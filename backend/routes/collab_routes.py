"""
Collaboration Routes - Live collaboration system
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
import logging

from auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/collab", tags=["Collaboration"])

# These will be injected from main server
collaboration_manager = None


def init_collab_routes(collab_mgr):
    """Initialize route dependencies"""
    global collaboration_manager
    collaboration_manager = collab_mgr


@router.post("/session/create")
async def create_collab_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new collaboration session"""
    project_id = data.get("project_id")
    layout = data.get("layout", "single")
    
    session = await collaboration_manager.create_session(
        project_id=project_id,
        host_id=current_user["id"],
        layout=layout
    )
    return {"success": True, "session": session}


@router.post("/invite/create")
async def create_invite(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create an invite link for collaboration"""
    session_id = data.get("session_id")
    
    invite = await collaboration_manager.create_invite(
        session_id=session_id,
        inviter_id=current_user["id"]
    )
    return {"success": True, "invite": invite}


@router.post("/join/{invite_code}")
async def join_session(
    invite_code: str,
    current_user: dict = Depends(get_current_user)
):
    """Join a collaboration session via invite code"""
    result = await collaboration_manager.join_session(
        invite_code=invite_code,
        user_id=current_user["id"],
        username=current_user.get("username", "Guest")
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to join"))
    
    return result


@router.post("/invite-ai")
async def invite_ai_collaborator(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Invite an AI agent to the collaboration session"""
    session_id = data.get("session_id")
    ai_type = data.get("ai_type", "dooski")
    
    result = await collaboration_manager.add_ai_collaborator(
        session_id=session_id,
        ai_type=ai_type,
        invited_by=current_user["id"]
    )
    return result


@router.post("/kick")
async def kick_participant(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Kick a participant from the session (host only)"""
    session_id = data.get("session_id")
    participant_id = data.get("participant_id")
    
    result = await collaboration_manager.kick_participant(
        session_id=session_id,
        participant_id=participant_id,
        kicked_by=current_user["id"]
    )
    return result


@router.get("/session/{session_id}")
async def get_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get collaboration session details"""
    session = await collaboration_manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"success": True, "session": session}


@router.post("/session/{session_id}/control")
async def session_control(
    session_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Control session settings (sync, layout, etc.)"""
    action = data.get("action")
    params = data.get("params", {})
    
    if action == "sync_toggle":
        result = await collaboration_manager.toggle_sync(
            session_id=session_id,
            user_id=current_user["id"],
            sync_enabled=params.get("enabled", True)
        )
    elif action == "change_layout":
        result = await collaboration_manager.change_layout(
            session_id=session_id,
            user_id=current_user["id"],
            layout=params.get("layout", "split_2")
        )
    elif action == "transfer_host":
        result = await collaboration_manager.transfer_host(
            session_id=session_id,
            current_host=current_user["id"],
            new_host=params.get("new_host_id")
        )
    else:
        raise HTTPException(status_code=400, detail="Unknown action")
    
    return result


@router.delete("/session/{session_id}")
async def end_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """End a collaboration session (host only)"""
    result = await collaboration_manager.end_session(
        session_id=session_id,
        ended_by=current_user["id"]
    )
    return result


@router.get("/ai-collaborators")
async def get_ai_collaborators():
    """Get available AI collaborators"""
    return {"collaborators": collaboration_manager.get_ai_collaborators()}


@router.get("/layouts")
async def get_layouts():
    """Get available collaboration layouts"""
    return {"layouts": collaboration_manager.get_available_layouts()}
