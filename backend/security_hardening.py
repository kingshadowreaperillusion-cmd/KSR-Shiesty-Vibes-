"""
Security Hardening Module
Comprehensive protection against common vulnerabilities and exploits
"""

import re
import time
import hashlib
import logging
from typing import Dict, List, Optional, Set
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from functools import wraps
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

# ==================== Rate Limiting ====================

class AdvancedRateLimiter:
    """
    Multi-tier rate limiting with endpoint-specific limits
    Prevents API abuse, brute force, and DDoS attempts
    """
    
    # Default limits per endpoint category (requests per minute)
    LIMITS = {
        "auth": 10,           # Login, register, password reset
        "payment": 20,        # Payment endpoints
        "api_write": 60,      # POST/PUT/DELETE operations
        "api_read": 200,      # GET operations
        "ai": 30,             # AI/agent endpoints (expensive)
        "upload": 10,         # File uploads
        "admin": 100,         # Admin endpoints
        "default": 100        # Default fallback
    }
    
    # Burst allowance (extra requests allowed in short burst)
    BURST_MULTIPLIER = 1.5
    
    def __init__(self):
        self.requests: Dict[str, List[float]] = defaultdict(list)
        self.blocked_ips: Dict[str, float] = {}
        self.violation_counts: Dict[str, int] = defaultdict(int)
        self.window_seconds = 60
    
    def _get_endpoint_category(self, path: str, method: str) -> str:
        """Categorize endpoint for rate limiting"""
        path_lower = path.lower()
        
        if "/auth/" in path_lower:
            return "auth"
        elif "/payment" in path_lower or "/stripe" in path_lower or "/paypal" in path_lower:
            return "payment"
        elif "/ai/" in path_lower or "/agent" in path_lower:
            return "ai"
        elif "/upload" in path_lower or "/file" in path_lower:
            return "upload"
        elif "/admin" in path_lower:
            return "admin"
        elif method in ["POST", "PUT", "DELETE", "PATCH"]:
            return "api_write"
        else:
            return "api_read"
    
    def _cleanup_old_requests(self, key: str, now: float):
        """Remove requests outside the time window"""
        cutoff = now - self.window_seconds
        self.requests[key] = [t for t in self.requests[key] if t > cutoff]
    
    def check_rate_limit(self, ip: str, path: str, method: str, user_id: str = None) -> Dict:
        """
        Check if request should be rate limited
        Returns: {"allowed": bool, "remaining": int, "reset_in": int}
        """
        now = time.time()
        
        # Check if IP is temporarily blocked
        if ip in self.blocked_ips:
            if now < self.blocked_ips[ip]:
                return {
                    "allowed": False,
                    "reason": "IP temporarily blocked due to abuse",
                    "reset_in": int(self.blocked_ips[ip] - now)
                }
            else:
                del self.blocked_ips[ip]
        
        category = self._get_endpoint_category(path, method)
        limit = self.LIMITS.get(category, self.LIMITS["default"])
        burst_limit = int(limit * self.BURST_MULTIPLIER)
        
        # Create composite key (IP + user if authenticated)
        key = f"{ip}:{category}"
        if user_id:
            key = f"{user_id}:{category}"
        
        self._cleanup_old_requests(key, now)
        
        request_count = len(self.requests[key])
        
        if request_count >= burst_limit:
            # Exceeded burst limit - potential abuse
            self.violation_counts[ip] += 1
            
            if self.violation_counts[ip] >= 5:
                # Block IP for 15 minutes after 5 violations
                self.blocked_ips[ip] = now + 900
                logger.warning(f"IP {ip} blocked for rate limit abuse")
            
            return {
                "allowed": False,
                "reason": f"Rate limit exceeded for {category} endpoints",
                "remaining": 0,
                "reset_in": self.window_seconds
            }
        
        # Record this request
        self.requests[key].append(now)
        
        return {
            "allowed": True,
            "remaining": burst_limit - request_count - 1,
            "reset_in": self.window_seconds
        }


# ==================== Input Sanitization ====================

