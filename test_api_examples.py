"""
API Usage Examples for Admission Readiness Analysis

Demonstrates how to use the API endpoints from frontend or other clients.
"""

import requests
import json


# Base URL (adjust for your deployment)
BASE_URL = "http://localhost:8000"


def example_1_health_check():
    """Example 1: Check if the service is running"""
    print("=" * 80)
    print("EXAMPLE 1: Health Check")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/admission/health")
    data = response.json()
    
    print(f"Status: {data['status']}")
    print(f"Service: {data['service']}")
    print("\nComponents:")
    for component, status in data['components']['components'].items():
        print(f"  - {component}: {status}")
    print()


def example_2_get_info():
    """Example 2: Get service information"""
    print("=" * 80)
    print("EXAMPLE 2: Service Information")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/admission/info")
    data = response.json()
    
    print(f"Service: {data['service']}")
    print(f"Version: {data['version']}")
    print(f"\nDescription: {data['description']}")
    print(f"\nSupported Formats: {', '.join(data['supported_formats'])}")
    print(f"\nFeatures:")
    for feature in data['features']:
        print(f"  • {feature}")
    print()


def example_3_analyze_with_text():
    """Example 3: Analyze using text-only (JSON payload)"""
    print("=" * 80)
    print("EXAMPLE 3: Analyze with Text (JSON)")
    print("=" * 80)
    
    payload = {
        "sop_text": """
        My passion for computer science began in high school and has grown stronger 
        throughout my undergraduate studies at Stanford University, where I achieved 
        a 3.8 GPA. I am determined to pursue a Master's degree in Artificial Intelligence 
        to advance my skills in machine learning and contribute to solving real-world 
        problems in healthcare.
        
        I have demonstrated strong research capabilities by leading a team project on 
        medical image analysis that achieved 92% accuracy. My goal is clear: to become 
        a research scientist specializing in AI for healthcare applications.
        """,
        
        "resume_text": """
        EDUCATION
        Stanford University
        Bachelor of Science in Computer Science, GPA: 3.8/4.0
        
        EXPERIENCE
        Research Assistant | Stanford AI Lab | 2022-2023
        • Led team of 3 in developing medical image analysis system
        • Achieved 92% accuracy using deep learning techniques
        • Published findings in peer-reviewed conference
        
        Software Engineering Intern | Microsoft | Summer 2022
        • Developed machine learning pipeline processing 1M+ records
        • Improved system performance by 35%
        • Collaborated with 10+ engineers on cloud infrastructure
        
        SKILLS
        Python, TensorFlow, PyTorch, scikit-learn, AWS
        
        ACHIEVEMENTS
        • Published 1 paper in AI conference
        • Won university coding competition (200+ participants)
        """,
        
        "gpa": 3.8,
        "gpa_scale": 4.0,
        "gre_total": 325,
        "toefl": 108,
        "target_countries": ["USA", "Canada"],
        "program_type": "graduate"
    }
    
    response = requests.post(
        f"{BASE_URL}/admission/analyze-text",
        json=payload
    )
    
    if response.status_code == 200:
        data = response.json()
        
        if data['success']:
            result = data['data']
            
            print(f"\n✅ Analysis Successful!")
            print(f"\n🎯 Unified Score: {result['unified_score']:.1f}/100")
            print(f"📊 Category: {result['category']}")
            print(f"📝 {result['category_description']}")
            
            print(f"\n📈 Component Scores:")
            print(f"  • SOP: {result['scores']['sop']:.1f}")
            print(f"  • Resume: {result['scores']['resume']:.1f}")
            print(f"  • Academic: {result['scores']['academic']:.1f}")
            
            print(f"\n💪 Top Strengths:")
            for strength in result['insights']['strengths'][:3]:
                print(f"  • {strength}")
            
            print(f"\n🔧 Areas to Improve:")
            for improvement in result['insights']['improvements'][:3]:
                print(f"  • {improvement['area']}: {improvement['action']}")
            
        else:
            print(f"❌ Analysis failed: {data['error']}")
    else:
        print(f"❌ HTTP Error {response.status_code}: {response.text}")
    
    print()


