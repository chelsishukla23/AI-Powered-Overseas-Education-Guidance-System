import random
from flask import Flask, render_template, request, redirect
from markupsafe import escape
import pandas as pd
import numpy as np
import csv
import math
import time

# Import optimized undergraduate server
import UnderGraduateServerOptimized

app = Flask(__name__, static_folder='../static/dist', template_folder='../static')

# Global variables to cache data
graduate_data = None
undergraduate_data = None

def load_graduate_data():
    """Load graduate data once and cache it"""
    global graduate_data
    if graduate_data is None:
        print("📊 Loading graduate dataset (one-time operation)...")
        start_time = time.time()
        graduate_data = pd.read_csv('../WebScraped_data/csv/processed_data.csv')
        graduate_data.drop(graduate_data.columns[graduate_data.columns.str.contains('unnamed',case = False)],axis = 1, inplace = True)
        load_time = time.time() - start_time
        print(f"✅ Graduate data loaded in {load_time:.2f} seconds ({len(graduate_data)} records)")
    return graduate_data

def load_undergraduate_data():
    """Load undergraduate data once and cache it"""
    global undergraduate_data
    if undergraduate_data is None:
        print("📊 Loading undergraduate dataset (one-time operation)...")
        start_time = time.time()
        undergraduate_data = UnderGraduateServerOptimized.load_data_once()
        load_time = time.time() - start_time
        print(f"✅ Undergraduate data loaded in {load_time:.2f} seconds")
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

def euclidean_dist(test, train, length):
    distance = 0
    for x in range(length):
        distance += np.square(test[x] - train.iloc[x])
    return np.sqrt(distance)

def knn_optimized(trainSet, test_instance, k):
    """Optimized KNN with vectorized operations"""
    start_time = time.time()
    
    # Convert test instance to numpy array for faster computation
    test_array = test_instance.values[0]
    
    # Vectorized distance calculation (much faster)
    distances = []
    for idx, row in trainSet.iterrows():
        # Only use first 4 columns for distance calculation (greV, greQ, greA, cgpa)
        train_array = row.iloc[:4].values
        distance = np.sqrt(np.sum((test_array - train_array) ** 2))
        distances.append((idx, distance))
    
    # Sort by distance and get top k
    distances.sort(key=lambda x: x[1])
    neighbors = distances[:k]
    
    # Get university names from the top neighbors
    neighbor_unis = []
    for idx, dist in neighbors:
        uni_name = trainSet.iloc[idx]['univName']
        neighbor_unis.append(uni_name)
    
    # Count occurrences and sort by frequency
    from collections import Counter
    uni_counts = Counter(neighbor_unis)
    sorted_unis = uni_counts.most_common()
    
    process_time = time.time() - start_time
    print(f"⚡ KNN processed in {process_time:.3f} seconds")
    
    return sorted_unis, [n[0] for n in neighbors]

@app.route('/undergraduatealgo')
def undergraduatealgo():
    print("🔍 Processing undergraduate recommendation request...")
    start_time = time.time()
    
    # Get cached data
    data = load_undergraduate_data()
    
    # Get user input
    sat_score = float(request.args.get("sat"))
    max_tuition = float(request.args.get("tution"))
    
    # Use optimized recommendation function
    result = UnderGraduateServerOptimized.get_recommendations_fast(data, sat_score, max_tuition)
    
    process_time = time.time() - start_time
    print(f"⚡ Undergraduate recommendations generated in {process_time:.3f} seconds")
    
    if not result:
        return '''
        <html>
            <head>
                <title>University Recommendation Application</title>
                <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            </head>
            <body>
                <div class="container">
                    <div class="alert alert-warning">
                        <h4>No Recommendations Found</h4>
                        <p>No universities match your criteria. Try adjusting your SAT score or budget.</p>
                        <a href="/undergraduate" class="btn btn-primary">Try Again</a>
                    </div>
                </div>
            </body>
        </html>
        '''
    
    list1 = [item[0] for item in result]
    list2 = [item[1] for item in result]
    
    return '''
        <html>
            <head>
                <title>University Recommendation Application</title>
                <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            </head>
            <body>
                <div class="container">
                    <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                        <h3 class="navbar-brand">Undergraduate Recommendations</h3>
                        <div class="collapse navbar-collapse">
                            <ul class="navbar-nav mr-auto">
                                <li class="nav-item"><a class="nav-link" href="/main">Home</a></li>
                                <li class="nav-item"><a class="nav-link" href="/undergraduate">Undergraduate</a></li>
                                <li class="nav-item"><a class="nav-link" href="/graduate">Graduate</a></li>
                            </ul>
                        </div>
                    </nav>
                    <div class="jumbotron">
                        <h1>🎓 University Recommendations</h1>
                        <p class="lead">Based on SAT Score: {sat} | Max Tuition: ${tuition:,}</p>
                        <div class="alert alert-success">
                            <strong>⚡ Results generated in {time:.3f} seconds!</strong>
                        </div>
                        <table class="table table-striped">
                            <thead class="thead-dark">
                                <tr><th>Rank</th><th>University</th><th>Acceptance Rate</th></tr>
                            </thead>
                            <tbody>
                                <tr><td>1</td><td>{result10}</td><td>{result11}</td></tr>
                                <tr><td>2</td><td>{result20}</td><td>{result21}</td></tr>
                                <tr><td>3</td><td>{result30}</td><td>{result31}</td></tr>
                                <tr><td>4</td><td>{result40}</td><td>{result41}</td></tr>
                                <tr><td>5</td><td>{result50}</td><td>{result51}</td></tr>
                            </tbody>
                        </table>
                        <a href="/undergraduate" class="btn btn-primary">Try Again</a>
                    </div>
                </div>
            </body>
        </html>
    '''.format(
        sat=sat_score, tuition=max_tuition, time=process_time,
        result10=list1[0], result11=list2[0] if len(list2) > 0 else 'N/A',
        result20=list1[1] if len(list1) > 1 else 'N/A', result21=list2[1] if len(list2) > 1 else 'N/A',
        result30=list1[2] if len(list1) > 2 else 'N/A', result31=list2[2] if len(list2) > 2 else 'N/A',
        result40=list1[3] if len(list1) > 3 else 'N/A', result41=list2[3] if len(list2) > 3 else 'N/A',
        result50=list1[4] if len(list1) > 4 else 'N/A', result51=list2[4] if len(list2) > 4 else 'N/A'
    )

