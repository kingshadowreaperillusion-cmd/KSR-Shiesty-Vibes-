#!/usr/bin/env python3
"""
Additional Backend Tests for KSR Shiesty Vibes IDE
Testing with unique usernames and specific scenarios from review request
"""

import requests
import json
import sys
import os
import uuid
from datetime import datetime

# Get backend URL from frontend .env file
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except FileNotFoundError:
        pass
    return "http://localhost:8001"

BASE_URL = get_backend_url()
API_URL = f"{BASE_URL}/api"

class AdditionalAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name, success, details="", response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        if response_data and not success:
            print(f"   Response: {response_data}")
        print()
        
        self.test_results.append({
            'test': test_name,
            'success': success,
            'details': details,
            'timestamp': datetime.now().isoformat()
        })
    
    def test_unique_user_registration(self):
        """Test registration with unique usernames as requested"""
        print("=== UNIQUE USER REGISTRATION TESTS ===")
        
        # Generate unique username
        unique_username = f"ksr_user_{str(uuid.uuid4())[:8]}"
        
        try:
            register_data = {
                "username": unique_username,
                "password": "Test123!"
            }
            
            response = self.session.post(f"{API_URL}/auth/register", json=register_data)
            
            if response.status_code == 200:
                data = response.json()
                auth_token = data.get('access_token')
                user_id = data.get('user', {}).get('id')
                self.log_test("Unique User Registration", True, f"Username: {unique_username}, User ID: {user_id}")
                
                # Test immediate login with same credentials
                login_response = self.session.post(f"{API_URL}/auth/login", json=register_data)
                if login_response.status_code == 200:
                    self.log_test("Login After Registration", True, "Successfully logged in with new credentials")
                else:
                    self.log_test("Login After Registration", False, f"Status: {login_response.status_code}")
                    
            else:
                self.log_test("Unique User Registration", False, f"Status: {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Unique User Registration", False, f"Exception: {str(e)}")
    
    def test_jwt_security_implementation(self):
        """Test JWT security implementation specifically"""
        print("=== JWT SECURITY TESTS ===")
        
        # Test with invalid token
        try:
            headers = {"Authorization": "Bearer invalid_token_here"}
            response = self.session.get(f"{API_URL}/auth/me", headers=headers)
            
            if response.status_code == 401:
                self.log_test("Invalid JWT Token Rejection", True, "Correctly rejected invalid token")
            else:
                self.log_test("Invalid JWT Token Rejection", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Invalid JWT Token Rejection", False, f"Exception: {str(e)}")
        
        # Test without token
        try:
            response = self.session.get(f"{API_URL}/auth/me")
            
            if response.status_code == 401:
                self.log_test("No Token Rejection", True, "Correctly rejected request without token")
            else:
                self.log_test("No Token Rejection", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("No Token Rejection", False, f"Exception: {str(e)}")
    
    def test_project_authorization(self):
        """Test project authorization between different users"""
        print("=== PROJECT AUTHORIZATION TESTS ===")
        
        # Create two different users
        user1_username = f"user1_{str(uuid.uuid4())[:8]}"
        user2_username = f"user2_{str(uuid.uuid4())[:8]}"
        
        user1_token = None
        user2_token = None
        project_id = None
        
        # Register and login user 1
        try:
            user1_data = {"username": user1_username, "password": "Test123!"}
            response = self.session.post(f"{API_URL}/auth/register", json=user1_data)
            if response.status_code == 200:
                user1_token = response.json().get('access_token')
                self.log_test("User 1 Registration", True, f"Username: {user1_username}")
        except Exception as e:
            self.log_test("User 1 Registration", False, f"Exception: {str(e)}")
        
        # Register and login user 2
        try:
            user2_data = {"username": user2_username, "password": "Test123!"}
            response = self.session.post(f"{API_URL}/auth/register", json=user2_data)
            if response.status_code == 200:
                user2_token = response.json().get('access_token')
                self.log_test("User 2 Registration", True, f"Username: {user2_username}")
        except Exception as e:
            self.log_test("User 2 Registration", False, f"Exception: {str(e)}")
        
        # User 1 creates a project
        if user1_token:
            try:
                headers = {"Authorization": f"Bearer {user1_token}"}
                project_data = {
                    "name": "User 1 Private Project",
                    "language": "python",
                    "description": "This should be private to user 1"
                }
                response = self.session.post(f"{API_URL}/projects", json=project_data, headers=headers)
                if response.status_code == 200:
                    project_id = response.json().get('id')
                    self.log_test("User 1 Create Project", True, f"Project ID: {project_id}")
            except Exception as e:
                self.log_test("User 1 Create Project", False, f"Exception: {str(e)}")
        
        # User 2 tries to access User 1's project (should fail)
        if user2_token and project_id:
            try:
                headers = {"Authorization": f"Bearer {user2_token}"}
                response = self.session.get(f"{API_URL}/projects/{project_id}", headers=headers)
                if response.status_code == 404:
                    self.log_test("Cross-User Project Access Denied", True, "User 2 correctly denied access to User 1's project")
                else:
                    self.log_test("Cross-User Project Access Denied", False, f"Status: {response.status_code} - Security issue!")
            except Exception as e:
                self.log_test("Cross-User Project Access Denied", False, f"Exception: {str(e)}")
    
    def test_code_execution_edge_cases(self):
        """Test code execution with edge cases"""
        print("=== CODE EXECUTION EDGE CASES ===")
        
        # Create a test user for code execution
        username = f"coder_{str(uuid.uuid4())[:8]}"
        try:
            user_data = {"username": username, "password": "Test123!"}
            response = self.session.post(f"{API_URL}/auth/register", json=user_data)
            if response.status_code == 200:
                auth_token = response.json().get('access_token')
                headers = {"Authorization": f"Bearer {auth_token}"}
                
                # Test Python with error
                try:
                    python_error_code = {
                        "language": "python",
                        "code": 'print("Before error")\nraise ValueError("Test error")\nprint("After error")'
                    }
                    response = self.session.post(f"{API_URL}/execute", json=python_error_code, headers=headers)
                    if response.status_code == 200:
                        data = response.json()
                        if data.get('error') and "ValueError" in data.get('error'):
                            self.log_test("Python Error Handling", True, "Error correctly captured")
                        else:
                            self.log_test("Python Error Handling", False, f"Unexpected response: {data}")
                    else:
                        self.log_test("Python Error Handling", False, f"Status: {response.status_code}")
                except Exception as e:
                    self.log_test("Python Error Handling", False, f"Exception: {str(e)}")
                
                # Test unsupported language
                try:
                    unsupported_code = {
                        "language": "cobol",
                        "code": 'DISPLAY "Hello World".'
                    }
                    response = self.session.post(f"{API_URL}/execute", json=unsupported_code, headers=headers)
                    if response.status_code == 200:
                        data = response.json()
                        if data.get('error') and "not supported" in data.get('error').lower():
                            self.log_test("Unsupported Language Handling", True, "Unsupported language correctly rejected")
                        else:
                            self.log_test("Unsupported Language Handling", False, f"Unexpected response: {data}")
                    else:
                        self.log_test("Unsupported Language Handling", False, f"Status: {response.status_code}")
                except Exception as e:
                    self.log_test("Unsupported Language Handling", False, f"Exception: {str(e)}")
                    
        except Exception as e:
            self.log_test("Code Execution Setup", False, f"Exception: {str(e)}")
    
    def run_additional_tests(self):
        """Run all additional test suites"""
        print(f"Starting additional API tests for: {API_URL}")
        print("=" * 60)
        
        self.test_unique_user_registration()
        self.test_jwt_security_implementation()
        self.test_project_authorization()
        self.test_code_execution_edge_cases()
        
        # Summary
        print("=" * 60)
        print("ADDITIONAL TESTS SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\nFailed Tests:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  ❌ {result['test']}: {result['details']}")
        
        return passed == total

if __name__ == "__main__":
    print("KSR Shiesty Vibes IDE Additional Backend Tests")
    print(f"Testing backend at: {API_URL}")
    print()
    
    tester = AdditionalAPITester()
    success = tester.run_additional_tests()
    
    sys.exit(0 if success else 1)