class InputSanitizer:
    """
    Sanitize and validate user inputs to prevent injection attacks
    """
    
    # Dangerous patterns for NoSQL injection
    NOSQL_PATTERNS = [
        r'\$where',
        r'\$gt',
        r'\$lt',
        r'\$ne',
        r'\$regex',
        r'\$or',
        r'\$and',
        r'\$exists',
        r'\$type',
        r'\$expr',
        r'{\s*"\$',
        r"{\s*'\$",
    ]
    
    # XSS patterns
    XSS_PATTERNS = [
        r'<script[^>]*>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe',
        r'<object',
        r'<embed',
        r'<form[^>]*action',
        r'expression\s*\(',
        r'url\s*\([^)]*javascript',
    ]
    
    # Path traversal patterns
    PATH_TRAVERSAL_PATTERNS = [
        r'\.\.',
        r'%2e%2e',
        r'%252e%252e',
        r'/etc/',
        r'/proc/',
        r'c:\\',
        r'\\\\',
    ]
    
    @classmethod
    def check_nosql_injection(cls, value: str) -> bool:
        """Check for NoSQL injection attempts"""
        if not isinstance(value, str):
            return False
        for pattern in cls.NOSQL_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        return False
    
    @classmethod
    def check_xss(cls, value: str) -> bool:
        """Check for XSS attempts"""
        if not isinstance(value, str):
            return False
        for pattern in cls.XSS_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        return False
    
    @classmethod
    def check_path_traversal(cls, value: str) -> bool:
        """Check for path traversal attempts"""
        if not isinstance(value, str):
            return False
        for pattern in cls.PATH_TRAVERSAL_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        return False
    
    @classmethod
    def sanitize_string(cls, value: str, max_length: int = 10000) -> str:
        """Sanitize string input"""
        if not isinstance(value, str):
            return str(value)[:max_length]
        
        # Truncate
        value = value[:max_length]
        
        # Remove null bytes
        value = value.replace('\x00', '')
        
        # Basic HTML entity encoding for display
        value = value.replace('<', '&lt;').replace('>', '&gt;')
        
        return value
    
    @classmethod
    def validate_input(cls, data: dict, context: str = "general") -> Dict:
        """
        Validate input data for security issues
        Returns: {"safe": bool, "issues": list}
        """
        issues = []
        
        def check_value(key: str, value):
            if isinstance(value, str):
                if cls.check_nosql_injection(value):
                    issues.append(f"NoSQL injection attempt in '{key}'")
                if cls.check_xss(value):
                    issues.append(f"XSS attempt in '{key}'")
                if context == "file" and cls.check_path_traversal(value):
                    issues.append(f"Path traversal attempt in '{key}'")
            elif isinstance(value, dict):
                for k, v in value.items():
                    check_value(f"{key}.{k}", v)
            elif isinstance(value, list):
                for i, v in enumerate(value):
                    check_value(f"{key}[{i}]", v)
        
        for key, value in data.items():
            check_value(key, value)
        
        return {
            "safe": len(issues) == 0,
            "issues": issues
        }


# ==================== Request Fingerprinting ====================

class RequestFingerprinter:
    """
    Fingerprint requests to detect automated attacks and suspicious patterns
    """
    
    def __init__(self):
        self.fingerprints: Dict[str, List[Dict]] = defaultdict(list)
        self.suspicious_ips: Set[str] = set()
    
    def fingerprint_request(self, request: Request) -> str:
        """Generate a fingerprint for the request"""
        components = [
            request.headers.get("user-agent", ""),
            request.headers.get("accept-language", ""),
            request.headers.get("accept-encoding", ""),
            request.headers.get("accept", ""),
        ]
        
        fingerprint = hashlib.md5("|".join(components).encode()).hexdigest()[:16]
        return fingerprint
    
    def analyze_request(self, request: Request, ip: str) -> Dict:
        """
        Analyze request for suspicious patterns
        Returns: {"suspicious": bool, "reason": str}
        """
        fingerprint = self.fingerprint_request(request)
        user_agent = request.headers.get("user-agent", "")
        
        # Check for missing/suspicious user agent
        if not user_agent or len(user_agent) < 10:
            return {"suspicious": True, "reason": "Missing or invalid User-Agent"}
        
        # Check for known bad bots
        bad_bots = ["sqlmap", "nikto", "nmap", "masscan", "zgrab", "python-requests"]
        for bot in bad_bots:
            if bot.lower() in user_agent.lower():
                self.suspicious_ips.add(ip)
                return {"suspicious": True, "reason": f"Known scanner detected: {bot}"}
        
        # Check for rapid fingerprint changes (bot rotating user agents)
        now = time.time()
        recent = [f for f in self.fingerprints[ip] if now - f["time"] < 60]
        unique_fingerprints = set(f["fp"] for f in recent)
        
        if len(unique_fingerprints) > 5:
            self.suspicious_ips.add(ip)
            return {"suspicious": True, "reason": "Rapid user-agent rotation detected"}
        
        # Record fingerprint
        self.fingerprints[ip].append({"fp": fingerprint, "time": now})
        
        # Cleanup old entries
        self.fingerprints[ip] = [f for f in self.fingerprints[ip] if now - f["time"] < 300]
        
        return {"suspicious": False}


# ==================== Payment Fraud Prevention ====================

