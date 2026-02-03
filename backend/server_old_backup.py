from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from datetime import datetime, timedelta
import uuid
import asyncio
import httpx

from models import (
    User, UserCreate, UserLogin, UserResponse, Token,
    Project, ProjectCreate, ProjectUpdate,
    File, FileCreate, FileUpdate,
    CodeExecute, ExecutionResult,
    AIChatRequest, AIMessage, AISettings, AITeamChatRequest,
    GitHubPushRequest, GitHubPullRequest, GitHubSyncResponse
)
from auth import (
    get_password_hash, verify_password, create_access_token, get_current_user
)
from code_execution import code_executor
from github_service import create_github_service
from ai_service import get_ai_response, get_ai_personalities
from security_service import security_service
from security_middleware import SecurityMiddleware
from chat_service import ChatService, file_scanner
from advanced_auth import AdvancedAuthService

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

# Initialize Chat Service
chat_service = ChatService(db)

# Initialize Advanced Auth Service
auth_service = AdvancedAuthService(db)

# Create the main app
app = FastAPI(title="KSR Shiesty Vibes IDE API")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# Add Security Middleware (before CORS)
app.add_middleware(SecurityMiddleware)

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

# Whitelist mode - set to True to require invite codes
WHITELIST_ENABLED = True


# ============= Authentication Endpoints =============

