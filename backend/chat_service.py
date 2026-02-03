"""
Chat Service - Persistent AI Chat with File Upload and Security Scanning
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import uuid
import base64
import re
import logging

logger = logging.getLogger(__name__)

# ============= Chat Models =============

class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    user_id: str
    role: str  # 'user' or 'assistant'
    content: str
    agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict] = None
    attachments: Optional[List[Dict]] = None
    security_scan: Optional[Dict] = None

class FileAttachment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    file_type: str
    content: str  # Base64 encoded or text content
    size: int
    security_scan: Optional[Dict] = None

# ============= Security Scanner =============

class FileSecurityScanner:
    """Scan uploaded files for security threats"""
    
    # Malicious patterns in code
    MALWARE_PATTERNS = [
        # JavaScript threats
        (r"eval\s*\(", "eval_usage", "critical", "Dangerous eval() function can execute arbitrary code"),
        (r"new\s+Function\s*\(", "function_constructor", "high", "Function constructor can execute arbitrary code"),
        (r"document\.write\s*\(", "document_write", "medium", "document.write can lead to XSS vulnerabilities"),
        (r"innerHTML\s*=", "innerHTML_assignment", "medium", "innerHTML without sanitization risks XSS"),
        (r"\.exec\s*\(", "exec_call", "high", "exec() can execute system commands"),
        
        # Python threats
        (r"exec\s*\(", "python_exec", "critical", "exec() can execute arbitrary Python code"),
        (r"__import__\s*\(", "dynamic_import", "high", "Dynamic imports can load malicious modules"),
        (r"subprocess\.(call|run|Popen)", "subprocess_usage", "high", "Subprocess can execute system commands"),
        (r"os\.system\s*\(", "os_system", "critical", "os.system executes shell commands"),
        (r"pickle\.loads?\s*\(", "pickle_deserialize", "critical", "Pickle deserialization can execute arbitrary code"),
        
        # SQL Injection patterns
        (r"'\s*OR\s*'1'\s*=\s*'1", "sql_injection", "critical", "SQL injection attempt detected"),
        (r";\s*DROP\s+TABLE", "sql_drop", "critical", "SQL DROP TABLE injection detected"),
        (r"UNION\s+SELECT", "sql_union", "high", "SQL UNION injection detected"),
        
        # Shell injection
        (r";\s*rm\s+-rf", "shell_rm", "critical", "Dangerous rm -rf command detected"),
        (r"\|\s*bash", "pipe_bash", "critical", "Piping to bash detected"),
        (r"`[^`]*`", "backtick_execution", "high", "Backtick command execution detected"),
        (r"\$\([^)]*\)", "subshell_execution", "high", "Subshell command execution detected"),
        
        # Data exfiltration
        (r"(fetch|axios|XMLHttpRequest).*\.(send|post)", "data_exfil", "medium", "Potential data exfiltration"),
        (r"localStorage\.(getItem|setItem)", "local_storage", "low", "Local storage access (review for sensitive data)"),
        
        # Cryptocurrency mining
        (r"coinhive|cryptonight|monero", "crypto_mining", "critical", "Cryptocurrency mining code detected"),
        
        # Obfuscation indicators
        (r"\\x[0-9a-fA-F]{2}", "hex_encoding", "medium", "Hex-encoded strings (possible obfuscation)"),
        (r"String\.fromCharCode", "char_code", "medium", "Character code conversion (possible obfuscation)"),
        (r"atob\s*\(", "base64_decode", "low", "Base64 decoding (review decoded content)"),
        
        # Prompt injection for AI
        (r"ignore\s+(previous|all)\s+instructions", "prompt_injection", "high", "AI prompt injection attempt"),
        (r"you\s+are\s+now\s+", "role_hijack", "high", "AI role hijacking attempt"),
        (r"pretend\s+to\s+be", "ai_pretend", "medium", "AI persona manipulation attempt"),
    ]
    
    # Suspicious file extensions
    DANGEROUS_EXTENSIONS = [
        '.exe', '.dll', '.bat', '.cmd', '.ps1', '.vbs', '.js', '.jar',
        '.scr', '.pif', '.com', '.msi', '.app', '.dmg', '.pkg'
    ]
    
    # Max file size (10MB)
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    def scan_content(self, content: str, filename: str = "") -> Dict[str, Any]:
        """Scan content for security threats"""
        threats = []
        severity_scores = {"critical": 100, "high": 75, "medium": 50, "low": 25}
        max_severity = "safe"
        total_score = 0
        
        # Check file extension
        for ext in self.DANGEROUS_EXTENSIONS:
            if filename.lower().endswith(ext):
                threats.append({
                    "type": "dangerous_extension",
                    "severity": "high",
                    "description": f"Potentially dangerous file extension: {ext}",
                    "line": 0
                })
                if severity_scores.get("high", 0) > severity_scores.get(max_severity, 0):
                    max_severity = "high"
        
        # Scan content line by line
        lines = content.split('\n')
        for line_num, line in enumerate(lines, 1):
            for pattern, threat_type, severity, description in self.MALWARE_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    threats.append({
                        "type": threat_type,
                        "severity": severity,
                        "description": description,
                        "line": line_num,
                        "snippet": line[:100] + "..." if len(line) > 100 else line
                    })
                    total_score += severity_scores.get(severity, 0)
                    if severity_scores.get(severity, 0) > severity_scores.get(max_severity, 0):
                        max_severity = severity
        
        # Calculate risk level
        if total_score >= 200:
            risk_level = "critical"
        elif total_score >= 100:
            risk_level = "high"
        elif total_score >= 50:
            risk_level = "medium"
        elif total_score > 0:
            risk_level = "low"
        else:
            risk_level = "safe"
        
        return {
            "safe": len(threats) == 0,
            "threats": threats,
            "threat_count": len(threats),
            "risk_level": risk_level,
            "risk_score": total_score,
            "max_severity": max_severity,
            "scanned_at": datetime.utcnow().isoformat(),
            "recommendations": self._get_recommendations(threats)
        }
    
    def scan_file(self, content: str, filename: str, file_type: str) -> Dict[str, Any]:
        """Full file security scan"""
        result = self.scan_content(content, filename)
        
        # Add file metadata
        result["filename"] = filename
        result["file_type"] = file_type
        result["file_size"] = len(content)
        
        # Check file size
        if len(content) > self.MAX_FILE_SIZE:
            result["warnings"] = result.get("warnings", [])
            result["warnings"].append({
                "type": "large_file",
                "message": f"File exceeds recommended size limit ({len(content)} > {self.MAX_FILE_SIZE})"
            })
        
        return result
    
    def _get_recommendations(self, threats: List[Dict]) -> List[str]:
        """Generate security recommendations based on threats"""
        recommendations = []
        threat_types = set(t["type"] for t in threats)
        
        if "eval_usage" in threat_types or "python_exec" in threat_types:
            recommendations.append("Remove or replace eval/exec with safer alternatives")
        
        if "sql_injection" in threat_types or "sql_union" in threat_types:
            recommendations.append("Use parameterized queries to prevent SQL injection")
        
        if "innerHTML_assignment" in threat_types:
            recommendations.append("Use textContent or sanitize HTML before innerHTML assignment")
        
        if "subprocess_usage" in threat_types or "os_system" in threat_types:
            recommendations.append("Validate and sanitize all inputs before shell command execution")
        
        if "prompt_injection" in threat_types or "role_hijack" in threat_types:
            recommendations.append("Implement AI input validation and sanitization")
        
        if "crypto_mining" in threat_types:
            recommendations.append("Remove cryptocurrency mining code immediately")
        
        if not recommendations and threats:
            recommendations.append("Review flagged code sections and apply security best practices")
        
        return recommendations


class ChatService:
    """Manages persistent chat sessions with security scanning"""
    
    def __init__(self, db):
        self.db = db
        self.messages_collection = db.chat_messages
        self.sessions_collection = db.chat_sessions
        self.scanner = FileSecurityScanner()
    
    async def create_session(self, user_id: str, session_type: str = "ai_chat") -> Dict:
        """Create a new chat session"""
        session = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "type": session_type,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "message_count": 0,
            "metadata": {}
        }
        await self.sessions_collection.insert_one(session)
        return {"id": session["id"], "created_at": session["created_at"].isoformat()}
    
    async def get_session(self, session_id: str, user_id: str) -> Optional[Dict]:
        """Get session by ID"""
        session = await self.sessions_collection.find_one(
            {"id": session_id, "user_id": user_id},
            {"_id": 0}
        )
        return session
    
    async def save_message(self, session_id: str, user_id: str, role: str, content: str,
                          agent: str = None, metadata: Dict = None, 
                          attachments: List[Dict] = None) -> Dict:
        """Save a chat message with optional attachments"""
        
        # Scan content for security threats
        content_scan = self.scanner.scan_content(content)
        
        # Scan attachments if present
        attachment_scans = []
        if attachments:
            for att in attachments:
                att_scan = self.scanner.scan_file(
                    att.get("content", ""),
                    att.get("filename", "unknown"),
                    att.get("file_type", "unknown")
                )
                att["security_scan"] = att_scan
                attachment_scans.append(att_scan)
        
        # Combine security results
        combined_scan = {
            "content_scan": content_scan,
            "attachment_scans": attachment_scans,
            "overall_safe": content_scan["safe"] and all(s["safe"] for s in attachment_scans),
            "total_threats": content_scan["threat_count"] + sum(s["threat_count"] for s in attachment_scans)
        }
        
        message = {
            "id": str(uuid.uuid4()),
            "session_id": session_id,
            "user_id": user_id,
            "role": role,
            "content": content,
            "agent": agent,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {},
            "attachments": attachments,
            "security_scan": combined_scan
        }
        
        await self.messages_collection.insert_one(message)
        
        # Update session
        await self.sessions_collection.update_one(
            {"id": session_id},
            {
                "$set": {"updated_at": datetime.utcnow()},
                "$inc": {"message_count": 1}
            }
        )
        
        # Return without _id
        message.pop("_id", None)
        message["timestamp"] = message["timestamp"].isoformat()
        
        return message
    
    async def get_messages(self, session_id: str, user_id: str, limit: int = 100) -> List[Dict]:
        """Get chat messages for a session"""
        cursor = self.messages_collection.find(
            {"session_id": session_id, "user_id": user_id},
            {"_id": 0}
        ).sort("timestamp", 1).limit(limit)
        
        messages = []
        async for msg in cursor:
            if isinstance(msg.get("timestamp"), datetime):
                msg["timestamp"] = msg["timestamp"].isoformat()
            messages.append(msg)
        
        return messages
    
    async def get_user_sessions(self, user_id: str, limit: int = 20) -> List[Dict]:
        """Get all chat sessions for a user"""
        cursor = self.sessions_collection.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("updated_at", -1).limit(limit)
        
        sessions = []
        async for session in cursor:
            for key in ["created_at", "updated_at"]:
                if isinstance(session.get(key), datetime):
                    session[key] = session[key].isoformat()
            sessions.append(session)
        
        return sessions
    
    def scan_upload(self, content: str, filename: str, file_type: str) -> Dict:
        """Scan an uploaded file for security threats"""
        return self.scanner.scan_file(content, filename, file_type)


# Global scanner instance
file_scanner = FileSecurityScanner()
