#!/usr/bin/env python3
"""
Simulate the exact user scenario to test the bug
"""

import requests
import json
from datetime import datetime

BASE_URL = "https://policypal.preview.emergentagent.com/api"
HEADERS = {"Content-Type": "application/json"}

def simulate_user_payments():
    """Simulate user paying 6 premiums and check overdue count"""
    print("🔍 Simulating User Scenario: Paying 6 premiums...")
    
    policy_id = "c8ab4afe-926a-4679-8285-c26980fe5ea3"
    
    # Get current premiums
    response = requests.get(f"{BASE_URL}/policies/{policy_id}/premiums", headers=HEADERS, timeout=10)
    if response.status_code != 200:
        print(f"❌ Failed to get premiums: {response.status_code}")
        return
    
    premiums = response.json()
    print(f"📋 Policy has {len(premiums)} total premiums")
    
    # Sort by due date to pay in chronological order
    premiums.sort(key=lambda x: x["due_date"])
    
    # Show current status
    now = datetime.now()
    overdue_count = 0
    for i, premium in enumerate(premiums):
        due_date = datetime.fromisoformat(premium["due_date"])
        is_overdue = due_date < now
        if is_overdue and premium["payment_status"] == "pending":
            overdue_count += 1
        status_icon = "🔴" if is_overdue and premium["payment_status"] == "pending" else ("💰" if premium["payment_status"] == "paid" else "🟡")
        print(f"  {i+1}. {status_icon} Due: {due_date.strftime('%Y-%m-%d')} | Status: {premium['payment_status']}")
    
    print(f"\n📊 Current overdue count: {overdue_count}")
    
    # Pay first 6 premiums (user's scenario)
    print(f"\n💰 Paying first 6 premiums...")
    paid_count = 0
    for i, premium in enumerate(premiums[:6]):
        response = requests.put(f"{BASE_URL}/premiums/{premium['id']}/pay", headers=HEADERS, timeout=10)
        if response.status_code == 200:
            paid_count += 1
            due_date = datetime.fromisoformat(premium["due_date"])
            print(f"  ✅ Paid premium {i+1} (Due: {due_date.strftime('%Y-%m-%d')})")
        else:
            print(f"  ❌ Failed to pay premium {i+1}: {response.status_code}")
    
    print(f"\n✅ Successfully paid {paid_count} premiums")
    
    # Check dashboard after payments
    response = requests.get(f"{BASE_URL}/dashboard", headers=HEADERS, timeout=10)
    if response.status_code == 200:
        dashboard = response.json()
        overdue_count_after = dashboard.get("overdue_premiums", 0)
        overdue_payments = dashboard.get("overdue_payments", [])
        
        print(f"\n📊 Dashboard after payments:")
        print(f"  Overdue premiums count: {overdue_count_after}")
        print(f"  Overdue payments list: {len(overdue_payments)} items")
        
        # Filter for our policy
        policy_overdue = [p for p in overdue_payments if p.get("policy_id") == policy_id]
        print(f"  Overdue for this policy: {len(policy_overdue)}")
        
        # Show remaining overdue premiums
        if policy_overdue:
            print(f"\n🔴 Remaining overdue premiums for this policy:")
            for i, overdue in enumerate(policy_overdue):
                due_date = datetime.fromisoformat(overdue["due_date"])
                print(f"    {i+1}. Due: {due_date.strftime('%Y-%m-%d')} | Amount: ₹{overdue['amount']}")
        
        # Verify payment status
        response = requests.get(f"{BASE_URL}/policies/{policy_id}/premiums", headers=HEADERS, timeout=10)
        if response.status_code == 200:
            updated_premiums = response.json()
            updated_premiums.sort(key=lambda x: x["due_date"])
            
            paid_premiums = [p for p in updated_premiums if p["payment_status"] == "paid"]
            pending_premiums = [p for p in updated_premiums if p["payment_status"] == "pending"]
            
            now = datetime.now()
            actually_overdue = [p for p in pending_premiums if datetime.fromisoformat(p["due_date"]) < now]
            
            print(f"\n🔍 Final Status Analysis:")
            print(f"  Total premiums: {len(updated_premiums)}")
            print(f"  Paid premiums: {len(paid_premiums)}")
            print(f"  Pending premiums: {len(pending_premiums)}")
            print(f"  Actually overdue (pending + past due): {len(actually_overdue)}")
            
            print(f"\n📋 Updated Premium Status:")
            for i, premium in enumerate(updated_premiums):
                due_date = datetime.fromisoformat(premium["due_date"])
                is_overdue = due_date < now and premium["payment_status"] == "pending"
                status_icon = "💰" if premium["payment_status"] == "paid" else ("🔴" if is_overdue else "🟡")
                print(f"    {i+1}. {status_icon} Due: {due_date.strftime('%Y-%m-%d')} | Status: {premium['payment_status']}")
            
            # The bug analysis
            expected_overdue = len(actually_overdue)
            dashboard_overdue = len(policy_overdue)
            
            print(f"\n🐛 Bug Analysis:")
            print(f"  Expected overdue count: {expected_overdue}")
            print(f"  Dashboard shows: {dashboard_overdue}")
            
            if expected_overdue == dashboard_overdue:
                print(f"  ✅ Dashboard calculation is CORRECT")
            else:
                print(f"  ❌ Dashboard calculation is INCORRECT")
                print(f"  🔍 Root cause: Dashboard overdue calculation logic issue")

if __name__ == "__main__":
    simulate_user_payments()