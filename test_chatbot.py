"""
Simple test script to verify chatbot functionality
"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("🧪 Testing University Recommendation Chatbot\n")
print("=" * 60)

# Test 1: Health Check
print("\n1️⃣  Testing Health Check...")
try:
    response = requests.get(f"{BASE_URL}/chat/health")
    if response.status_code == 200:
        print("✅ Health check passed!")
        print(f"   Response: {response.json()}")
    else:
        print(f"❌ Health check failed with status {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Start Session
print("\n2️⃣  Starting Chat Session...")
try:
    response = requests.post(f"{BASE_URL}/chat/start", json={})
    if response.status_code == 200:
        data = response.json()
        session_id = data.get("session_id")
        print(f"✅ Session started!")
        print(f"   Session ID: {session_id}")
        print(f"   Message: {data.get('message')}")
    else:
        print(f"❌ Failed with status {response.status_code}")
        session_id = None
except Exception as e:
    print(f"❌ Error: {e}")
    session_id = None

# Test 3: Send Message
if session_id:
    print("\n3️⃣  Sending Test Message...")
    test_questions = [
        "What programs does MIT offer?",
        "What GRE score do I need for Stanford?",
        "Tell me about undergraduate programs"
    ]
    
    for question in test_questions:
        print(f"\n   Question: {question}")
        try:
            response = requests.post(
                f"{BASE_URL}/chat/message",
                json={
                    "session_id": session_id,
                    "message": question
                }
            )
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Response: {data.get('response')[:200]}...")
            else:
                print(f"   ❌ Failed with status {response.status_code}")
        except Exception as e:
            print(f"   ❌ Error: {e}")

print("\n" + "=" * 60)
print("✅ Testing Complete!")
print("\n🌐 You can also access:")
print(f"   • API Documentation: {BASE_URL}/docs")
print(f"   • Interactive API: {BASE_URL}/redoc")
print(f"   • HTML Interface: {BASE_URL}/static/index.html")
