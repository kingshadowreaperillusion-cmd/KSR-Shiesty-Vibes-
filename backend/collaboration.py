"""
Live Collaboration System for KSR Shiesty Vibes IDE
Real-time multi-user/AI collaboration with invite links

Features:
- Invite links with expiration
- Real users and AI entities
- Kick functionality
- Session management
"""

import os
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta
from uuid import uuid4
import secrets
import hashlib

logger = logging.getLogger(__name__)

# Active collaboration sessions
ACTIVE_SESSIONS: Dict[str, Dict] = {}

# Invite links
INVITE_LINKS: Dict[str, Dict] = {}

# Predefined AI Collaborators
AI_COLLABORATORS = {
    "omega": {
        "id": "ai_omega",
        "name": "Omega",
        "type": "ai",
        "role": "Code Optimizer",
        "icon": "⚡",
        "color": "#f59e0b",
        "specialty": "Performance optimization, code refactoring, efficiency improvements",
        "auto_actions": ["optimize", "refactor", "simplify"]
    },
    "cybersarges": {
        "id": "ai_cybersarges",
        "name": "Cybersarges",
        "type": "ai", 
        "role": "Security Auditor",
        "icon": "🔐",
        "color": "#ef4444",
        "specialty": "Security audits, vulnerability detection, hardening",
        "auto_actions": ["audit", "secure", "validate"]
    },
    "code_genie": {
        "id": "ai_code_genie",
        "name": "Code Genie",
        "type": "ai",
        "role": "Pattern Advisor",
        "icon": "🧞",
        "color": "#8b5cf6",
        "specialty": "Best practices, design patterns, code quality suggestions",
        "auto_actions": ["suggest", "improve", "recommend"]
    },
    "shadow_coder": {
        "id": "ai_shadow_coder",
        "name": "Shadow Coder",
        "type": "ai",
        "role": "Parallel Implementer",
        "icon": "👤",
        "color": "#1e293b",
        "specialty": "Parallel code writing, feature implementation",
        "auto_actions": ["implement", "build", "create"]
    }
}


class CollaborationSession:
    """Manages a live collaboration session"""
    
    def __init__(self, session_id: str, owner_id: str, project_id: str):
        self.session_id = session_id
        self.owner_id = owner_id
        self.project_id = project_id
        self.created_at = datetime.now(timezone.utc)
        self.participants: Dict[str, Dict] = {}
        self.layout = "single"  # single, split2, split3, split4
        self.sync_mode = True  # All windows synced by default
        self.speed = 1.0  # 0.5x, 1x, 2x, 4x (Sonic mode!)
        self.paused = False
        self.activity_log: List[Dict] = []
        
        # Add owner as first participant
        self.add_participant({
            "id": owner_id,
            "name": "Owner",
            "type": "human",
            "role": "Host",
            "icon": "👑",
            "color": "#a855f7",
            "window": 0,
            "synced": True,
            "paused": False
        })
    
    def add_participant(self, participant: Dict) -> Dict:
        """Add a participant to the session"""
        participant["joined_at"] = datetime.now(timezone.utc).isoformat()
        participant["window"] = len(self.participants)
        participant["synced"] = True
        participant["paused"] = False
        self.participants[participant["id"]] = participant
        
        self._log_activity("join", participant["name"], f"{participant['name']} joined the session")
        self._update_layout()
        
        return participant
    
    def remove_participant(self, participant_id: str, reason: str = "left") -> bool:
        """Remove/kick a participant"""
        if participant_id in self.participants:
            name = self.participants[participant_id]["name"]
            del self.participants[participant_id]
            self._log_activity("leave", name, f"{name} {reason} the session")
            self._update_layout()
            return True
        return False
    
    def _update_layout(self):
        """Auto-update layout based on participant count"""
        count = len(self.participants)
        if count == 1:
            self.layout = "single"
        elif count == 2:
            self.layout = "split2"
        elif count == 3:
            self.layout = "split3"
        elif count >= 4:
            self.layout = "split4"
        
        # Reassign windows
        for i, (pid, p) in enumerate(self.participants.items()):
            p["window"] = i % 4  # Max 4 windows
    
    def toggle_pause(self, participant_id: Optional[str] = None) -> Dict:
        """Toggle pause for a participant or all (double-click behavior)"""
        if participant_id:
            if participant_id in self.participants:
                self.participants[participant_id]["paused"] = not self.participants[participant_id]["paused"]
                return {"participant": participant_id, "paused": self.participants[participant_id]["paused"]}
        else:
            # Toggle all
            self.paused = not self.paused
            for p in self.participants.values():
                if p["synced"]:
                    p["paused"] = self.paused
            return {"all": True, "paused": self.paused}
        return {}
    
    def toggle_sync(self, participant_id: str) -> Dict:
        """Toggle sync for a participant (double-click main)"""
        if participant_id in self.participants:
            self.participants[participant_id]["synced"] = not self.participants[participant_id]["synced"]
            return {"participant": participant_id, "synced": self.participants[participant_id]["synced"]}
        return {}
    
    def set_speed(self, speed: float) -> Dict:
        """Set coding speed (Sonic mode!)"""
        valid_speeds = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0]  # 8x = Sonic.exe mode!
        if speed in valid_speeds:
            self.speed = speed
            speed_name = {0.25: "Slow-mo", 0.5: "Careful", 1.0: "Normal", 2.0: "Fast", 4.0: "Turbo", 8.0: "🔥 SONIC.EXE 🔥"}
            self._log_activity("speed", "System", f"Speed set to {speed_name.get(speed, speed)}x")
            return {"speed": speed, "name": speed_name.get(speed)}
        return {"error": "Invalid speed"}
    
    def _log_activity(self, action: str, actor: str, message: str):
        """Log session activity"""
        self.activity_log.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "actor": actor,
            "message": message
        })
        # Keep last 100 entries
        if len(self.activity_log) > 100:
            self.activity_log = self.activity_log[-100:]
    
    def to_dict(self) -> Dict:
        """Convert session to dictionary"""
        return {
            "session_id": self.session_id,
            "owner_id": self.owner_id,
            "project_id": self.project_id,
            "created_at": self.created_at.isoformat(),
            "participants": self.participants,
            "layout": self.layout,
            "sync_mode": self.sync_mode,
            "speed": self.speed,
            "paused": self.paused,
            "participant_count": len(self.participants),
            "activity_log": self.activity_log[-10:]  # Last 10 activities
        }