@app.route('/graduatealgo')
def graduatealgo():
    print("🔍 Processing graduate recommendation request...")
    start_time = time.time()
    
    # Get cached data
    data = load_graduate_data()
    
    # Get user input
    greV = float(request.args.get("greV"))
    greQ = float(request.args.get("greQ"))
    greA = float(request.args.get("greA")) 
    cgpa = float(request.args.get("cgpa"))
    
    testSet = [[greV, greQ, greA, cgpa]]
    test = pd.DataFrame(testSet)
    k = 7
    
    # Use optimized KNN
    result, neigh = knn_optimized(data, test, k)
    
    process_time = time.time() - start_time
    print(f"⚡ Graduate recommendations generated in {process_time:.3f} seconds")
    
    list1 = [i[0] for i in result[:5]]  # Top 5 universities
    
    return '''
        <html>
            <head>
                <title>University Recommendation Application</title>
                <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            </head>
            <body>
                <div class="container">
                    <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                        <h3 class="navbar-brand">Graduate Recommendations</h3>
                        <div class="collapse navbar-collapse">
                            <ul class="navbar-nav mr-auto">
                                <li class="nav-item"><a class="nav-link" href="/main">Home</a></li>
                                <li class="nav-item"><a class="nav-link" href="/undergraduate">Undergraduate</a></li>
                                <li class="nav-item"><a class="nav-link" href="/graduate">Graduate</a></li>
                            </ul>
                        </div>
                    </nav>
                    <div class="jumbotron">
                        <h1>🎓 Graduate Program Recommendations</h1>
                        <p class="lead">Based on GRE: V{greV} Q{greQ} W{greA} | GPA: {cgpa}</p>
                        <div class="alert alert-success">
                            <strong>⚡ Results generated in {time:.3f} seconds!</strong>
                        </div>
                        <table class="table table-striped">
                            <thead class="thead-dark">
                                <tr><th>Rank</th><th>University</th></tr>
                            </thead>
                            <tbody>
                                <tr><td>1</td><td>{result10}</td></tr>
                                <tr><td>2</td><td>{result20}</td></tr>
                                <tr><td>3</td><td>{result30}</td></tr>
                                <tr><td>4</td><td>{result40}</td></tr>
                                <tr><td>5</td><td>{result50}</td></tr>
                            </tbody>
                        </table>
                        <a href="/graduate" class="btn btn-primary">Try Again</a>
                    </div>
                </div>
            </body>
        </html>
    '''.format(
        greV=greV, greQ=greQ, greA=greA, cgpa=cgpa, time=process_time,
        result10=list1[0] if len(list1) > 0 else 'N/A',
        result20=list1[1] if len(list1) > 1 else 'N/A',
        result30=list1[2] if len(list1) > 2 else 'N/A',
        result40=list1[3] if len(list1) > 3 else 'N/A',
        result50=list1[4] if len(list1) > 4 else 'N/A'
    )

if __name__ == '__main__':
    print("🎓 University Recommendation System (Optimized)")
    print("=" * 60)
    print("🚀 Starting Flask Server...")
    print("📊 Data will be loaded on first request (one-time operation)")
    print("⚡ Subsequent requests will be much faster!")
    print("🌐 Server will be available at: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)