"""
OmniUI Routes - Customizable UI system
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
import logging

from auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/omniui", tags=["OmniUI"])

# These will be injected from main server
omniui_manager = None
db = None


def init_omniui_routes(omni_mgr, database):
    """Initialize route dependencies"""
    global omniui_manager, db
    omniui_manager = omni_mgr
    db = database


@router.get("/themes")
async def get_themes():
    """Get available UI themes"""
    return {"themes": omniui_manager.get_available_themes()}


@router.get("/theme/{theme_name}")
async def get_theme(theme_name: str):
    """Get specific theme configuration"""
    theme = omniui_manager.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return {"theme": theme}


@router.get("/config")
async def get_user_config(current_user: dict = Depends(get_current_user)):
    """Get user's UI configuration"""
    config = await omniui_manager.get_user_config(current_user["id"])
    return {"success": True, "config": config}


@router.post("/config")
async def save_user_config(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Save user's UI configuration"""
    result = await omniui_manager.save_user_config(current_user["id"], data.get("config", {}))
    return result


@router.post("/apply-theme")
async def apply_theme(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Apply a theme to user's UI"""
    theme_name = data.get("theme_name")
    customizations = data.get("customizations", {})
    
    result = await omniui_manager.apply_theme(
        user_id=current_user["id"],
        theme_name=theme_name,
        customizations=customizations
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to apply theme"))
    
    return result


@router.post("/generate")
async def generate_ui_config(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Generate UI configuration using AI"""
    prompt = data.get("prompt", "")
    preferences = data.get("preferences", {})
    
    result = await omniui_manager.generate_config(
        user_id=current_user["id"],
        prompt=prompt,
        preferences=preferences
    )
    return result


@router.get("/setup-wizard")
async def get_setup_wizard():
    """Get UI setup wizard configuration"""
    return {"wizard": omniui_manager.get_setup_wizard()}