@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate, request: Request):
    """Register a new user (requires invite code if whitelist enabled)"""
    invite_code = user_data.dict().get("invite_code") if hasattr(user_data, "invite_code") else None
    
    # Check whitelist
    if WHITELIST_ENABLED:
        if not invite_code:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Registration requires an invite code. This is a whitelist-only platform."
            )
        
        valid, message = await auth_service.validate_invite_code(invite_code)
        if not valid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=message
            )
    
    # Check if username exists
    existing_user = await users_collection.find_one({"username": user_data.username})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email exists (if provided)
    email = user_data.dict().get("email") if hasattr(user_data, "email") else None
    if email:
        existing_email = await users_collection.find_one({"email": email})
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Create new user
    user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password)
    )
    
    user_dict = user.dict()
    if email:
        user_dict["email"] = email
        user_dict["email_verified"] = False
    
    await users_collection.insert_one(user_dict)
    
    # Mark invite code as used
    if invite_code:
        await auth_service.use_invite_code(invite_code, user.id)
    
    # Send verification email if email provided
    if email:
        await auth_service.send_verification_email(user.id, user.username, email)
    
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
async def login(credentials: UserLogin, request: Request):
    """Login user"""
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    
    user = await users_collection.find_one({"username": credentials.username})
    
    if not user or not verify_password(credentials.password, user['password_hash']):
        # Record failed auth attempt
        security_service.record_auth_attempt(False, client_ip, credentials.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Record successful auth
    security_service.record_auth_attempt(True, client_ip, credentials.username)
    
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


# ============= Advanced Auth Endpoints =============

@api_router.post("/auth/verify-email")
async def verify_email(data: dict):
    """Verify email with token"""
    token = data.get("token")
    if not token:
        raise HTTPException(status_code=400, detail="Token required")
    
    success, message = await auth_service.verify_email(token)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@api_router.post("/auth/forgot-password")
async def forgot_password(data: dict):
    """Request password reset email"""
    email = data.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    result = await auth_service.send_password_reset_email(email)
    return result


@api_router.post("/auth/reset-password")
async def reset_password(data: dict):
    """Reset password with token"""
    token = data.get("token")
    new_password = data.get("new_password")
    
    if not token or not new_password:
        raise HTTPException(status_code=400, detail="Token and new password required")
    
    if len(new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    new_hash = get_password_hash(new_password)
    success, message = await auth_service.reset_password(token, new_hash)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@api_router.post("/auth/resend-verification")
async def resend_verification(current_user: dict = Depends(get_current_user)):
    """Resend email verification"""
    user = await users_collection.find_one({"id": current_user['id']}, {"_id": 0})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.get("email"):
        raise HTTPException(status_code=400, detail="No email associated with account")
    
    if user.get("email_verified"):
        return {"success": True, "message": "Email already verified"}
    
    result = await auth_service.send_verification_email(user['id'], user['username'], user['email'])
    return result


# ============= PIN Authentication =============

@api_router.post("/auth/pin/setup")
async def setup_pin(data: dict, current_user: dict = Depends(get_current_user)):
    """Set up PIN for account"""
    pin = data.get("pin")
    
    if not pin or len(pin) < 4 or len(pin) > 8:
        raise HTTPException(status_code=400, detail="PIN must be 4-8 digits")
    
    if not pin.isdigit():
        raise HTTPException(status_code=400, detail="PIN must contain only numbers")
    
    result = await auth_service.setup_pin(current_user['id'], pin)
    return result


@api_router.post("/auth/pin/verify")
async def verify_pin(data: dict, current_user: dict = Depends(get_current_user)):
    """Verify PIN for sensitive operations"""
    pin = data.get("pin")
    
    if not pin:
        raise HTTPException(status_code=400, detail="PIN required")
    
    success, message = await auth_service.verify_pin(current_user['id'], pin)
    
    if not success:
        raise HTTPException(status_code=401, detail=message)
    
    return {"success": True, "message": message}


# ============= WebAuthn/Passkeys =============

@api_router.post("/auth/passkey/register")
async def register_passkey(data: dict, current_user: dict = Depends(get_current_user)):
    """Register a new passkey/WebAuthn credential"""
    credential_data = {
        "credential_id": data.get("credential_id"),
        "public_key": data.get("public_key"),
        "device_name": data.get("device_name", "Unknown Device")
    }
    
    if not credential_data["credential_id"] or not credential_data["public_key"]:
        raise HTTPException(status_code=400, detail="Credential ID and public key required")
    
    result = await auth_service.register_webauthn_credential(current_user['id'], credential_data)
    return result


@api_router.get("/auth/passkey/credentials")
async def get_passkeys(current_user: dict = Depends(get_current_user)):
    """Get all registered passkeys for user"""
    credentials = await auth_service.get_user_credentials(current_user['id'])
    return {"success": True, "credentials": credentials}


@api_router.delete("/auth/passkey/{credential_id}")
async def delete_passkey(credential_id: str, current_user: dict = Depends(get_current_user)):
    """Delete a passkey"""
    success = await auth_service.delete_credential(current_user['id'], credential_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Credential not found")
    
    return {"success": True, "message": "Passkey deleted"}


# ============= Invite System (Admin) =============

@api_router.post("/auth/invite/generate")
async def generate_invite_code(data: dict, current_user: dict = Depends(get_current_user)):
    """Generate an invite code (admin only for now - can add role check later)"""
    max_uses = data.get("max_uses", 1)
    expires_days = data.get("expires_days", 30)
    
    result = await auth_service.generate_invite_code(current_user['id'], max_uses, expires_days)
    return {"success": True, "invite": result}


@api_router.post("/auth/invite/send-email")
async def send_email_invite(data: dict, current_user: dict = Depends(get_current_user)):
    """Send an email invitation"""
    email = data.get("email")
    
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    # Get current user's username
    user = await users_collection.find_one({"id": current_user['id']}, {"_id": 0})
    
    result = await auth_service.send_email_invite(email, user['username'], current_user['id'])
    
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Failed to send invite"))
    
    return result


@api_router.post("/auth/invite/validate")
async def validate_invite(data: dict):
    """Validate an invite code or email invite token"""
    invite_code = data.get("invite_code")
    email_token = data.get("email_token")
    
    if invite_code:
        valid, message = await auth_service.validate_invite_code(invite_code)
        return {"valid": valid, "message": message, "type": "invite_code"}
    
    if email_token:
        valid, message, email = await auth_service.validate_email_invite(email_token)
        return {"valid": valid, "message": message, "type": "email_invite", "email": email}
    
    raise HTTPException(status_code=400, detail="Invite code or email token required")


@api_router.get("/auth/invite/list")
async def list_invites(current_user: dict = Depends(get_current_user)):
    """List all invite codes (admin view)"""
    invites = await auth_service.get_all_invites(current_user['id'])
    return {"success": True, "invites": invites}


@api_router.post("/auth/invite/deactivate")
async def deactivate_invite(data: dict, current_user: dict = Depends(get_current_user)):
    """Deactivate an invite code"""
    code = data.get("code")
    
    if not code:
        raise HTTPException(status_code=400, detail="Invite code required")
    
    success = await auth_service.deactivate_invite(code)
    
    if not success:
        raise HTTPException(status_code=404, detail="Invite code not found")
    
    return {"success": True, "message": "Invite deactivated"}


@api_router.get("/auth/whitelist/status")
async def get_whitelist_status(current_user: dict = Depends(get_current_user)):
    """Get whitelist status and statistics"""
    stats = await auth_service.get_whitelist_status()
    return {"success": True, **stats}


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


# ============= GitHub Sync Endpoints =============

@api_router.post("/github/push", response_model=GitHubSyncResponse)
async def push_to_github(
    request: GitHubPushRequest,
    current_user: dict = Depends(get_current_user)
):
    """Push project files to GitHub repository"""
    # Get the project
    project = await projects_collection.find_one({
        "id": request.project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Create GitHub service with user's token
    github = create_github_service(request.token)
    
    # Prepare files
    files = [
        {"name": f.get('name', 'untitled'), "content": f.get('content', '')}
        for f in project.get('files', [])
    ]
    
    # Push to GitHub
    result = await github.push_project(
        repo_url=request.repo_url,
        project_name=project.get('name', 'Untitled Project'),
        project_description=project.get('description', ''),
        project_language=project.get('language', 'javascript'),
        files=files,
        commit_message=request.commit_message
    )
    
    logger.info(f"GitHub push for project {request.project_id}: {result.get('success')}")
    
    return GitHubSyncResponse(
        success=result.get('success', False),
        message=result.get('message', 'Unknown error'),
        commit_sha=result.get('commit_sha'),
        synced_files=result.get('synced_files', [])
    )


@api_router.post("/github/pull")
async def pull_from_github(
    request: GitHubPullRequest,
    current_user: dict = Depends(get_current_user)
):
    """Pull files from GitHub repository to update project"""
    # Get the project
    project = await projects_collection.find_one({
        "id": request.project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Create GitHub service
    github = create_github_service(request.token)
    
    # Pull from GitHub
    result = await github.pull_project(request.repo_url)
    
    if result.get('success') and result.get('files'):
        # Convert pulled files to project file format
        new_files = []
        for f in result['files']:
            new_files.append(File(
                name=f.get('name', 'untitled'),
                type=f.get('type', 'file'),
                content=f.get('content', '')
            ).dict())
        
        # Update project with new files
        await projects_collection.update_one(
            {"id": request.project_id},
            {
                "$set": {
                    "files": new_files,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        logger.info(f"GitHub pull for project {request.project_id}: {len(new_files)} files")
    
    return {
        "success": result.get('success', False),
        "message": result.get('message', 'Unknown error'),
        "files_count": len(result.get('files', []))
    }


@api_router.post("/github/verify")
async def verify_github_token(
    token_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Verify a GitHub personal access token"""
    token = token_data.get('token', '')
    
    if not token:
        return {"valid": False, "message": "No token provided"}
    
    github = create_github_service(token)
    is_valid = await github.verify_token()
    
    return {
        "valid": is_valid,
        "message": "Token is valid" if is_valid else "Invalid token or insufficient permissions"
    }


# ============= AI Team Endpoints =============

@api_router.get("/ai/personalities")
async def get_personalities():
    """Get all AI team personalities"""
    personalities = get_ai_personalities()
    return {
        "success": True,
        "personalities": {
            key: {
                "name": p["name"],
                "icon": p["icon"],
                "role": p["role"]
            }
            for key, p in personalities.items()
        }
    }


@api_router.post("/ai/chat")
async def ai_chat(
    request: AITeamChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Send a message to an AI team member
    
    Phase 3 & 4 Enhanced:
    - Smart routing with 'auto' ai_type
    - Model pool management with fallbacks
    - Context memory for conversation continuity
    - User preference integration
    - Analytics tracking
    
    Request body:
    - ai_type: 'dooski' | 'drewski' | 'king' | 'emperor' | 'auto' (smart routing)
    - message: The user's request
    - code_context: Optional current code
    - language: Programming language (default: javascript)
    - session_id: Optional session ID for conversation continuity
    """
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    session_id = request.session_id or f"{current_user['id']}_{request.ai_type}"
    
    response = await get_ai_response(
        ai_type=request.ai_type,
        user_message=request.message,
        code_context=request.code_context,
        language=request.language,
        session_id=session_id,
        user_id=current_user['id']  # Phase 4: Pass user_id for analytics
    )
    
    if "error" in response and not response.get("success"):
        raise HTTPException(status_code=500, detail=response["error"])
    
    # Log AI usage with Phase 4 details
    logger.info(
        f"AI chat: user={current_user['id']}, ai={response.get('ai')}, "
        f"task={response.get('task_type', 'unknown')}, "
        f"complexity={response.get('complexity', 0)}, "
        f"tokens={response.get('tokens_used', 0)}"
    )
    
    return response


# ============= Enhanced File Management Endpoints =============

@api_router.post("/projects/{project_id}/files/create")
async def create_file_enhanced(
    project_id: str,
    file_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new file in a project with enhanced response"""
    # Get the project
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Create new file
    new_file = {
        "id": str(uuid.uuid4()),
        "name": file_data.get('name', 'untitled.js'),
        "type": file_data.get('type', 'file'),
        "content": file_data.get('content', ''),
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    # Add to project files
    files = project.get('files', [])
    files.append(new_file)
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"files": files, "updated_at": datetime.utcnow()}}
    )
    
    return {"success": True, "file": new_file}


@api_router.put("/projects/{project_id}/files/{file_id}/rename")
async def rename_file(
    project_id: str,
    file_id: str,
    rename_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Rename a file in a project"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    new_name = rename_data.get('name')
    if not new_name:
        raise HTTPException(status_code=400, detail="New name is required")
    
    files = project.get('files', [])
    file_found = False
    
    for f in files:
        if f.get('id') == file_id:
            f['name'] = new_name
            f['updated_at'] = datetime.utcnow().isoformat()
            file_found = True
            break
    
    if not file_found:
        raise HTTPException(status_code=404, detail="File not found")
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"files": files, "updated_at": datetime.utcnow()}}
    )
    
    return {"success": True, "message": f"File renamed to {new_name}"}


@api_router.delete("/projects/{project_id}/files/{file_id}/remove")
async def delete_file_enhanced(
    project_id: str,
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a file from a project with validation"""
    project = await projects_collection.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    files = project.get('files', [])
    original_count = len(files)
    files = [f for f in files if f.get('id') != file_id]
    
    if len(files) == original_count:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Ensure at least one file exists
    if len(files) == 0:
        raise HTTPException(status_code=400, detail="Cannot delete the last file in a project")
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"files": files, "updated_at": datetime.utcnow()}}
    )
    
    return {"success": True, "message": "File deleted"}


# ============= Project Templates =============

PROJECT_TEMPLATES = {
    "javascript": {
        "name": "JavaScript Starter",
        "files": [
            {"name": "main.js", "type": "file", "content": "// Welcome to KSR Shiesty Vibes IDE!\n// Start coding here\n\nconsole.log('Hello, World!');\n"},
            {"name": "utils.js", "type": "file", "content": "// Utility functions\n\nfunction add(a, b) {\n  return a + b;\n}\n\nmodule.exports = { add };\n"}
        ]
    },
    "python": {
        "name": "Python Starter",
        "files": [
            {"name": "main.py", "type": "file", "content": "# Welcome to KSR Shiesty Vibes IDE!\n# Start coding here\n\ndef main():\n    print('Hello, World!')\n\nif __name__ == '__main__':\n    main()\n"},
            {"name": "utils.py", "type": "file", "content": "# Utility functions\n\ndef add(a, b):\n    return a + b\n"}
        ]
    },
    "html": {
        "name": "HTML/CSS/JS Starter",
        "files": [
            {"name": "index.html", "type": "file", "content": "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n    <meta charset=\"UTF-8\">\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n    <title>KSR Shiesty Vibes</title>\n    <link rel=\"stylesheet\" href=\"styles.css\">\n</head>\n<body>\n    <div class=\"container\">\n        <h1>🔥 KSR Shiesty Vibes IDE</h1>\n        <p>Welcome to your project!</p>\n    </div>\n    <script src=\"script.js\"></script>\n</body>\n</html>"},
            {"name": "styles.css", "type": "file", "content": "* {\n    margin: 0;\n    padding: 0;\n    box-sizing: border-box;\n}\n\nbody {\n    font-family: Arial, sans-serif;\n    background: linear-gradient(135deg, #1a1a2e, #16213e);\n    min-height: 100vh;\n    display: flex;\n    align-items: center;\n    justify-content: center;\n    color: white;\n}\n\n.container {\n    text-align: center;\n    padding: 2rem;\n}\n\nh1 {\n    font-size: 2.5rem;\n    margin-bottom: 1rem;\n}\n"},
            {"name": "script.js", "type": "file", "content": "// JavaScript for your project\n\ndocument.addEventListener('DOMContentLoaded', () => {\n    console.log('KSR Shiesty Vibes loaded!');\n});\n"}
        ]
    },
    "react": {
        "name": "React Starter",
        "files": [
            {"name": "App.jsx", "type": "file", "content": "import React, { useState } from 'react';\n\nfunction App() {\n  const [count, setCount] = useState(0);\n\n  return (\n    <div className=\"app\">\n      <h1>🔥 KSR Shiesty Vibes</h1>\n      <p>Count: {count}</p>\n      <button onClick={() => setCount(count + 1)}>\n        Increment\n      </button>\n    </div>\n  );\n}\n\nexport default App;\n"},
            {"name": "index.js", "type": "file", "content": "import React from 'react';\nimport ReactDOM from 'react-dom';\nimport App from './App';\n\nReactDOM.render(<App />, document.getElementById('root'));\n"}
        ]
    },
    "game": {
        "name": "Game Starter (Canvas)",
        "files": [
            {"name": "game.html", "type": "file", "content": "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n    <meta charset=\"UTF-8\">\n    <title>KSR Game</title>\n    <style>\n        body { margin: 0; background: #000; display: flex; justify-content: center; align-items: center; height: 100vh; }\n        canvas { border: 2px solid #333; }\n    </style>\n</head>\n<body>\n    <canvas id=\"game\" width=\"800\" height=\"600\"></canvas>\n    <script src=\"game.js\"></script>\n</body>\n</html>"},
            {"name": "game.js", "type": "file", "content": "// KSR Shiesty Vibes Game Engine\nconst canvas = document.getElementById('game');\nconst ctx = canvas.getContext('2d');\n\n// Game state\nlet player = { x: 400, y: 300, size: 20, speed: 5 };\nlet keys = {};\n\n// Input handling\ndocument.addEventListener('keydown', (e) => keys[e.key] = true);\ndocument.addEventListener('keyup', (e) => keys[e.key] = false);\n\n// Game loop\nfunction gameLoop() {\n    // Update\n    if (keys['ArrowUp'] || keys['w']) player.y -= player.speed;\n    if (keys['ArrowDown'] || keys['s']) player.y += player.speed;\n    if (keys['ArrowLeft'] || keys['a']) player.x -= player.speed;\n    if (keys['ArrowRight'] || keys['d']) player.x += player.speed;\n\n    // Render\n    ctx.fillStyle = '#1a1a2e';\n    ctx.fillRect(0, 0, canvas.width, canvas.height);\n    \n    ctx.fillStyle = '#ff6b6b';\n    ctx.fillRect(player.x - player.size/2, player.y - player.size/2, player.size, player.size);\n    \n    ctx.fillStyle = '#fff';\n    ctx.font = '20px Arial';\n    ctx.fillText('🔥 KSR Shiesty Vibes - Use WASD to move', 10, 30);\n\n    requestAnimationFrame(gameLoop);\n}\n\ngameLoop();\n"}
        ]
    }
}

@api_router.get("/templates")
async def get_templates():
    """Get available project templates"""
    return {
        "success": True,
        "templates": {
            key: {"name": t["name"], "file_count": len(t["files"])}
            for key, t in PROJECT_TEMPLATES.items()
        }
    }


@api_router.post("/projects/from-template")
async def create_project_from_template(
    request: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new project from a template"""
    template_id = request.get('template_id', 'javascript')
    project_name = request.get('name', 'New Project')
    description = request.get('description', '')
    
    template = PROJECT_TEMPLATES.get(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Create files with IDs
    files = []
    for f in template["files"]:
        files.append({
            "id": str(uuid.uuid4()),
            "name": f["name"],
            "type": f["type"],
            "content": f["content"],
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        })
    
    # Determine language from template
    language_map = {
        "javascript": "javascript",
        "python": "python", 
        "html": "html",
        "react": "javascript",
        "game": "html"
    }
    
    project = {
        "id": str(uuid.uuid4()),
        "user_id": current_user['id'],
        "name": project_name,
        "language": language_map.get(template_id, "javascript"),
        "description": description or f"Created from {template['name']} template",
        "files": files,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await projects_collection.insert_one(project)
    
    # Remove MongoDB _id
    project.pop('_id', None)
    
    return {"success": True, "project": project}


# ============= Health Check & Keep-Alive =============

# Store for external URLs to ping
KEEP_ALIVE_URLS = []
keep_alive_task = None

async def keep_alive_worker():
    """Background task to ping external URLs every 14 minutes"""
    while True:
        await asyncio.sleep(14 * 60)  # Wait 14 minutes
        if KEEP_ALIVE_URLS:
            async with httpx.AsyncClient() as client:
                for url in KEEP_ALIVE_URLS:
                    try:
                        response = await client.get(url, timeout=30)
                        logger.info(f"Keep-alive ping to {url}: {response.status_code}")
                    except Exception as e:
                        logger.error(f"Keep-alive ping failed for {url}: {e}")


@api_router.get("/")
async def root():
    return {"message": "KSR Shiesty Vibes IDE API", "status": "running"}


@api_router.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@api_router.get("/ping")
async def ping():
    """Simple ping endpoint for keep-alive checks"""
    return {"pong": True, "time": datetime.utcnow().isoformat()}


# ============= Security Endpoints =============

@api_router.get("/security/dashboard")
async def get_security_dashboard(current_user: dict = Depends(get_current_user)):
    """Get comprehensive security dashboard data"""
    return security_service.get_dashboard_data()


@api_router.get("/security/health")
async def get_security_health(current_user: dict = Depends(get_current_user)):
    """Get AI Guardian security health analysis"""
    return security_service.guardian.analyze_system_health()


@api_router.get("/security/metrics")
async def get_security_metrics(current_user: dict = Depends(get_current_user)):
    """Get real-time security metrics"""
    return security_service.metrics.to_dict()


@api_router.get("/security/alerts")
async def get_security_alerts(current_user: dict = Depends(get_current_user)):
    """Get active security alerts"""
    health = security_service.guardian.analyze_system_health()
    return {
        "alerts": health["alerts"],
        "health_score": health["health_score"],
        "status": health["status"]
    }


@api_router.get("/security/audit-log")
async def get_audit_log(
    limit: int = 100,
    severity: str = None,
    event_type: str = None,
    current_user: dict = Depends(get_current_user)
):
    """Get security audit log with optional filtering"""
    return {
        "logs": security_service.audit_logger.get_logs(limit, severity, event_type),
        "total_entries": len(security_service.audit_logger.logs)
    }


@api_router.get("/security/blocked-ips")
async def get_blocked_ips(current_user: dict = Depends(get_current_user)):
    """Get list of blocked IP addresses"""
    return {
        "blocked_ips": security_service.ip_blocker.get_blocked_list(),
        "total_blocked": len(security_service.ip_blocker.blocked_ips)
    }


@api_router.post("/security/block-ip")
async def block_ip(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Manually block an IP address"""
    ip = data.get("ip")
    reason = data.get("reason", "manual_block")
    duration = data.get("duration_hours", 24)
    
    if not ip:
        raise HTTPException(status_code=400, detail="IP address is required")
    
    security_service.ip_blocker.block_ip(ip, reason, duration)
    security_service.audit_logger.log(
        "manual_ip_block", 
        {"ip": ip, "reason": reason, "duration": duration},
        "info",
        user_id=current_user.get("user_id")
    )
    
    return {"success": True, "message": f"IP {ip} blocked for {duration} hours"}


@api_router.post("/security/unblock-ip")
async def unblock_ip(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Unblock an IP address"""
    ip = data.get("ip")
    if not ip:
        raise HTTPException(status_code=400, detail="IP address is required")
    
    success = security_service.ip_blocker.unblock_ip(ip)
    if success:
        security_service.audit_logger.log(
            "manual_ip_unblock",
            {"ip": ip},
            "info", 
            user_id=current_user.get("user_id")
        )
        return {"success": True, "message": f"IP {ip} unblocked"}
    
    raise HTTPException(status_code=404, detail="IP not found in block list")


@api_router.post("/security/analyze-input")
async def analyze_input(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Analyze input text for threats"""
    content = data.get("content", "")
    return security_service.threat_detector.analyze_input(content)


@api_router.post("/security/analyze-code")
async def analyze_code_security(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Analyze code for security vulnerabilities"""
    code = data.get("code", "")
    language = data.get("language", "javascript")
    return security_service.guardian.analyze_code_for_vulnerabilities(code, language)


@api_router.post("/security/validate-ai-response")
async def validate_ai_response(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Validate AI response for potential issues"""
    response = data.get("response", "")
    prompt = data.get("prompt", "")
    return security_service.guardian.validate_ai_response(response, prompt)


# ============= Persistent Chat Endpoints =============

@api_router.post("/chat/sessions")
async def create_chat_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new chat session"""
    session_type = data.get("type", "ai_chat")
    session = await chat_service.create_session(current_user["id"], session_type)
    return {"success": True, "session": session}


@api_router.get("/chat/sessions")
async def get_chat_sessions(
    current_user: dict = Depends(get_current_user)
):
    """Get all chat sessions for current user"""
    sessions = await chat_service.get_user_sessions(current_user["id"])
    return {"success": True, "sessions": sessions}


@api_router.get("/chat/sessions/{session_id}")
async def get_chat_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific chat session"""
    session = await chat_service.get_session(session_id, current_user["id"])
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True, "session": session}


@api_router.get("/chat/sessions/{session_id}/messages")
async def get_chat_messages(
    session_id: str,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get messages for a chat session"""
    messages = await chat_service.get_messages(session_id, current_user["id"], limit)
    return {"success": True, "messages": messages, "count": len(messages)}


@api_router.post("/chat/sessions/{session_id}/messages")
async def save_chat_message(
    session_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Save a chat message with optional attachments"""
    role = data.get("role", "user")
    content = data.get("content", "")
    agent = data.get("agent")
    metadata = data.get("metadata")
    attachments = data.get("attachments")
    
    if not content and not attachments:
        raise HTTPException(status_code=400, detail="Message content or attachments required")
    
    message = await chat_service.save_message(
        session_id=session_id,
        user_id=current_user["id"],
        role=role,
        content=content,
        agent=agent,
        metadata=metadata,
        attachments=attachments
    )
    
    return {"success": True, "message": message}


@api_router.post("/chat/scan-file")
async def scan_uploaded_file(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Scan an uploaded file for security threats"""
    content = data.get("content", "")
    filename = data.get("filename", "unknown")
    file_type = data.get("file_type", "unknown")
    
    if not content:
        raise HTTPException(status_code=400, detail="File content required")
    
    scan_result = file_scanner.scan_file(content, filename, file_type)
    
    # Log security scan
    security_service.audit_logger.log(
        "file_scan",
        {
            "filename": filename,
            "file_type": file_type,
            "threats_found": scan_result["threat_count"],
            "risk_level": scan_result["risk_level"]
        },
        "warning" if not scan_result["safe"] else "info",
        user_id=current_user["id"]
    )
    
    return {"success": True, "scan": scan_result}


@api_router.post("/chat/analyze-upload")
async def analyze_upload_for_threats(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Comprehensive analysis of uploaded content (code, images, designs)"""
    content = data.get("content", "")
    filename = data.get("filename", "unknown")
    file_type = data.get("file_type", "unknown")
    content_type = data.get("content_type", "text")  # text, image, design
    
    result = {
        "filename": filename,
        "file_type": file_type,
        "content_type": content_type,
        "analysis": {}
    }
    
    # Security scan for code/text
    if content_type in ["text", "code"]:
        result["analysis"]["security"] = file_scanner.scan_file(content, filename, file_type)
        result["analysis"]["code_quality"] = security_service.guardian.analyze_code_for_vulnerabilities(content, file_type)
    
    # For images/designs - check for embedded code or suspicious patterns
    elif content_type in ["image", "design"]:
        # Check if base64 content contains suspicious patterns
        if "base64," in content:
            decoded_check = security_service.threat_detector.analyze_input(content)
            result["analysis"]["embedded_threats"] = decoded_check
        else:
            result["analysis"]["embedded_threats"] = {"safe": True, "threats": []}
    
    # Overall safety determination
    all_safe = all(
        analysis.get("safe", True) 
        for analysis in result["analysis"].values()
    )
    result["overall_safe"] = all_safe
    result["recommendation"] = "Safe to use" if all_safe else "Review flagged issues before proceeding"
    
    return {"success": True, "result": result}


@api_router.post("/keep-alive/register")
async def register_keep_alive(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Register a URL to be pinged every 14 minutes"""
    url = data.get('url')
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    
    if url not in KEEP_ALIVE_URLS:
        KEEP_ALIVE_URLS.append(url)
        logger.info(f"Registered keep-alive URL: {url}")
    
    return {"success": True, "message": f"URL registered for keep-alive", "urls": KEEP_ALIVE_URLS}


@api_router.get("/keep-alive/status")
async def keep_alive_status(current_user: dict = Depends(get_current_user)):
    """Get registered keep-alive URLs"""
    return {"urls": KEEP_ALIVE_URLS, "interval_minutes": 14}


@api_router.delete("/keep-alive/unregister")
async def unregister_keep_alive(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Remove a URL from keep-alive list"""
    url = data.get('url')
    if url in KEEP_ALIVE_URLS:
        KEEP_ALIVE_URLS.remove(url)
        return {"success": True, "message": "URL removed"}
    return {"success": False, "message": "URL not found"}


# ============= Phase 3 & 4: Advanced AI Team Endpoints =============

from ai_team_advanced import (
    memory_store, 
    get_routing_decision, 
    classify_task,
    get_complexity_score,
    get_ai_team_config,
    get_session_summary,
    MODEL_POOLS,
    SPECIALIST_POOLS
)


@api_router.post("/ai/smart-route")
async def smart_route_request(
    request: AITeamChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 3: Smart routing endpoint
    Analyzes the request and suggests the best AI agent
    """
    routing = get_routing_decision(
        user_id=current_user['id'],
        message=request.message,
        code_context=request.code_context,
        requested_agent=request.ai_type if request.ai_type != "auto" else None
    )
    
    return {
        "success": True,
        "routing": routing,
        "suggested_agent": routing["agent"],
        "task_type": routing["task_type"],
        "complexity": routing["complexity"],
        "specialists": routing.get("specialists", [])
    }


@api_router.get("/ai/team-config")
async def get_team_configuration(current_user: dict = Depends(get_current_user)):
    """
    Phase 3: Get full AI team configuration
    Returns model pools and specialist info
    """
    return {
        "success": True,
        "config": get_ai_team_config(),
        "model_pools": {
            key: {
                "primary": pool["primary"],
                "fallback_count": len(pool.get("fallback", [])),
                "specialization": pool["specialization"]
            }
            for key, pool in MODEL_POOLS.items()
        },
        "specialists": {
            key: {
                "name": spec["name"],
                "icon": spec["icon"],
                "role": spec["role"],
                "specialization": spec["specialization"]
            }
            for key, spec in SPECIALIST_POOLS.items()
        }
    }


@api_router.get("/ai/user-analytics")
async def get_user_ai_analytics(current_user: dict = Depends(get_current_user)):
    """
    Phase 4: Get user's AI usage analytics
    """
    summary = get_session_summary(current_user['id'])
    
    return {
        "success": True,
        "analytics": summary,
        "recommendations": _get_personalized_recommendations(current_user['id'])
    }


def _get_personalized_recommendations(user_id: str) -> list:
    """Generate personalized recommendations based on usage"""
    analytics = memory_store.get_user_analytics(user_id)
    recommendations = []
    
    total_requests = analytics.get("total_requests", 0)
    tasks_by_type = analytics.get("tasks_by_type", {})
    
    if total_requests == 0:
        recommendations.append({
            "type": "getting_started",
            "message": "Try asking Dooski to generate some code, or ask Drewski to explain a concept!",
            "agent": "dooski"
        })
    elif total_requests > 10:
        # Find most common task type
        if tasks_by_type:
            most_common = max(tasks_by_type.items(), key=lambda x: x[1])
            if most_common[0] == "code_generation":
                recommendations.append({
                    "type": "efficiency",
                    "message": "You generate a lot of code! Try using King Shadow Reaper for complex architecture planning first.",
                    "agent": "king"
                })
            elif most_common[0] == "explanation":
                recommendations.append({
                    "type": "learning",
                    "message": "Great learning habit! Consider using Drewski's /teach command for structured tutorials.",
                    "agent": "drewski"
                })
    
    return recommendations


@api_router.post("/ai/preferences")
async def update_user_preferences(
    preferences: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 4: Update user preferences for AI responses
    """
    valid_keys = ["verbosity", "expertise_level", "preferred_agent", "code_style"]
    
    for key, value in preferences.items():
        if key in valid_keys:
            memory_store.update_user_preference(current_user['id'], key, value)
    
    return {
        "success": True,
        "message": "Preferences updated",
        "preferences": memory_store.get_user_preferences(current_user['id'])
    }


@api_router.get("/ai/preferences")
async def get_user_preferences(current_user: dict = Depends(get_current_user)):
    """
    Phase 4: Get user's AI preferences
    """
    return {
        "success": True,
        "preferences": memory_store.get_user_preferences(current_user['id']),
        "available_options": {
            "verbosity": ["concise", "normal", "detailed"],
            "expertise_level": ["beginner", "intermediate", "expert"],
            "preferred_agent": ["dooski", "drewski", "king", "emperor", "auto"],
            "code_style": ["minimal", "documented", "verbose"]
        }
    }


@api_router.get("/ai/agent-stats")
async def get_agent_statistics(current_user: dict = Depends(get_current_user)):
    """
    Phase 4: Get performance statistics for all agents
    """
    agent_stats = memory_store.get_agent_analytics()
    
    return {
        "success": True,
        "agents": {
            agent: {
                "total_requests": stats["total_requests"],
                "success_rate": (
                    (stats["successful"] / max(stats["total_requests"], 1)) * 100
                ),
                "avg_tokens": round(stats["avg_tokens"], 2),
                "top_tasks": dict(sorted(
                    stats["common_tasks"].items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:3])
            }
            for agent, stats in agent_stats.items()
        }
    }


# ============= Phase 5: Multi-Agent Orchestration =============

from ai_orchestration import (
    detect_orchestration_need,
    start_orchestration,
    get_orchestration_step,
    complete_orchestration_step,
    get_orchestration_summary,
    review_code,
    get_available_patterns
)


@api_router.post("/ai/orchestrate/detect")
async def detect_orchestration(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 5: Detect if a task needs multi-agent orchestration
    """
    message = data.get('message', '')
    result = detect_orchestration_need(message)
    return {"success": True, **result}


@api_router.post("/ai/orchestrate/start")
async def start_orchestration_chain(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 5: Start a multi-agent orchestration chain
    """
    message = data.get('message', '')
    pattern = data.get('pattern')
    
    if not pattern:
        # Auto-detect pattern
        detection = detect_orchestration_need(message)
        if detection.get('needs_orchestration'):
            pattern = detection['pattern']
        else:
            raise HTTPException(status_code=400, detail="Could not detect orchestration pattern")
    
    chain = start_orchestration(current_user['id'], message, pattern)
    if 'error' in chain:
        raise HTTPException(status_code=400, detail=chain['error'])
    
    # Get first step
    first_step = get_orchestration_step(chain['id'])
    
    return {
        "success": True,
        "chain": chain,
        "next_step": first_step
    }


@api_router.get("/ai/orchestrate/{chain_id}/next")
async def get_next_orchestration_step(
    chain_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 5: Get the next step in an orchestration chain
    """
    step = get_orchestration_step(chain_id)
    if not step:
        summary = get_orchestration_summary(chain_id)
        return {
            "success": True,
            "completed": True,
            "summary": summary
        }
    
    return {
        "success": True,
        "completed": False,
        "step": step
    }


@api_router.post("/ai/orchestrate/{chain_id}/complete")
async def complete_orchestration_chain_step(
    chain_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 5: Complete a step in the orchestration chain
    """
    result = data.get('result', {})
    completion = complete_orchestration_step(chain_id, result)
    
    if 'error' in completion:
        raise HTTPException(status_code=400, detail=completion['error'])
    
    # Get next step or summary
    if completion['chain_status'] == 'completed':
        summary = get_orchestration_summary(chain_id)
        return {
            "success": True,
            "chain_status": "completed",
            "summary": summary
        }
    else:
        next_step = get_orchestration_step(chain_id)
        return {
            "success": True,
            "chain_status": completion['chain_status'],
            "next_step": next_step
        }


@api_router.get("/ai/orchestrate/{chain_id}/summary")
async def get_chain_summary(
    chain_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 5: Get summary of an orchestration chain
    """
    summary = get_orchestration_summary(chain_id)
    if 'error' in summary:
        raise HTTPException(status_code=404, detail=summary['error'])
    
    return {"success": True, "summary": summary}


@api_router.get("/ai/orchestrate/patterns")
async def get_patterns(current_user: dict = Depends(get_current_user)):
    """
    Phase 5: Get available orchestration patterns
    """
    return {
        "success": True,
        "patterns": get_available_patterns()
    }


@api_router.post("/ai/code-review")
async def automated_code_review(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 5: Run automated code review with all specialists
    """
    code = data.get('code', '')
    language = data.get('language', 'javascript')
    
    if not code:
        raise HTTPException(status_code=400, detail="Code is required")
    
    review_result = review_code(code, language)
    
    return {
        "success": True,
        "review": review_result
    }


# ============= Live Collaboration System =============

from collaboration import (
    create_session, create_invite_link, join_session_with_invite,
    invite_ai_collaborator, kick_participant, get_session, end_session,
    get_available_ai_collaborators, get_layout_config, ACTIVE_SESSIONS
)


@api_router.post("/collab/session/create")
async def create_collab_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new collaboration session"""
    project_id = data.get('project_id')
    if not project_id:
        raise HTTPException(status_code=400, detail="Project ID required")
    
    result = create_session(current_user['id'], project_id)
    return result


@api_router.post("/collab/invite/create")
async def create_collab_invite(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create an invite link for a session"""
    session_id = data.get('session_id')
    expires_hours = data.get('expires_in_hours', 24)
    
    result = create_invite_link(session_id, current_user['id'], expires_hours)
    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])
    return result


@api_router.post("/collab/join/{invite_code}")
async def join_collab_session(
    invite_code: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Join a session with invite code"""
    user_info = {
        "id": current_user['id'],
        "name": current_user.get('username', 'Guest'),
        "type": "human"
    }
    result = join_session_with_invite(invite_code, user_info)
    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])
    return result


@api_router.post("/collab/invite-ai")
async def invite_ai_to_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Invite an AI collaborator to a session"""
    session_id = data.get('session_id')
    ai_name = data.get('ai_name')
    
    result = invite_ai_collaborator(session_id, current_user['id'], ai_name)
    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])
    return result


@api_router.post("/collab/kick")
async def kick_from_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Kick a participant from the session"""
    session_id = data.get('session_id')
    participant_id = data.get('participant_id')
    
    result = kick_participant(session_id, current_user['id'], participant_id)
    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])
    return result


@api_router.get("/collab/session/{session_id}")
async def get_collab_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get session info"""
    result = get_session(session_id)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@api_router.post("/collab/session/{session_id}/control")
async def control_session(
    session_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Control session (pause, speed, sync)"""
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    action = data.get('action')
    
    if action == 'pause':
        participant_id = data.get('participant_id')
        result = session.toggle_pause(participant_id)
    elif action == 'sync':
        participant_id = data.get('participant_id')
        result = session.toggle_sync(participant_id)
    elif action == 'speed':
        speed = data.get('speed', 1.0)
        result = session.set_speed(speed)
    else:
        raise HTTPException(status_code=400, detail="Invalid action")
    
    return {"success": True, **result, "session": session.to_dict()}


@api_router.delete("/collab/session/{session_id}")
async def end_collab_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """End a collaboration session"""
    result = end_session(session_id, current_user['id'])
    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])
    return result


@api_router.get("/collab/ai-collaborators")
async def list_ai_collaborators():
    """Get available AI collaborators"""
    return get_available_ai_collaborators()


@api_router.get("/collab/layouts")
async def list_layouts():
    """Get available layout configurations"""
    from collaboration import LAYOUT_CONFIGS
    return {"success": True, "layouts": LAYOUT_CONFIGS}


# ============= OmniUI - Customizable UI System =============

from omniui import (
    get_available_themes, get_theme, get_user_ui_config,
    save_user_ui_config, apply_theme, generate_ui_from_description,
    get_first_time_setup_prompts
)


@api_router.get("/omniui/themes")
async def list_themes():
    """Get available UI themes"""
    return get_available_themes()


@api_router.get("/omniui/theme/{theme_name}")
async def get_theme_config(theme_name: str):
    """Get full theme configuration"""
    result = get_theme(theme_name)
    if 'error' in result:
        raise HTTPException(status_code=404, detail=result['error'])
    return result


@api_router.get("/omniui/config")
async def get_my_ui_config(current_user: dict = Depends(get_current_user)):
    """Get current user's UI configuration"""
    return get_user_ui_config(current_user['id'])


@api_router.post("/omniui/config")
async def save_my_ui_config(
    config: dict,
    current_user: dict = Depends(get_current_user)
):
    """Save user's UI configuration"""
    return save_user_ui_config(current_user['id'], config)


@api_router.post("/omniui/apply-theme")
async def apply_ui_theme(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Apply a theme with optional customizations"""
    theme_name = data.get('theme')
    customizations = data.get('customizations')
    
    if not theme_name:
        raise HTTPException(status_code=400, detail="Theme name required")
    
    result = apply_theme(current_user['id'], theme_name, customizations)
    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])
    return result


@api_router.post("/omniui/generate")
async def generate_ui_config(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Generate UI config from natural language description"""
    description = data.get('description', '')
    if not description:
        raise HTTPException(status_code=400, detail="Description required")
    
    return generate_ui_from_description(description)


@api_router.get("/omniui/setup-wizard")
async def get_setup_wizard():
    """Get first-time setup wizard prompts"""
    return get_first_time_setup_prompts()


# Include the router in the main app
# Root-level health check for deployment environment (Kubernetes probes)
@app.get("/health")
async def root_health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


app.include_router(api_router)


@app.on_event("startup")
async def startup_event():
    """Start background tasks on server startup"""
    global keep_alive_task
    keep_alive_task = asyncio.create_task(keep_alive_worker())
    logger.info("🚀 Keep-alive worker started")


@app.on_event("shutdown")
async def shutdown_db_client():
    global keep_alive_task
    if keep_alive_task:
        keep_alive_task.cancel()
    client.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
