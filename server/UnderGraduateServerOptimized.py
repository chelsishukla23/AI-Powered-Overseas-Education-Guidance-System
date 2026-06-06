import csv
import urllib.request
import pandas as pd
import numpy as np
from flask import request
import time

# Global variables for caching
cached_data = None
university_rankings = None

class UserProfile:
    def __init__(self, sat_score, max_tuition):
        self.sat_score = sat_score
        self.max_tuition = max_tuition

class College_Info:
    def __init__(self, rank, city, state, tuition, sat, accept_rate, debt, male_ratio):
        self.rank = rank
        self.city = city
        self.state = state
        self.tuition = tuition
        self.sat = sat
        self.accept_rate = accept_rate
        self.debt = debt
        self.male_ratio = male_ratio

def get_university_rankings():
    """Get university rankings (cached)"""
    global university_rankings
    if university_rankings is None:
        print("📈 Fetching university rankings...")
        try:
            url = "http://www.4icu.org/us/"
            handle = urllib.request.urlopen(url)
            html = handle.read().decode("utf8")
            
            university_rankings = {}
            location = 0
            rank = 0
            while True:
                try:
                    location1 = html.index('.htm">', location)
                    location2 = html.index('</a>', location1)
                    university_rankings[html[(location1 + len('.htm">')): location2]] = rank
                    rank += 1
                    location = location2 + 1
                except:
                    break
        except:
            # Fallback: create dummy rankings
            university_rankings = {}
            print("⚠️ Using fallback rankings (no internet connection)")
    
    return university_rankings

def load_data_once():
    """Load and process all data once, return processed data"""
    global cached_data
    
    if cached_data is not None:
        return cached_data
    
    print("📊 Processing undergraduate data (one-time operation)...")
    start_time = time.time()
    
    # Load CSV data
    data_file = '../WebScraped_data/csv/Undergrad/MERGED2016_17_PP.csv'
    
    try:
        # Use pandas for faster CSV reading
        df = pd.read_csv(data_file, low_memory=False)
        
        # Filter for required columns
        required_cols = ['INSTNM', 'CITY', 'STABBR', 'TUITIONFEE_OUT', 'SAT_AVG_ALL', 'ADM_RATE_ALL', 'DEBT_MDN_SUPP', 'UGDS_MEN']
        
        # Check which columns exist
        existing_cols = [col for col in required_cols if col in df.columns]
        df_filtered = df[existing_cols].copy()
        
        # Convert numeric columns
        numeric_cols = ['TUITIONFEE_OUT', 'SAT_AVG_ALL', 'ADM_RATE_ALL', 'DEBT_MDN_SUPP', 'UGDS_MEN']
        for col in numeric_cols:
            if col in df_filtered.columns:
                df_filtered[col] = pd.to_numeric(df_filtered[col], errors='coerce')
        
        # Remove rows with missing critical data
        df_filtered = df_filtered.dropna(subset=['INSTNM', 'TUITIONFEE_OUT', 'SAT_AVG_ALL', 'ADM_RATE_ALL'])
        
        # Get rankings
        rankings = get_university_rankings()
        
        # Process into final format
        processed_data = {}
        
        for idx, row in df_filtered.iterrows():
            name = row['INSTNM']
            
            # Get ranking (default to high number if not found)
            rank = rankings.get(name, 1000)
            
            try:
                college_info = College_Info(
                    rank=rank,
                    city=row.get('CITY', 'Unknown'),
                    state=row.get('STABBR', 'Unknown'),
                    tuition=float(row['TUITIONFEE_OUT']),
                    sat=float(row['SAT_AVG_ALL']),
                    accept_rate=float(row['ADM_RATE_ALL']),
                    debt=float(row.get('DEBT_MDN_SUPP', 0)),
                    male_ratio=float(row.get('UGDS_MEN', 0.5))
                )
                processed_data[name] = college_info
            except (ValueError, TypeError):
                continue
        
        cached_data = processed_data
        load_time = time.time() - start_time
        print(f"✅ Processed {len(processed_data)} universities in {load_time:.2f} seconds")
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        cached_data = {}
    
    return cached_data

def filter_colleges_fast(user_profile, data):
    """Fast filtering of colleges"""
    result = {}
    for name, college in data.items():
        if (user_profile.sat_score >= college.sat and 
            user_profile.max_tuition >= college.tuition):
            result[name] = college
    return result

def normalize_data_fast(data):
    """Fast normalization using numpy"""
    data_array = np.array(data)
    min_val = np.min(data_array)
    max_val = np.max(data_array)
    if max_val == min_val:
        return np.ones_like(data_array)
    return (data_array - min_val) / (max_val - min_val)

def get_recommendations_fast(data, sat_score, max_tuition):
    """Fast recommendation generation"""
    start_time = time.time()
    
    user_profile = UserProfile(sat_score, max_tuition)
    
    # Filter colleges
    filtered_data = filter_colleges_fast(user_profile, data)
    
    if not filtered_data:
        return []
    
    # Extract data for vectorized operations
    names = list(filtered_data.keys())
    tuitions = [college.tuition for college in filtered_data.values()]
    sats = [college.sat for college in filtered_data.values()]
    accept_rates = [college.accept_rate for college in filtered_data.values()]
    ranks = [college.rank for college in filtered_data.values()]
    
    # Normalize using numpy (much faster)
    tuitions_norm = normalize_data_fast(tuitions)
    sats_norm = normalize_data_fast(sats)
    ranks_norm = normalize_data_fast(ranks)
    
    # Calculate scores vectorized
    scores = {}
    for i, name in enumerate(names):
        score = (0.15 * (1 - tuitions_norm[i]) + 
                0.4 * (1 - sats_norm[i]) + 
                0.35 * accept_rates[i] + 
                0.2 * (1 - ranks_norm[i]))
        scores[name] = score
    
    # Get top 5
    top_colleges = sorted(scores.items(), key=lambda x: -x[1])[:5]
    
    # Format results
    result = []
    for name, score in top_colleges:
        college = filtered_data[name]
        result.append((name, f"{college.accept_rate:.1%}"))
    
    process_time = time.time() - start_time
    print(f"⚡ Filtered {len(filtered_data)} colleges in {process_time:.3f} seconds")
    
    return result

def main():
    """Main function for compatibility"""
    try:
        # Get user input from Flask request
        sat_score = float(request.args.get("sat", 1000))
        max_tuition = float(request.args.get("tution", 50000))
        
        # Load data
        data = load_data_once()
        
        # Get recommendations
        return get_recommendations_fast(data, sat_score, max_tuition)
    except Exception as e:
        print(f"❌ Error in main function: {e}")
        return []