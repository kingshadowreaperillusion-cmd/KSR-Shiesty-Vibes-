"""
Real-time Collaboration Service using WebSockets
Enables live split-screen coding sessions
"""

import asyncio
import json
import logging
from typing import Dict, Set, Optional
from datetime import datetime, timezone
from fastapi import WebSocket, WebSocketDisconnect
import uuid

logger = logging.getLogger(__name__)


class CollaborationSession:
    """Represents an active collaboration session"""
    
    def __init__(self, session_id: str, host_id: str, project_id: str):
        self.id = session_id
        self.host_id = host_id
        self.project_id = project_id
        self.created_at = datetime.now(timezone.utc)
        self.participants: Dict[str, dict] = {}  # user_id -> participant info
        self.connections: Dict[str, WebSocket] = {}  # user_id -> websocket
        self.code_state: Dict[str, str] = {}  # file_path -> content
        self.cursors: Dict[str, dict] = {}  # user_id -> cursor position
        self.chat_history: list = []
        self.layout = "single"
    
    def to_dict(self):
        return {
            "id": self.id,
            "host_id": self.host_id,
            "project_id": self.project_id,
            "created_at": self.created_at.isoformat(),
            "participants": list(self.participants.values()),
            "layout": self.layout,
            "participant_count": len(self.participants)
        }


