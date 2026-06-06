"""
University Recommendation Algorithm Routes

Provides KNN-based recommendations for:
- Graduate programs (based on GRE scores and GPA)
- Undergraduate programs (based on SAT scores and tuition budget)
"""

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse
import csv
import math
import time
from pathlib import Path
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Global data caches
graduate_data = None
undergraduate_data = None


def load_graduate_data() -> List[Dict]:
    """Load and cache graduate university data"""
    global graduate_data
    if graduate_data is None:
        logger.info("📊 Loading graduate dataset...")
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
            logger.info(f"✅ Graduate data loaded: {len(graduate_data)} records in {load_time:.2f}s")
        except Exception as e:
            logger.error(f"❌ Error loading graduate data: {e}")
            graduate_data = []
    
    return graduate_data


def load_undergraduate_data() -> Dict:
    """Load and cache undergraduate university data"""
    global undergraduate_data
    if undergraduate_data is None:
        logger.info("📊 Loading undergraduate dataset...")
        start_time = time.time()
        
        undergraduate_data = {}
        try:
            csv_path = PROJECT_ROOT / 'WebScraped_data' / 'csv' / 'Undergrad' / 'MERGED2016_17_PP.csv'
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for i, row in enumerate(reader):
                    if i > 50000:  # Limit for performance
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
                                'rank': i
                            }
                    except (ValueError, KeyError):
                        continue
            
            load_time = time.time() - start_time
            logger.info(f"✅ Undergraduate data loaded: {len(undergraduate_data)} universities in {load_time:.2f}s")
        except Exception as e:
            logger.error(f"❌ Error loading undergraduate data: {e}")
            undergraduate_data = {}
    
    return undergraduate_data


def euclidean_distance(test_point: List[float], train_point: Dict) -> float:
    """Calculate Euclidean distance between test and training points"""
    distance = 0
    train_values = [train_point['greV'], train_point['greQ'], train_point['greA'], train_point['cgpa']]
    for i in range(4):
        test_val = test_point[i] if i < len(test_point) else 0
        train_val = train_values[i] if i < len(train_values) else 0
        distance += (test_val - train_val) ** 2
    return math.sqrt(distance)


def knn_graduate(data: List[Dict], test_instance: Dict, k: int = 7) -> List[Tuple[str, int]]:
    """K-Nearest Neighbors algorithm for graduate recommendations"""
    test_point = [
        test_instance['greV'],
        test_instance['greQ'],
        test_instance['greA'],
        test_instance['cgpa']
    ]
    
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
    return result[:5]


