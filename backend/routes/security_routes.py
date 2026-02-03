"""
Security Routes - Security dashboard, blocking, audit, threat analysis
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
import logging

from auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/security", tags=["Security"])

# These will be injected from main server
security_service = None
file_scanner = None


def init_security_routes(security_svc, scanner):
    """Initialize route dependencies"""
    global security_service, file_scanner
    security_service = security_svc
    file_scanner = scanner


@router.get("/dashboard")
async def get_security_dashboard(current_user: dict = Depends(get_current_user)):
    """Get comprehensive security dashboard data"""
    return security_service.get_dashboard_data()


@router.get("/health")
async def get_security_health(current_user: dict = Depends(get_current_user)):
    """Get AI Guardian security health analysis"""
    return security_service.guardian.analyze_system_health()


@router.get("/metrics")
async def get_security_metrics(current_user: dict = Depends(get_current_user)):
    """Get real-time security metrics"""
    return security_service.metrics.to_dict()


@router.get("/alerts")
async def get_security_alerts(current_user: dict = Depends(get_current_user)):
    """Get active security alerts"""
    health = security_service.guardian.analyze_system_health()
    return {
        "alerts": health["alerts"],
        "health_score": health["health_score"],
        "status": health["status"]
    }


@router.get("/audit-log")
async def get_audit_log(
    limit: int = 100,
    severity: str = None,
    event_type: str = None,
    current_user: dict = Depends(get_current_user)
):
    """Get security audit log with optional filtering"""
    return {
        "logs": security_service.audit_logger.get_logs(limit, severity, event_type),
        "total_entries": len(security_service.audit_logger.logs)
    }


@router.get("/blocked-ips")
async def get_blocked_ips(current_user: dict = Depends(get_current_user)):
    """Get list of blocked IP addresses"""
    return {
        "blocked_ips": security_service.ip_blocker.get_blocked_list(),
        "total_blocked": len(security_service.ip_blocker.blocked_ips)
    }


@router.post("/block-ip")
async def block_ip(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Manually block an IP address"""
    ip = data.get("ip")
    reason = data.get("reason", "manual_block")
    duration = data.get("duration_hours", 24)
    permanent = data.get("permanent", False)
    
    if not ip:
        raise HTTPException(status_code=400, detail="IP address is required")
    
    if permanent:
        await security_service.ip_blocker.auto_ban_ip(ip, f"Manual permanent ban: {reason}", "manual")
    else:
        security_service.ip_blocker.block_ip(ip, reason, duration)
    
    security_service.audit_logger.log(
        "manual_ip_block", 
        {"ip": ip, "reason": reason, "duration": duration, "permanent": permanent},
        "info",
        user_id=current_user.get("id")
    )
    
    return {"success": True, "message": f"IP {ip} blocked {'permanently' if permanent else f'for {duration} hours'}"}


@router.post("/unblock-ip")
async def unblock_ip(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Unblock an IP address"""
    ip = data.get("ip")
    if not ip:
        raise HTTPException(status_code=400, detail="IP address is required")
    
    success = await security_service.ip_blocker.unblock_ip(ip)
    if success:
        security_service.audit_logger.log(
            "manual_ip_unblock",
            {"ip": ip},
            "info", 
            user_id=current_user.get("id")
        )
        return {"success": True, "message": f"IP {ip} unblocked"}
    
    raise HTTPException(status_code=404, detail="IP not found in block list")


@router.get("/banned-ips")
async def get_banned_ips(current_user: dict = Depends(get_current_user)):
    """Get all banned IPs with details"""
    blocked_list = security_service.ip_blocker.get_blocked_list()
    stats = security_service.ip_blocker.get_stats()
    
    return {
        "banned_ips": blocked_list,
        "stats": stats,
        "auto_ban_config": {
            "threat_ban_duration_days": 7,
            "rate_limit_ban_duration_hours": 24,
            "brute_force_ban_duration_days": 3,
            "scanner_ban_duration_days": 30,
            "permanent_ban_after_bans": 3
        }
    }


@router.get("/auto-ban-config")
async def get_auto_ban_config():
    """Get current auto-ban configuration (public)"""
    from security_service import AUTO_BAN_CONFIG
    return {
        "enabled": AUTO_BAN_CONFIG["enabled"],
        "config": {
            "threat_ban_duration": f"{AUTO_BAN_CONFIG['threat_ban_duration'] // 86400} days",
            "rate_limit_violations_before_ban": AUTO_BAN_CONFIG["rate_limit_violations"],
            "rate_limit_ban_duration": f"{AUTO_BAN_CONFIG['rate_limit_ban_duration'] // 3600} hours",
            "brute_force_ban_duration": f"{AUTO_BAN_CONFIG['brute_force_ban_duration'] // 86400} days",
            "scanner_ban_duration": f"{AUTO_BAN_CONFIG['scanner_ban_duration'] // 86400} days",
            "permanent_ban_after": f"{AUTO_BAN_CONFIG['permanent_ban_threshold']} temporary bans"
        },
        "message": "Auto-ban is active. Malicious IPs are automatically banned based on threat detection."
    }


@router.post("/analyze-input")
async def analyze_input(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Analyze input text for threats"""
    content = data.get("content", "")
    return security_service.threat_detector.analyze_input(content)


@router.get("/brute-force-status")
async def get_brute_force_status():
    """Get current brute force protection status (public endpoint for status check)"""
    return {
        "protection_enabled": True,
        "config": {
            "max_failed_attempts": 5,
            "lockout_duration_seconds": 900,
            "ip_block_threshold": 20,
            "ip_block_duration_seconds": 3600
        },
        "message": "Brute force protection is active. Accounts are locked after 5 failed attempts for 15 minutes. IPs are blocked after 20 failed attempts for 1 hour."
    }


@router.post("/analyze-code")
async def analyze_code_security(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Analyze code for security vulnerabilities"""
    code = data.get("code", "")
    language = data.get("language", "javascript")
    return security_service.guardian.analyze_code_for_vulnerabilities(code, language)


@router.post("/validate-ai-response")
async def validate_ai_response(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Validate AI response for potential issues"""
    response = data.get("response", "")
    prompt = data.get("prompt", "")
    return security_service.guardian.validate_ai_response(response, prompt)