def create_session(owner_id: str, project_id: str) -> Dict:
    """Create a new collaboration session"""
    session_id = f"collab_{uuid4().hex[:12]}"
    session = CollaborationSession(session_id, owner_id, project_id)
    ACTIVE_SESSIONS[session_id] = session
    
    return {
        "success": True,
        "session": session.to_dict()
    }


def create_invite_link(session_id: str, owner_id: str, expires_in_hours: int = 24) -> Dict:
    """Create an invite link for a session"""
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return {"error": "Session not found"}
    
    if session.owner_id != owner_id:
        return {"error": "Only owner can create invites"}
    
    # Generate secure invite code
    invite_code = secrets.token_urlsafe(16)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)
    
    INVITE_LINKS[invite_code] = {
        "session_id": session_id,
        "created_by": owner_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "expires_at": expires_at.isoformat(),
        "used_count": 0,
        "max_uses": 10  # Can be customized
    }
    
    return {
        "success": True,
        "invite_code": invite_code,
        "expires_at": expires_at.isoformat(),
        "link": f"/join/{invite_code}"
    }


def join_session_with_invite(invite_code: str, user_info: Dict) -> Dict:
    """Join a session using an invite link"""
    invite = INVITE_LINKS.get(invite_code)
    if not invite:
        return {"error": "Invalid invite link"}
    
    # Check expiration
    expires_at = datetime.fromisoformat(invite["expires_at"].replace('Z', '+00:00'))
    if datetime.now(timezone.utc) > expires_at:
        del INVITE_LINKS[invite_code]
        return {"error": "Invite link has expired"}
    
    # Check max uses
    if invite["used_count"] >= invite["max_uses"]:
        return {"error": "Invite link has reached maximum uses"}
    
    session = ACTIVE_SESSIONS.get(invite["session_id"])
    if not session:
        return {"error": "Session no longer exists"}
    
    # Add participant
    participant = session.add_participant({
        "id": user_info.get("id", f"user_{uuid4().hex[:8]}"),
        "name": user_info.get("name", "Guest"),
        "type": user_info.get("type", "human"),
        "role": user_info.get("role", "Collaborator"),
        "icon": user_info.get("icon", "👤"),
        "color": user_info.get("color", "#64748b")
    })
    
    invite["used_count"] += 1
    
    return {
        "success": True,
        "session": session.to_dict(),
        "participant": participant
    }