@router.get("/graduatealgo", response_class=HTMLResponse)
async def graduate_algorithm(
    greV: float = Query(..., description="GRE Verbal Score (130-170)", ge=130, le=170),
    greQ: float = Query(..., description="GRE Quantitative Score (130-170)", ge=130, le=170),
    greA: float = Query(..., description="GRE Analytical Writing Score (0-6)", ge=0, le=6),
    cgpa: float = Query(..., description="Cumulative GPA (0-4.0)", ge=0, le=4.0)
):
    """
    Generate graduate university recommendations based on GRE scores and GPA.
    Uses K-Nearest Neighbors algorithm.
    """
    logger.info(f"🔍 Graduate recommendation request: GRE V{greV} Q{greQ} W{greA}, GPA {cgpa}")
    start_time = time.time()
    
    try:
        # Load data
        data = load_graduate_data()
        
        if not data:
            return """
            <html>
                <head>
                    <title>Error</title>
                    <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
                </head>
                <body>
                    <div class="container mt-5">
                        <div class="alert alert-danger">
                            <h4>Error: Could not load graduate data</h4>
                            <p>Please contact system administrator.</p>
                        </div>
                        <a href="/graduate" class="btn btn-primary">Go Back</a>
                    </div>
                </body>
            </html>
            """
        
        # Create test instance
        test_instance = {'greV': greV, 'greQ': greQ, 'greA': greA, 'cgpa': cgpa}
        
        # Get recommendations
        result = knn_graduate(data, test_instance, k=7)
        
        process_time = time.time() - start_time
        logger.info(f"⚡ Graduate recommendations generated in {process_time:.3f}s")
        
        # Format results
        universities = [item[0] for item in result]
        
        return f'''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Graduate Recommendations</title>
            <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            <style>
                body {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                }}
                .container {{
                    max-width: 900px;
                }}
                .navbar {{
                    border-radius: 10px;
                    margin-bottom: 30px;
                }}
                .result-card {{
                    background: white;
                    border-radius: 15px;
                    padding: 40px;
                    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
                }}
                .uni-rank {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    width: 50px;
                    height: 50px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-weight: bold;
                    font-size: 20px;
                }}
                .table td {{
                    vertical-align: middle;
                    padding: 15px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                    <h3 class="navbar-brand">🎓 Graduate Recommendations</h3>
                    <div class="collapse navbar-collapse">
                        <ul class="navbar-nav ml-auto">
                            <li class="nav-item"><a class="nav-link" href="/">Home</a></li>
                            <li class="nav-item"><a class="nav-link" href="/undergraduate">Undergraduate</a></li>
                            <li class="nav-item"><a class="nav-link" href="/graduate">Graduate</a></li>
                            <li class="nav-item"><a class="nav-link" href="/chatbot">AI Chatbot</a></li>
                        </ul>
                    </div>
                </nav>
                
                <div class="result-card">
                    <h1>🎓 Your Graduate Program Recommendations</h1>
                    <p class="lead">Based on your profile:</p>
                    <div class="alert alert-info">
                        <strong>GRE Scores:</strong> Verbal {greV} | Quantitative {greQ} | Writing {greA}<br>
                        <strong>GPA:</strong> {cgpa}
                    </div>
                    <div class="alert alert-success">
                        <strong>⚡ Results generated in {process_time:.3f} seconds!</strong>
                    </div>
                    
                    <table class="table">
                        <thead class="thead-dark">
                            <tr>
                                <th width="80">Rank</th>
                                <th>University</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td><div class="uni-rank">1</div></td>
                                <td><h5>{universities[0] if len(universities) > 0 else "N/A"}</h5></td>
                            </tr>
                            <tr>
                                <td><div class="uni-rank">2</div></td>
                                <td><h5>{universities[1] if len(universities) > 1 else "N/A"}</h5></td>
                            </tr>
                            <tr>
                                <td><div class="uni-rank">3</div></td>
                                <td><h5>{universities[2] if len(universities) > 2 else "N/A"}</h5></td>
                            </tr>
                            <tr>
                                <td><div class="uni-rank">4</div></td>
                                <td><h5>{universities[3] if len(universities) > 3 else "N/A"}</h5></td>
                            </tr>
                            <tr>
                                <td><div class="uni-rank">5</div></td>
                                <td><h5>{universities[4] if len(universities) > 4 else "N/A"}</h5></td>
                            </tr>
                        </tbody>
                    </table>
                    
                    <div class="mt-4">
                        <a href="/graduate" class="btn btn-primary btn-lg">Try Again</a>
                        <a href="/chatbot" class="btn btn-secondary btn-lg">Ask AI Chatbot</a>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''
    except Exception as e:
        logger.error(f"❌ Error in graduate algorithm: {e}")
        return f"<html><body><div class='alert alert-danger'>Error: {str(e)}</div><a href='/graduate'>Go Back</a></body></html>"


@router.get("/undergraduatealgo", response_class=HTMLResponse)
async def undergraduate_algorithm(
    sat: float = Query(..., description="SAT Score (400-1600)", ge=400, le=1600),
    tution: float = Query(..., description="Maximum Tuition Budget (USD)", ge=0)
):
    """
    Generate undergraduate university recommendations based on SAT score and tuition budget.
    Uses scoring algorithm with acceptance rate, tuition, and SAT requirements.
    """
    logger.info(f"🔍 Undergraduate recommendation request: SAT {sat}, Max Tuition ${tution:,.0f}")
    start_time = time.time()
    
    try:
        # Load data
        data = load_undergraduate_data()
        
        if not data:
            return """
            <html>
                <head>
                    <title>Error</title>
                    <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
                </head>
                <body>
                    <div class="container mt-5">
                        <div class="alert alert-danger">
                            <h4>Error: Could not load undergraduate data</h4>
                            <p>Please contact system administrator.</p>
                        </div>
                        <a href="/undergraduate" class="btn btn-primary">Go Back</a>
                    </div>
                </body>
            </html>
            """
        
        # Filter and score universities
        filtered_unis = []
        for name, info in data.items():
            # Check if user meets criteria
            if sat >= info['sat'] * 0.9 and tution >= info['tuition']:  # Allow 10% below SAT average
                # Calculate match score
                score = (
                    0.4 * (1 - abs(sat - info['sat']) / 1600) +  # SAT match
                    0.35 * info['accept_rate'] +  # Higher acceptance rate is better
                    0.15 * (1 - info['tuition'] / 100000) +  # Lower tuition is better
                    0.1 * (1 - info['rank'] / 50000)  # Lower rank number is better
                )
                filtered_unis.append((name, info, score))
        
        # Sort by score and get top 5
        filtered_unis.sort(key=lambda x: x[2], reverse=True)
        top_5 = filtered_unis[:5]
        
        process_time = time.time() - start_time
        logger.info(f"⚡ Undergraduate recommendations generated in {process_time:.3f}s")
        
        if not top_5:
            return f'''
            <!DOCTYPE html>
            <html>
                <head>
                    <title>No Recommendations Found</title>
                    <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
                    <style>
                        body {{
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            min-height: 100vh;
                            padding: 20px;
                        }}
                    </style>
                </head>
                <body>
                    <div class="container mt-5">
                        <div class="alert alert-warning">
                            <h4>⚠️ No Universities Found</h4>
                            <p>No universities match your criteria:</p>
                            <ul>
                                <li><strong>SAT Score:</strong> {sat}</li>
                                <li><strong>Maximum Tuition:</strong> ${tution:,.0f}</li>
                            </ul>
                            <p>Try:</p>
                            <ul>
                                <li>Lowering your SAT requirement</li>
                                <li>Increasing your tuition budget</li>
                            </ul>
                            <a href="/undergraduate" class="btn btn-primary">Try Again</a>
                        </div>
                    </div>
                </body>
            </html>
            '''
        
        # Build results HTML
        rows_html = ""
        for i, (name, info, score) in enumerate(top_5, 1):
            rows_html += f'''
            <tr>
                <td><div class="uni-rank">{i}</div></td>
                <td>
                    <h5>{name}</h5>
                    <small class="text-muted">{info['city']}, {info['state']}</small>
                </td>
                <td>${info['tuition']:,.0f}</td>
                <td>{info['sat']:.0f}</td>
                <td>{info['accept_rate']:.1%}</td>
            </tr>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Undergraduate Recommendations</title>
            <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
            <style>
                body {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                }}
                .container {{
                    max-width: 1000px;
                }}
                .navbar {{
                    border-radius: 10px;
                    margin-bottom: 30px;
                }}
                .result-card {{
                    background: white;
                    border-radius: 15px;
                    padding: 40px;
                    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
                }}
                .uni-rank {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    width: 50px;
                    height: 50px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-weight: bold;
                    font-size: 20px;
                }}
                .table td {{
                    vertical-align: middle;
                    padding: 15px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                    <h3 class="navbar-brand">🎓 Undergraduate Recommendations</h3>
                    <div class="collapse navbar-collapse">
                        <ul class="navbar-nav ml-auto">
                            <li class="nav-item"><a class="nav-link" href="/">Home</a></li>
                            <li class="nav-item"><a class="nav-link" href="/undergraduate">Undergraduate</a></li>
                            <li class="nav-item"><a class="nav-link" href="/graduate">Graduate</a></li>
                            <li class="nav-item"><a class="nav-link" href="/chatbot">AI Chatbot</a></li>
                        </ul>
                    </div>
                </nav>
                
                <div class="result-card">
                    <h1>🎓 Your University Recommendations</h1>
                    <p class="lead">Based on your profile:</p>
                    <div class="alert alert-info">
                        <strong>SAT Score:</strong> {sat}<br>
                        <strong>Maximum Tuition:</strong> ${tution:,.0f} per year
                    </div>
                    <div class="alert alert-success">
                        <strong>⚡ Results generated in {process_time:.3f} seconds!</strong>
                    </div>
                    
                    <table class="table">
                        <thead class="thead-dark">
                            <tr>
                                <th width="80">Rank</th>
                                <th>University</th>
                                <th>Tuition</th>
                                <th>Avg SAT</th>
                                <th>Acceptance Rate</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows_html}
                        </tbody>
                    </table>
                    
                    <div class="mt-4">
                        <a href="/undergraduate" class="btn btn-primary btn-lg">Try Again</a>
                        <a href="/chatbot" class="btn btn-secondary btn-lg">Ask AI Chatbot</a>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''
    except Exception as e:
        logger.error(f"❌ Error in undergraduate algorithm: {e}")
        return f"<html><body><div class='alert alert-danger'>Error: {str(e)}</div><a href='/undergraduate'>Go Back</a></body></html>"
