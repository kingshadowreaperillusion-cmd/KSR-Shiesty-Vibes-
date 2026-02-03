"""
Test Pro Agent v2 API endpoints and Project/File creation
Tests the autonomous agent workflow for KSR Shiesty Vibes IDE
"""

import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestProAgentV2:
    """Test the Pro Agent v2 autonomous agent endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixtures - login and get auth token"""
        # Login to get auth token
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "kingshadowreaper", "password": "KSR2024!"}
        )
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        self.token = login_response.json().get("token")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        self.user_id = login_response.json().get("user", {}).get("id")
        
    def test_agent_v2_chat_discovery_phase(self):
        """Test Pro Agent v2 chat endpoint - discovery phase with build request"""
        response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Build me a simple todo app with React",
                "session_id": None,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert response.status_code == 200, f"Agent v2 chat failed: {response.text}"
        data = response.json()
        
        # Verify response structure
        assert data.get("success") == True
        assert "session_id" in data
        assert "phase" in data
        assert "message" in data
        
        # Should be in clarification phase after discovery
        assert data.get("phase") in ["discovery", "clarification"], f"Unexpected phase: {data.get('phase')}"
        
        # Should have intent analysis
        if data.get("intent_analysis"):
            assert "project_type" in data["intent_analysis"] or "summary" in data["intent_analysis"]
        
        print(f"✅ Agent v2 chat - Discovery phase passed")
        print(f"   Session ID: {data.get('session_id')}")
        print(f"   Phase: {data.get('phase')}")
        return data.get("session_id")
    
    def test_agent_v2_chat_clarification_phase(self):
        """Test Pro Agent v2 chat endpoint - clarification phase with answers"""
        # First, start a session
        start_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Build me a task manager app",
                "session_id": None,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert start_response.status_code == 200
        session_id = start_response.json().get("session_id")
        
        # Answer a clarification question
        answer_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Web Application (Frontend + Backend)",
                "session_id": session_id,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert answer_response.status_code == 200, f"Clarification answer failed: {answer_response.text}"
        data = answer_response.json()
        
        assert data.get("success") == True
        assert data.get("session_id") == session_id
        
        print(f"✅ Agent v2 chat - Clarification phase passed")
        print(f"   Phase: {data.get('phase')}")
        
    def test_agent_v2_chat_skip_questions(self):
        """Test Pro Agent v2 - skip remaining questions"""
        # Start a session
        start_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Build me a calculator app",
                "session_id": None,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert start_response.status_code == 200
        session_id = start_response.json().get("session_id")
        
        # Skip remaining questions
        skip_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "skip remaining questions, let the agent decide",
                "session_id": session_id,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert skip_response.status_code == 200, f"Skip questions failed: {skip_response.text}"
        data = skip_response.json()
        
        # Should move to architecture phase
        assert data.get("phase") in ["architecture", "planning", "confirmation"], f"Unexpected phase after skip: {data.get('phase')}"
        
        print(f"✅ Agent v2 chat - Skip questions passed")
        print(f"   Phase after skip: {data.get('phase')}")
        
    def test_agent_v2_session_status(self):
        """Test getting agent session status"""
        # Start a session
        start_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Build me a notes app",
                "session_id": None,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert start_response.status_code == 200
        session_id = start_response.json().get("session_id")
        
        # Get session status
        status_response = requests.get(
            f"{BASE_URL}/api/ai/agent/v2/session/{session_id}",
            headers=self.headers
        )
        
        assert status_response.status_code == 200, f"Get session status failed: {status_response.text}"
        data = status_response.json()
        
        assert data.get("success") == True
        assert data.get("session_id") == session_id
        assert "phase" in data
        
        print(f"✅ Agent v2 session status passed")
        print(f"   Session: {session_id}")
        print(f"   Phase: {data.get('phase')}")
        
    def test_agent_v2_reset_session(self):
        """Test resetting an agent session"""
        # Start a session
        start_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Build me a weather app",
                "session_id": None,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert start_response.status_code == 200
        session_id = start_response.json().get("session_id")
        
        # Reset session
        reset_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/reset",
            headers=self.headers,
            json={"session_id": session_id}
        )
        
        assert reset_response.status_code == 200, f"Reset session failed: {reset_response.text}"
        data = reset_response.json()
        
        assert data.get("success") == True
        
        print(f"✅ Agent v2 reset session passed")
        
    def test_agent_v2_llm_providers(self):
        """Test getting available LLM providers"""
        response = requests.get(
            f"{BASE_URL}/api/ai/agent/v2/llm-providers",
            headers=self.headers
        )
        
        assert response.status_code == 200, f"Get LLM providers failed: {response.text}"
        data = response.json()
        
        assert data.get("success") == True
        assert "providers" in data
        
        # Should have at least GPT provider
        providers = data.get("providers", {})
        assert len(providers) > 0, "No LLM providers returned"
        
        print(f"✅ Agent v2 LLM providers passed")
        print(f"   Providers: {list(providers.keys())}")


