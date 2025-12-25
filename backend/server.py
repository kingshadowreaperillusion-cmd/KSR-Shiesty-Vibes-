from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from datetime import datetime, timedelta
import uuid

from models import (
    User, UserCreate, UserLogin, UserResponse, Token,
    Project, ProjectCreate, ProjectUpdate,
    File, FileCreate, FileUpdate,
    CodeExecute, ExecutionResult,
    AIChatRequest, AIMessage, AISettings,
    GitHubPushRequest, GitHubPullRequest, GitHubSyncResponse
)
from auth import (
    get_password_hash, verify_password, create_access_token, get_current_user
)
from code_execution import code_executor
from github_service import create_github_service

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Collections
users_collection = db.users
projects_collection = db.projects
ai_settings_collection = db.ai_settings

# Create the main app
app = FastAPI(title="KSR Shiesty Vibes IDE API")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============= Authentication Endpoints =============

@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    """Register a new user"""
    # Check if username exists
    existing_user = await users_collection.find_one({"username": user_data.username})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Create new user
    user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password)
    )
    
    await users_collection.insert_one(user.dict())
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.id, "username": user.username}
    )
    
    user_response = UserResponse(
        id=user.id,
        username=user.username,
        created_at=user.created_at
    )
    
    return Token(access_token=access_token, user=user_response)


@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    """Login user"""
    user = await users_collection.find_one({"username": credentials.username})
    
    if not user or not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user['id'], "username": user['username']}
    )
    
    user_response = UserResponse(
        id=user['id'],
        username=user['username'],
        created_at=user['created_at']
    )
    
    return Token(access_token=access_token, user=user_response)


@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    user = await users_collection.find_one({"id": current_user['id']})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=user['id'],
        username=user['username'],
        created_at=user['created_at']
    )


# ============= Project Endpoints =============

@api_router.get("/projects")
async def get_projects(current_user: dict = Depends(get_current_user)):
    """Get all projects for current user"""
    # Optimized query with projection and limit
    projects_data = await projects_collection.find(
        {"user_id": current_user['id']},
        {"_id": 0}  # Exclude MongoDB _id field
    ).sort("updated_at", -1).limit(100).to_list(100)
    
    # Convert to Project models to handle serialization properly
    projects = []
    for project_data in projects_data:
        projects.append(Project(**project_data))
    
    return {"projects": projects}


@api_router.post("/projects", response_model=Project)
async def create_project(
    project_data: ProjectCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new project"""
    # Create default file based on language
    language_extensions = {
        'javascript': 'js',
        'typescript': 'ts',
        'python': 'py',
        'html': 'html',
        'java': 'java',
        'cpp': 'cpp',
        'c': 'c',
        'go': 'go',
        'rust': 'rs',
        'ruby': 'rb',
        'php': 'php',
        'swift': 'swift',
        'kotlin': 'kt',
        'r': 'r',
        'bash': 'sh',
        'sql': 'sql',
        'postgresql': 'sql'
    }
    
    ext = language_extensions.get(project_data.language, 'txt')
    default_file = File(
        name=f"main.{ext}",
        type="file",
        content="// Start coding here...\n"
    )
    
    project = Project(
        user_id=current_user['id'],
        name=project_data.name,
        language=project_data.language,
        description=project_data.description,
        files=[default_file]
    )
    
    await projects_collection.insert_one(project.dict())
    
    return project


@api_router.get("/projects/{project_id}", response_model=Project)
async def get_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific project"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return Project(**project)


@api_router.put("/projects/{project_id}", response_model=Project)
async def update_project(
    project_id: str,
    project_update: ProjectUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a project"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_update.dict(exclude_unset=True)
    update_data['updated_at'] = datetime.utcnow()
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": update_data}
    )
    
    updated_project = await projects_collection.find_one({"id": project_id})
    return Project(**updated_project)


@api_router.delete("/projects/{project_id}")
async def delete_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a project"""
    result = await projects_collection.delete_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return {"success": True}


@api_router.post("/projects/{project_id}/share")
async def share_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Generate share link for project"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    share_token = str(uuid.uuid4())
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"share_token": share_token}}
    )
    
    share_url = f"/share/{share_token}"
    
    return {"share_token": share_token, "share_url": share_url}


