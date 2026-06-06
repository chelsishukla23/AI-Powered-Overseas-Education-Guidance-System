import random
from flask import Flask, render_template, request, redirect
from flask_cors import CORS
from markupsafe import escape
import csv
import math
import time
import json
from pathlib import Path
import os

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

app = Flask(__name__, static_folder='../static/dist', template_folder='../static')
CORS(app)  # Enable CORS for all routes

# Global variables to cache data
graduate_data = None
undergraduate_data = None

def load_graduate_data_simple():
    """Load graduate data using simple CSV reader"""
    global graduate_data
    if graduate_data is None:
        print("📊 Loading graduate dataset (one-time operation)...")
        start_time = time.time()
        
        graduate_data = []
        try:
            csv_path = PROJECT_ROOT / 'WebScraped_data' / 'csv' / 'Processed_data.csv'
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        data_point = {
                            'greV': float(row['greV']),
                            'greQ': float(row['greQ']), 
                            'greA': float(row['greA']),
                            'cgpa': float(row['cgpa']),
                            'univName': row['univName'].strip('"')
                        }
                        graduate_data.append(data_point)
                    except (ValueError, KeyError):
                        continue
            
            load_time = time.time() - start_time
            print(f"✅ Graduate data loaded in {load_time:.2f} seconds ({len(graduate_data)} records)")
        except Exception as e:
            print(f"❌ Error loading graduate data: {e}")
            graduate_data = []
    
    return graduate_data

def load_undergraduate_data_simple():
    """Load undergraduate data using simple CSV reader"""
    global undergraduate_data
    if undergraduate_data is None:
        print("📊 Loading undergraduate dataset (one-time operation)...")
        start_time = time.time()
        
        undergraduate_data = {}
        try:
            csv_path = PROJECT_ROOT / 'WebScraped_data' / 'csv' / 'Undergrad' / 'MERGED2016_17_PP.csv'
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for i, row in enumerate(reader):
                    if i > 50000:  # Limit for faster loading
                        break
                    try:
                        name = row.get('INSTNM', '').strip()
                        if not name:
                            continue
                            
                        tuition = float(row.get('TUITIONFEE_OUT', 0))
                        sat = float(row.get('SAT_AVG_ALL', 0))
                        accept_rate = float(row.get('ADM_RATE_ALL', 0))
                        
                        if tuition > 0 and sat > 0 and accept_rate > 0:
                            undergraduate_data[name] = {
                                'tuition': tuition,
                                'sat': sat,
                                'accept_rate': accept_rate,
                                'city': row.get('CITY', 'Unknown'),
                                'state': row.get('STABBR', 'Unknown'),
                                'rank': i  # Use row number as rank
                            }
                    except (ValueError, KeyError):
                        continue
            
            load_time = time.time() - start_time
            print(f"✅ Undergraduate data loaded in {load_time:.2f} seconds ({len(undergraduate_data)} universities)")
        except Exception as e:
            print(f"❌ Error loading undergraduate data: {e}")
            undergraduate_data = {}
    
    return undergraduate_data

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/graduate')
def graduate():
    return render_template('graduate.html')

@app.route("/main")
def return_main():
    return render_template('index.html')

@app.route('/undergraduate')
def undergraduate():
    return render_template('undergraduate.html')

def euclidean_distance(test_point, train_point):
    """Calculate Euclidean distance between two points"""
    distance = 0
    for i in range(4):  # greV, greQ, greA, cgpa
        test_val = test_point[i] if i < len(test_point) else 0
        train_val = list(train_point.values())[i] if i < len(train_point) else 0
        distance += (test_val - train_val) ** 2
    return math.sqrt(distance)

