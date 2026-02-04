"""
KSR Shiesty Vibes IDE - Main Server
Refactored modular architecture
"""

from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from datetime import datetime
import asyncio

# Load environment
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Import services
from security_service import security_service
from security_middleware import SecurityMiddleware
from chat_service import ChatService, file_scanner
from advanced_auth import AdvancedAuthService
from code_execution import code_executor
from github_service import create_github_service
from project_memory_service import init_project_memory
import omniui
import keep_alive

# Import route modules
from routes.auth_routes import router as auth_router, init_auth_routes
from routes.project_routes import router as project_router, init_project_routes
from routes.ai_routes import router as ai_router
from routes.security_routes import router as security_router, init_security_routes
from routes.chat_routes import router as chat_router, init_chat_routes
from routes.github_routes import router as github_router
from routes.app_hub_routes import router as app_hub_router, init_app_hub_routes
from routes.memory_routes import router as memory_router
from routes.collab_routes import router as collab_router

# Import models for code execution
from models import CodeExecute, ExecutionResult
from auth import get_current_user

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============= Database Setup =============

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Collections
users_collection = db.users
projects_collection = db.projects
ai_settings_collection = db.ai_settings

# ============= Service Initialization =============

chat_service = ChatService(db)
auth_service = AdvancedAuthService(db)

# Whitelist mode - can be disabled via environment variable for initial setup
WHITELIST_ENABLED = os.environ.get('WHITELIST_ENABLED', 'false').lower() == 'true'

# ============= Initialize Route Dependencies =============

init_auth_routes(users_collection, auth_service, security_service, WHITELIST_ENABLED)
init_project_routes(projects_collection, db)
init_security_routes(security_service, file_scanner)
init_chat_routes(chat_service, file_scanner, security_service)
init_app_hub_routes(db)

# Initialize Project Memory Service
init_project_memory(db)

# Initialize Autonomous Agent
from routes.ai_routes import init_autonomous_agent
from ai_service import get_ai_response
init_autonomous_agent(get_ai_response, db)

# ============= FastAPI App Setup =============

app = FastAPI(
    title="KSR Shiesty Vibes IDE API",
    description="Elite AI-powered development environment",
    version="2.0.0"
)

# Create main API router
api_router = APIRouter(prefix="/api")