class TestProjectCreation:
    """Test project creation API endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixtures - login and get auth token"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "kingshadowreaper", "password": "KSR2024!"}
        )
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        self.token = login_response.json().get("token")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        self.created_project_ids = []
        
    def teardown_method(self, method):
        """Cleanup created test projects"""
        for project_id in self.created_project_ids:
            try:
                requests.delete(
                    f"{BASE_URL}/api/projects/{project_id}",
                    headers=self.headers
                )
            except:
                pass
    
    def test_create_project(self):
        """Test creating a new project"""
        response = requests.post(
            f"{BASE_URL}/api/projects",
            headers=self.headers,
            json={
                "name": "TEST_Agent_Created_Project",
                "language": "javascript",
                "description": "Test project created by agent"
            }
        )
        
        assert response.status_code == 200, f"Create project failed: {response.text}"
        data = response.json()
        
        assert "id" in data
        assert data.get("name") == "TEST_Agent_Created_Project"
        assert data.get("language") == "javascript"
        
        self.created_project_ids.append(data.get("id"))
        
        print(f"✅ Create project passed")
        print(f"   Project ID: {data.get('id')}")
        print(f"   Name: {data.get('name')}")
        
        return data.get("id")
    
    def test_get_project(self):
        """Test getting a project by ID"""
        # First create a project
        create_response = requests.post(
            f"{BASE_URL}/api/projects",
            headers=self.headers,
            json={
                "name": "TEST_Get_Project",
                "language": "python",
                "description": "Test get project"
            }
        )
        
        assert create_response.status_code == 200
        project_id = create_response.json().get("id")
        self.created_project_ids.append(project_id)
        
        # Get the project
        get_response = requests.get(
            f"{BASE_URL}/api/projects/{project_id}",
            headers=self.headers
        )
        
        assert get_response.status_code == 200, f"Get project failed: {get_response.text}"
        data = get_response.json()
        
        assert data.get("id") == project_id
        assert data.get("name") == "TEST_Get_Project"
        
        print(f"✅ Get project passed")
        
    def test_list_projects(self):
        """Test listing all projects"""
        response = requests.get(
            f"{BASE_URL}/api/projects",
            headers=self.headers
        )
        
        assert response.status_code == 200, f"List projects failed: {response.text}"
        data = response.json()
        
        assert isinstance(data, list)
        
        print(f"✅ List projects passed")
        print(f"   Total projects: {len(data)}")


class TestFileCreation:
    """Test file creation API endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixtures - login and create a test project"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "kingshadowreaper", "password": "KSR2024!"}
        )
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        self.token = login_response.json().get("token")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        # Create a test project
        project_response = requests.post(
            f"{BASE_URL}/api/projects",
            headers=self.headers,
            json={
                "name": "TEST_File_Creation_Project",
                "language": "javascript",
                "description": "Test project for file creation"
            }
        )
        assert project_response.status_code == 200
        self.project_id = project_response.json().get("id")
        self.created_file_ids = []
        
    def teardown_method(self, method):
        """Cleanup test project"""
        try:
            requests.delete(
                f"{BASE_URL}/api/projects/{self.project_id}",
                headers=self.headers
            )
        except:
            pass
    
    def test_create_file(self):
        """Test creating a file in a project"""
        response = requests.post(
            f"{BASE_URL}/api/projects/{self.project_id}/files",
            headers=self.headers,
            json={
                "name": "test_file.js",
                "content": "// Test file content\nconsole.log('Hello from test file');"
            }
        )
        
        assert response.status_code == 200, f"Create file failed: {response.text}"
        data = response.json()
        
        assert "id" in data
        assert data.get("name") == "test_file.js"
        
        self.created_file_ids.append(data.get("id"))
        
        print(f"✅ Create file passed")
        print(f"   File ID: {data.get('id')}")
        print(f"   Name: {data.get('name')}")
        
        return data.get("id")
    
    def test_create_file_with_code_content(self):
        """Test creating a file with actual code content (tests XSS bypass)"""
        code_content = '''
import React from 'react';

function App() {
    const [count, setCount] = React.useState(0);
    
    return (
        <div className="app">
            <h1>Counter: {count}</h1>
            <button onClick={() => setCount(count + 1)}>
                Increment
            </button>
        </div>
    );
}

export default App;
'''
        
        response = requests.post(
            f"{BASE_URL}/api/projects/{self.project_id}/files",
            headers=self.headers,
            json={
                "name": "App.jsx",
                "content": code_content
            }
        )
        
        assert response.status_code == 200, f"Create file with code failed: {response.text}"
        data = response.json()
        
        assert "id" in data
        assert data.get("name") == "App.jsx"
        
        print(f"✅ Create file with code content passed (XSS bypass working)")
        
    def test_update_file(self):
        """Test updating a file's content"""
        # First create a file
        create_response = requests.post(
            f"{BASE_URL}/api/projects/{self.project_id}/files",
            headers=self.headers,
            json={
                "name": "update_test.js",
                "content": "// Original content"
            }
        )
        
        assert create_response.status_code == 200
        file_id = create_response.json().get("id")
        
        # Update the file
        update_response = requests.put(
            f"{BASE_URL}/api/projects/{self.project_id}/files/{file_id}",
            headers=self.headers,
            json={
                "content": "// Updated content\nconsole.log('Updated!');"
            }
        )
        
        assert update_response.status_code == 200, f"Update file failed: {update_response.text}"
        data = update_response.json()
        
        assert "Updated content" in data.get("content", "")
        
        print(f"✅ Update file passed")
        
    def test_delete_file(self):
        """Test deleting a file"""
        # First create a file
        create_response = requests.post(
            f"{BASE_URL}/api/projects/{self.project_id}/files",
            headers=self.headers,
            json={
                "name": "delete_test.js",
                "content": "// To be deleted"
            }
        )
        
        assert create_response.status_code == 200
        file_id = create_response.json().get("id")
        
        # Delete the file
        delete_response = requests.delete(
            f"{BASE_URL}/api/projects/{self.project_id}/files/{file_id}",
            headers=self.headers
        )
        
        assert delete_response.status_code == 200, f"Delete file failed: {delete_response.text}"
        
        print(f"✅ Delete file passed")


