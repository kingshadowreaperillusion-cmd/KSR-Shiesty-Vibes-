"""
Test Suite for KSR Shiesty Vibes IDE - Phase 6 Features
Tests: Autonomous Agent System and Auto-Ban Security System
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthAndAuth:
    """Basic health and authentication tests"""
    
    def test_health_endpoint(self):
        """Test API health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print("✅ Health endpoint working")
    
    def test_login_success(self):
        """Test successful login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["username"] == "kingshadowreaper"
        print("✅ Login successful")
        return data["access_token"]


class TestAutonomousAgent:
    """Tests for the Autonomous Agent System"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed")
    
    @pytest.fixture
    def auth_headers(self, auth_token):
        """Get headers with auth token"""
        return {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
    
    def test_agent_chat_initial_message(self, auth_headers):
        """Test agent chat with initial message - should ask clarifying questions"""
        response = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "build me a cool game"}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert data["success"] == True
        assert "session_id" in data
        assert "action" in data
        assert "state" in data
        
        # Agent should ask clarifying questions for vague requests
        assert data["action"] == "ask_question"
        assert data["state"] == "gathering_info"
        assert "question" in data
        assert "remaining_questions" in data
        
        print(f"✅ Agent asked clarifying question: {data['question']}")
        return data["session_id"]
    
    def test_agent_chat_answer_questions(self, auth_headers):
        """Test answering agent's clarifying questions"""
        # First message
        response1 = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "build me a cool game"}
        )
        assert response1.status_code == 200
        session_id = response1.json()["session_id"]
        
        # Answer first question
        response2 = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "a snake game", "session_id": session_id}
        )
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["action"] == "ask_question"
        print(f"✅ Agent asked second question: {data2['question']}")
        
        # Answer second question
        response3 = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "classic snake with score tracking", "session_id": session_id}
        )
        assert response3.status_code == 200
        data3 = response3.json()
        assert data3["action"] == "ask_question"
        print(f"✅ Agent asked third question: {data3['question']}")
        
        # Answer third question - should get plan
        response4 = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "vanilla javascript with canvas", "session_id": session_id}
        )
        assert response4.status_code == 200
        data4 = response4.json()
        
        # After all questions, should have a plan
        assert data4["action"] == "plan_ready"
        assert data4["state"] == "planning"
        assert "plan" in data4
        assert len(data4["plan"]) > 0
        assert data4["ready_to_execute"] == True
        
        print(f"✅ Agent created execution plan with {len(data4['plan'])} steps")
    
    def test_agent_session_status(self, auth_headers):
        """Test getting agent session status"""
        # Create a session first
        response1 = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "build me something cool"}
        )
        session_id = response1.json()["session_id"]
        
        # Get session status
        response = requests.get(
            f"{BASE_URL}/api/ai/agent/session/{session_id}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert data["session_id"] == session_id
        assert "state" in data
        assert "current_step" in data
        
        print(f"✅ Session status retrieved: state={data['state']}")
    
    def test_agent_reset_session(self, auth_headers):
        """Test resetting an agent session"""
        # Create a session first
        response1 = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            headers=auth_headers,
            json={"message": "build me something"}
        )
        session_id = response1.json()["session_id"]
        
        # Reset the session
        response = requests.post(
            f"{BASE_URL}/api/ai/agent/reset",
            headers=auth_headers,
            json={"session_id": session_id}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        print("✅ Agent session reset successfully")
    
    def test_agent_chat_requires_auth(self):
        """Test that agent chat requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/ai/agent/chat",
            json={"message": "build me something"}
        )
        # Accept both 401 (Unauthorized) and 403 (Forbidden) as valid auth rejection
        assert response.status_code in [401, 403]
        print("✅ Agent chat correctly requires authentication")


class TestAutoBanSecurity:
    """Tests for the Auto-Ban Security System"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed")
    
    @pytest.fixture
    def auth_headers(self, auth_token):
        """Get headers with auth token"""
        return {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
    
    def test_auto_ban_config_endpoint(self):
        """Test auto-ban configuration endpoint (public)"""
        response = requests.get(f"{BASE_URL}/api/security/auto-ban-config")
        assert response.status_code == 200
        data = response.json()
        
        # Verify config structure
        assert "enabled" in data
        assert data["enabled"] == True
        assert "config" in data
        
        config = data["config"]
        assert "threat_ban_duration" in config
        assert "rate_limit_violations_before_ban" in config
        assert "brute_force_ban_duration" in config
        assert "scanner_ban_duration" in config
        
        print(f"✅ Auto-ban config retrieved: enabled={data['enabled']}")
    
    def test_banned_ips_endpoint(self, auth_headers):
        """Test banned IPs endpoint (requires auth)"""
        response = requests.get(
            f"{BASE_URL}/api/security/banned-ips",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "banned_ips" in data
        assert "stats" in data
        assert "auto_ban_config" in data
        
        stats = data["stats"]
        assert "total_blocked" in stats
        assert "permanent_bans" in stats
        assert "temporary_bans" in stats
        
        print(f"✅ Banned IPs retrieved: {stats['total_blocked']} blocked")
    
    def test_banned_ips_requires_auth(self):
        """Test that banned IPs endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/security/banned-ips")
        # Accept both 401 (Unauthorized) and 403 (Forbidden) as valid auth rejection
        assert response.status_code in [401, 403]
        print("✅ Banned IPs endpoint correctly requires authentication")
    
    def test_security_dashboard(self, auth_headers):
        """Test security dashboard endpoint"""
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
        
        health = data["health"]
        assert "health_score" in health
        assert "status" in health
        
        print(f"✅ Security dashboard: health_score={health['health_score']}, status={health['status']}")
    
    def test_security_metrics(self, auth_headers):
        """Test security metrics endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/security/metrics",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify metrics structure
        assert "requests_total" in data
        assert "requests_blocked" in data
        assert "auth_attempts" in data
        
        print(f"✅ Security metrics: {data['requests_total']} total requests")


class TestAITeamEndpoints:
    """Tests for AI Team endpoints"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed")
    
    @pytest.fixture
    def auth_headers(self, auth_token):
        """Get headers with auth token"""
        return {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
    
    def test_ai_personalities(self):
        """Test AI personalities endpoint"""
        response = requests.get(f"{BASE_URL}/api/ai/personalities")
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "personalities" in data
        
        # Check for expected AI team members
        personalities = data["personalities"]
        assert "dooski" in personalities
        assert "drewski" in personalities
        assert "king" in personalities
        
        print(f"✅ AI personalities: {list(personalities.keys())}")
    
    def test_ai_team_config(self, auth_headers):
        """Test AI team configuration endpoint"""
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
        
        print("✅ AI team config retrieved")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