# Add Security Middleware
app.add_middleware(SecurityMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= Include Route Modules =============

api_router.include_router(auth_router)
api_router.include_router(project_router)
api_router.include_router(ai_router)
api_router.include_router(security_router)
api_router.include_router(chat_router)
api_router.include_router(github_router)
api_router.include_router(app_hub_router)
api_router.include_router(memory_router)

# Note: collaboration and omniui routes need to be added 
# directly since they use module-level functions

# ============= Collaboration Endpoints =============

@api_router.post("/collab/session/create")
async def create_collab_session(data: dict, current_user: dict = Depends(get_current_user)):
    """Create a new collaboration session"""
    result = collaboration.create_session(
        owner_id=current_user["id"],
        project_id=data.get("project_id", "")
    )
    return {"success": True, "session": result}


@api_router.post("/collab/invite/create")
async def create_collab_invite(data: dict, current_user: dict = Depends(get_current_user)):
    """Create an invite link for collaboration"""
    result = collaboration.create_invite_link(
        session_id=data.get("session_id"),
        owner_id=current_user["id"]
    )
    return result


@api_router.post("/collab/join/{invite_code}")
async def join_collab_session(invite_code: str, current_user: dict = Depends(get_current_user)):
    """Join a collaboration session"""
    result = collaboration.join_session_with_invite(
        invite_code=invite_code,
        user_info={"user_id": current_user["id"], "username": current_user.get("username", "Guest")}
    )
    return result


@api_router.post("/collab/invite-ai")
async def invite_ai_to_collab(data: dict, current_user: dict = Depends(get_current_user)):
    """Invite an AI collaborator"""
    result = collaboration.invite_ai_collaborator(
        session_id=data.get("session_id"),
        owner_id=current_user["id"],
        ai_name=data.get("ai_type", "dooski")
    )
    return result


@api_router.post("/collab/kick")
async def kick_from_collab(data: dict, current_user: dict = Depends(get_current_user)):
    """Kick a participant"""
    result = collaboration.kick_participant(
        session_id=data.get("session_id"),
        owner_id=current_user["id"],
        participant_id=data.get("participant_id")
    )
    return result


@api_router.get("/collab/session/{session_id}")
async def get_collab_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Get collaboration session details"""
    result = collaboration.get_session(session_id)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True, "session": result}


@api_router.get("/collab/ai-collaborators")
async def get_ai_collaborators():
    """Get available AI collaborators"""
    return collaboration.get_available_ai_collaborators()


@api_router.get("/collab/layouts")
async def get_collab_layouts():
    """Get available layouts"""
    return {"layouts": ["single", "split_2", "split_3", "split_4"]}


# ============= OmniUI Endpoints =============

@api_router.get("/omniui/themes")
async def get_omniui_themes():
    """Get available UI themes"""
    return omniui.get_available_themes()


@api_router.get("/omniui/theme/{theme_name}")
async def get_omniui_theme(theme_name: str):
    """Get specific theme"""
    theme = omniui.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return {"theme": theme}


@api_router.get("/omniui/config")
async def get_omniui_config(current_user: dict = Depends(get_current_user)):
    """Get user's UI config"""
    config = omniui.get_user_ui_config(current_user["id"])
    return {"success": True, "config": config}


@api_router.post("/omniui/config")
async def save_omniui_config(data: dict, current_user: dict = Depends(get_current_user)):
    """Save user's UI config"""
    result = omniui.save_user_ui_config(current_user["id"], data.get("config", {}))
    return result


@api_router.post("/omniui/apply-theme")
async def apply_omniui_theme(data: dict, current_user: dict = Depends(get_current_user)):
    """Apply a theme"""
    result = omniui.apply_theme(
        user_id=current_user["id"],
        theme_name=data.get("theme_name"),
        customizations=data.get("customizations")
    )
    return result


@api_router.post("/omniui/generate")
async def generate_omniui_config(data: dict, current_user: dict = Depends(get_current_user)):
    """Generate UI config using AI"""
    result = omniui.generate_ui_from_description(data.get("prompt", ""))
    return result


@api_router.get("/omniui/setup-wizard")
async def get_omniui_wizard():
    """Get setup wizard prompts"""
    return omniui.get_first_time_setup_prompts()


# ============= Core Endpoints =============

@api_router.post("/execute", response_model=ExecutionResult)
async def execute_code(code_data: CodeExecute):
    """Execute code in various languages"""
    try:
        result = await code_executor.execute(
            language=code_data.language,
            code=code_data.code,
            stdin=code_data.stdin
        )
        return result
    except Exception as e:
        logger.error(f"Code execution error: {e}")
        return ExecutionResult(
            success=False,
            output="",
            error=str(e),
            execution_time=0
        )


@api_router.get("/settings")
async def get_settings(current_user: dict = Depends(get_current_user)):
    """Get AI settings for user"""
    settings = await ai_settings_collection.find_one(
        {"user_id": current_user['id']},
        {"_id": 0}
    )
    if not settings:
        # Return defaults
        return {
            "ai_enabled": True,
            "model": "gpt-4o",
            "temperature": 0.7,
            "max_tokens": 2000
        }
    return settings


@api_router.put("/settings")
async def update_settings(settings_data: dict, current_user: dict = Depends(get_current_user)):
    """Update AI settings"""
    await ai_settings_collection.update_one(
        {"user_id": current_user['id']},
        {"$set": {**settings_data, "updated_at": datetime.utcnow()}},
        upsert=True
    )
    return {"message": "Settings updated successfully"}


# ============= Keep-Alive Endpoints =============

KEEP_ALIVE_URLS = set()

@api_router.post("/keep-alive/register")
async def register_keep_alive(data: dict):
    """Register a URL for keep-alive pings"""
    url = data.get("url")
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    
    KEEP_ALIVE_URLS.add(url)
    return {"message": "URL registered for keep-alive", "urls": list(KEEP_ALIVE_URLS)}


@api_router.get("/keep-alive/status")
async def keep_alive_status():
    """Get keep-alive status"""
    return {"active": True, "urls": list(KEEP_ALIVE_URLS)}


@api_router.delete("/keep-alive/unregister")
async def unregister_keep_alive(data: dict):
    """Unregister a URL from keep-alive"""
    url = data.get("url")
    if url in KEEP_ALIVE_URLS:
        KEEP_ALIVE_URLS.discard(url)
    return {"message": "URL unregistered", "urls": list(KEEP_ALIVE_URLS)}


# ============= Health & Root Endpoints =============

@api_router.get("/")
async def api_root():
    return {"message": "KSR Shiesty Vibes IDE API", "status": "running", "version": "2.0.0"}


@api_router.get("/health")
async def api_health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@api_router.get("/ping")
async def ping():
    return {"pong": True, "time": datetime.utcnow().isoformat()}


# Root-level health check for Kubernetes
@app.get("/health")
async def root_health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# ============= Include API Router =============

app.include_router(api_router)


# ============= Startup & Shutdown Events =============

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 KSR Shiesty Vibes IDE API starting...")
    
    # Initialize security service with database for persistent bans
    try:
        security_service.set_database(db)
        await security_service.initialize()
        logger.info("✅ Security service initialized with persistent ban storage")
    except Exception as e:
        logger.warning(f"⚠️ Security service initialization failed: {e}")
    
    # Auto-bootstrap: Create default admin if no users exist
    try:
        user_count = await users_collection.count_documents({})
        if user_count == 0:
            from models import User
            from auth import get_password_hash
            
            admin_user = User(
                username="kingshadowreaper",
                password_hash=get_password_hash("KSR2024!")
            )
            user_dict = admin_user.dict()
            user_dict["is_admin"] = True
            await users_collection.insert_one(user_dict)
            logger.info("✅ Auto-bootstrap: Admin user 'kingshadowreaper' created")
        else:
            logger.info(f"✅ Found {user_count} existing users - skipping bootstrap")
    except Exception as e:
        logger.warning(f"⚠️ Bootstrap check failed: {e}")
    
    asyncio.create_task(keep_alive.keep_alive_loop())
    logger.info("✅ Keep-alive worker started")
    logger.info("✅ Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("👋 KSR Shiesty Vibes IDE API shutting down...")


# ============= Main Entry Point =============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