def knn_simple(data, test_instance, k=5):
    """Simple KNN implementation"""
    start_time = time.time()
    
    test_point = [test_instance['greV'], test_instance['greQ'], test_instance['greA'], test_instance['cgpa']]
    
    # Calculate distances
    distances = []
    for record in data:
        distance = euclidean_distance(test_point, record)
        distances.append((record['univName'], distance))
    
    # Sort by distance and get top k
    distances.sort(key=lambda x: x[1])
    top_k = distances[:k]
    
    # Count university occurrences
    uni_count = {}
    for uni_name, _ in top_k:
        uni_count[uni_name] = uni_count.get(uni_name, 0) + 1
    
    # Sort by frequency
    result = sorted(uni_count.items(), key=lambda x: x[1], reverse=True)
    
    process_time = time.time() - start_time
    print(f"⚡ KNN processed in {process_time:.3f} seconds")
    
    return result[:5]  # Return top 5

@app.route('/graduatealgo')
def graduatealgo():
    print("🔍 Processing graduate recommendation request...")
    start_time = time.time()
    
    try:
        # Get user input
        greV = float(request.args.get("greV", 150))
        greQ = float(request.args.get("greQ", 150))
        greA = float(request.args.get("greA", 3))
        cgpa = float(request.args.get("cgpa", 3.0))
        
        # Load data
        data = load_graduate_data_simple()
        
        if not data:
            return "Error: Could not load graduate data"
        
        # Create test instance
        test_instance = {'greV': greV, 'greQ': greQ, 'greA': greA, 'cgpa': cgpa}
        
        # Get recommendations
        result = knn_simple(data, test_instance, k=7)
        
        process_time = time.time() - start_time
        print(f"⚡ Graduate recommendations generated in {process_time:.3f} seconds")
        
        # Format results
        universities = [item[0] for item in result[:5]]
        
        return f'''
        <html>
            <head>
                <title>Graduate University Recommendations</title>
                <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            </head>
            <body>
                <div class="container">
                    <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                        <h3 class="navbar-brand">Graduate Recommendations</h3>
                        <div class="collapse navbar-collapse">
                            <ul class="navbar-nav mr-auto">
                                <li class="nav-item"><a class="nav-link" href="/">Home</a></li>
                                <li class="nav-item"><a class="nav-link" href="/undergraduate">Undergraduate</a></li>
                                <li class="nav-item"><a class="nav-link" href="/graduate">Graduate</a></li>
                            </ul>
                        </div>
                    </nav>
                    <div class="jumbotron">
                        <h1>🎓 Graduate Program Recommendations</h1>
                        <p class="lead">Based on GRE: V{greV} Q{greQ} W{greA} | GPA: {cgpa}</p>
                        <div class="alert alert-success">
                            <strong>⚡ Results generated in {process_time:.3f} seconds!</strong>
                        </div>
                        <table class="table table-striped">
                            <thead class="thead-dark">
                                <tr><th>Rank</th><th>University</th></tr>
                            </thead>
                            <tbody>
                                <tr><td>1</td><td>{universities[0] if len(universities) > 0 else "N/A"}</td></tr>
                                <tr><td>2</td><td>{universities[1] if len(universities) > 1 else "N/A"}</td></tr>
                                <tr><td>3</td><td>{universities[2] if len(universities) > 2 else "N/A"}</td></tr>
                                <tr><td>4</td><td>{universities[3] if len(universities) > 3 else "N/A"}</td></tr>
                                <tr><td>5</td><td>{universities[4] if len(universities) > 4 else "N/A"}</td></tr>
                            </tbody>
                        </table>
                        <a href="/graduate" class="btn btn-primary">Try Again</a>
                    </div>
                </div>
            </body>
        </html>
        '''
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/undergraduatealgo')
def undergraduatealgo():
    print("🔍 Processing undergraduate recommendation request...")
    start_time = time.time()
    
    try:
        # Get user input
        sat_score = float(request.args.get("sat", 1000))
        max_tuition = float(request.args.get("tution", 50000))
        
        # Load data
        data = load_undergraduate_data_simple()
        
        if not data:
            return "Error: Could not load undergraduate data"
        
        # Filter universities
        filtered_unis = []
        for name, info in data.items():
            if sat_score >= info['sat'] and max_tuition >= info['tuition']:
                # Calculate score
                score = (0.4 * (1 - info['sat']/1600) + 
                        0.35 * info['accept_rate'] + 
                        0.15 * (1 - info['tuition']/100000) + 
                        0.1 * (1 - info['rank']/50000))
                filtered_unis.append((name, info['accept_rate'], score))
        
        # Sort by score and get top 5
        filtered_unis.sort(key=lambda x: x[2], reverse=True)
        top_5 = filtered_unis[:5]
        
        process_time = time.time() - start_time
        print(f"⚡ Undergraduate recommendations generated in {process_time:.3f} seconds")
        
        if not top_5:
            return f'''
            <html>
                <head>
                    <title>No Recommendations Found</title>
                    <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
                </head>
                <body>
                    <div class="container">
                        <div class="alert alert-warning mt-4">
                            <h4>No Universities Found</h4>
                            <p>No universities match your criteria (SAT: {sat_score}, Max Tuition: ${max_tuition:,.0f})</p>
                            <p>Try lowering your SAT requirement or increasing your budget.</p>
                            <a href="/undergraduate" class="btn btn-primary">Try Again</a>
                        </div>
                    </div>
                </body>
            </html>
            '''
        
        return f'''
        <html>
            <head>
                <title>Undergraduate University Recommendations</title>
                <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            </head>
            <body>
                <div class="container">
                    <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                        <h3 class="navbar-brand">Undergraduate Recommendations</h3>
                        <div class="collapse navbar-collapse">
                            <ul class="navbar-nav mr-auto">
                                <li class="nav-item"><a class="nav-link" href="/">Home</a></li>
                                <li class="nav-item"><a class="nav-link" href="/undergraduate">Undergraduate</a></li>
                                <li class="nav-item"><a class="nav-link" href="/graduate">Graduate</a></li>
                            </ul>
                        </div>
                    </nav>
                    <div class="jumbotron">
                        <h1>🎓 University Recommendations</h1>
                        <p class="lead">Based on SAT Score: {sat_score} | Max Tuition: ${max_tuition:,.0f}</p>
                        <div class="alert alert-success">
                            <strong>⚡ Results generated in {process_time:.3f} seconds!</strong>
                        </div>
                        <table class="table table-striped">
                            <thead class="thead-dark">
                                <tr><th>Rank</th><th>University</th><th>Acceptance Rate</th></tr>
                            </thead>
                            <tbody>
                                <tr><td>1</td><td>{top_5[0][0] if len(top_5) > 0 else "N/A"}</td><td>{f"{top_5[0][1]:.1%}" if len(top_5) > 0 else "N/A"}</td></tr>
                                <tr><td>2</td><td>{top_5[1][0] if len(top_5) > 1 else "N/A"}</td><td>{f"{top_5[1][1]:.1%}" if len(top_5) > 1 else "N/A"}</td></tr>
                                <tr><td>3</td><td>{top_5[2][0] if len(top_5) > 2 else "N/A"}</td><td>{f"{top_5[2][1]:.1%}" if len(top_5) > 2 else "N/A"}</td></tr>
                                <tr><td>4</td><td>{top_5[3][0] if len(top_5) > 3 else "N/A"}</td><td>{f"{top_5[3][1]:.1%}" if len(top_5) > 3 else "N/A"}</td></tr>
                                <tr><td>5</td><td>{top_5[4][0] if len(top_5) > 4 else "N/A"}</td><td>{f"{top_5[4][1]:.1%}" if len(top_5) > 4 else "N/A"}</td></tr>
                            </tbody>
                        </table>
                        <a href="/undergraduate" class="btn btn-primary">Try Again</a>
                    </div>
                </div>
            </body>
        </html>
        '''
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == '__main__':
    print("🎓 University Recommendation System (Simplified & Fixed)")
    print("=" * 65)
    print("🚀 Starting Flask Server...")
    print("📊 Data will be loaded on first request")
    print("⚡ Fast and reliable recommendations!")
    print("🌐 Server will be available at: http://localhost:5000")
    print("=" * 65)
    app.run(debug=True, host='0.0.0.0', port=5000)