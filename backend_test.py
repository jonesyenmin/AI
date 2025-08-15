#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Budget Tracker
Tests all backend endpoints: auth, expenses, categories, budget, analytics
"""

import requests
import json
import uuid
import os
from datetime import datetime, timedelta

# Get base URL from environment - using localhost for testing since external URL has routing issues
BASE_URL = "http://localhost:3000/api"

class BudgetTrackerAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.test_user_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
        self.test_user_password = "TestPassword123!"
        self.test_results = {
            "auth": {"passed": 0, "failed": 0, "details": []},
            "expenses": {"passed": 0, "failed": 0, "details": []},
            "categories": {"passed": 0, "failed": 0, "details": []},
            "budget": {"passed": 0, "failed": 0, "details": []},
            "analytics": {"passed": 0, "failed": 0, "details": []}
        }
        self.created_expense_ids = []
        self.created_category_names = []

    def log_result(self, endpoint, test_name, passed, details):
        """Log test result"""
        if passed:
            self.test_results[endpoint]["passed"] += 1
            status = "✅ PASS"
        else:
            self.test_results[endpoint]["failed"] += 1
            status = "❌ FAIL"
        
        self.test_results[endpoint]["details"].append(f"{status}: {test_name} - {details}")
        print(f"{status}: {endpoint.upper()} - {test_name} - {details}")

    def test_auth_endpoints(self):
        """Test authentication endpoints"""
        print("\n=== TESTING AUTHENTICATION ENDPOINTS ===")
        
        # Test 1: User Registration
        try:
            register_data = {
                "action": "register",
                "email": self.test_user_email,
                "password": self.test_user_password
            }
            
            response = requests.post(f"{self.base_url}/auth", json=register_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "user" in data and "id" in data["user"] and "email" in data["user"]:
                    self.log_result("auth", "User Registration", True, f"User created successfully with ID: {data['user']['id']}")
                else:
                    self.log_result("auth", "User Registration", False, f"Invalid response structure: {data}")
            else:
                self.log_result("auth", "User Registration", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("auth", "User Registration", False, f"Exception: {str(e)}")

        # Test 2: User Login with correct credentials
        try:
            login_data = {
                "action": "login",
                "email": self.test_user_email,
                "password": self.test_user_password
            }
            
            response = requests.post(f"{self.base_url}/auth", json=login_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "user" in data and data["user"]["email"] == self.test_user_email:
                    self.log_result("auth", "User Login (Valid)", True, "Login successful with correct credentials")
                else:
                    self.log_result("auth", "User Login (Valid)", False, f"Invalid response: {data}")
            else:
                self.log_result("auth", "User Login (Valid)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("auth", "User Login (Valid)", False, f"Exception: {str(e)}")

        # Test 3: User Login with incorrect credentials
        try:
            login_data = {
                "action": "login",
                "email": self.test_user_email,
                "password": "wrongpassword"
            }
            
            response = requests.post(f"{self.base_url}/auth", json=login_data, timeout=10)
            
            if response.status_code == 401:
                self.log_result("auth", "User Login (Invalid)", True, "Correctly rejected invalid credentials")
            else:
                self.log_result("auth", "User Login (Invalid)", False, f"Expected 401, got {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("auth", "User Login (Invalid)", False, f"Exception: {str(e)}")

        # Test 4: Duplicate Registration
        try:
            register_data = {
                "action": "register",
                "email": self.test_user_email,
                "password": self.test_user_password
            }
            
            response = requests.post(f"{self.base_url}/auth", json=register_data, timeout=10)
            
            if response.status_code == 400:
                data = response.json()
                if "error" in data and "already exists" in data["error"].lower():
                    self.log_result("auth", "Duplicate Registration", True, "Correctly prevented duplicate registration")
                else:
                    self.log_result("auth", "Duplicate Registration", False, f"Wrong error message: {data}")
            else:
                self.log_result("auth", "Duplicate Registration", False, f"Expected 400, got {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("auth", "Duplicate Registration", False, f"Exception: {str(e)}")

    def test_categories_endpoints(self):
        """Test categories endpoints"""
        print("\n=== TESTING CATEGORIES ENDPOINTS ===")
        
        # Test 1: Get Categories (initially empty)
        try:
            response = requests.get(f"{self.base_url}/categories", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_result("categories", "Get Categories (Empty)", True, f"Retrieved {len(data)} categories")
                else:
                    self.log_result("categories", "Get Categories (Empty)", False, f"Expected array, got: {type(data)}")
            else:
                self.log_result("categories", "Get Categories (Empty)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("categories", "Get Categories (Empty)", False, f"Exception: {str(e)}")

        # Test 2: Create New Category
        try:
            category_data = {
                "name": "Food & Dining",
                "color": "#FF6B6B"
            }
            
            response = requests.post(f"{self.base_url}/categories", json=category_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "name" in data and data["name"] == "Food & Dining":
                    self.created_category_names.append(data["name"])
                    self.log_result("categories", "Create Category", True, f"Category created with ID: {data['id']}")
                else:
                    self.log_result("categories", "Create Category", False, f"Invalid response structure: {data}")
            else:
                self.log_result("categories", "Create Category", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("categories", "Create Category", False, f"Exception: {str(e)}")

        # Test 3: Create Another Category
        try:
            category_data = {
                "name": "Transportation",
                "color": "#4ECDC4"
            }
            
            response = requests.post(f"{self.base_url}/categories", json=category_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "name" in data and data["name"] == "Transportation":
                    self.created_category_names.append(data["name"])
                    self.log_result("categories", "Create Second Category", True, f"Second category created with ID: {data['id']}")
                else:
                    self.log_result("categories", "Create Second Category", False, f"Invalid response structure: {data}")
            else:
                self.log_result("categories", "Create Second Category", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("categories", "Create Second Category", False, f"Exception: {str(e)}")

        # Test 4: Get Categories (with data)
        try:
            response = requests.get(f"{self.base_url}/categories", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 2:
                    self.log_result("categories", "Get Categories (With Data)", True, f"Retrieved {len(data)} categories successfully")
                else:
                    self.log_result("categories", "Get Categories (With Data)", False, f"Expected at least 2 categories, got: {len(data) if isinstance(data, list) else 'invalid type'}")
            else:
                self.log_result("categories", "Get Categories (With Data)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("categories", "Get Categories (With Data)", False, f"Exception: {str(e)}")

        # Test 5: Create Duplicate Category
        try:
            category_data = {
                "name": "Food & Dining",  # Same as first category
                "color": "#FF0000"
            }
            
            response = requests.post(f"{self.base_url}/categories", json=category_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "name" in data and data["name"] == "Food & Dining":
                    self.log_result("categories", "Duplicate Category Handling", True, "Correctly returned existing category for duplicate name")
                else:
                    self.log_result("categories", "Duplicate Category Handling", False, f"Invalid response structure: {data}")
            else:
                self.log_result("categories", "Duplicate Category Handling", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("categories", "Duplicate Category Handling", False, f"Exception: {str(e)}")

    def test_expenses_endpoints(self):
        """Test expenses endpoints"""
        print("\n=== TESTING EXPENSES ENDPOINTS ===")
        
        # Test 1: Get Expenses (initially empty)
        try:
            response = requests.get(f"{self.base_url}/expenses", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_result("expenses", "Get Expenses (Empty)", True, f"Retrieved {len(data)} expenses")
                else:
                    self.log_result("expenses", "Get Expenses (Empty)", False, f"Expected array, got: {type(data)}")
            else:
                self.log_result("expenses", "Get Expenses (Empty)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("expenses", "Get Expenses (Empty)", False, f"Exception: {str(e)}")

        # Test 2: Create New Expense
        try:
            expense_data = {
                "description": "Lunch at Italian Restaurant",
                "amount": 25.50,
                "category": "Food & Dining",
                "date": datetime.now().isoformat(),
                "notes": "Business lunch with client"
            }
            
            response = requests.post(f"{self.base_url}/expenses", json=expense_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "description" in data and data["amount"] == 25.50:
                    self.created_expense_ids.append(data["id"])
                    self.log_result("expenses", "Create Expense", True, f"Expense created with ID: {data['id']}")
                else:
                    self.log_result("expenses", "Create Expense", False, f"Invalid response structure: {data}")
            else:
                self.log_result("expenses", "Create Expense", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("expenses", "Create Expense", False, f"Exception: {str(e)}")

        # Test 3: Create Another Expense
        try:
            expense_data = {
                "description": "Uber ride to airport",
                "amount": 45.00,
                "category": "Transportation",
                "date": (datetime.now() - timedelta(days=1)).isoformat(),
                "notes": "Trip to airport for business travel"
            }
            
            response = requests.post(f"{self.base_url}/expenses", json=expense_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "description" in data and data["amount"] == 45.00:
                    self.created_expense_ids.append(data["id"])
                    self.log_result("expenses", "Create Second Expense", True, f"Second expense created with ID: {data['id']}")
                else:
                    self.log_result("expenses", "Create Second Expense", False, f"Invalid response structure: {data}")
            else:
                self.log_result("expenses", "Create Second Expense", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("expenses", "Create Second Expense", False, f"Exception: {str(e)}")

        # Test 4: Get Expenses (with data)
        try:
            response = requests.get(f"{self.base_url}/expenses", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 2:
                    self.log_result("expenses", "Get Expenses (With Data)", True, f"Retrieved {len(data)} expenses successfully")
                else:
                    self.log_result("expenses", "Get Expenses (With Data)", False, f"Expected at least 2 expenses, got: {len(data) if isinstance(data, list) else 'invalid type'}")
            else:
                self.log_result("expenses", "Get Expenses (With Data)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("expenses", "Get Expenses (With Data)", False, f"Exception: {str(e)}")

        # Test 5: Delete Expense
        if self.created_expense_ids:
            try:
                expense_id = self.created_expense_ids[0]
                response = requests.delete(f"{self.base_url}/expenses?id={expense_id}", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if "message" in data and "deleted" in data["message"].lower():
                        self.log_result("expenses", "Delete Expense", True, f"Expense {expense_id} deleted successfully")
                    else:
                        self.log_result("expenses", "Delete Expense", False, f"Unexpected response: {data}")
                else:
                    self.log_result("expenses", "Delete Expense", False, f"Status: {response.status_code}, Response: {response.text}")
                    
            except Exception as e:
                self.log_result("expenses", "Delete Expense", False, f"Exception: {str(e)}")

        # Test 6: Delete Non-existent Expense
        try:
            fake_id = str(uuid.uuid4())
            response = requests.delete(f"{self.base_url}/expenses?id={fake_id}", timeout=10)
            
            if response.status_code == 404:
                self.log_result("expenses", "Delete Non-existent Expense", True, "Correctly returned 404 for non-existent expense")
            else:
                self.log_result("expenses", "Delete Non-existent Expense", False, f"Expected 404, got {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("expenses", "Delete Non-existent Expense", False, f"Exception: {str(e)}")

    def test_budget_endpoints(self):
        """Test budget endpoints"""
        print("\n=== TESTING BUDGET ENDPOINTS ===")
        
        # Test 1: Get Budget (initially empty)
        try:
            response = requests.get(f"{self.base_url}/budget", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "amount" in data:
                    self.log_result("budget", "Get Budget (Empty)", True, f"Retrieved budget: {data['amount']}")
                else:
                    self.log_result("budget", "Get Budget (Empty)", False, f"Invalid response structure: {data}")
            else:
                self.log_result("budget", "Get Budget (Empty)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("budget", "Get Budget (Empty)", False, f"Exception: {str(e)}")

        # Test 2: Set Budget
        try:
            budget_data = {
                "amount": 2000.00
            }
            
            response = requests.post(f"{self.base_url}/budget", json=budget_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "amount" in data and data["amount"] == 2000.00:
                    self.log_result("budget", "Set Budget", True, f"Budget set to ${data['amount']}")
                else:
                    self.log_result("budget", "Set Budget", False, f"Invalid response structure: {data}")
            else:
                self.log_result("budget", "Set Budget", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("budget", "Set Budget", False, f"Exception: {str(e)}")

        # Test 3: Get Budget (with data)
        try:
            response = requests.get(f"{self.base_url}/budget", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "amount" in data and data["amount"] == 2000.00:
                    self.log_result("budget", "Get Budget (With Data)", True, f"Retrieved budget: ${data['amount']}")
                else:
                    self.log_result("budget", "Get Budget (With Data)", False, f"Expected amount 2000, got: {data}")
            else:
                self.log_result("budget", "Get Budget (With Data)", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("budget", "Get Budget (With Data)", False, f"Exception: {str(e)}")

        # Test 4: Update Budget
        try:
            budget_data = {
                "amount": 2500.00
            }
            
            response = requests.post(f"{self.base_url}/budget", json=budget_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "amount" in data and data["amount"] == 2500.00:
                    self.log_result("budget", "Update Budget", True, f"Budget updated to ${data['amount']}")
                else:
                    self.log_result("budget", "Update Budget", False, f"Invalid response structure: {data}")
            else:
                self.log_result("budget", "Update Budget", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("budget", "Update Budget", False, f"Exception: {str(e)}")

    def test_analytics_endpoints(self):
        """Test analytics endpoints"""
        print("\n=== TESTING ANALYTICS ENDPOINTS ===")
        
        # Test 1: Get Analytics
        try:
            response = requests.get(f"{self.base_url}/analytics", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "totalSpent" in data and "categoryBreakdown" in data and "expenseCount" in data:
                    self.log_result("analytics", "Get Analytics", True, f"Analytics retrieved - Total: ${data['totalSpent']}, Categories: {len(data['categoryBreakdown'])}, Count: {data['expenseCount']}")
                else:
                    self.log_result("analytics", "Get Analytics", False, f"Invalid response structure: {data}")
            else:
                self.log_result("analytics", "Get Analytics", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_result("analytics", "Get Analytics", False, f"Exception: {str(e)}")

    def test_api_root(self):
        """Test API root endpoint"""
        print("\n=== TESTING API ROOT ENDPOINT ===")
        
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    print(f"✅ API Root: {data['message']}")
                else:
                    print(f"❌ API Root: Invalid response structure: {data}")
            else:
                print(f"❌ API Root: Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            print(f"❌ API Root: Exception: {str(e)}")

    def run_all_tests(self):
        """Run all API tests"""
        print(f"🚀 Starting Budget Tracker API Tests")
        print(f"📍 Base URL: {self.base_url}")
        print(f"👤 Test User: {self.test_user_email}")
        
        # Test API root
        self.test_api_root()
        
        # Test all endpoints in order
        self.test_auth_endpoints()
        self.test_categories_endpoints()
        self.test_expenses_endpoints()
        self.test_budget_endpoints()
        self.test_analytics_endpoints()
        
        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*80)
        print("🏁 BACKEND API TEST SUMMARY")
        print("="*80)
        
        total_passed = 0
        total_failed = 0
        
        for endpoint, results in self.test_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            status_icon = "✅" if failed == 0 else "❌" if passed == 0 else "⚠️"
            print(f"{status_icon} {endpoint.upper()}: {passed} passed, {failed} failed")
            
            # Print details for failed tests
            if failed > 0:
                for detail in results["details"]:
                    if "❌ FAIL" in detail:
                        print(f"   {detail}")
        
        print("-" * 80)
        print(f"📊 OVERALL: {total_passed} passed, {total_failed} failed")
        
        if total_failed == 0:
            print("🎉 ALL TESTS PASSED! Backend APIs are working correctly.")
        elif total_failed <= 2:
            print("⚠️  Minor issues found. Most functionality is working.")
        else:
            print("❌ Multiple critical issues found. Backend needs attention.")
        
        print("="*80)

if __name__ == "__main__":
    tester = BudgetTrackerAPITester()
    tester.run_all_tests()