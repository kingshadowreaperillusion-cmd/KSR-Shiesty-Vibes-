"""
Chat Routes - Persistent chat sessions with file uploads and security scanning
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
import logging

from auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])

# These will be injected from main server
chat_service = None
file_scanner = None
security_service = None


def init_chat_routes(chat_svc, scanner, security_svc):
    """Initialize route dependencies"""
    global chat_service, file_scanner, security_service
    chat_service = chat_svc
    file_scanner = scanner
    security_service = security_svc


@router.post("/sessions")
async def create_chat_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new chat session"""
    session_type = data.get("type", "ai_chat")
    session = await chat_service.create_session(current_user["id"], session_type)
    return {"success": True, "session": session}


@router.get("/sessions")
async def get_chat_sessions(
    current_user: dict = Depends(get_current_user)
):
    """Get all chat sessions for current user"""
    sessions = await chat_service.get_user_sessions(current_user["id"])
    return {"success": True, "sessions": sessions}


@router.get("/sessions/{session_id}")
async def get_chat_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific chat session"""
    session = await chat_service.get_session(session_id, current_user["id"])
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True, "session": session}


@router.get("/sessions/{session_id}/messages")
async def get_chat_messages(
    session_id: str,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get messages for a chat session"""
    messages = await chat_service.get_messages(session_id, current_user["id"], limit)
    return {"success": True, "messages": messages, "count": len(messages)}


@router.post("/sessions/{session_id}/messages")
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


@router.post("/scan-file")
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
    if security_service:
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


@router.post("/analyze-upload")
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