def invite_ai_collaborator(session_id: str, owner_id: str, ai_name: str) -> Dict:
    """Invite an AI collaborator to the session"""
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return {"error": "Session not found"}
    
    if session.owner_id != owner_id:
        return {"error": "Only owner can invite AI collaborators"}
    
    ai_info = AI_COLLABORATORS.get(ai_name.lower())
    if not ai_info:
        return {"error": f"Unknown AI: {ai_name}", "available": list(AI_COLLABORATORS.keys())}
    
    # Check if already in session
    if ai_info["id"] in session.participants:
        return {"error": f"{ai_info['name']} is already in the session"}
    
    participant = session.add_participant({
        "id": ai_info["id"],
        "name": ai_info["name"],
        "type": "ai",
        "role": ai_info["role"],
        "icon": ai_info["icon"],
        "color": ai_info["color"],
        "specialty": ai_info["specialty"],
        "auto_actions": ai_info["auto_actions"]
    })
    
    return {
        "success": True,
        "session": session.to_dict(),
        "ai_participant": participant
    }


def kick_participant(session_id: str, owner_id: str, participant_id: str) -> Dict:
    """Kick a participant from the session"""
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return {"error": "Session not found"}
    
    if session.owner_id != owner_id:
        return {"error": "Only owner can kick participants"}
    
    if participant_id == owner_id:
        return {"error": "Cannot kick yourself"}
    
    if session.remove_participant(participant_id, "was kicked from"):
        return {
            "success": True,
            "session": session.to_dict(),
            "kicked": participant_id
        }
    
    return {"error": "Participant not found"}


def get_session(session_id: str) -> Optional[Dict]:
    """Get session info"""
    session = ACTIVE_SESSIONS.get(session_id)
    if session:
        return {"success": True, "session": session.to_dict()}
    return None


def end_session(session_id: str, owner_id: str) -> Dict:
    """End a collaboration session"""
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return {"error": "Session not found"}
    
    if session.owner_id != owner_id:
        return {"error": "Only owner can end session"}
    
    del ACTIVE_SESSIONS[session_id]
    
    # Clean up related invites
    to_delete = [code for code, inv in INVITE_LINKS.items() if inv["session_id"] == session_id]
    for code in to_delete:
        del INVITE_LINKS[code]
    
    return {"success": True, "message": "Session ended"}


def get_available_ai_collaborators() -> Dict:
    """Get list of available AI collaborators"""
    return {
        "success": True,
        "collaborators": {
            name: {
                "name": info["name"],
                "icon": info["icon"],
                "role": info["role"],
                "specialty": info["specialty"],
                "color": info["color"]
            }
            for name, info in AI_COLLABORATORS.items()
        }
    }


# Layout configurations for frontend
LAYOUT_CONFIGS = {
    "single": {
        "name": "Single Player",
        "grid": "1x1",
        "windows": [{"x": 0, "y": 0, "w": 100, "h": 100}]
    },
    "split2": {
        "name": "Split Screen",
        "grid": "2x1",
        "windows": [
            {"x": 0, "y": 0, "w": 50, "h": 100},
            {"x": 50, "y": 0, "w": 50, "h": 100}
        ]
    },
    "split3": {
        "name": "Trifecta",
        "grid": "triangle",
        "windows": [
            {"x": 25, "y": 0, "w": 50, "h": 50, "shape": "top"},      # Top center
            {"x": 0, "y": 50, "w": 50, "h": 50, "shape": "bottom-left"},   # Bottom left
            {"x": 50, "y": 50, "w": 50, "h": 50, "shape": "bottom-right"}  # Bottom right
        ],
        "special": "angular_trifecta"
    },
    "split4": {
        "name": "Quad Screen",
        "grid": "2x2",
        "windows": [
            {"x": 0, "y": 0, "w": 50, "h": 50},    # Top left
            {"x": 50, "y": 0, "w": 50, "h": 50},   # Top right
            {"x": 0, "y": 50, "w": 50, "h": 50},   # Bottom left
            {"x": 50, "y": 50, "w": 50, "h": 50}   # Bottom right
        ]
    }
}


def get_layout_config(layout: str) -> Dict:
    """Get layout configuration"""
    return LAYOUT_CONFIGS.get(layout, LAYOUT_CONFIGS["single"])
