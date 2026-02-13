"""
Collaboration Routes - Live collaboration with WebSocket support
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Depends
import logging

from auth import get_current_user
from collab_service import get_collab_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/collab", tags=["Collaboration"])


@router.post("/session/create")
async def create_collab_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new collaboration session"""
    project_id = data.get("project_id")
    if not project_id:
        raise HTTPException(status_code=400, detail="Project ID required")
    
    manager = get_collab_manager()
    session, code = manager.create_session(
        host_id=current_user["id"],
        project_id=project_id
    )
    
    return {
        "success": True,
        "session_id": session.id,
        "code": code,
        "message": f"Share this code with collaborators: {code}"
    }


@router.post("/session/join")
async def join_collab_session_http(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Join an existing collaboration session by code (HTTP endpoint for initial join)"""
    code = data.get("code", "").upper().strip()
    if not code or len(code) != 6:
        raise HTTPException(status_code=400, detail="Valid 6-character code required")
    
    manager = get_collab_manager()
    session = manager.get_session_by_code(code)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found. Check the code and try again.")
    
    if len(session.participants) >= 4:
        raise HTTPException(status_code=400, detail="Session is full (max 4 collaborators)")
    
    return {
        "success": True,
        "session_id": session.id,
        "project_id": session.project_id,
        "participants": list(session.participants.values()),
        "layout": session.layout,
        "host_id": session.host_id
    }


@router.get("/session/{session_id}")
async def get_session_info(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get information about a session"""
    manager = get_collab_manager()
    session = manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "success": True,
        "session": session.to_dict(),
        "code_state": session.code_state,
        "chat_history": session.chat_history[-50:]
    }


@router.post("/session/{session_id}/leave")
async def leave_collab_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Leave a collaboration session"""
    manager = get_collab_manager()
    session = manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    await manager.leave_session(session, current_user["id"])
    
    return {"success": True, "message": "Left session"}


@router.delete("/session/{session_id}")
async def end_collab_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """End a collaboration session (host only)"""
    manager = get_collab_manager()
    session = manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.host_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Only the host can end the session")
    
    await manager.close_session(session)
    
    return {"success": True, "message": "Session ended"}


@router.get("/layouts")
async def get_available_layouts():
    """Get available collaboration layouts"""
    return {
        "layouts": [
            {"id": "single", "name": "Single View", "description": "One shared screen", "max_users": 4},
            {"id": "split_2", "name": "Split Screen (2)", "description": "Side by side views", "max_users": 2},
            {"id": "split_4", "name": "Quad View (4)", "description": "N64-style 4-player split", "max_users": 4},
            {"id": "focus", "name": "Focus Mode", "description": "One driver, others watch", "max_users": 4}
        ]
    }


@router.websocket("/ws/{session_id}")
async def collab_websocket(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time collaboration with JWT authentication"""
    await websocket.accept()
    
    manager = get_collab_manager()
    session = manager.get_session(session_id)
    
    if not session:
        await websocket.send_json({"type": "error", "message": "Session not found"})
        await websocket.close()
        return
    
    user_id = None
    
    try:
        # First message should be authentication with JWT token
        auth_data = await websocket.receive_json()
        
        if auth_data.get("type") != "auth":
            await websocket.send_json({"type": "error", "message": "Authentication required. Send {type: 'auth', token: 'jwt_token'}"})
            await websocket.close()
            return
        
        # Verify JWT token
        token = auth_data.get("token")
        if not token:
            await websocket.send_json({"type": "error", "message": "JWT token required for authentication"})
            await websocket.close()
            return
        
        try:
            from auth import decode_token
            payload = decode_token(token)
            user_id = payload.get("sub")
            username = payload.get("username", "Anonymous")
            
            if not user_id:
                raise ValueError("Invalid token payload")
                
        except Exception as e:
            logger.warning(f"WebSocket auth failed: {e}")
            await websocket.send_json({"type": "error", "message": "Invalid or expired token"})
            await websocket.close()
            return
        
        color = auth_data.get("color")
        
        # Join the session
        success = await manager.join_session(session, user_id, username, websocket, color)
        
        if not success:
            await websocket.send_json({"type": "error", "message": "Session is full (max 4 collaborators)"})
            await websocket.close()
            return
        
        # Send initial state to the new participant
        await websocket.send_json({
            "type": "connected",
            "session_id": session.id,
            "project_id": session.project_id,
            "host_id": session.host_id,
            "is_host": user_id == session.host_id,
            "participants": list(session.participants.values()),
            "layout": session.layout,
            "code_state": session.code_state,
            "cursors": {uid: session.cursors.get(uid, {}) for uid in session.participants if uid != user_id},
            "chat_history": session.chat_history[-50:]
        })
        
        logger.info(f"User {username} ({user_id}) connected to session {session_id}")
        
        # Listen for messages
        while True:
            data = await websocket.receive_json()
            await manager.handle_message(session, user_id, data)
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for user {user_id}")
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
    finally:
        if user_id and session:
            await manager.leave_session(session, user_id)
