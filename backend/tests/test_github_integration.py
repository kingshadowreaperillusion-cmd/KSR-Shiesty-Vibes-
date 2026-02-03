"""
GitHub Integration Tests for KSR Shiesty Vibes IDE
Tests: /api/github/connect, /api/github/repos, /api/github/import
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_USERNAME = "kingshadowreaper"
TEST_PASSWORD = "KSR2024!"
GITHUB_TOKEN = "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"


class TestGitHubIntegration:
    """GitHub Integration endpoint tests"""
    
    @classmethod
    def setup_class(cls):
        """Setup test session with authentication - runs once per class"""
        cls.session = requests.Session()
        cls.session.headers.update({"Content-Type": "application/json"})
        
        # Login to get auth token
        login_response = cls.session.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        
        if login_response.status_code == 200:
            data = login_response.json()
            # API returns access_token, not token
            token = data.get("access_token") or data.get("token")
            cls.session.headers.update({"Authorization": f"Bearer {token}"})
            cls.auth_token = token
            cls.auth_success = True
        else:
            cls.auth_success = False
            cls.auth_error = f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    @pytest.fixture(autouse=True)
    def check_auth(self):
        """Check if auth was successful before each test"""
        if not getattr(self.__class__, 'auth_success', False):
            pytest.skip(getattr(self.__class__, 'auth_error', 'Authentication failed'))
    
    def test_01_login_success(self):
        """Test login works with provided credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD},
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        # API returns access_token, not token
        assert "access_token" in data or "token" in data, "No token in response"
        assert "user" in data, "No user in response"
        print(f"✓ Login successful for user: {data['user'].get('username')}")
    
    def test_02_github_connect(self):
        """Test POST /api/github/connect with GitHub token"""
        response = self.session.post(
            f"{BASE_URL}/api/github/connect",
            json={"token": GITHUB_TOKEN}
        )
        
        assert response.status_code == 200, f"GitHub connect failed: {response.text}"
        data = response.json()
        assert data.get("success") == True, "Connect not successful"
        assert "user" in data, "No user info in response"
        
        user = data["user"]
        assert "login" in user, "No login in user info"
        print(f"✓ GitHub connected as: {user.get('login')}")
        print(f"  - Name: {user.get('name')}")
        print(f"  - Public repos: {user.get('public_repos')}")
    
    def test_03_github_connect_invalid_token(self):
        """Test POST /api/github/connect with invalid token"""
        response = self.session.post(
            f"{BASE_URL}/api/github/connect",
            json={"token": "invalid_token_12345"}
        )
        
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("✓ Invalid token correctly rejected with 401")
    
    def test_04_github_connect_missing_token(self):
        """Test POST /api/github/connect without token"""
        response = self.session.post(
            f"{BASE_URL}/api/github/connect",
            json={}
        )
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        print("✓ Missing token correctly rejected with 400")
    
    def test_05_github_repos_list(self):
        """Test GET /api/github/repos?token=... to list user repos"""
        response = self.session.get(
            f"{BASE_URL}/api/github/repos",
            params={"token": GITHUB_TOKEN}
        )
        
        assert response.status_code == 200, f"Repos list failed: {response.text}"
        data = response.json()
        assert data.get("success") == True, "Repos list not successful"
        assert "repos" in data, "No repos in response"
        
        repos = data["repos"]
        assert isinstance(repos, list), "Repos should be a list"
        print(f"✓ Found {len(repos)} repositories")
        
        # Verify repo structure
        if len(repos) > 0:
            repo = repos[0]
            assert "name" in repo, "Repo missing name"
            assert "full_name" in repo, "Repo missing full_name"
            assert "html_url" in repo, "Repo missing html_url"
            print(f"  - First repo: {repo.get('name')}")
            print(f"  - Language: {repo.get('language')}")
    
    def test_06_github_repos_pagination(self):
        """Test GET /api/github/repos with pagination"""
        response = self.session.get(
            f"{BASE_URL}/api/github/repos",
            params={"token": GITHUB_TOKEN, "page": 1}
        )
        
        assert response.status_code == 200, f"Repos list failed: {response.text}"
        data = response.json()
        assert "page" in data, "No page info in response"
        print(f"✓ Pagination working, page: {data.get('page')}")
    
    def test_07_github_import_repo(self):
        """Test POST /api/github/import to import a repository"""
        # Use a known repo from the user's account
        response = self.session.post(
            f"{BASE_URL}/api/github/import",
            json={
                "token": GITHUB_TOKEN,
                "repo_url": "https://github.com/kingshadowreaperillusion-cmd/KSR-Shiesty-Vibes-"
            }
        )
        
        # Could be 200 (success) or 404 (repo not found)
        if response.status_code == 200:
            data = response.json()
            assert data.get("success") == True, "Import not successful"
            assert "project" in data, "No project in response"
            
            project = data["project"]
            assert "id" in project, "Project missing id"
            assert "name" in project, "Project missing name"
            print(f"✓ Imported repo as project: {project.get('name')}")
            print(f"  - Project ID: {project.get('id')}")
            print(f"  - File count: {project.get('file_count')}")
            print(f"  - Message: {data.get('message')}")
            
            # Store project ID for later tests
            self.imported_project_id = project.get("id")
        elif response.status_code == 404:
            print(f"⚠ Repo not found (404) - may need different repo URL")
            print(f"  Response: {response.text}")
        else:
            pytest.fail(f"Import failed with status {response.status_code}: {response.text}")
    
    def test_08_github_import_missing_params(self):
        """Test POST /api/github/import without required params"""
        response = self.session.post(
            f"{BASE_URL}/api/github/import",
            json={"token": GITHUB_TOKEN}  # Missing repo_url
        )
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        print("✓ Missing repo_url correctly rejected with 400")
    
    def test_09_github_import_invalid_url(self):
        """Test POST /api/github/import with invalid repo URL"""
        response = self.session.post(
            f"{BASE_URL}/api/github/import",
            json={
                "token": GITHUB_TOKEN,
                "repo_url": "not-a-valid-url"
            }
        )
        
        # Should return 400 or 404
        assert response.status_code in [400, 404], f"Expected 400/404, got {response.status_code}"
        print(f"✓ Invalid URL correctly rejected with {response.status_code}")
    
    def test_10_verify_token_endpoint(self):
        """Test POST /api/github/verify-token endpoint"""
        response = self.session.post(
            f"{BASE_URL}/api/github/verify-token",
            json={"token": GITHUB_TOKEN}
        )
        
        assert response.status_code == 200, f"Verify token failed: {response.text}"
        data = response.json()
        assert data.get("success") == True, "Token verification not successful"
        assert "user" in data, "No user in response"
        print(f"✓ Token verified for user: {data['user'].get('login')}")


class TestGitHubIntegrationWithoutAuth:
    """Test GitHub endpoints without authentication"""
    
    def test_github_connect_requires_auth(self):
        """Test that /api/github/connect requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/github/connect",
            json={"token": GITHUB_TOKEN},
            headers={"Content-Type": "application/json"}
        )
        
        # Should return 401 or 403 without auth
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("✓ GitHub connect correctly requires authentication")
    
    def test_github_repos_requires_auth(self):
        """Test that /api/github/repos requires authentication"""
        response = requests.get(
            f"{BASE_URL}/api/github/repos",
            params={"token": GITHUB_TOKEN},
            headers={"Content-Type": "application/json"}
        )
        
        # Should return 401 or 403 without auth
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("✓ GitHub repos correctly requires authentication")
    
    def test_github_import_requires_auth(self):
        """Test that /api/github/import requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/github/import",
            json={"token": GITHUB_TOKEN, "repo_url": "https://github.com/test/test"},
            headers={"Content-Type": "application/json"}
        )
        
        # Should return 401 or 403 without auth
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("✓ GitHub import correctly requires authentication")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