class PaymentFraudDetector:
    """
    Detect and prevent payment fraud attempts
    """
    
    def __init__(self, db=None):
        self.db = db
        self.failed_payments: Dict[str, List[float]] = defaultdict(list)
        self.payment_velocity: Dict[str, List[float]] = defaultdict(list)
    
    def check_payment_velocity(self, user_id: str, ip: str, amount: float) -> Dict:
        """
        Check for suspicious payment patterns
        - Multiple failed payments
        - Rapid successive payments
        - Unusual amounts
        """
        now = time.time()
        issues = []
        
        # Check failed payment history
        key = f"{user_id}:{ip}"
        recent_failures = [t for t in self.failed_payments[key] if now - t < 3600]
        
        if len(recent_failures) >= 3:
            issues.append("Multiple failed payment attempts in the last hour")
        
        # Check payment velocity (more than 5 payments in 10 minutes is suspicious)
        recent_payments = [t for t in self.payment_velocity[key] if now - t < 600]
        
        if len(recent_payments) >= 5:
            issues.append("Unusual payment velocity detected")
        
        # Check for unusual amounts
        if amount <= 0:
            issues.append("Invalid payment amount")
        elif amount > 1000:
            issues.append("Unusually high payment amount - requires review")
        
        return {
            "allowed": len([i for i in issues if "requires review" not in i]) == 0,
            "requires_review": any("requires review" in i for i in issues),
            "issues": issues
        }
    
    def record_payment_attempt(self, user_id: str, ip: str, success: bool):
        """Record a payment attempt for fraud detection"""
        now = time.time()
        key = f"{user_id}:{ip}"
        
        if success:
            self.payment_velocity[key].append(now)
            # Cleanup old entries
            self.payment_velocity[key] = [t for t in self.payment_velocity[key] if now - t < 3600]
        else:
            self.failed_payments[key].append(now)
            self.failed_payments[key] = [t for t in self.failed_payments[key] if now - t < 3600]


# ==================== Security Middleware ====================

# Global instances
rate_limiter = AdvancedRateLimiter()
fingerprinter = RequestFingerprinter()
fraud_detector = PaymentFraudDetector()


async def security_middleware(request: Request, call_next):
    """
    Comprehensive security middleware
    Apply to all requests
    """
    # Get client IP
    ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if "," in ip:
        ip = ip.split(",")[0].strip()
    
    path = request.url.path
    method = request.method
    
    # Skip health checks and security health endpoint
    if path in ["/api/health", "/health", "/", "/api/security/health"]:
        return await call_next(request)
    
    # 1. Request fingerprinting
    fp_result = fingerprinter.analyze_request(request, ip)
    if fp_result["suspicious"]:
        logger.warning(f"Suspicious request from {ip}: {fp_result['reason']}")
        # Don't block yet, just log - could add blocking for repeat offenders
    
    # 2. Rate limiting
    user_id = None  # Would need to extract from token if needed
    rate_result = rate_limiter.check_rate_limit(ip, path, method, user_id)
    
    if not rate_result["allowed"]:
        logger.warning(f"Rate limit exceeded for {ip} on {path}")
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "detail": rate_result["reason"],
                "retry_after": rate_result["reset_in"]
            },
            headers={"Retry-After": str(rate_result["reset_in"])}
        )
    
    # 3. Add security headers to response
    response = await call_next(request)
    
    # Security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Rate-Limit-Remaining"] = str(rate_result.get("remaining", 0))
    
    # Additional security headers
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(self), camera=()"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    
    # Content Security Policy (allow inline for React, restrict external)
    csp = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data: https: blob:; "
        "connect-src 'self' https: wss:; "
        "frame-ancestors 'none';"
    )
    response.headers["Content-Security-Policy"] = csp
    
    return response


# ==================== Utility Functions ====================

def validate_request_data(data: dict, context: str = "general"):
    """
    Decorator/helper to validate request data
    Raises HTTPException if malicious input detected
    """
    result = InputSanitizer.validate_input(data, context)
    
    if not result["safe"]:
        logger.warning(f"Malicious input detected: {result['issues']}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid input detected"
        )
    
    return True


def require_admin(current_user: dict):
    """Helper to check admin access"""
    if not current_user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )


def get_security_status() -> Dict:
    """Get current security status for admin dashboard"""
    return {
        "rate_limiter": {
            "blocked_ips": len(rate_limiter.blocked_ips),
            "active_violations": sum(rate_limiter.violation_counts.values())
        },
        "fingerprinter": {
            "suspicious_ips": len(fingerprinter.suspicious_ips)
        },
        "fraud_detector": {
            "tracked_users": len(fraud_detector.failed_payments)
        }
    }
