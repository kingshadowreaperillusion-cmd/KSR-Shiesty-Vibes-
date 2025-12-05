# Replit Clone - Backend Integration Contracts

## Overview
This document outlines the API contracts, data models, and integration plan for transitioning from mock data to a fully functional backend.

## 1. Data Models

### User Model
```python
{
    "id": str,
    "username": str,
    "password_hash": str,  # bcrypt hashed
    "created_at": datetime,
    "updated_at": datetime
}
```

### Project Model
```python
{
    "id": str,
    "user_id": str,  # Foreign key to User
    "name": str,
    "language": str,  # javascript, python, html, java, cpp, go, rust, c
    "description": str,
    "files": List[File],  # Embedded documents
    "created_at": datetime,
    "updated_at": datetime,
    "share_token": str  # Optional, for sharing projects
}
```

### File Model (Embedded in Project)
```python
{
    "id": str,
    "name": str,
    "type": str,  # "file" or "folder"
    "content": str,  # For files only
    "children": List[File]  # For folders only
}
```

### AI Message Model
```python
{
    "id": str,
    "project_id": str,
    "user_id": str,
    "provider": str,  # openai, claude, gemini, meta, grok
    "messages": List[dict],  # [{"role": "user/assistant", "content": str}]
    "created_at": datetime
}
```

## 2. API Endpoints

### Authentication APIs
- **POST /api/auth/register** - Create new user account
  - Request: `{ username, password }`
  - Response: `{ user, token }`

- **POST /api/auth/login** - Login user
  - Request: `{ username, password }`
  - Response: `{ user, token }`

- **GET /api/auth/me** - Get current user (requires auth)
  - Response: `{ user }`

### Project APIs
- **GET /api/projects** - Get all user projects (requires auth)
  - Response: `{ projects: [...] }`

- **POST /api/projects** - Create new project (requires auth)
  - Request: `{ name, language, description }`
  - Response: `{ project }`

- **GET /api/projects/:id** - Get project by ID (requires auth)
  - Response: `{ project }`

- **PUT /api/projects/:id** - Update project (requires auth)
  - Request: `{ name?, description?, files? }`
  - Response: `{ project }`

- **DELETE /api/projects/:id** - Delete project (requires auth)
  - Response: `{ success: true }`

- **GET /api/projects/share/:token** - Get shared project (public)
  - Response: `{ project }`

- **POST /api/projects/:id/share** - Generate share link (requires auth)
  - Response: `{ share_token, share_url }`

### File APIs
- **POST /api/projects/:id/files** - Create file in project (requires auth)
  - Request: `{ name, type, content? }`
  - Response: `{ file }`

- **PUT /api/projects/:id/files/:fileId** - Update file (requires auth)
  - Request: `{ name?, content? }`
  - Response: `{ file }`

- **DELETE /api/projects/:id/files/:fileId** - Delete file (requires auth)
  - Response: `{ success: true }`

### Code Execution APIs
- **POST /api/execute** - Execute code (requires auth)
  - Request: `{ language, code, stdin? }`
  - Response: `{ output, error, exitCode, executionTime }`

### AI Assistant APIs
- **POST /api/ai/chat** - Chat with AI assistant (requires auth + API keys)
  - Request: `{ provider, messages, code?, language? }`
  - Response: `{ message, provider }`

- **POST /api/ai/explain** - Explain code (requires auth + API keys)
  - Request: `{ code, language }`
  - Response: `{ explanation }`

- **POST /api/ai/optimize** - Get optimization suggestions (requires auth + API keys)
  - Request: `{ code, language }`
  - Response: `{ suggestions }`

- **POST /api/ai/debug** - Debug code (requires auth + API keys)
  - Request: `{ code, language, error? }`
  - Response: `{ analysis, fixes }`

### Settings APIs
- **GET /api/settings** - Get user settings (requires auth)
  - Response: `{ settings }`

- **PUT /api/settings** - Update user settings (requires auth)
  - Request: `{ ai_providers: { openai: { apiKey }, claude: {...}, ... } }`
  - Response: `{ settings }`

## 3. Mocked Data in Frontend (mock.js)

