"""
Security Middleware for FastAPI
Integrates security checks into request processing pipeline
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import time
import logging

from security_service import security_service

logger = logging.getLogger(__name__)


class SecurityMiddleware(BaseHTTPMiddleware):
    """
    Comprehensive security middleware that:
    - Validates all incoming requests
    - Enforces rate limiting
    - Detects and blocks threats
    - Logs security events
    """
    
    # Endpoints to skip security completely (health checks only)
    SKIP_ENDPOINTS = ["/health", "/api/health", "/api/ping", "/favicon.ico", "/api/security/health"]
    # Auth endpoints use custom rate limiting (handled in auth_routes)
    AUTH_ENDPOINTS = ["/api/auth/login", "/api/auth/register", "/api/auth/bootstrap"]
    # Skip body scanning for endpoints that handle code content legitimately
    SKIP_BODY_SCAN_ENDPOINTS = [
        "/api/chat/", 
        "/api/security/", 
        "/api/auth/",
        "/api/projects/",  # Project and file operations contain code
        "/api/ai/",        # AI endpoints send code context
        "/api/execute",    # Code execution endpoint
    ]
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Get client info
        client_ip = self._get_client_ip(request)
        endpoint = request.url.path
        method = request.method
        user_agent = request.headers.get("user-agent", "")
        
        # Skip security for health checks
        if endpoint in self.SKIP_ENDPOINTS:
            response = await call_next(request)
            return response
        
        # Check if endpoint handles its own body scanning
        skip_body_scan = any(endpoint.startswith(skip) for skip in self.SKIP_BODY_SCAN_ENDPOINTS)
        
        # Get request body for POST/PUT/PATCH (unless skipping body scan)
        body = ""
        if method in ["POST", "PUT", "PATCH"] and not skip_body_scan:
            try:
                body_bytes = await request.body()
                body = body_bytes.decode("utf-8")
                # Reconstruct request with body (since we consumed it)
                request._body = body_bytes
            except Exception:
                pass
        
        # Process through security service
        security_result = security_service.process_request(
            ip=client_ip,
            endpoint=endpoint,
            method=method,
            user_agent=user_agent,
            body=body
        )
        
        # Block if not allowed
        if not security_result["allowed"]:
            logger.warning(f"🚫 Blocked request from {client_ip} to {endpoint}: {security_result['reason']}")
            return JSONResponse(
                status_code=429 if "Rate limit" in str(security_result.get("reason", "")) else 403,
                content={
                    "detail": security_result["reason"],
                    "retry_after": security_result.get("retry_after")
                },
                headers={
                    "X-Security-Block": "true",
                    "Retry-After": str(security_result.get("retry_after", 60))
                }
            )
        
        # Add security headers to response
        response = await call_next(request)
        
        # Record errors
        if response.status_code >= 400:
            security_service.record_error(response.status_code)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Rate-Limit-Remaining"] = str(security_result.get("rate_limit_remaining", 0))
        
        # Log request timing
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(round(process_time, 3))
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request, handling proxies"""
        # Check for forwarded headers (when behind proxy/load balancer)
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        # Fallback to direct client
        if request.client:
            return request.client.host
        
        return "unknown"