def example_4_analyze_with_files():
    """Example 4: Analyze using file uploads"""
    print("=" * 80)
    print("EXAMPLE 4: Analyze with File Uploads")
    print("=" * 80)
    
    # Note: This example assumes you have SOP and Resume files
    # Create sample text files for testing
    
    sop_content = """
    I am passionate about pursuing graduate studies in Computer Science, 
    specifically in the field of machine learning. My undergraduate experience 
    has prepared me well for advanced research.
    """
    
    resume_content = """
    EDUCATION
    University of California, Berkeley
    B.S. Computer Science, GPA: 3.7
    
    EXPERIENCE
    Software Engineer Intern | Google | 2023
    • Developed features used by 1M+ users
    • Improved system efficiency by 25%
    """
    
    # Save to temporary files
    with open('temp_sop.txt', 'w') as f:
        f.write(sop_content)
    
    with open('temp_resume.txt', 'w') as f:
        f.write(resume_content)
    
    # Prepare files for upload
    files = {
        'sop_file': ('sop.txt', open('temp_sop.txt', 'rb'), 'text/plain'),
        'resume_file': ('resume.txt', open('temp_resume.txt', 'rb'), 'text/plain')
    }
    
    data = {
        'gpa': '3.7',
        'gre_total': '318',
        'toefl': '102',
        'target_countries': 'USA,UK',
        'program_type': 'graduate'
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/admission/analyze",
            files=files,
            data=data
        )
        
        if response.status_code == 200:
            result = response.json()
            
            if result['success']:
                print(f"✅ Analysis Successful!")
                print(f"Unified Score: {result['data']['unified_score']:.1f}/100")
                print(f"Category: {result['data']['category']}")
            else:
                print(f"❌ Analysis failed: {result['error']}")
        else:
            print(f"❌ HTTP Error {response.status_code}")
            
    finally:
        # Clean up temp files
        import os
        if os.path.exists('temp_sop.txt'):
            os.remove('temp_sop.txt')
        if os.path.exists('temp_resume.txt'):
            os.remove('temp_resume.txt')
    
    print()


def example_5_batch_analysis():
    """Example 5: Analyze multiple students (batch processing concept)"""
    print("=" * 80)
    print("EXAMPLE 5: Batch Analysis (Multiple Students)")
    print("=" * 80)
    
    students = [
        {
            "name": "Alice",
            "gpa": 3.9,
            "gre_total": 330,
            "toefl": 115
        },
        {
            "name": "Bob",
            "gpa": 3.6,
            "gre_total": 310,
            "toefl": 98
        },
        {
            "name": "Charlie",
            "gpa": 3.7,
            "gre_total": 320,
            "toefl": 105
        }
    ]
    
    results = []
    
    for student in students:
        payload = {
            "sop_text": f"{student['name']}'s statement of purpose with clear goals and motivation...",
            "resume_text": f"Resume for {student['name']} with relevant experience...",
            "gpa": student["gpa"],
            "gre_total": student["gre_total"],
            "toefl": student["toefl"],
            "target_countries": ["USA"],
            "program_type": "graduate"
        }
        
        response = requests.post(f"{BASE_URL}/admission/analyze-text", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                results.append({
                    "name": student["name"],
                    "score": data['data']['unified_score'],
                    "category": data['data']['category']
                })
    
    print("\nBatch Analysis Results:")
    print(f"{'Name':<10} {'Score':<10} {'Category':<15}")
    print("-" * 35)
    for result in results:
        print(f"{result['name']:<10} {result['score']:<10.1f} {result['category']:<15}")
    
    print()


def main():
    """Run all examples"""
    print("\n" + "=" * 80)
    print("ADMISSION READINESS ANALYSIS - API USAGE EXAMPLES")
    print("=" * 80 + "\n")
    
    try:
        # Run examples
        example_1_health_check()
        example_2_get_info()
        example_3_analyze_with_text()
        # example_4_analyze_with_files()  # Uncomment to test file uploads
        # example_5_batch_analysis()      # Uncomment to test batch processing
        
        print("=" * 80)
        print("✅ ALL EXAMPLES COMPLETED")
        print("=" * 80)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server")
        print(f"Make sure the server is running at {BASE_URL}")
        print("Run: uvicorn backend.main:app --reload --port 8000")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")


if __name__ == "__main__":
    main()
