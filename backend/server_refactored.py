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
from collaboration import CollaborationManager
from omniui import OmniUIManager
from keep_alive import KeepAliveWorker

# Import route modules
from routes.auth_routes import router as auth_router, init_auth_routes
from routes.project_routes import router as project_router, init_project_routes
from routes.ai_routes import router as ai_router
from routes.security_routes import router as security_router, init_security_routes
from routes.chat_routes import router as chat_router, init_chat_routes
from routes.collab_routes import router as collab_router, init_collab_routes
from routes.omniui_routes import router as omniui_router, init_omniui_routes
from routes.github_routes import router as github_router

# Import models for code execution
from models import CodeExecute, ExecutionResult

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
collaboration_manager = CollaborationManager(db)
omniui_manager = OmniUIManager(db)
keep_alive_worker = KeepAliveWorker()

# Whitelist mode
WHITELIST_ENABLED = True

# ============= Initialize Route Dependencies =============

init_auth_routes(users_collection, auth_service, security_service, WHITELIST_ENABLED)
init_project_routes(projects_collection, db)
init_security_routes(security_service, file_scanner)
init_chat_routes(chat_service, file_scanner, security_service)
init_collab_routes(collaboration_manager)
init_omniui_routes(omniui_manager, db)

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
api_router.include_router(collab_router)
api_router.include_router(omniui_router)
api_router.include_router(github_router)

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
    from auth import get_current_user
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
    from auth import get_current_user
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

keep_alive_task = None

@app.on_event("startup")
async def startup_event():
    global keep_alive_task
    logger.info("🚀 KSR Shiesty Vibes IDE API starting...")
    keep_alive_task = asyncio.create_task(keep_alive_worker.start())
    logger.info("✅ Keep-alive worker started")
    logger.info("✅ Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    global keep_alive_task
    if keep_alive_task:
        keep_alive_task.cancel()
    logger.info("👋 KSR Shiesty Vibes IDE API shutting down...")


# ============= Main Entry Point =============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