class TestAgentWorkflowIntegration:
    """Test the full agent workflow - from build request to project creation"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixtures"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "kingshadowreaper", "password": "KSR2024!"}
        )
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        self.token = login_response.json().get("token")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        self.created_project_ids = []
        
    def teardown_method(self, method):
        """Cleanup created test projects"""
        for project_id in self.created_project_ids:
            try:
                requests.delete(
                    f"{BASE_URL}/api/projects/{project_id}",
                    headers=self.headers
                )
            except:
                pass
    
    def test_full_agent_workflow_to_architecture(self):
        """Test agent workflow from discovery to architecture phase"""
        # Step 1: Start with build request
        start_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "Build me a simple counter app with HTML and JavaScript",
                "session_id": None,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert start_response.status_code == 200
        session_id = start_response.json().get("session_id")
        print(f"Step 1: Started session {session_id}")
        
        # Step 2: Skip questions to get to architecture
        skip_response = requests.post(
            f"{BASE_URL}/api/ai/agent/v2/chat",
            headers=self.headers,
            json={
                "message": "skip remaining questions, let the agent decide",
                "session_id": session_id,
                "current_code": None,
                "project_id": None
            }
        )
        
        assert skip_response.status_code == 200
        data = skip_response.json()
        print(f"Step 2: Skipped to phase {data.get('phase')}")
        
        # Should have system design or be in planning/confirmation
        if data.get("system_design"):
            print(f"   Architecture: {data.get('system_design', {}).get('project_name')}")
            print(f"   Files planned: {len(data.get('system_design', {}).get('file_structure', []))}")
        
        # Verify we progressed past clarification
        assert data.get("phase") in ["architecture", "planning", "confirmation", "execution"], \
            f"Did not progress to architecture phase: {data.get('phase')}"
        
        print(f"✅ Full agent workflow to architecture passed")
        
    def test_agent_creates_project_and_files(self):
        """Test that agent workflow can create project and files"""
        # This tests the integration between agent and project/file APIs
        
        # Create a project via API (simulating what agent would do)
        project_response = requests.post(
            f"{BASE_URL}/api/projects",
            headers=self.headers,
            json={
                "name": "TEST_Agent_Integration_Project",
                "language": "javascript",
                "description": "Created by agent integration test"
            }
        )
        
        assert project_response.status_code == 200
        project_id = project_response.json().get("id")
        self.created_project_ids.append(project_id)
        print(f"Created project: {project_id}")
        
        # Create files in the project (simulating agent file creation)
        files_to_create = [
            {"name": "index.html", "content": "<!DOCTYPE html><html><body><h1>Test</h1></body></html>"},
            {"name": "app.js", "content": "console.log('Hello from agent');"},
            {"name": "styles.css", "content": "body { background: #000; }"}
        ]
        
        created_files = []
        for file_data in files_to_create:
            file_response = requests.post(
                f"{BASE_URL}/api/projects/{project_id}/files",
                headers=self.headers,
                json=file_data
            )
            assert file_response.status_code == 200, f"Failed to create {file_data['name']}: {file_response.text}"
            created_files.append(file_response.json())
            print(f"   Created file: {file_data['name']}")
        
        # Verify project has all files
        get_project_response = requests.get(
            f"{BASE_URL}/api/projects/{project_id}",
            headers=self.headers
        )
        
        assert get_project_response.status_code == 200
        project_data = get_project_response.json()
        
        # Should have the files we created plus any default file
        assert len(project_data.get("files", [])) >= len(files_to_create)
        
        print(f"✅ Agent creates project and files integration passed")
        print(f"   Project: {project_data.get('name')}")
        print(f"   Total files: {len(project_data.get('files', []))}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
