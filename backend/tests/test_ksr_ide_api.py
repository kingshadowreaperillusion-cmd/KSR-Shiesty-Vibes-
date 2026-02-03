"""
KSR Shiesty Vibes IDE - Backend API Tests
Tests for: Auth, AI Team, Chat Sessions, Security Dashboard, Orchestration
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_USERNAME = "kingshadowreaper"
TEST_PASSWORD = "KSR2024!"


class TestHealthEndpoints:
    """Health check endpoints - run first"""
    
    def test_api_health(self):
        """Test /api/health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_api_root(self):
        """Test /api/ root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"
        assert "version" in data


class TestAuthentication:
    """Authentication flow tests"""
    
    def test_login_success(self):
        """Test successful login with valid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["username"] == TEST_USERNAME
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "wronguser", "password": "wrongpass"}
        )
        assert response.status_code == 401


class TestAITeamEndpoints:
    """AI Team and Personalities tests"""
    
    def test_get_ai_personalities(self):
        """Test GET /api/ai/personalities - no auth required"""
        response = requests.get(f"{BASE_URL}/api/ai/personalities")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "personalities" in data
        # Verify expected AI personalities exist
        personalities = data["personalities"]
        assert "dooski" in personalities
        assert "drewski" in personalities
        assert "king" in personalities
        assert "emperor" in personalities
        # Verify personality structure
        assert personalities["dooski"]["name"] == "Dooski_ai"
        assert personalities["emperor"]["name"] == "Emperor Reaperus Prime"
    
    def test_get_orchestration_patterns(self):
        """Test GET /api/ai/orchestrate/patterns - no auth required"""
        response = requests.get(f"{BASE_URL}/api/ai/orchestrate/patterns")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "patterns" in data
        patterns = data["patterns"]
        # Verify expected patterns exist
        assert "full_feature" in patterns
        assert "code_review" in patterns
        assert "bug_hunt" in patterns
        assert "refactor" in patterns
        # Verify pattern structure
        assert "description" in patterns["full_feature"]
        assert "agents" in patterns["full_feature"]
        assert "steps" in patterns["full_feature"]


class TestChatSessions:
    """Chat session CRUD tests - requires authentication"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed - skipping authenticated tests")
    
    @pytest.fixture
    def auth_headers(self, auth_token):
        """Get headers with auth token"""
        return {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
    
    def test_create_chat_session(self, auth_headers):
        """Test POST /api/chat/sessions - create new session"""
        response = requests.post(
            f"{BASE_URL}/api/chat/sessions",
            headers=auth_headers,
            json={"type": "ai_chat"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "session" in data
        assert "id" in data["session"]
        assert "created_at" in data["session"]
    
    def test_get_chat_sessions(self, auth_headers):
        """Test GET /api/chat/sessions - list user sessions"""
        response = requests.get(
            f"{BASE_URL}/api/chat/sessions",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "sessions" in data
        assert isinstance(data["sessions"], list)
    
    def test_create_and_get_session(self, auth_headers):
        """Test create session then retrieve it"""
        # Create session
        create_response = requests.post(
            f"{BASE_URL}/api/chat/sessions",
            headers=auth_headers,
            json={"type": "ai_chat"}
        )
        assert create_response.status_code == 200
        session_id = create_response.json()["session"]["id"]
        
        # Get specific session
        get_response = requests.get(
            f"{BASE_URL}/api/chat/sessions/{session_id}",
            headers=auth_headers
        )
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["success"] == True
        assert data["session"]["id"] == session_id


class TestSecurityDashboard:
    """Security dashboard tests - requires authentication"""
    
    @pytest.fixture
    def auth_headers(self):
        """Get headers with auth token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        if response.status_code == 200:
            token = response.json().get("access_token")
            return {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        pytest.skip("Authentication failed - skipping authenticated tests")
    
    def test_get_security_dashboard(self, auth_headers):
        """Test GET /api/security/dashboard"""
        response = requests.get(
            f"{BASE_URL}/api/security/dashboard",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        # Verify dashboard structure
        assert "health" in data
        assert "metrics" in data
        assert "blocked_ips" in data
        assert "recent_logs" in data
        # Verify health data
        assert "health_score" in data["health"]
        assert "status" in data["health"]
    
    def test_get_security_metrics(self, auth_headers):
        """Test GET /api/security/metrics"""
        response = requests.get(
            f"{BASE_URL}/api/security/metrics",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "uptime_seconds" in data
        assert "requests_total" in data
    
    def test_get_security_alerts(self, auth_headers):
        """Test GET /api/security/alerts"""
        response = requests.get(
            f"{BASE_URL}/api/security/alerts",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "alerts" in data
        assert "health_score" in data
        assert "status" in data
    
    def test_get_blocked_ips(self, auth_headers):
        """Test GET /api/security/blocked-ips"""
        response = requests.get(
            f"{BASE_URL}/api/security/blocked-ips",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "blocked_ips" in data
        assert "total_blocked" in data


class TestAITeamAdvanced:
    """Advanced AI Team features - requires authentication"""
    
    @pytest.fixture(autouse=True)
    def setup_auth(self):
        """Get headers with auth token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        if response.status_code == 200:
            token = response.json().get("access_token")
            self.auth_headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        else:
            pytest.skip("Authentication failed - skipping authenticated tests")
    
    def test_get_team_config(self, auth_headers):
        """Test GET /api/ai/team-config"""
        response = requests.get(
            f"{BASE_URL}/api/ai/team-config",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "config" in data
        assert "model_pools" in data
        assert "specialists" in data
    
    def test_get_user_preferences(self, auth_headers):
        """Test GET /api/ai/preferences"""
        response = requests.get(
            f"{BASE_URL}/api/ai/preferences",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "preferences" in data
        assert "available_options" in data
    
    def test_get_user_analytics(self, auth_headers):
        """Test GET /api/ai/user-analytics"""
        response = requests.get(
            f"{BASE_URL}/api/ai/user-analytics",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "analytics" in data
        assert "recommendations" in data


class TestOrchestration:
    """Multi-agent orchestration tests - requires authentication"""
    
    @pytest.fixture
    def auth_headers(self):
        """Get headers with auth token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        if response.status_code == 200:
            token = response.json().get("access_token")
            return {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        pytest.skip("Authentication failed - skipping authenticated tests")
    
    def test_detect_orchestration_need(self, auth_headers):
        """Test POST /api/ai/orchestrate/detect"""
        response = requests.post(
            f"{BASE_URL}/api/ai/orchestrate/detect",
            headers=auth_headers,
            json={"task": "Build a complete user authentication system with login, registration, and password reset"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "detection" in data
    
    def test_start_orchestration(self, auth_headers):
        """Test POST /api/ai/orchestrate/start"""
        response = requests.post(
            f"{BASE_URL}/api/ai/orchestrate/start",
            headers=auth_headers,
            json={
                "pattern": "full_feature",
                "task": "Create a simple todo list component"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "chain" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
