"""
Complete System Test - All Models
Tests Graduate, Undergraduate, and Chatbot models
"""
import requests
import time

BASE_URL = "http://localhost:8000"

print("=" * 80)
print("🧪 TESTING COMPLETE UNIVERSITY RECOMMENDATION SYSTEM")
print("=" * 80)
print()

# Test 1: Server Health
print("1️⃣  SERVER HEALTH CHECK")
print("-" * 80)
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    if response.status_code == 200:
        print("✅ Server is running and healthy")
        print(f"   Response: {response.json()}")
    else:
        print(f"❌ Health check failed: {response.status_code}")
except Exception as e:
    print(f"❌ Cannot connect to server: {e}")
    print("   Make sure the server is running!")
    exit(1)

print()

# Test 2: Graduate Model
print("2️⃣  GRADUATE MODEL TEST (KNN Algorithm)")
print("-" * 80)
print("   Testing with: GRE V=160, Q=165, W=4.5, GPA=3.7")
start = time.time()
try:
    response = requests.get(f"{BASE_URL}/graduatealgo", params={
        "greV": 160,
        "greQ": 165,
        "greA": 4.5,
        "cgpa": 3.7
    }, timeout=30)
    elapsed = time.time() - start
    
    if response.status_code == 200:
        print(f"✅ Graduate model working! ({elapsed:.2f}s)")
        # Extract university names from HTML
        if "university" in response.text.lower():
            print("   ✅ Recommendations generated successfully")
            # Count how many universities mentioned
            import re
            unis = re.findall(r'<h5>(.*?)</h5>', response.text)
            if unis:
                print(f"   📊 Found {len(unis)} recommendations:")
                for i, uni in enumerate(unis[:5], 1):
                    print(f"      {i}. {uni}")
        else:
            print("   ⚠️  Response format unexpected")
    else:
        print(f"❌ Failed with status {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print()

# Test 3: Undergraduate Model
print("3️⃣  UNDERGRADUATE MODEL TEST (Scoring Algorithm)")
print("-" * 80)
print("   Testing with: SAT=1400, Max Tuition=$50,000")
start = time.time()
try:
    response = requests.get(f"{BASE_URL}/undergraduatealgo", params={
        "sat": 1400,
        "tution": 50000
    }, timeout=30)
    elapsed = time.time() - start
    
    if response.status_code == 200:
        print(f"✅ Undergraduate model working! ({elapsed:.2f}s)")
        if "university" in response.text.lower() or "recommendations" in response.text.lower():
            print("   ✅ Recommendations generated successfully")
            # Extract data from HTML
            import re
            unis = re.findall(r'<h5>(.*?)</h5>', response.text)
            rates = re.findall(r'(\d+\.\d+%)', response.text)
            if unis:
                print(f"   📊 Found {len(unis)} recommendations:")
                for i, (uni, rate) in enumerate(zip(unis[:5], rates[:5]), 1):
                    print(f"      {i}. {uni} - Acceptance: {rate}")
        else:
            print("   ⚠️  Response format unexpected")
    else:
        print(f"❌ Failed with status {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print()

# Test 4: AI Chatbot
print("4️⃣  AI CHATBOT TEST (RAG System)")
print("-" * 80)
try:
    # Start session
    print("   Creating chat session...")
    response = requests.post(f"{BASE_URL}/chat/start", json={}, timeout=10)
    if response.status_code == 201:
        session_id = response.json().get('session_id')
        print(f"   ✅ Session created: {session_id[:8]}...")
        
        # Send test message
        print("   Sending test message: 'What programs does MIT offer?'")
        start = time.time()
        response = requests.post(
            f"{BASE_URL}/chat/message",
            json={
                "session_id": session_id,
                "message": "What programs does MIT offer?"
            },
            timeout=60
        )
        elapsed = time.time() - start
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Chatbot working! ({elapsed:.2f}s)")
            print(f"   Response preview: {data.get('response', '')[:150]}...")
        else:
            print(f"❌ Message failed: {response.status_code}")
    else:
        print(f"❌ Session creation failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print()

# Test 5: API Documentation
print("5️⃣  API DOCUMENTATION CHECK")
print("-" * 80)
try:
    response = requests.get(f"{BASE_URL}/openapi.json", timeout=5)
    if response.status_code == 200:
        openapi = response.json()
        paths = openapi.get("paths", {})
        
        endpoints = [
            "/graduatealgo",
            "/undergraduatealgo",
            "/chat/start",
            "/chat/message",
            "/health"
        ]
        
        print("   Checking registered endpoints:")
        all_present = True
        for endpoint in endpoints:
            present = endpoint in paths
            status = "✅" if present else "❌"
            print(f"      {status} {endpoint}")
            if not present:
                all_present = False
        
        if all_present:
            print("   ✅ All endpoints registered!")
    else:
        print(f"❌ Failed to get API schema: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print()
print("=" * 80)
print("✅ SYSTEM TEST COMPLETE!")
print("=" * 80)
print()
print("🌐 Access your application:")
print(f"   • Home Page:         {BASE_URL}/")
print(f"   • Graduate Model:    {BASE_URL}/graduate")
print(f"   • Undergraduate:     {BASE_URL}/undergraduate")
print(f"   • AI Chatbot:        {BASE_URL}/chatbot")
print(f"   • API Docs:          {BASE_URL}/docs")
print()
print("=" * 80)
