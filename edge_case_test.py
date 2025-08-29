#!/usr/bin/env python3
"""
PolicyPal Edge Case Tests
Tests error handling and edge cases
"""

import requests
import json

BASE_URL = "https://policypal.preview.emergentagent.com/api"
HEADERS = {"Content-Type": "application/json"}

def test_edge_cases():
    print("🔍 Testing Edge Cases and Error Handling...")
    
    # Test 1: Invalid policy data
    print("\n1. Testing invalid policy creation...")
    invalid_policy = {
        "policy_number": "",  # Empty policy number
        "provider": "Test Provider",
        "start_date": "invalid-date",  # Invalid date format
        "end_date": "2030-01-01T00:00:00",
        "premium_frequency": "invalid_frequency",  # Invalid frequency
        "premium_amount": -1000.0  # Negative amount
    }
    
    try:
        response = requests.post(f"{BASE_URL}/policies", json=invalid_policy, headers=HEADERS, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 422:
            print("   ✅ Properly validates invalid data")
        else:
            print("   ⚠️ Unexpected response to invalid data")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Non-existent premium payment
    print("\n2. Testing non-existent premium payment...")
    try:
        response = requests.put(f"{BASE_URL}/premiums/fake-id/pay", headers=HEADERS, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 404:
            print("   ✅ Properly handles non-existent premium")
        else:
            print("   ⚠️ Unexpected response for non-existent premium")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Invalid JSON in requests
    print("\n3. Testing invalid JSON...")
    try:
        response = requests.post(f"{BASE_URL}/policies", data="invalid json", headers=HEADERS, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code in [400, 422]:
            print("   ✅ Properly handles invalid JSON")
        else:
            print("   ⚠️ Unexpected response to invalid JSON")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 4: Large policy list handling
    print("\n4. Testing API performance with existing data...")
    try:
        response = requests.get(f"{BASE_URL}/policies", headers=HEADERS, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            policies = response.json()
            print(f"   ✅ Successfully retrieved {len(policies)} policies")
        else:
            print("   ⚠️ Failed to retrieve policies")
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_edge_cases()
    print("\n✅ Edge case testing completed!")