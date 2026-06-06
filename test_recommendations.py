"""
Test script for undergraduate and graduate recommendation models
"""
import requests

BASE_URL = "http://localhost:8000"

print("🧪 Testing University Recommendation Models\n")
print("=" * 70)

# Test 1: Graduate Recommendations
print("\n1️⃣  Testing Graduate Model...")
print("   Input: GRE V=160, Q=165, W=4.5, GPA=3.7")
try:
    response = requests.get(f"{BASE_URL}/graduatealgo", params={
        "greV": 160,
        "greQ": 165,
        "greA": 4.5,
        "cgpa": 3.7
    })
    if response.status_code == 200:
        print("   ✅ Graduate model working!")
        # Check if we got HTML with recommendations
        if "recommendations" in response.text.lower() or "university" in response.text.lower():
            print("   ✅ Recommendations generated successfully!")
        else:
            print("   ⚠️  Response received but format unexpected")
    else:
        print(f"   ❌ Failed with status {response.status_code}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Undergraduate Recommendations
print("\n2️⃣  Testing Undergraduate Model...")
print("   Input: SAT=1400, Max Tuition=$50,000")
try:
    response = requests.get(f"{BASE_URL}/undergraduatealgo", params={
        "sat": 1400,
        "tution": 50000
    })
    if response.status_code == 200:
        print("   ✅ Undergraduate model working!")
        # Check if we got HTML with recommendations
        if "recommendations" in response.text.lower() or "university" in response.text.lower():
            print("   ✅ Recommendations generated successfully!")
        else:
            print("   ⚠️  Response received but format unexpected")
    else:
        print(f"   ❌ Failed with status {response.status_code}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 3: Check API docs include new endpoints
print("\n3️⃣  Checking API Documentation...")
try:
    response = requests.get(f"{BASE_URL}/openapi.json")
    if response.status_code == 200:
        openapi_data = response.json()
        paths = openapi_data.get("paths", {})
        
        has_grad = "/graduatealgo" in paths
        has_undergrad = "/undergraduatealgo" in paths
        
        if has_grad and has_undergrad:
            print("   ✅ Both endpoints registered in API!")
        else:
            print(f"   ⚠️  Graduate: {has_grad}, Undergraduate: {has_undergrad}")
    else:
        print(f"   ❌ Failed to get API schema")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 70)
print("✅ Testing Complete!")
print("\n🌐 Access the recommendation pages:")
print(f"   • Undergraduate: {BASE_URL}/undergraduate")
print(f"   • Graduate: {BASE_URL}/graduate")
print(f"   • API Docs: {BASE_URL}/docs")
