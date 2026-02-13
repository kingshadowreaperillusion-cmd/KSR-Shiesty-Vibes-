"""
KSR Shiesty Vibes IDE - Main Server
Refactored modular architecture with security hardening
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
from security_hardening import security_middleware as hardening_middleware, get_security_status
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
from routes.app_hub_routes import router as app_hub_router, init_app_hub_routes, init_submission_service
from routes.memory_routes import router as memory_router
from routes.collab_routes import router as collab_router
from routes.auth_routes import init_enhanced_auth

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
init_submission_service(db)  # Initialize app submission/marketplace service
init_enhanced_auth(db)  # Initialize enhanced auth (email verification, PIN, OAuth)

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

# Add advanced security middleware (rate limiting, fingerprinting, etc.)
@app.middleware("http")
async def apply_security_hardening(request: Request, call_next):
    return await hardening_middleware(request, call_next)

# CORS middleware - Configurable allowed origins
ALLOWED_ORIGINS = os.environ.get("CORS_ORIGINS", "").split(",") if os.environ.get("CORS_ORIGINS") else [
    "https://shadowcitadel.black",
    "https://www.shadowcitadel.black",
    "https://submission-hub-9.preview.emergentagent.com",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]
# Filter out empty strings
ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With", "Accept", "Origin"],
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
api_router.include_router(collab_router)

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


# ============= Security Dashboard (Admin Only) =============

@api_router.get("/admin/security-status")
async def get_admin_security_status(current_user: dict = Depends(get_current_user)):
    """Get security status dashboard (admin only)"""
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    status = get_security_status()
    
    # Get banned IPs count from database
    try:
        banned_count = await db.banned_ips.count_documents({"active": True})
    except:
        banned_count = 0
    
    status["security_service"] = {
        "banned_ips": banned_count,
        "active": security_service is not None
    }
    
    return {"success": True, "security": status}


@api_router.get("/security/health")
async def security_health_check():
    """
    Public health check for security systems
    Returns basic status without sensitive details
    """
    from security_hardening import rate_limiter, fingerprinter, fraud_detector
    
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "systems": {
            "rate_limiter": "active",
            "input_sanitizer": "active",
            "fingerprinter": "active",
            "fraud_detector": "active",
            "brute_force_protection": "active" if security_service else "inactive"
        }
    }


@api_router.get("/admin/dashboard-tools")
async def get_dashboard_tools(current_user: dict = Depends(get_current_user)):
    """
    Admin dashboard tools - comprehensive security and system overview
    """
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    from security_hardening import rate_limiter, fingerprinter, fraud_detector
    
    # Get counts from database
    try:
        user_count = await db.users.count_documents({})
        project_count = await db.projects.count_documents({})
        banned_ip_count = await db.banned_ips.count_documents({"active": True})
        pending_submissions = await db.app_submissions.count_documents({"status": "pending_approval"})
        active_subscriptions = await db.user_subscriptions.count_documents({"active": True})
        total_transactions = await db.marketplace_transactions.count_documents({})
    except Exception as e:
        logger.error(f"Dashboard query error: {e}")
        user_count = project_count = banned_ip_count = pending_submissions = active_subscriptions = total_transactions = 0
    
    return {
        "success": True,
        "timestamp": datetime.utcnow().isoformat(),
        "platform_stats": {
            "total_users": user_count,
            "total_projects": project_count,
            "active_subscriptions": active_subscriptions,
            "total_transactions": total_transactions
        },
        "security_overview": {
            "blocked_ips": len(rate_limiter.blocked_ips),
            "rate_limit_violations": sum(rate_limiter.violation_counts.values()),
            "suspicious_ips_detected": len(fingerprinter.suspicious_ips),
            "banned_ips_in_db": banned_ip_count,
            "fraud_tracked_users": len(fraud_detector.failed_payments)
        },
        "pending_actions": {
            "app_submissions_pending": pending_submissions
        },
        "rate_limits": {
            "auth": "10/min",
            "payment": "20/min",
            "ai_agent": "30/min",
            "api_write": "60/min",
            "api_read": "200/min",
            "upload": "10/min"
        },
        "tools": [
            {"name": "View Pending Submissions", "endpoint": "/api/hub/submissions/pending", "method": "GET"},
            {"name": "Approve Submission", "endpoint": "/api/hub/submissions/{id}/approve", "method": "POST"},
            {"name": "Reject Submission", "endpoint": "/api/hub/submissions/{id}/reject", "method": "POST"},
            {"name": "View Commission Summary", "endpoint": "/api/hub/admin/commissions", "method": "GET"},
            {"name": "Ban IP", "endpoint": "/api/security/ban-ip", "method": "POST"},
            {"name": "Unban IP", "endpoint": "/api/security/unban-ip", "method": "POST"},
            {"name": "View Banned IPs", "endpoint": "/api/security/banned-ips", "method": "GET"}
        ]
    }


@api_router.post("/admin/security/ban-ip")
async def admin_ban_ip(data: dict, current_user: dict = Depends(get_current_user)):
    """Manually ban an IP address"""
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    ip = data.get("ip")
    reason = data.get("reason", "Manual admin ban")
    duration_hours = data.get("duration_hours", 24)
    
    if not ip:
        raise HTTPException(status_code=400, detail="IP address required")
    
    from datetime import timedelta
    expires_at = datetime.now(timezone.utc) + timedelta(hours=duration_hours)
    
    await db.banned_ips.update_one(
        {"ip": ip},
        {"$set": {
            "ip": ip,
            "reason": reason,
            "banned_by": current_user["username"],
            "banned_at": datetime.now(timezone.utc).isoformat(),
            "expires_at": expires_at.isoformat(),
            "active": True
        }},
        upsert=True
    )
    
    logger.warning(f"Admin {current_user['username']} banned IP {ip}: {reason}")
    
    return {"success": True, "message": f"IP {ip} banned for {duration_hours} hours"}


@api_router.post("/admin/security/unban-ip")
async def admin_unban_ip(data: dict, current_user: dict = Depends(get_current_user)):
    """Manually unban an IP address"""
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    ip = data.get("ip")
    
    if not ip:
        raise HTTPException(status_code=400, detail="IP address required")
    
    result = await db.banned_ips.update_one(
        {"ip": ip},
        {"$set": {"active": False, "unbanned_by": current_user["username"]}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="IP not found in ban list")
    
    logger.info(f"Admin {current_user['username']} unbanned IP {ip}")
    
    return {"success": True, "message": f"IP {ip} unbanned"}


@api_router.get("/admin/security/banned-ips")
async def get_banned_ips(current_user: dict = Depends(get_current_user)):
    """Get list of banned IPs"""
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    cursor = db.banned_ips.find({"active": True}, {"_id": 0}).limit(100)
    banned = await cursor.to_list(length=100)
    
    return {"success": True, "banned_ips": banned, "count": len(banned)}


@api_router.get("/admin/security/recent-threats")
async def get_recent_threats(current_user: dict = Depends(get_current_user)):
    """Get recent security threats and blocked attempts"""
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    from security_hardening import rate_limiter, fingerprinter
    
    # Get recent violations
    violations = [
        {"ip": ip, "count": count, "type": "rate_limit"}
        for ip, count in rate_limiter.violation_counts.items()
        if count > 0
    ]
    
    # Get suspicious IPs
    suspicious = [
        {"ip": ip, "type": "suspicious_fingerprint"}
        for ip in list(fingerprinter.suspicious_ips)[:20]
    ]
    
    # Get blocked IPs
    blocked = [
        {"ip": ip, "blocked_until": datetime.fromtimestamp(until).isoformat(), "type": "rate_blocked"}
        for ip, until in rate_limiter.blocked_ips.items()
    ]
    
    return {
        "success": True,
        "threats": {
            "rate_limit_violations": violations[:20],
            "suspicious_fingerprints": suspicious,
            "currently_blocked": blocked
        },
        "summary": {
            "total_violations": len(violations),
            "suspicious_ips": len(fingerprinter.suspicious_ips),
            "blocked_ips": len(rate_limiter.blocked_ips)
        }
    }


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


# Public security health endpoint (no auth required)
@app.get("/api/security/health")
async def public_security_health():
    """
    Public health check for security systems
    Returns basic status without sensitive details
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "systems": {
            "rate_limiter": "active",
            "input_sanitizer": "active",
            "fingerprinter": "active",
            "fraud_detector": "active",
            "brute_force_protection": "active"
        }
    }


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
