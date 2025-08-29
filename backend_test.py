#!/usr/bin/env python3
"""
PolicyPal Backend API Test Suite
Tests all backend APIs for the Policy Management & Premium Reminder system
"""

import requests
import json
import uuid
from datetime import datetime, timedelta, timezone
import time

# Configuration
BASE_URL = "https://policypal.preview.emergentagent.com/api"
HEADERS = {"Content-Type": "application/json"}

class PolicyPalTester:
    def __init__(self):
        self.base_url = BASE_URL
        self.headers = HEADERS
        self.test_policy_id = None
        self.test_premium_id = None
        self.results = {
            "policy_crud": {"passed": 0, "failed": 0, "errors": []},
            "premium_management": {"passed": 0, "failed": 0, "errors": []},
            "dashboard": {"passed": 0, "failed": 0, "errors": []},
            "notifications": {"passed": 0, "failed": 0, "errors": []}
        }

    def log_result(self, category, test_name, success, error_msg=None):
        """Log test results"""
        if success:
            self.results[category]["passed"] += 1
            print(f"✅ {test_name}")
        else:
            self.results[category]["failed"] += 1
            self.results[category]["errors"].append(f"{test_name}: {error_msg}")
            print(f"❌ {test_name}: {error_msg}")

    def test_api_health(self):
        """Test basic API connectivity"""
        print("\n🔍 Testing API Health...")
        try:
            response = requests.get(f"{self.base_url}/", headers=self.headers, timeout=10)
            if response.status_code == 200:
                print("✅ API is accessible")
                return True
            else:
                print(f"❌ API health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ API connection failed: {str(e)}")
            return False

    def test_policy_crud_operations(self):
        """Test Policy CRUD operations"""
        print("\n🏛️ Testing Policy CRUD Operations...")
        
        # Test 1: Create Policy
        policy_data = {
            "policy_number": "LIC-2025-001",
            "provider": "Life Insurance Corporation of India",
            "start_date": "2025-01-01T00:00:00",
            "end_date": "2030-01-01T00:00:00",
            "premium_frequency": "yearly",
            "premium_amount": 50000.0,
            "grace_period_days": 30,
            "payment_portal_url": "https://licindia.in/payment"
        }
        
        try:
            response = requests.post(f"{self.base_url}/policies", 
                                   json=policy_data, headers=self.headers, timeout=10)
            if response.status_code == 200:
                policy = response.json()
                self.test_policy_id = policy["id"]
                self.log_result("policy_crud", "Create Policy", True)
                
                # Validate policy structure
                required_fields = ["id", "policy_number", "provider", "status", "created_at"]
                missing_fields = [field for field in required_fields if field not in policy]
                if missing_fields:
                    self.log_result("policy_crud", "Policy Structure Validation", 
                                  False, f"Missing fields: {missing_fields}")
                else:
                    self.log_result("policy_crud", "Policy Structure Validation", True)
            else:
                self.log_result("policy_crud", "Create Policy", 
                              False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("policy_crud", "Create Policy", False, str(e))

        # Test 2: Get All Policies
        try:
            response = requests.get(f"{self.base_url}/policies", headers=self.headers, timeout=10)
            if response.status_code == 200:
                policies = response.json()
                if isinstance(policies, list) and len(policies) > 0:
                    self.log_result("policy_crud", "Get All Policies", True)
                else:
                    self.log_result("policy_crud", "Get All Policies", 
                                  False, "No policies returned or invalid format")
            else:
                self.log_result("policy_crud", "Get All Policies", 
                              False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("policy_crud", "Get All Policies", False, str(e))

        # Test 3: Get Single Policy
        if self.test_policy_id:
            try:
                response = requests.get(f"{self.base_url}/policies/{self.test_policy_id}", 
                                      headers=self.headers, timeout=10)
                if response.status_code == 200:
                    policy = response.json()
                    if policy["id"] == self.test_policy_id:
                        self.log_result("policy_crud", "Get Single Policy", True)
                    else:
                        self.log_result("policy_crud", "Get Single Policy", 
                                      False, "Policy ID mismatch")
                else:
                    self.log_result("policy_crud", "Get Single Policy", 
                                  False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("policy_crud", "Get Single Policy", False, str(e))

        # Test 4: Update Policy
        if self.test_policy_id:
            update_data = {
                "premium_amount": 55000.0,
                "status": "active"
            }
            try:
                response = requests.put(f"{self.base_url}/policies/{self.test_policy_id}", 
                                      json=update_data, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    updated_policy = response.json()
                    if updated_policy["premium_amount"] == 55000.0:
                        self.log_result("policy_crud", "Update Policy", True)
                    else:
                        self.log_result("policy_crud", "Update Policy", 
                                      False, "Update not reflected")
                else:
                    self.log_result("policy_crud", "Update Policy", 
                                  False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("policy_crud", "Update Policy", False, str(e))

        # Test 5: Get Policy Not Found
        try:
            fake_id = str(uuid.uuid4())
            response = requests.get(f"{self.base_url}/policies/{fake_id}", 
                                  headers=self.headers, timeout=10)
            if response.status_code == 404:
                self.log_result("policy_crud", "Policy Not Found Handling", True)
            else:
                self.log_result("policy_crud", "Policy Not Found Handling", 
                              False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_result("policy_crud", "Policy Not Found Handling", False, str(e))

    def test_premium_management(self):
        """Test Premium Schedule Management"""
        print("\n💰 Testing Premium Management...")
        
        # Test 1: Get Policy Premiums
        if self.test_policy_id:
            try:
                response = requests.get(f"{self.base_url}/policies/{self.test_policy_id}/premiums", 
                                      headers=self.headers, timeout=10)
                if response.status_code == 200:
                    premiums = response.json()
                    if isinstance(premiums, list) and len(premiums) > 0:
                        self.test_premium_id = premiums[0]["id"]
                        self.log_result("premium_management", "Get Policy Premiums", True)
                        
                        # Validate premium structure
                        premium = premiums[0]
                        required_fields = ["id", "policy_id", "due_date", "amount", "payment_status"]
                        missing_fields = [field for field in required_fields if field not in premium]
                        if missing_fields:
                            self.log_result("premium_management", "Premium Structure Validation", 
                                          False, f"Missing fields: {missing_fields}")
                        else:
                            self.log_result("premium_management", "Premium Structure Validation", True)
                            
                        # Validate auto-generated schedule
                        if len(premiums) >= 5:  # 5-year policy should have 5 yearly premiums
                            self.log_result("premium_management", "Premium Schedule Auto-Generation", True)
                        else:
                            self.log_result("premium_management", "Premium Schedule Auto-Generation", 
                                          False, f"Expected 5+ premiums, got {len(premiums)}")
                    else:
                        self.log_result("premium_management", "Get Policy Premiums", 
                                      False, "No premiums returned")
                else:
                    self.log_result("premium_management", "Get Policy Premiums", 
                                  False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("premium_management", "Get Policy Premiums", False, str(e))

        # Test 2: Mark Premium as Paid
        if self.test_premium_id:
            try:
                response = requests.put(f"{self.base_url}/premiums/{self.test_premium_id}/pay", 
                                      headers=self.headers, timeout=10)
                if response.status_code == 200:
                    result = response.json()
                    if "message" in result and "paid" in result["message"].lower():
                        self.log_result("premium_management", "Mark Premium as Paid", True)
                    else:
                        self.log_result("premium_management", "Mark Premium as Paid", 
                                      False, "Unexpected response format")
                else:
                    self.log_result("premium_management", "Mark Premium as Paid", 
                                  False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("premium_management", "Mark Premium as Paid", False, str(e))

        # Test 3: Verify Premium Payment Status
        if self.test_policy_id:
            try:
                response = requests.get(f"{self.base_url}/policies/{self.test_policy_id}/premiums", 
                                      headers=self.headers, timeout=10)
                if response.status_code == 200:
                    premiums = response.json()
                    paid_premium = next((p for p in premiums if p["id"] == self.test_premium_id), None)
                    if paid_premium and paid_premium["payment_status"] == "paid":
                        self.log_result("premium_management", "Verify Payment Status Update", True)
                    else:
                        self.log_result("premium_management", "Verify Payment Status Update", 
                                      False, "Payment status not updated")
                else:
                    self.log_result("premium_management", "Verify Payment Status Update", 
                                  False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("premium_management", "Verify Payment Status Update", False, str(e))

    def test_dashboard_api(self):
        """Test Dashboard API with Statistics"""
        print("\n📊 Testing Dashboard API...")
        
        try:
            response = requests.get(f"{self.base_url}/dashboard", headers=self.headers, timeout=10)
            if response.status_code == 200:
                dashboard = response.json()
                
                # Test dashboard structure
                required_fields = ["total_policies", "active_policies", "upcoming_premiums", 
                                 "overdue_premiums", "policies"]
                missing_fields = [field for field in required_fields if field not in dashboard]
                if missing_fields:
                    self.log_result("dashboard", "Dashboard Structure", 
                                  False, f"Missing fields: {missing_fields}")
                else:
                    self.log_result("dashboard", "Dashboard Structure", True)

                # Test statistics calculation
                if dashboard["total_policies"] >= 1:
                    self.log_result("dashboard", "Policy Count Statistics", True)
                else:
                    self.log_result("dashboard", "Policy Count Statistics", 
                                  False, "No policies counted")

                # Test upcoming premiums
                if "upcoming_payments" in dashboard and isinstance(dashboard["upcoming_payments"], list):
                    self.log_result("dashboard", "Upcoming Premiums Data", True)
                else:
                    self.log_result("dashboard", "Upcoming Premiums Data", 
                                  False, "Missing or invalid upcoming_payments")

                # Test overdue premiums
                if "overdue_payments" in dashboard and isinstance(dashboard["overdue_payments"], list):
                    self.log_result("dashboard", "Overdue Premiums Data", True)
                else:
                    self.log_result("dashboard", "Overdue Premiums Data", 
                                  False, "Missing or invalid overdue_payments")

                # Test policies list
                if isinstance(dashboard["policies"], list) and len(dashboard["policies"]) > 0:
                    self.log_result("dashboard", "Policies List in Dashboard", True)
                else:
                    self.log_result("dashboard", "Policies List in Dashboard", 
                                  False, "No policies in dashboard")

            else:
                self.log_result("dashboard", "Dashboard API Response", 
                              False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("dashboard", "Dashboard API Response", False, str(e))

    def test_enhanced_payment_information(self):
        """Test Enhanced Payment Information Feature in Dashboard API"""
        print("\n💳 Testing Enhanced Payment Information Feature...")
        
        test_policies = []
        
        try:
            # Test Scenario 1: Create policy with upcoming payment (due_soon status)
            upcoming_policy_data = {
                "policy_number": "UPCOMING-2025-001",
                "provider": "Future Insurance Ltd",
                "start_date": (datetime.now() - timedelta(days=360)).isoformat(),  # Started ~1 year ago
                "end_date": (datetime.now() + timedelta(days=1095)).isoformat(),   # Ends in 3 years
                "premium_frequency": "yearly",
                "premium_amount": 45000.0,
                "grace_period_days": 30,
                "payment_portal_url": "https://future-insurance.com/pay"
            }
            
            response = requests.post(f"{self.base_url}/policies", 
                                   json=upcoming_policy_data, headers=self.headers, timeout=10)
            if response.status_code == 200:
                upcoming_policy = response.json()
                test_policies.append(upcoming_policy["id"])
                self.log_result("dashboard", "Create Policy for Due Soon Test", True)
            else:
                self.log_result("dashboard", "Create Policy for Due Soon Test", 
                              False, f"Status: {response.status_code}")
                
            # Test Scenario 2: Create policy with overdue payment (in_grace_period status)
            overdue_policy_data = {
                "policy_number": "OVERDUE-2024-001", 
                "provider": "Grace Period Insurance Co",
                "start_date": (datetime.now() - timedelta(days=400)).isoformat(),  # Started over a year ago
                "end_date": (datetime.now() + timedelta(days=1000)).isoformat(),   # Still active
                "premium_frequency": "yearly",
                "premium_amount": 35000.0,
                "grace_period_days": 45,  # Longer grace period
                "payment_portal_url": "https://grace-insurance.com/pay"
            }
            
            response = requests.post(f"{self.base_url}/policies", 
                                   json=overdue_policy_data, headers=self.headers, timeout=10)
            if response.status_code == 200:
                overdue_policy = response.json()
                test_policies.append(overdue_policy["id"])
                self.log_result("dashboard", "Create Policy for Grace Period Test", True)
            else:
                self.log_result("dashboard", "Create Policy for Grace Period Test", 
                              False, f"Status: {response.status_code}")
            
            # Wait a moment for data to be processed
            time.sleep(2)
            
            # Test Enhanced Dashboard Response
            response = requests.get(f"{self.base_url}/dashboard", headers=self.headers, timeout=10)
            if response.status_code == 200:
                dashboard = response.json()
                
                # Verify enhanced policies structure
                if "policies" in dashboard and isinstance(dashboard["policies"], list):
                    enhanced_policies = dashboard["policies"]
                    
                    # Find our test policies
                    test_policy_data = [p for p in enhanced_policies if p["id"] in test_policies]
                    
                    if len(test_policy_data) >= 2:
                        self.log_result("dashboard", "Enhanced Policies Retrieved", True)
                        
                        # Test payment_info structure for each policy
                        for policy in test_policy_data:
                            if "payment_info" in policy:
                                payment_info = policy["payment_info"]
                                
                                # Verify required payment_info fields
                                required_payment_fields = [
                                    "next_payment_date", "next_payment_amount", "grace_period_days",
                                    "absolute_deadline", "days_until_due", "days_until_deadline", 
                                    "payment_status", "is_in_grace_period"
                                ]
                                
                                missing_payment_fields = [field for field in required_payment_fields 
                                                        if field not in payment_info]
                                
                                if not missing_payment_fields:
                                    self.log_result("dashboard", f"Payment Info Structure - {policy['policy_number']}", True)
                                    
                                    # Test payment status values
                                    valid_statuses = ["current", "due_soon", "in_grace_period", "lapsed"]
                                    if payment_info["payment_status"] in valid_statuses:
                                        self.log_result("dashboard", f"Payment Status Valid - {policy['policy_number']}", True)
                                    else:
                                        self.log_result("dashboard", f"Payment Status Valid - {policy['policy_number']}", 
                                                      False, f"Invalid status: {payment_info['payment_status']}")
                                    
                                    # Test absolute deadline calculation
                                    if payment_info["next_payment_date"] and payment_info["absolute_deadline"]:
                                        try:
                                            next_payment_str = payment_info["next_payment_date"].replace('Z', '+00:00')
                                            absolute_deadline_str = payment_info["absolute_deadline"].replace('Z', '+00:00')
                                            
                                            next_payment = datetime.fromisoformat(next_payment_str)
                                            absolute_deadline = datetime.fromisoformat(absolute_deadline_str)
                                            
                                            # Ensure both datetimes have timezone info
                                            if next_payment.tzinfo is None:
                                                next_payment = next_payment.replace(tzinfo=timezone.utc)
                                            if absolute_deadline.tzinfo is None:
                                                absolute_deadline = absolute_deadline.replace(tzinfo=timezone.utc)
                                            
                                            grace_days = payment_info["grace_period_days"]
                                            expected_deadline = next_payment + timedelta(days=grace_days)
                                            
                                            # Allow for small time differences (within 1 day)
                                            time_diff = abs((absolute_deadline - expected_deadline).total_seconds())
                                            if time_diff <= 86400:  # 24 hours in seconds
                                                self.log_result("dashboard", f"Absolute Deadline Calculation - {policy['policy_number']}", True)
                                            else:
                                                self.log_result("dashboard", f"Absolute Deadline Calculation - {policy['policy_number']}", 
                                                              False, f"Deadline mismatch: expected {expected_deadline}, got {absolute_deadline}")
                                        except Exception as e:
                                            self.log_result("dashboard", f"Absolute Deadline Calculation - {policy['policy_number']}", 
                                                          False, f"Date parsing error: {str(e)}")
                                    
                                    # Test days calculation consistency
                                    if (payment_info["days_until_due"] is not None and 
                                        payment_info["days_until_deadline"] is not None):
                                        
                                        days_diff = payment_info["days_until_deadline"] - payment_info["days_until_due"]
                                        expected_diff = payment_info["grace_period_days"]
                                        
                                        if abs(days_diff - expected_diff) <= 1:  # Allow 1 day tolerance
                                            self.log_result("dashboard", f"Days Calculation Consistency - {policy['policy_number']}", True)
                                        else:
                                            self.log_result("dashboard", f"Days Calculation Consistency - {policy['policy_number']}", 
                                                          False, f"Days difference mismatch: {days_diff} vs expected {expected_diff}")
                                    
                                    # Test grace period logic
                                    if payment_info["payment_status"] == "in_grace_period":
                                        if payment_info["is_in_grace_period"]:
                                            self.log_result("dashboard", f"Grace Period Logic - {policy['policy_number']}", True)
                                        else:
                                            self.log_result("dashboard", f"Grace Period Logic - {policy['policy_number']}", 
                                                          False, "Status is in_grace_period but flag is False")
                                    
                                else:
                                    self.log_result("dashboard", f"Payment Info Structure - {policy['policy_number']}", 
                                                  False, f"Missing fields: {missing_payment_fields}")
                            else:
                                self.log_result("dashboard", f"Payment Info Present - {policy['policy_number']}", 
                                              False, "No payment_info object found")
                    else:
                        self.log_result("dashboard", "Enhanced Policies Retrieved", 
                                      False, f"Expected 2 test policies, found {len(test_policy_data)}")
                else:
                    self.log_result("dashboard", "Enhanced Policies Structure", 
                                  False, "No policies array in dashboard response")
            else:
                self.log_result("dashboard", "Enhanced Dashboard API Response", 
                              False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_result("dashboard", "Enhanced Payment Information Test", False, str(e))
        
        finally:
            # Cleanup test policies
            for policy_id in test_policies:
                try:
                    requests.delete(f"{self.base_url}/policies/{policy_id}", 
                                  headers=self.headers, timeout=10)
                except Exception as e:
                    print(f"⚠️ Failed to cleanup test policy {policy_id}: {str(e)}")
            
            if test_policies:
                print(f"✅ Cleaned up {len(test_policies)} test policies for enhanced payment info tests")

    def test_notification_system(self):
        """Test Notification System APIs"""
        print("\n🔔 Testing Notification System...")
        
        # Test 1: Get Notification Preferences
        try:
            response = requests.get(f"{self.base_url}/notifications/preferences", 
                                  headers=self.headers, timeout=10)
            if response.status_code == 200:
                prefs = response.json()
                required_fields = ["days_before_due", "grace_period_reminders", "browser_notifications"]
                missing_fields = [field for field in required_fields if field not in prefs]
                if missing_fields:
                    self.log_result("notifications", "Get Notification Preferences", 
                                  False, f"Missing fields: {missing_fields}")
                else:
                    self.log_result("notifications", "Get Notification Preferences", True)
            else:
                self.log_result("notifications", "Get Notification Preferences", 
                              False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("notifications", "Get Notification Preferences", False, str(e))

        # Test 2: Update Notification Preferences
        update_prefs = {
            "days_before_due": [14, 7, 3, 1],
            "grace_period_reminders": True,
            "browser_notifications": True
        }
        try:
            response = requests.put(f"{self.base_url}/notifications/preferences", 
                                  json=update_prefs, headers=self.headers, timeout=10)
            if response.status_code == 200:
                updated_prefs = response.json()
                if updated_prefs["days_before_due"] == [14, 7, 3, 1]:
                    self.log_result("notifications", "Update Notification Preferences", True)
                else:
                    self.log_result("notifications", "Update Notification Preferences", 
                                  False, "Preferences not updated correctly")
            else:
                self.log_result("notifications", "Update Notification Preferences", 
                              False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("notifications", "Update Notification Preferences", False, str(e))

        # Test 3: Get Pending Notifications
        try:
            response = requests.get(f"{self.base_url}/notifications/pending", 
                                  headers=self.headers, timeout=10)
            if response.status_code == 200:
                notifications = response.json()
                if isinstance(notifications, list):
                    self.log_result("notifications", "Get Pending Notifications", True)
                    
                    # If there are notifications, validate structure
                    if len(notifications) > 0:
                        notification = notifications[0]
                        required_fields = ["id", "type", "title", "message", "policy_id"]
                        missing_fields = [field for field in required_fields if field not in notification]
                        if missing_fields:
                            self.log_result("notifications", "Notification Structure", 
                                          False, f"Missing fields: {missing_fields}")
                        else:
                            self.log_result("notifications", "Notification Structure", True)
                else:
                    self.log_result("notifications", "Get Pending Notifications", 
                                  False, "Invalid response format")
            else:
                self.log_result("notifications", "Get Pending Notifications", 
                              False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("notifications", "Get Pending Notifications", False, str(e))

    def test_premium_tracking_bug(self):
        """Test the specific bug reported by user: Premium tracking logic issue"""
        print("\n🐛 Testing Premium Tracking Bug (User Report)...")
        
        # Create policy with exact scenario from user report
        bug_policy_data = {
            "policy_number": "BUG-TEST-2019",
            "provider": "Test Insurance Company",
            "start_date": "2019-05-24T00:00:00",  # Exact date from user report
            "end_date": "2024-05-24T00:00:00",    # 5-year policy
            "premium_frequency": "yearly",
            "premium_amount": 25000.0,
            "grace_period_days": 30,
            "payment_portal_url": "https://test.com/payment"
        }
        
        bug_policy_id = None
        premium_ids = []
        
        try:
            # Step 1: Create the policy
            response = requests.post(f"{self.base_url}/policies", 
                                   json=bug_policy_data, headers=self.headers, timeout=10)
            if response.status_code == 200:
                policy = response.json()
                bug_policy_id = policy["id"]
                self.log_result("premium_management", "Bug Test - Create Historical Policy", True)
            else:
                self.log_result("premium_management", "Bug Test - Create Historical Policy", 
                              False, f"Status: {response.status_code}")
                return
                
            # Step 2: Get premium schedule for the policy
            response = requests.get(f"{self.base_url}/policies/{bug_policy_id}/premiums", 
                                  headers=self.headers, timeout=10)
            if response.status_code == 200:
                premiums = response.json()
                premium_ids = [p["id"] for p in premiums]
                
                # Verify premium schedule generation for historical dates
                expected_premiums = 5  # 2019-2024 = 5 years
                if len(premiums) == expected_premiums:
                    self.log_result("premium_management", "Bug Test - Historical Premium Schedule Generation", True)
                else:
                    self.log_result("premium_management", "Bug Test - Historical Premium Schedule Generation", 
                                  False, f"Expected {expected_premiums} premiums, got {len(premiums)}")
                
                # Check if premiums are properly dated
                premium_dates = [p["due_date"] for p in premiums]
                print(f"Generated premium dates: {premium_dates}")
                
            else:
                self.log_result("premium_management", "Bug Test - Get Premium Schedule", 
                              False, f"Status: {response.status_code}")
                return
            
            # Step 3: Mark 6 premiums as paid (as per user report)
            paid_count = 0
            for i, premium_id in enumerate(premium_ids):
                if i < 6:  # Pay first 6 premiums
                    try:
                        response = requests.put(f"{self.base_url}/premiums/{premium_id}/pay", 
                                              headers=self.headers, timeout=10)
                        if response.status_code == 200:
                            paid_count += 1
                        else:
                            print(f"Failed to mark premium {i+1} as paid: {response.status_code}")
                    except Exception as e:
                        print(f"Error marking premium {i+1} as paid: {str(e)}")
            
            if paid_count == 6:
                self.log_result("premium_management", "Bug Test - Mark 6 Premiums as Paid", True)
            else:
                self.log_result("premium_management", "Bug Test - Mark 6 Premiums as Paid", 
                              False, f"Only marked {paid_count} premiums as paid")
            
            # Step 4: Check dashboard overdue calculation
            response = requests.get(f"{self.base_url}/dashboard", headers=self.headers, timeout=10)
            if response.status_code == 200:
                dashboard = response.json()
                overdue_count = dashboard.get("overdue_premiums", 0)
                overdue_payments = dashboard.get("overdue_payments", [])
                
                print(f"Dashboard shows {overdue_count} overdue premiums")
                print(f"Overdue payments details: {len(overdue_payments)} items")
                
                # Filter overdue payments for our test policy
                test_policy_overdue = [p for p in overdue_payments if p.get("policy_id") == bug_policy_id]
                print(f"Overdue premiums for test policy: {len(test_policy_overdue)}")
                
                # The bug: User paid 6 premiums but app shows 7 overdue
                # With a 5-year policy starting 2019-05-24, all premiums should be past due by now
                # But since 6 are paid, there should be 0 overdue (if all 5 premiums are covered)
                # OR maximum 1 overdue if there are more than 5 premiums generated
                
                # Check if paid premiums are properly excluded from overdue count
                if len(test_policy_overdue) <= 1:  # Should be 0 or 1, not 7 as user reported
                    self.log_result("premium_management", "Bug Test - Overdue Calculation Accuracy", True)
                else:
                    self.log_result("premium_management", "Bug Test - Overdue Calculation Accuracy", 
                                  False, f"Expected ≤1 overdue premium, but got {len(test_policy_overdue)}")
                
                # Verify that paid premiums are not in overdue list
                paid_premiums_in_overdue = 0
                for overdue_payment in test_policy_overdue:
                    # Check if this overdue premium was actually paid
                    premium_response = requests.get(f"{self.base_url}/policies/{bug_policy_id}/premiums", 
                                                  headers=self.headers, timeout=10)
                    if premium_response.status_code == 200:
                        all_premiums = premium_response.json()
                        matching_premium = next((p for p in all_premiums if p["id"] == overdue_payment["id"]), None)
                        if matching_premium and matching_premium["payment_status"] == "paid":
                            paid_premiums_in_overdue += 1
                
                if paid_premiums_in_overdue == 0:
                    self.log_result("premium_management", "Bug Test - Paid Premiums Excluded from Overdue", True)
                else:
                    self.log_result("premium_management", "Bug Test - Paid Premiums Excluded from Overdue", 
                                  False, f"Found {paid_premiums_in_overdue} paid premiums in overdue list")
                
            else:
                self.log_result("premium_management", "Bug Test - Dashboard Overdue Check", 
                              False, f"Status: {response.status_code}")
            
        except Exception as e:
            self.log_result("premium_management", "Bug Test - General Error", False, str(e))
        
        finally:
            # Cleanup bug test policy
            if bug_policy_id:
                try:
                    requests.delete(f"{self.base_url}/policies/{bug_policy_id}", 
                                  headers=self.headers, timeout=10)
                    print("✅ Bug test policy cleaned up")
                except Exception as e:
                    print(f"⚠️ Failed to cleanup bug test policy: {str(e)}")

    def cleanup_test_data(self):
        """Clean up test data"""
        print("\n🧹 Cleaning up test data...")
        if self.test_policy_id:
            try:
                response = requests.delete(f"{self.base_url}/policies/{self.test_policy_id}", 
                                         headers=self.headers, timeout=10)
                if response.status_code == 200:
                    print("✅ Test policy deleted successfully")
                else:
                    print(f"⚠️ Failed to delete test policy: {response.status_code}")
            except Exception as e:
                print(f"⚠️ Error during cleanup: {str(e)}")

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("🏁 POLICYPAL BACKEND TEST SUMMARY")
        print("="*60)
        
        total_passed = sum(category["passed"] for category in self.results.values())
        total_failed = sum(category["failed"] for category in self.results.values())
        total_tests = total_passed + total_failed
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {total_passed}")
        print(f"Failed: {total_failed}")
        print(f"Success Rate: {(total_passed/total_tests*100):.1f}%" if total_tests > 0 else "0%")
        
        print("\nDetailed Results:")
        for category, results in self.results.items():
            category_name = category.replace("_", " ").title()
            print(f"\n{category_name}:")
            print(f"  ✅ Passed: {results['passed']}")
            print(f"  ❌ Failed: {results['failed']}")
            
            if results["errors"]:
                print("  Errors:")
                for error in results["errors"]:
                    print(f"    • {error}")
        
        return total_failed == 0

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting PolicyPal Backend API Tests...")
        print(f"Testing against: {self.base_url}")
        
        # Check API health first
        if not self.test_api_health():
            print("❌ API is not accessible. Aborting tests.")
            return False
        
        # Run all test suites
        self.test_policy_crud_operations()
        self.test_premium_management()
        self.test_dashboard_api()
        
        # Run enhanced payment information tests
        self.test_enhanced_payment_information()
        
        self.test_notification_system()
        
        # Run the specific bug test
        self.test_premium_tracking_bug()
        
        # Cleanup
        self.cleanup_test_data()
        
        # Print summary
        return self.print_summary()

if __name__ == "__main__":
    tester = PolicyPalTester()
    success = tester.run_all_tests()
    exit(0 if success else 1)