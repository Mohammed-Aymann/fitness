"""
API Test Script
Run this to test if all endpoints are working correctly
"""

import requests
import json

# API Base URL
BASE_URL = "http://localhost:8001/api"

def test_health_check():
    """Test the health check endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Health Check: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health Check Failed: {e}")
        return False

def test_user_registration():
    """Test user registration."""
    try:
        user_data = {
            "email": "test@example.com",
            "password": "testpass123",
            "first_name": "Test",
            "last_name": "User",
            "role": "client"
        }
        
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        print(f"Registration: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Token received: {bool(data.get('access_token'))}")
            return data.get('access_token')
        else:
            print(f"Registration error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Registration Failed: {e}")
        return None

def test_exercises_endpoint():
    """Test exercises endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/exercises")
        print(f"Exercises: {response.status_code}")
        
        if response.status_code == 200:
            exercises = response.json()
            print(f"Exercises found: {len(exercises)}")
            return True
        return False
        
    except Exception as e:
        print(f"Exercises test failed: {e}")
        return False

def test_foods_endpoint():
    """Test foods endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/nutrition/foods")
        print(f"Foods: {response.status_code}")
        
        if response.status_code == 200:
            foods = response.json()
            print(f"Foods found: {len(foods)}")
            return True
        return False
        
    except Exception as e:
        print(f"Foods test failed: {e}")
        return False

def test_calculations():
    """Test calculation endpoints."""
    try:
        # Test BMI calculation
        response = requests.get(f"{BASE_URL}/calculations/bmi?weight=70&height=175")
        print(f"BMI Calculation: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"BMI: {result.get('bmi')}, Category: {result.get('category')}")
        
        # Test BMR calculation
        response = requests.get(f"{BASE_URL}/calculations/bmr?weight=70&height=175&age=25&gender=male")
        print(f"BMR Calculation: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"BMR: {result.get('bmr')}, Daily Calories: {result.get('daily_calories')}")
            return True
        
        return False
        
    except Exception as e:
        print(f"Calculations test failed: {e}")
        return False

def run_all_tests():
    """Run all API tests."""
    print("=" * 50)
    print("AMR FITNESS COACH API TESTS")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 5
    
    # Test 1: Health Check
    print("\n1. Testing Health Check...")
    if test_health_check():
        tests_passed += 1
    
    # Test 2: User Registration
    print("\n2. Testing User Registration...")
    token = test_user_registration()
    if token:
        tests_passed += 1
    
    # Test 3: Exercises
    print("\n3. Testing Exercises Endpoint...")
    if test_exercises_endpoint():
        tests_passed += 1
    
    # Test 4: Foods
    print("\n4. Testing Foods Endpoint...")
    if test_foods_endpoint():
        tests_passed += 1
    
    # Test 5: Calculations
    print("\n5. Testing Calculations...")
    if test_calculations():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"RESULTS: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED! API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the logs above.")
    
    print("=" * 50)

if __name__ == "__main__":
    run_all_tests()