### To Be Replaced:
1. **mockProjects** → Backend API: `GET /api/projects`
2. **mockExecutionResult** → Backend API: `POST /api/execute`
3. **mockAIResponse** → Backend API: `POST /api/ai/chat`
4. **Authentication** → JWT tokens from backend

### To Be Retained (Static):
- **mockLanguages** - Static language configurations
- **mockAIProviders** - Static AI provider list

## 4. Backend Implementation Plan

### Phase 1: Authentication & Projects
1. Implement User model with password hashing
2. JWT authentication middleware
3. Auth endpoints (register, login, me)
4. Project CRUD endpoints
5. Update frontend to use real auth tokens

### Phase 2: File Management
1. File CRUD operations within projects
2. File tree navigation
3. Update FileTree component to use real APIs

### Phase 3: Code Execution
1. Docker-based code execution service
2. Support for multiple languages
3. Stdin/stdout handling
4. Error handling and timeouts
5. Update Editor to use real execution

### Phase 4: AI Integration
1. Settings API for storing API keys (encrypted)
2. AI provider proxy endpoints
3. Integration with OpenAI, Claude, Gemini, Meta AI, Grok
4. Code explanation, optimization, debugging features
5. Update AIAssistant component

### Phase 5: Advanced Features
1. Project sharing with tokens
2. Realtime collaboration (WebSockets - optional)
3. Project templates
4. Build system for compiled languages
5. Live preview for web projects

## 5. Frontend Integration Changes

### Authentication Flow:
```javascript
// Before (mock.js)
localStorage.setItem('user', JSON.stringify(mockUser));

// After (real API)
const response = await axios.post('/api/auth/login', { username, password });
localStorage.setItem('token', response.data.token);
axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
```

### Project Loading:
```javascript
// Before (mock.js)
const projects = mockProjects;

// After (real API)
const response = await axios.get('/api/projects');
const projects = response.data.projects;
```

### Code Execution:
```javascript
// Before (mock.js)
const result = mockExecutionResult[language];

// After (real API)
const response = await axios.post('/api/execute', { language, code });
const result = response.data;
```

### AI Chat:
```javascript
// Before (mock.js)
const aiResponse = mockAIResponse;

// After (real API)
const response = await axios.post('/api/ai/chat', { 
  provider: selectedProvider, 
  messages 
});
const aiResponse = response.data.message;
```

## 6. Security Considerations

1. **JWT Tokens**: 
   - Store in httpOnly cookies or localStorage
   - Include in Authorization header for all requests
   - Implement token refresh mechanism

2. **API Keys**:
   - Store encrypted in database
   - Never expose in frontend
   - Proxy all AI requests through backend

3. **Code Execution**:
   - Run in isolated Docker containers
   - Set resource limits (CPU, memory, time)
   - Sanitize input/output

4. **File Operations**:
   - Validate file paths
   - Limit file sizes
   - Check ownership before operations

## 7. Environment Variables

### Backend (.env)
```
MONGO_URL=<existing>
DB_NAME=replit_clone
JWT_SECRET=<generate_random_secret>
JWT_EXPIRE=7d

# AI Provider Keys (optional - users can add their own)
OPENAI_API_KEY=
CLAUDE_API_KEY=
GEMINI_API_KEY=
META_API_KEY=
GROK_API_KEY=

# Code Execution
DOCKER_ENABLED=true
MAX_EXECUTION_TIME=30
MAX_MEMORY=512M
```

### Frontend (.env)
```
REACT_APP_BACKEND_URL=<existing>
```

## 8. Testing Strategy

1. **Unit Tests**: Test individual functions and models
2. **Integration Tests**: Test API endpoints
3. **E2E Tests**: Test complete user flows
4. **Code Execution Tests**: Test each language execution
5. **AI Integration Tests**: Test with mock AI responses

## 9. Success Metrics

- [ ] Users can register and login
- [ ] Projects are saved to MongoDB
- [ ] Code executes successfully for all languages
- [ ] Files can be created, edited, deleted
- [ ] AI assistant responds (with user API keys)
- [ ] Projects can be shared via links
- [ ] Live preview works for HTML projects
- [ ] Build system works for compiled languages