class CollaborationManager:
    """Manages all active collaboration sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, CollaborationSession] = {}
        self.user_sessions: Dict[str, str] = {}  # user_id -> session_id
        self.session_codes: Dict[str, str] = {}  # 6-char code -> session_id
    
    def generate_code(self) -> str:
        """Generate a unique 6-character session code"""
        chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        while True:
            code = ''.join([chars[ord(c) % len(chars)] for c in uuid.uuid4().hex[:6]])
            if code not in self.session_codes:
                return code
    
    def create_session(self, host_id: str, project_id: str) -> tuple[CollaborationSession, str]:
        """Create a new collaboration session"""
        session_id = str(uuid.uuid4())
        code = self.generate_code()
        
        session = CollaborationSession(session_id, host_id, project_id)
        self.sessions[session_id] = session
        self.session_codes[code] = session_id
        
        logger.info(f"Created collab session {session_id} with code {code}")
        return session, code
    
    def get_session_by_code(self, code: str) -> Optional[CollaborationSession]:
        """Get session by its 6-character code"""
        session_id = self.session_codes.get(code.upper())
        if session_id:
            return self.sessions.get(session_id)
        return None
    
    def get_session(self, session_id: str) -> Optional[CollaborationSession]:
        """Get session by ID"""
        return self.sessions.get(session_id)
    
    async def join_session(
        self, 
        session: CollaborationSession, 
        user_id: str, 
        username: str,
        websocket: WebSocket,
        color: str = None
    ) -> bool:
        """Add a user to a session"""
        if len(session.participants) >= 4:
            return False  # Max 4 players
        
        # Assign color if not provided
        colors = ["#ef4444", "#3b82f6", "#22c55e", "#f59e0b", "#8b5cf6"]
        used_colors = [p.get("color") for p in session.participants.values()]
        if not color:
            color = next((c for c in colors if c not in used_colors), colors[0])
        
        participant = {
            "id": user_id,
            "username": username,
            "color": color,
            "is_host": user_id == session.host_id,
            "joined_at": datetime.now(timezone.utc).isoformat(),
            "cursor": {"line": 1, "column": 1, "file": None}
        }
        
        session.participants[user_id] = participant
        session.connections[user_id] = websocket
        self.user_sessions[user_id] = session.id
        
        # Notify others
        await self.broadcast(session, {
            "type": "user_joined",
            "user": participant,
            "participants": list(session.participants.values())
        }, exclude=user_id)
        
        logger.info(f"User {username} joined session {session.id}")
        return True
    
    async def leave_session(self, session: CollaborationSession, user_id: str):
        """Remove a user from a session"""
        if user_id in session.participants:
            username = session.participants[user_id].get("username", "Unknown")
            del session.participants[user_id]
            
            if user_id in session.connections:
                del session.connections[user_id]
            
            if user_id in self.user_sessions:
                del self.user_sessions[user_id]
            
            if user_id in session.cursors:
                del session.cursors[user_id]
            
            # If host leaves or no participants, close session
            if user_id == session.host_id or len(session.participants) == 0:
                await self.close_session(session)
            else:
                # Notify others
                await self.broadcast(session, {
                    "type": "user_left",
                    "user_id": user_id,
                    "username": username,
                    "participants": list(session.participants.values())
                })
            
            logger.info(f"User {username} left session {session.id}")
    
    async def close_session(self, session: CollaborationSession):
        """Close a session and disconnect all users"""
        # Notify all users
        await self.broadcast(session, {
            "type": "session_closed",
            "message": "Session has been closed"
        })
        
        # Clean up
        session_id = session.id
        code_to_remove = None
        for code, sid in self.session_codes.items():
            if sid == session_id:
                code_to_remove = code
                break
        
        if code_to_remove:
            del self.session_codes[code_to_remove]
        
        for user_id in list(session.participants.keys()):
            if user_id in self.user_sessions:
                del self.user_sessions[user_id]
        
        if session_id in self.sessions:
            del self.sessions[session_id]
        
        logger.info(f"Closed session {session_id}")
    
    async def broadcast(self, session: CollaborationSession, message: dict, exclude: str = None):
        """Broadcast a message to all participants except excluded user"""
        disconnected = []
        
        for user_id, websocket in session.connections.items():
            if user_id == exclude:
                continue
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Failed to send to {user_id}: {e}")
                disconnected.append(user_id)
        
        # Clean up disconnected users
        for user_id in disconnected:
            await self.leave_session(session, user_id)
    
    async def handle_message(self, session: CollaborationSession, user_id: str, data: dict):
        """Handle incoming WebSocket message"""
        msg_type = data.get("type")
        
        if msg_type == "cursor_move":
            # Update cursor position
            session.cursors[user_id] = {
                "line": data.get("line", 1),
                "column": data.get("column", 1),
                "file": data.get("file")
            }
            if user_id in session.participants:
                session.participants[user_id]["cursor"] = session.cursors[user_id]
            
            await self.broadcast(session, {
                "type": "cursor_update",
                "user_id": user_id,
                "cursor": session.cursors[user_id]
            }, exclude=user_id)
        
        elif msg_type == "code_change":
            # Sync code changes
            file_path = data.get("file")
            content = data.get("content")
            
            if file_path and content is not None:
                session.code_state[file_path] = content
                
                await self.broadcast(session, {
                    "type": "code_sync",
                    "user_id": user_id,
                    "file": file_path,
                    "content": content,
                    "change": data.get("change")  # Optional delta for OT
                }, exclude=user_id)
        
        elif msg_type == "chat":
            # Chat message
            message = {
                "id": str(uuid.uuid4()),
                "user_id": user_id,
                "username": session.participants.get(user_id, {}).get("username", "Unknown"),
                "message": data.get("message", ""),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            session.chat_history.append(message)
            
            await self.broadcast(session, {
                "type": "chat_message",
                **message
            })
        
        elif msg_type == "layout_change":
            # Change screen layout
            if user_id == session.host_id:  # Only host can change layout
                session.layout = data.get("layout", "single")
                await self.broadcast(session, {
                    "type": "layout_updated",
                    "layout": session.layout
                })
        
        elif msg_type == "ping":
            # Keep-alive ping
            websocket = session.connections.get(user_id)
            if websocket:
                await websocket.send_json({"type": "pong"})


# Global instance
collab_manager = CollaborationManager()


def get_collab_manager() -> CollaborationManager:
    return collab_manager
