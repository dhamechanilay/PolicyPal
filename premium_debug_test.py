#!/usr/bin/env python3
"""
Debug test for premium tracking bug investigation
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "https://policypal.preview.emergentagent.com/api"
HEADERS = {"Content-Type": "application/json"}

def debug_premium_calculation():
    """Debug the premium calculation issue"""
    print("🔍 Debugging Premium Calculation Logic...")
    
    # Test the exact scenario from user report
    policy_data = {
        "policy_number": "DEBUG-2019",
        "provider": "Debug Insurance",
        "start_date": "2019-05-24T00:00:00",
        "end_date": "2024-05-24T00:00:00",  # Exactly 5 years
        "premium_frequency": "yearly",
        "premium_amount": 25000.0,
        "grace_period_days": 30,
        "payment_portal_url": "https://debug.com"
    }
    
    try:
        # Create policy
        response = requests.post(f"{BASE_URL}/policies", json=policy_data, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            print(f"❌ Failed to create policy: {response.status_code}")
            return
        
        policy = response.json()
        policy_id = policy["id"]
        print(f"✅ Created policy: {policy_id}")
        
        # Get premiums
        response = requests.get(f"{BASE_URL}/policies/{policy_id}/premiums", headers=HEADERS, timeout=10)
        if response.status_code != 200:
            print(f"❌ Failed to get premiums: {response.status_code}")
            return
        
        premiums = response.json()
        print(f"\n📅 Generated {len(premiums)} premiums:")
        
        for i, premium in enumerate(premiums):
            due_date = datetime.fromisoformat(premium["due_date"])
            print(f"  {i+1}. Due: {due_date.strftime('%Y-%m-%d')} | Amount: ₹{premium['amount']} | Status: {premium['payment_status']}")
        
        # Calculate expected vs actual
        start_date = datetime.fromisoformat(policy_data["start_date"])
        end_date = datetime.fromisoformat(policy_data["end_date"])
        years_diff = (end_date - start_date).days / 365.25  # Account for leap years
        
        print(f"\n📊 Analysis:")
        print(f"  Policy period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        print(f"  Actual years: {years_diff:.2f}")
        print(f"  Expected premiums: 5 (for 5-year policy)")
        print(f"  Generated premiums: {len(premiums)}")
        
        # Mark 6 premiums as paid (user scenario)
        print(f"\n💰 Marking first 6 premiums as paid...")
        paid_count = 0
        for i, premium in enumerate(premiums[:6]):  # First 6 premiums
            response = requests.put(f"{BASE_URL}/premiums/{premium['id']}/pay", headers=HEADERS, timeout=10)
            if response.status_code == 200:
                paid_count += 1
                print(f"  ✅ Paid premium {i+1}")
            else:
                print(f"  ❌ Failed to pay premium {i+1}: {response.status_code}")
        
        print(f"Successfully paid {paid_count} premiums")
        
        # Check dashboard
        response = requests.get(f"{BASE_URL}/dashboard", headers=HEADERS, timeout=10)
        if response.status_code == 200:
            dashboard = response.json()
            overdue_count = dashboard.get("overdue_premiums", 0)
            overdue_payments = dashboard.get("overdue_payments", [])
            
            print(f"\n📊 Dashboard Analysis:")
            print(f"  Total overdue premiums: {overdue_count}")
            print(f"  Overdue payments count: {len(overdue_payments)}")
            
            # Filter for our test policy
            test_policy_overdue = [p for p in overdue_payments if p.get("policy_id") == policy_id]
            print(f"  Overdue for test policy: {len(test_policy_overdue)}")
            
            # Get current premium status
            response = requests.get(f"{BASE_URL}/policies/{policy_id}/premiums", headers=HEADERS, timeout=10)
            if response.status_code == 200:
                current_premiums = response.json()
                paid_premiums = [p for p in current_premiums if p["payment_status"] == "paid"]
                pending_premiums = [p for p in current_premiums if p["payment_status"] == "pending"]
                
                now = datetime.now()
                overdue_pending = [p for p in pending_premiums if datetime.fromisoformat(p["due_date"]) < now]
                
                print(f"\n🔍 Premium Status Breakdown:")
                print(f"  Total premiums: {len(current_premiums)}")
                print(f"  Paid premiums: {len(paid_premiums)}")
                print(f"  Pending premiums: {len(pending_premiums)}")
                print(f"  Actually overdue (pending + past due): {len(overdue_pending)}")
                
                print(f"\n📋 Detailed Premium Status:")
                for i, premium in enumerate(current_premiums):
                    due_date = datetime.fromisoformat(premium["due_date"])
                    is_overdue = due_date < now and premium["payment_status"] == "pending"
                    status_icon = "💰" if premium["payment_status"] == "paid" else ("🔴" if is_overdue else "🟡")
                    print(f"  {i+1}. {status_icon} Due: {due_date.strftime('%Y-%m-%d')} | Status: {premium['payment_status']}")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/policies/{policy_id}", headers=HEADERS, timeout=10)
        print(f"\n✅ Cleaned up test policy")
        
    except Exception as e:
        print(f"❌ Error during debug: {str(e)}")

if __name__ == "__main__":
    debug_premium_calculation()