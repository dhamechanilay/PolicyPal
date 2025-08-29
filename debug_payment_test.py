#!/usr/bin/env python3
"""
Debug Payment Status Test
"""

import requests
import json
from datetime import datetime, timedelta, timezone
import time

BASE_URL = "https://policypal.preview.emergentagent.com/api"
HEADERS = {"Content-Type": "application/json"}

def debug_payment_status():
    """Debug payment status calculation"""
    print("🔍 Debugging Payment Status Calculation")
    
    # Create a policy that starts today (should have future premiums)
    future_policy = {
        "policy_number": "FUTURE-2025-001",
        "provider": "Future Insurance Co",
        "start_date": datetime.now().isoformat(),  # Starts today
        "end_date": (datetime.now() + timedelta(days=1095)).isoformat(),   # Ends in 3 years
        "premium_frequency": "yearly",
        "premium_amount": 50000.0,
        "grace_period_days": 30,
        "payment_portal_url": "https://future.com/pay"
    }
    
    policy_id = None
    
    try:
        # Create policy
        response = requests.post(f"{BASE_URL}/policies", json=future_policy, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            policy = response.json()
            policy_id = policy["id"]
            print(f"✅ Created future policy: {policy_id}")
            
            # Get premiums for this policy
            response = requests.get(f"{BASE_URL}/policies/{policy_id}/premiums", headers=HEADERS, timeout=10)
            if response.status_code == 200:
                premiums = response.json()
                print(f"\n📅 Generated {len(premiums)} premiums:")
                now = datetime.now(timezone.utc)
                
                for i, premium in enumerate(premiums):
                    due_date = datetime.fromisoformat(premium["due_date"])
                    if due_date.tzinfo is None:
                        due_date = due_date.replace(tzinfo=timezone.utc)
                    
                    days_diff = (due_date - now).days
                    status = "OVERDUE" if days_diff < 0 else "FUTURE"
                    print(f"  Premium {i+1}: {premium['due_date']} ({days_diff} days) - {status}")
            
            # Wait and get dashboard
            time.sleep(2)
            response = requests.get(f"{BASE_URL}/dashboard", headers=HEADERS, timeout=10)
            if response.status_code == 200:
                dashboard = response.json()
                enhanced_policies = dashboard.get("policies", [])
                
                test_policy = next((p for p in enhanced_policies if p["id"] == policy_id), None)
                if test_policy:
                    payment_info = test_policy.get("payment_info", {})
                    print(f"\n💳 Payment Info for Future Policy:")
                    print(f"  Payment Status: {payment_info.get('payment_status')}")
                    print(f"  Next Payment Date: {payment_info.get('next_payment_date')}")
                    print(f"  Days Until Due: {payment_info.get('days_until_due')}")
                    print(f"  Is In Grace Period: {payment_info.get('is_in_grace_period')}")
                    
                    # This should be "current" status since payment is far in future
                    expected_status = "current"
                    actual_status = payment_info.get('payment_status')
                    
                    if actual_status == expected_status:
                        print(f"✅ Payment status correct: {actual_status}")
                    else:
                        print(f"❌ Payment status incorrect: expected {expected_status}, got {actual_status}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    finally:
        if policy_id:
            try:
                requests.delete(f"{BASE_URL}/policies/{policy_id}", headers=HEADERS, timeout=10)
                print(f"\n🧹 Cleaned up test policy")
            except:
                pass

if __name__ == "__main__":
    debug_payment_status()