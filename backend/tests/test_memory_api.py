"""
Test Memory API Endpoints
Tests for Project Memory Service - history, context, connections
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestMemoryAPI:
    """Memory API endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test session with authentication"""
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        
        # Login to get auth token
        login_response = self.session.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        
        if login_response.status_code == 200:
            token = login_response.json().get("token")
            self.session.headers.update({"Authorization": f"Bearer {token}"})
            self.authenticated = True
        else:
            self.authenticated = False
            pytest.skip("Authentication failed - skipping authenticated tests")
    
    def test_get_project_history(self):
        """Test GET /api/memory/history - Get user's project history"""
        response = self.session.get(f"{BASE_URL}/api/memory/history")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data
        assert data["success"] == True
        assert "projects" in data
        assert "count" in data
        assert isinstance(data["projects"], list)
        print(f"✓ GET /api/memory/history - Found {data['count']} projects in history")
    
    def test_get_project_history_with_limit(self):
        """Test GET /api/memory/history with limit parameter"""
        response = self.session.get(f"{BASE_URL}/api/memory/history?limit=5")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert len(data["projects"]) <= 5
        print(f"✓ GET /api/memory/history?limit=5 - Returned {len(data['projects'])} projects")
    
    def test_get_project_history_with_tech_filter(self):
        """Test GET /api/memory/history with tech filter"""
        response = self.session.get(f"{BASE_URL}/api/memory/history?tech=react")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        print(f"✓ GET /api/memory/history?tech=react - Returned {len(data['projects'])} projects")
    
    def test_get_agent_context(self):
        """Test POST /api/memory/context - Get rich context for autonomous agent"""
        response = self.session.post(f"{BASE_URL}/api/memory/context", json={
            "intent": "Build a React dashboard with authentication"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["success"] == True
        assert "total_projects" in data
        assert "recent_projects" in data
        assert "related_to_current" in data
        assert "user_patterns" in data
        assert "suggested_connections" in data
        print(f"✓ POST /api/memory/context - Got context with {data['total_projects']} total projects")
    
    def test_get_related_projects(self):
        """Test GET /api/memory/related - Find related projects"""
        response = self.session.get(f"{BASE_URL}/api/memory/related?intent=Build%20a%20web%20app")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["success"] == True
        assert "related" in data
        assert isinstance(data["related"], list)
        print(f"✓ GET /api/memory/related - Found {len(data['related'])} related projects")
    
    def test_record_project_memory(self):
        """Test POST /api/memory/record - Record a new project in memory"""
        test_project_id = f"TEST_{uuid.uuid4().hex[:8]}"
        
        response = self.session.post(f"{BASE_URL}/api/memory/record", json={
            "project_id": test_project_id,
            "project_name": "Test Memory Project",
            "description": "A test project for memory service",
            "tech_stack": {
                "frontend": {"framework": "React"},
                "backend": {"language": "Python", "framework": "FastAPI"}
            },
            "file_structure": ["src/App.js", "src/index.js"],
            "intent": "Testing the memory service"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["success"] == True
        assert "memory" in data
        assert data["memory"]["project_id"] == test_project_id
        print(f"✓ POST /api/memory/record - Recorded project {test_project_id}")
    
    def test_connect_projects(self):
        """Test POST /api/memory/connect - Add connection between projects"""
        response = self.session.post(f"{BASE_URL}/api/memory/connect", json={
            "project_id": "test_project_1",
            "connected_project_id": "test_project_2",
            "connection_type": "integrates_with"
        })
        
        # This may return success=false if projects don't exist, but should not error
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data
        print(f"✓ POST /api/memory/connect - Connection result: {data['success']}")
    
    def test_update_project_summary(self):
        """Test PUT /api/memory/summary/{project_id} - Update project summary"""
        response = self.session.put(f"{BASE_URL}/api/memory/summary/test_project", json={
            "summary": "This is an AI-generated summary of the project",
            "features": ["Feature 1", "Feature 2"],
            "lessons_learned": ["Lesson 1"]
        })
        
        # May return success=false if project doesn't exist
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data
        print(f"✓ PUT /api/memory/summary - Update result: {data['success']}")
    
    def test_memory_history_requires_auth(self):
        """Test that memory endpoints require authentication"""
        # Create a new session without auth
        unauth_session = requests.Session()
        unauth_session.headers.update({"Content-Type": "application/json"})
        
        response = unauth_session.get(f"{BASE_URL}/api/memory/history")
        
        # Should return 401 or 403
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print(f"✓ Memory endpoints require authentication - Got {response.status_code}")


class TestOmniUIAPI:
    """OmniUI API endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test session with authentication"""
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        
        # Login to get auth token
        login_response = self.session.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        
        if login_response.status_code == 200:
            token = login_response.json().get("token")
            self.session.headers.update({"Authorization": f"Bearer {token}"})
    
    def test_get_themes(self):
        """Test GET /api/omniui/themes - Get available themes"""
        response = self.session.get(f"{BASE_URL}/api/omniui/themes")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "themes" in data
        print(f"✓ GET /api/omniui/themes - Found {len(data['themes'])} themes")
    
    def test_get_specific_theme(self):
        """Test GET /api/omniui/theme/{theme_name} - Get specific theme"""
        response = self.session.get(f"{BASE_URL}/api/omniui/theme/midnight")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "theme" in data
        print(f"✓ GET /api/omniui/theme/midnight - Got theme data")
    
    def test_get_user_config(self):
        """Test GET /api/omniui/config - Get user's UI config"""
        response = self.session.get(f"{BASE_URL}/api/omniui/config")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["success"] == True
        assert "config" in data
        print(f"✓ GET /api/omniui/config - Got user config")
    
    def test_save_user_config(self):
        """Test POST /api/omniui/config - Save user's UI config"""
        response = self.session.post(f"{BASE_URL}/api/omniui/config", json={
            "config": {
                "theme": "midnight",
                "fontSize": 14,
                "animations": True
            }
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        print(f"✓ POST /api/omniui/config - Saved user config")
    
    def test_get_setup_wizard(self):
        """Test GET /api/omniui/setup-wizard - Get setup wizard prompts"""
        response = self.session.get(f"{BASE_URL}/api/omniui/setup-wizard")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        print(f"✓ GET /api/omniui/setup-wizard - Got wizard prompts")


class TestCollabAPI:
    """Collaboration API endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test session with authentication"""
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        
        # Login to get auth token
        login_response = self.session.post(f"{BASE_URL}/api/auth/login", json={
            "username": "kingshadowreaper",
            "password": "KSR2024!"
        })
        
        if login_response.status_code == 200:
            token = login_response.json().get("token")
            self.session.headers.update({"Authorization": f"Bearer {token}"})
    
    def test_create_collab_session(self):
        """Test POST /api/collab/session/create - Create collaboration session"""
        response = self.session.post(f"{BASE_URL}/api/collab/session/create", json={
            "project_id": "test_project"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["success"] == True
        assert "session" in data
        print(f"✓ POST /api/collab/session/create - Created session")
    
    def test_get_ai_collaborators(self):
        """Test GET /api/collab/ai-collaborators - Get available AI collaborators"""
        response = self.session.get(f"{BASE_URL}/api/collab/ai-collaborators")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "collaborators" in data
        print(f"✓ GET /api/collab/ai-collaborators - Found {len(data['collaborators'])} AI collaborators")
    
    def test_get_collab_layouts(self):
        """Test GET /api/collab/layouts - Get available layouts"""
        response = self.session.get(f"{BASE_URL}/api/collab/layouts")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "layouts" in data
        assert "single" in data["layouts"]
        print(f"✓ GET /api/collab/layouts - Found {len(data['layouts'])} layouts")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