@api_router.get("/projects/share/{token}")
async def get_shared_project(token: str):
    """Get a shared project (public)"""
    project = await projects_collection.find_one({"share_token": token})
    
    if not project:
        raise HTTPException(status_code=404, detail="Shared project not found")
    
    return Project(**project)


# ============= File Management Endpoints =============

@api_router.post("/projects/{project_id}/files")
async def create_file(
    project_id: str,
    file_data: FileCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new file in project"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    new_file = File(**file_data.dict())
    
    await projects_collection.update_one(
        {"id": project_id},
        {
            "$push": {"files": new_file.dict()},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    return new_file


@api_router.put("/projects/{project_id}/files/{file_id}")
async def update_file(
    project_id: str,
    file_id: str,
    file_update: FileUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a file"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Update file in array
    update_data = file_update.dict(exclude_unset=True)
    
    await projects_collection.update_one(
        {"id": project_id, "files.id": file_id},
        {
            "$set": {
                f"files.$.{k}": v for k, v in update_data.items()
            }
        }
    )
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"updated_at": datetime.utcnow()}}
    )
    
    return {"success": True}


@api_router.delete("/projects/{project_id}/files/{file_id}")
async def delete_file(
    project_id: str,
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a file"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    await projects_collection.update_one(
        {"id": project_id},
        {
            "$pull": {"files": {"id": file_id}},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    return {"success": True}


# ============= Code Execution Endpoint =============

@api_router.post("/execute", response_model=ExecutionResult)
async def execute_code(
    execution: CodeExecute,
    current_user: dict = Depends(get_current_user)
):
    """Execute code"""
    logger.info(f"Executing {execution.language} code for user {current_user['id']}")
    
    output, error, exit_code, execution_time = await code_executor.execute(
        execution.language,
        execution.code,
        execution.stdin
    )
    
    return ExecutionResult(
        output=output,
        error=error,
        exitCode=exit_code,
        executionTime=execution_time
    )


# ============= AI Assistant Endpoints =============

@api_router.post("/ai/chat")
async def ai_chat(
    request: AIChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """Chat with AI assistant (requires API keys in settings)"""
    # Get user's AI settings
    settings = await ai_settings_collection.find_one({"user_id": current_user['id']})
    
    if not settings or request.provider not in settings.get('providers', {}):
        raise HTTPException(
            status_code=400,
            detail=f"API key for {request.provider} not configured. Please add it in Settings."
        )
    
    # Here you would integrate with actual AI providers
    # For now, return a mock response
    return {
        "message": {
            "role": "assistant",
            "content": "This is a mock response. Real AI integration requires API keys configured in Settings. The backend is ready to proxy requests to: OpenAI, Claude, Gemini, Meta AI, and Grok."
        },
        "provider": request.provider
    }


@api_router.get("/settings")
async def get_settings(current_user: dict = Depends(get_current_user)):
    """Get user settings"""
    settings = await ai_settings_collection.find_one({"user_id": current_user['id']})
    
    if not settings:
        return {"providers": {}}
    
    # Don't expose full API keys, just show if they're configured
    masked_providers = {}
    for provider, config in settings.get('providers', {}).items():
        masked_providers[provider] = {
            "configured": bool(config.get('apiKey'))
        }
    
    return {"providers": masked_providers}


@api_router.put("/settings")
async def update_settings(
    settings_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update user settings (AI API keys)"""
    settings = AISettings(
        user_id=current_user['id'],
        providers=settings_data.get('ai_providers', {})
    )
    
    await ai_settings_collection.update_one(
        {"user_id": current_user['id']},
        {"$set": settings.dict()},
        upsert=True
    )
    
    return {"success": True}


# ============= Health Check =============

@api_router.get("/")
async def root():
    return {"message": "KSR Shiesty Vibes IDE API", "status": "running"}


@api_router.get("/health")
async def health():
    return {"status": "healthy"}


# Include the router in the main app
app.include_router(api_router)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
