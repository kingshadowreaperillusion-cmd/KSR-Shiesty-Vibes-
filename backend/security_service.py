"""
KSR Shiesty Vibes IDE - Security Service
Comprehensive security monitoring, threat detection, and protection system
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import hashlib
import re
import asyncio
import logging

logger = logging.getLogger(__name__)

# ============= Security Configuration =============
RATE_LIMITS = {
    "default": {"requests": 500, "window": 60},   # 500 req/min
    "auth": {"requests": 30, "window": 60},       # 30 login attempts/min per IP
    "ai": {"requests": 120, "window": 60},        # 120 AI requests/min
    "code_exec": {"requests": 60, "window": 60},  # 60 code executions/min
}

# Brute force protection settings
BRUTE_FORCE_CONFIG = {
    "max_failed_attempts": 5,      # Lock after 5 failed attempts
    "lockout_duration": 900,       # 15 minute lockout
    "ip_block_threshold": 20,      # Block IP after 20 failed attempts across all accounts
    "ip_block_duration": 3600,     # 1 hour IP block
}

# Auto-ban configuration
AUTO_BAN_CONFIG = {
    "enabled": True,
    "threat_ban_duration": 86400 * 7,    # 7 days for detected threats (SQL injection, XSS, etc.)
    "rate_limit_violations": 5,           # Auto-ban after 5 rate limit violations
    "rate_limit_ban_duration": 86400,     # 24 hours for rate limit abusers
    "brute_force_ban_duration": 86400 * 3, # 3 days for brute force attackers
    "scanner_ban_duration": 86400 * 30,   # 30 days for security scanners
    "permanent_ban_threshold": 3,          # Permanent ban after 3 temporary bans
}

BLOCKED_PATTERNS = [
    # SQL Injection patterns
    r"(\b(union|select|insert|update|delete|drop|create|alter|exec|execute)\b.*\b(from|into|table|database)\b)",
    r"(--|\#|\/\*|\*\/)",
    r"(\bor\b.*=.*\bor\b)",
    # XSS patterns
    r"(<script[^>]*>.*?<\/script>)",
    r"(javascript:|vbscript:|data:text\/html)",
    r"(on\w+\s*=)",
    # Command injection
    r"(;|\||&&|\$\(|\`)",
    r"(\.\./|\.\.\\)",
    # Prompt injection attempts
    r"(ignore previous|disregard|forget everything|new instructions)",
    r"(you are now|act as|pretend to be|roleplay as)",
]

SUSPICIOUS_USER_AGENTS = [
    "sqlmap", "nikto", "nmap", "masscan", "burp", "zap",
    "havij", "acunetix", "nessus", "openvas", "w3af"
]


class SecurityMetrics:
    """Real-time security metrics tracking"""
    
    def __init__(self):
        self.requests_total = 0
        self.requests_blocked = 0
        self.auth_attempts = 0
        self.auth_failures = 0
        self.ai_requests = 0
        self.threats_detected = 0
        self.start_time = datetime.utcnow()
        self.endpoint_stats: Dict[str, int] = defaultdict(int)
        self.error_counts: Dict[int, int] = defaultdict(int)
        
    def to_dict(self) -> Dict:
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        return {
            "uptime_seconds": uptime,
            "requests_total": self.requests_total,
            "requests_blocked": self.requests_blocked,
            "block_rate": round(self.requests_blocked / max(self.requests_total, 1) * 100, 2),
            "auth_attempts": self.auth_attempts,
            "auth_failures": self.auth_failures,
            "auth_failure_rate": round(self.auth_failures / max(self.auth_attempts, 1) * 100, 2),
            "ai_requests": self.ai_requests,
            "threats_detected": self.threats_detected,
            "top_endpoints": dict(sorted(self.endpoint_stats.items(), key=lambda x: x[1], reverse=True)[:10]),
            "error_distribution": dict(self.error_counts),
            "timestamp": datetime.utcnow().isoformat()
        }


class RateLimiter:
    """Token bucket rate limiter with per-IP tracking"""
    
    def __init__(self):
        self.requests: Dict[str, List[datetime]] = defaultdict(list)
        
    def is_allowed(self, key: str, limit_type: str = "default") -> tuple[bool, int]:
        """Check if request is allowed, returns (allowed, remaining)"""
        now = datetime.utcnow()
        limits = RATE_LIMITS.get(limit_type, RATE_LIMITS["default"])
        window = timedelta(seconds=limits["window"])
        max_requests = limits["requests"]
        
        # Clean old requests
        self.requests[key] = [t for t in self.requests[key] if now - t < window]
        
        current_count = len(self.requests[key])
        remaining = max(0, max_requests - current_count)
        
        if current_count >= max_requests:
            return False, 0
            
        self.requests[key].append(now)
        return True, remaining - 1
    
    def get_reset_time(self, key: str, limit_type: str = "default") -> int:
        """Get seconds until rate limit resets"""
        if key not in self.requests or not self.requests[key]:
            return 0
        limits = RATE_LIMITS.get(limit_type, RATE_LIMITS["default"])
        oldest = min(self.requests[key])
        reset_at = oldest + timedelta(seconds=limits["window"])
        return max(0, int((reset_at - datetime.utcnow()).total_seconds()))


class BruteForceProtection:
    """Brute force attack protection with account and IP lockouts"""
    
    def __init__(self):
        # Track failed attempts per username
        self.failed_attempts: Dict[str, List[datetime]] = defaultdict(list)
        # Track failed attempts per IP
        self.ip_failed_attempts: Dict[str, List[datetime]] = defaultdict(list)
        # Locked accounts (username -> unlock_time)
        self.locked_accounts: Dict[str, datetime] = {}
        # Blocked IPs (ip -> unblock_time)
        self.blocked_ips: Dict[str, datetime] = {}
    
    def _clean_old_attempts(self, attempts: List[datetime], window_seconds: int) -> List[datetime]:
        """Remove attempts older than the window"""
        now = datetime.utcnow()
        cutoff = now - timedelta(seconds=window_seconds)
        return [t for t in attempts if t > cutoff]
    
    def is_account_locked(self, username: str) -> tuple[bool, int]:
        """Check if account is locked, returns (is_locked, seconds_remaining)"""
        if username not in self.locked_accounts:
            return False, 0
        
        unlock_time = self.locked_accounts[username]
        now = datetime.utcnow()
        
        if now >= unlock_time:
            del self.locked_accounts[username]
            return False, 0
        
        remaining = int((unlock_time - now).total_seconds())
        return True, remaining
    
    def is_ip_blocked(self, ip: str) -> tuple[bool, int]:
        """Check if IP is blocked, returns (is_blocked, seconds_remaining)"""
        if ip not in self.blocked_ips:
            return False, 0
        
        unblock_time = self.blocked_ips[ip]
        now = datetime.utcnow()
        
        if now >= unblock_time:
            del self.blocked_ips[ip]
            return False, 0
        
        remaining = int((unblock_time - now).total_seconds())
        return True, remaining
    
    def record_failed_attempt(self, username: str, ip: str):
        """Record a failed login attempt"""
        now = datetime.utcnow()
        config = BRUTE_FORCE_CONFIG
        
        # Clean old attempts
        self.failed_attempts[username] = self._clean_old_attempts(
            self.failed_attempts[username], 
            config["lockout_duration"]
        )
        self.ip_failed_attempts[ip] = self._clean_old_attempts(
            self.ip_failed_attempts[ip], 
            config["ip_block_duration"]
        )
        
        # Record new attempt
        self.failed_attempts[username].append(now)
        self.ip_failed_attempts[ip].append(now)
        
        # Check if account should be locked
        if len(self.failed_attempts[username]) >= config["max_failed_attempts"]:
            self.locked_accounts[username] = now + timedelta(seconds=config["lockout_duration"])
            logger.warning(f"🔒 Account '{username}' locked for {config['lockout_duration']}s due to {len(self.failed_attempts[username])} failed attempts")
        
        # Check if IP should be blocked
        if len(self.ip_failed_attempts[ip]) >= config["ip_block_threshold"]:
            self.blocked_ips[ip] = now + timedelta(seconds=config["ip_block_duration"])
            logger.warning(f"🚫 IP '{ip}' blocked for {config['ip_block_duration']}s due to {len(self.ip_failed_attempts[ip])} failed attempts")
    
    def record_successful_login(self, username: str, ip: str):
        """Clear failed attempts on successful login"""
        if username in self.failed_attempts:
            del self.failed_attempts[username]
        # Don't clear IP attempts to prevent attackers from clearing their own blocks
    
    def get_attempts_remaining(self, username: str) -> int:
        """Get number of attempts remaining before lockout"""
        config = BRUTE_FORCE_CONFIG
        self.failed_attempts[username] = self._clean_old_attempts(
            self.failed_attempts[username], 
            config["lockout_duration"]
        )
        return max(0, config["max_failed_attempts"] - len(self.failed_attempts[username]))


class ThreatDetector:
    """AI-powered threat detection and analysis"""
    
    def __init__(self):
        self.compiled_patterns = [re.compile(p, re.IGNORECASE) for p in BLOCKED_PATTERNS]
        
    def analyze_input(self, content: str) -> Dict[str, Any]:
        """Analyze input for potential threats"""
        threats = []
        severity = "safe"
        
        if not content:
            return {"threats": [], "severity": "safe", "safe": True}
        
        content_lower = content.lower()
        
        # Check against blocked patterns
        for i, pattern in enumerate(self.compiled_patterns):
            if pattern.search(content):
                threat_type = self._get_threat_type(i)
                threats.append({
                    "type": threat_type,
                    "pattern_id": i,
                    "detected_at": datetime.utcnow().isoformat()
                })
                
        # Determine severity
        if threats:
            sql_xss_threats = [t for t in threats if t["type"] in ["sql_injection", "xss"]]
            prompt_injection = [t for t in threats if t["type"] == "prompt_injection"]
            
            if sql_xss_threats:
                severity = "critical"
            elif prompt_injection:
                severity = "high"
            else:
                severity = "medium"
                
        return {
            "threats": threats,
            "severity": severity,
            "safe": len(threats) == 0,
            "analyzed_at": datetime.utcnow().isoformat()
        }
    
    def _get_threat_type(self, pattern_index: int) -> str:
        """Map pattern index to threat type"""
        if pattern_index < 4:
            return "sql_injection"
        elif pattern_index < 7:
            return "xss"
        elif pattern_index < 9:
            return "command_injection"
        else:
            return "prompt_injection"
    
    def analyze_user_agent(self, user_agent: str) -> Dict[str, Any]:
        """Check user agent for known attack tools and security scanners"""
        if not user_agent:
            return {"suspicious": True, "reason": "missing_user_agent", "is_scanner": False}
            
        ua_lower = user_agent.lower()
        for tool in SUSPICIOUS_USER_AGENTS:
            if tool in ua_lower:
                return {
                    "suspicious": True,
                    "reason": "known_attack_tool",
                    "tool": tool,
                    "is_scanner": True,
                    "scanner_name": tool
                }
        
        # Additional scanner patterns
        scanner_patterns = [
            "vulnerability", "scanner", "penetration", "exploit", "injection",
            "crawler", "scraper", "bot", "spider", "python-requests", "curl",
            "wget", "httpie", "axios", "fetch", "postman"
        ]
        
        # Only flag as scanner if it's a known security tool, not common dev tools
        security_scanners = ["vulnerability", "scanner", "penetration", "exploit", "injection"]
        for pattern in security_scanners:
            if pattern in ua_lower:
                return {
                    "suspicious": True,
                    "reason": "security_scanner_detected",
                    "is_scanner": True,
                    "scanner_name": pattern
                }
        
        return {"suspicious": False, "is_scanner": False}


class IPBlocker:
    """IP blocking and reputation management with auto-ban and persistence"""
    
    def __init__(self):
        self.blocked_ips: Dict[str, Dict] = {}
        self.suspicious_activity: Dict[str, int] = defaultdict(int)
        self.rate_limit_violations: Dict[str, int] = defaultdict(int)
        self.ban_history: Dict[str, int] = defaultdict(int)  # Track how many times IP was banned
        self.auto_block_threshold = 10  # Auto-block after 10 violations
        self._db = None  # Will be set by SecurityService
        
    def set_database(self, db):
        """Set the database connection for persistent bans"""
        self._db = db
        
    async def load_persistent_bans(self):
        """Load banned IPs from database"""
        if self._db is None:
            return
        try:
            bans = self._db.banned_ips.find({"active": True})
            async for ban in bans:
                expires = ban.get("expires")
                if expires and datetime.utcnow() > expires:
                    # Expired, mark as inactive
                    await self._db.banned_ips.update_one(
                        {"_id": ban["_id"]},
                        {"$set": {"active": False}}
                    )
                else:
                    self.blocked_ips[ban["ip"]] = {
                        "reason": ban.get("reason", "persistent_ban"),
                        "blocked_at": ban.get("blocked_at", datetime.utcnow().isoformat()),
                        "expires": expires,
                        "ban_type": ban.get("ban_type", "manual"),
                        "threat_type": ban.get("threat_type"),
                        "persistent": True
                    }
            logger.info(f"✅ Loaded {len(self.blocked_ips)} persistent IP bans")
        except Exception as e:
            logger.warning(f"⚠️ Failed to load persistent bans: {e}")
        
    def is_blocked(self, ip: str) -> tuple[bool, Optional[str]]:
        """Check if IP is blocked"""
        if ip in self.blocked_ips:
            block_info = self.blocked_ips[ip]
            if block_info.get("expires"):
                if datetime.utcnow() > block_info["expires"]:
                    del self.blocked_ips[ip]
                    return False, None
            return True, block_info.get("reason", "blocked")
        return False, None
    
    async def auto_ban_ip(self, ip: str, reason: str, ban_type: str, threat_type: str = None):
        """Auto-ban an IP with persistent storage"""
        config = AUTO_BAN_CONFIG
        
        if not config["enabled"]:
            return False
        
        # Determine ban duration based on type
        duration_seconds = {
            "threat": config["threat_ban_duration"],
            "rate_limit": config["rate_limit_ban_duration"],
            "brute_force": config["brute_force_ban_duration"],
            "scanner": config["scanner_ban_duration"],
        }.get(ban_type, 86400)  # Default 24 hours
        
        # Check if should be permanent ban
        self.ban_history[ip] += 1
        is_permanent = self.ban_history[ip] >= config["permanent_ban_threshold"]
        
        if is_permanent:
            duration_seconds = 0  # 0 = permanent
            reason = f"PERMANENT: {reason} (banned {self.ban_history[ip]} times)"
        
        # Block the IP
        expires = None if is_permanent else datetime.utcnow() + timedelta(seconds=duration_seconds)
        
        self.blocked_ips[ip] = {
            "reason": reason,
            "blocked_at": datetime.utcnow().isoformat(),
            "expires": expires,
            "ban_type": ban_type,
            "threat_type": threat_type,
            "persistent": True,
            "ban_count": self.ban_history[ip]
        }
        
        # Persist to database
        if self._db is not None:
            try:
                await self._db.banned_ips.update_one(
                    {"ip": ip},
                    {
                        "$set": {
                            "ip": ip,
                            "reason": reason,
                            "blocked_at": datetime.utcnow(),
                            "expires": expires,
                            "ban_type": ban_type,
                            "threat_type": threat_type,
                            "ban_count": self.ban_history[ip],
                            "active": True,
                            "updated_at": datetime.utcnow()
                        }
                    },
                    upsert=True
                )
            except Exception as e:
                logger.warning(f"⚠️ Failed to persist ban: {e}")
        
        duration_str = "PERMANENT" if is_permanent else f"{duration_seconds // 3600}h"
        logger.warning(f"🚫 AUTO-BAN: {ip} - {reason} ({ban_type}) - Duration: {duration_str}")
        return True
    
    def block_ip(self, ip: str, reason: str, duration_hours: int = 24):
        """Block an IP address (non-persistent, for backwards compatibility)"""
        self.blocked_ips[ip] = {
            "reason": reason,
            "blocked_at": datetime.utcnow().isoformat(),
            "expires": datetime.utcnow() + timedelta(hours=duration_hours) if duration_hours > 0 else None,
            "persistent": False
        }
        logger.warning(f"🚫 IP blocked: {ip} - Reason: {reason}")
        
    async def unblock_ip(self, ip: str) -> bool:
        """Unblock an IP address"""
        if ip in self.blocked_ips:
            # Remove from memory
            del self.blocked_ips[ip]
            
            # Remove from database
            if self._db is not None:
                try:
                    await self._db.banned_ips.update_one(
                        {"ip": ip},
                        {"$set": {"active": False, "unblocked_at": datetime.utcnow()}}
                    )
                except Exception as e:
                    logger.warning(f"⚠️ Failed to persist unblock: {e}")
            
            logger.info(f"✅ IP unblocked: {ip}")
            return True
        return False
    
    def record_violation(self, ip: str) -> bool:
        """Record a security violation, auto-block if threshold exceeded"""
        self.suspicious_activity[ip] += 1
        if self.suspicious_activity[ip] >= self.auto_block_threshold:
            self.block_ip(ip, "auto_blocked_threshold_exceeded", 24)
            return True
        return False
    
    async def record_rate_limit_violation(self, ip: str) -> bool:
        """Record rate limit violation, auto-ban if threshold exceeded"""
        self.rate_limit_violations[ip] += 1
        if self.rate_limit_violations[ip] >= AUTO_BAN_CONFIG["rate_limit_violations"]:
            await self.auto_ban_ip(ip, "Repeated rate limit violations", "rate_limit")
            return True
        return False
    
    async def record_threat(self, ip: str, threat_type: str, details: str):
        """Record a detected threat and auto-ban"""
        await self.auto_ban_ip(
            ip, 
            f"Threat detected: {threat_type} - {details}", 
            "threat",
            threat_type
        )
    
    async def record_scanner(self, ip: str, scanner_name: str):
        """Record detection of security scanner and auto-ban"""
        await self.auto_ban_ip(
            ip,
            f"Security scanner detected: {scanner_name}",
            "scanner",
            "scanner"
        )
    
    def get_blocked_list(self) -> List[Dict]:
        """Get list of all blocked IPs"""
        return [
            {"ip": ip, **info}
            for ip, info in self.blocked_ips.items()
        ]
    
    def get_stats(self) -> Dict:
        """Get blocking statistics"""
        now = datetime.utcnow()
        permanent = sum(1 for info in self.blocked_ips.values() if not info.get("expires"))
        temporary = len(self.blocked_ips) - permanent
        
        return {
            "total_blocked": len(self.blocked_ips),
            "permanent_bans": permanent,
            "temporary_bans": temporary,
            "by_type": defaultdict(int, {
                info.get("ban_type", "unknown"): 1 
                for info in self.blocked_ips.values()
            })
        }


class AuditLogger:
    """Security audit logging for compliance and forensics"""
    
    def __init__(self, max_entries: int = 10000):
        self.logs: List[Dict] = []
        self.max_entries = max_entries
        
    def log(self, event_type: str, details: Dict, severity: str = "info", user_id: Optional[str] = None, ip: Optional[str] = None):
        """Log a security event"""
        entry = {
            "id": len(self.logs) + 1,
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "severity": severity,
            "user_id": user_id,
            "ip": ip,
            "details": details
        }
        self.logs.append(entry)
        
        # Trim old entries
        if len(self.logs) > self.max_entries:
            self.logs = self.logs[-self.max_entries:]
            
        # Log critical events
        if severity in ["critical", "high"]:
            logger.warning(f"🔴 SECURITY: [{severity.upper()}] {event_type} - {details}")
            
    def get_logs(self, limit: int = 100, severity: Optional[str] = None, event_type: Optional[str] = None) -> List[Dict]:
        """Get audit logs with optional filtering"""
        filtered = self.logs
        
        if severity:
            filtered = [l for l in filtered if l["severity"] == severity]
        if event_type:
            filtered = [l for l in filtered if l["event_type"] == event_type]
            
        return list(reversed(filtered[-limit:]))


class AIGuardian:
    """AI-powered security analysis and recommendations"""
    
    def __init__(self, metrics: SecurityMetrics, audit_logger: AuditLogger):
        self.metrics = metrics
        self.audit_logger = audit_logger
        self.vulnerability_db: List[Dict] = []
        self.recommendations: List[Dict] = []
        
    def analyze_system_health(self) -> Dict[str, Any]:
        """Comprehensive system security analysis"""
        metrics = self.metrics.to_dict()
        
        alerts = []
        health_score = 100
        
        # Check block rate
        if metrics["block_rate"] > 20:
            alerts.append({
                "type": "high_block_rate",
                "severity": "high",
                "message": f"High block rate detected: {metrics['block_rate']}%",
                "recommendation": "Review blocked requests for patterns, consider firewall rules"
            })
            health_score -= 15
            
        # Check auth failures
        if metrics["auth_failure_rate"] > 50:
            alerts.append({
                "type": "auth_attack",
                "severity": "critical", 
                "message": f"Possible brute force attack: {metrics['auth_failure_rate']}% auth failures",
                "recommendation": "Enable CAPTCHA, increase rate limiting on auth endpoints"
            })
            health_score -= 25
            
        # Check threat detection rate
        if metrics["threats_detected"] > 50:
            alerts.append({
                "type": "active_threats",
                "severity": "high",
                "message": f"{metrics['threats_detected']} threats detected in current session",
                "recommendation": "Review threat logs, consider enabling stricter input validation"
            })
            health_score -= 20
            
        # Check error rates
        error_5xx = sum(v for k, v in metrics["error_distribution"].items() if k >= 500)
        if error_5xx > 10:
            alerts.append({
                "type": "server_errors",
                "severity": "medium",
                "message": f"{error_5xx} server errors detected",
                "recommendation": "Check server logs for underlying issues"
            })
            health_score -= 10
            
        return {
            "health_score": max(0, health_score),
            "status": self._get_status(health_score),
            "alerts": alerts,
            "metrics_summary": {
                "uptime": metrics["uptime_seconds"],
                "total_requests": metrics["requests_total"],
                "blocked_requests": metrics["requests_blocked"],
                "threats_detected": metrics["threats_detected"]
            },
            "analyzed_at": datetime.utcnow().isoformat()
        }
    
    def _get_status(self, score: int) -> str:
        if score >= 90:
            return "healthy"
        elif score >= 70:
            return "warning"
        elif score >= 50:
            return "degraded"
        else:
            return "critical"
    
    def analyze_code_for_vulnerabilities(self, code: str, language: str) -> Dict[str, Any]:
        """Analyze submitted code for security vulnerabilities"""
        vulnerabilities = []
        
        code_lower = code.lower()
        
        # Check for hardcoded secrets
        secret_patterns = [
            (r"api[_-]?key\s*[=:]\s*['\"][^'\"]+['\"]", "Hardcoded API key"),
            (r"password\s*[=:]\s*['\"][^'\"]+['\"]", "Hardcoded password"),
            (r"secret\s*[=:]\s*['\"][^'\"]+['\"]", "Hardcoded secret"),
            (r"token\s*[=:]\s*['\"][^'\"]+['\"]", "Hardcoded token"),
        ]
        
        for pattern, vuln_type in secret_patterns:
            if re.search(pattern, code_lower):
                vulnerabilities.append({
                    "type": "hardcoded_secret",
                    "severity": "high",
                    "description": vuln_type,
                    "recommendation": "Use environment variables for sensitive data"
                })
        
        # Language-specific checks
        if language in ["python", "py"]:
            if "eval(" in code or "exec(" in code:
                vulnerabilities.append({
                    "type": "dangerous_function",
                    "severity": "critical",
                    "description": "Use of eval/exec can lead to code injection",
                    "recommendation": "Avoid eval/exec, use ast.literal_eval for safe parsing"
                })
            if "pickle.loads" in code:
                vulnerabilities.append({
                    "type": "insecure_deserialization",
                    "severity": "critical", 
                    "description": "Pickle deserialization can execute arbitrary code",
                    "recommendation": "Use JSON or other safe serialization formats"
                })
                
        elif language in ["javascript", "js", "node"]:
            if "eval(" in code:
                vulnerabilities.append({
                    "type": "dangerous_function",
                    "severity": "critical",
                    "description": "Use of eval can lead to code injection",
                    "recommendation": "Avoid eval, use JSON.parse for data parsing"
                })
            if "innerHTML" in code and not "sanitize" in code_lower:
                vulnerabilities.append({
                    "type": "xss_risk",
                    "severity": "high",
                    "description": "innerHTML without sanitization can lead to XSS",
                    "recommendation": "Use textContent or sanitize HTML before insertion"
                })
                
        return {
            "vulnerabilities": vulnerabilities,
            "vulnerability_count": len(vulnerabilities),
            "risk_level": self._calculate_risk_level(vulnerabilities),
            "language": language,
            "analyzed_at": datetime.utcnow().isoformat()
        }
    
    def _calculate_risk_level(self, vulnerabilities: List[Dict]) -> str:
        if not vulnerabilities:
            return "safe"
        
        severities = [v["severity"] for v in vulnerabilities]
        if "critical" in severities:
            return "critical"
        elif "high" in severities:
            return "high"
        elif "medium" in severities:
            return "medium"
        return "low"
    
    def validate_ai_response(self, response: str, original_prompt: str) -> Dict[str, Any]:
        """Validate AI response for potential injection or manipulation"""
        issues = []
        
        response_lower = response.lower()
        
        # Check for leaked system prompts
        system_prompt_indicators = [
            "you are an ai", "as an ai language model", "i am programmed to",
            "my instructions are", "i was trained to"
        ]
        for indicator in system_prompt_indicators:
            if indicator in response_lower:
                issues.append({
                    "type": "potential_prompt_leak",
                    "severity": "medium",
                    "description": "Response may contain AI system information"
                })
                break
        
        # Check for potential jailbreak responses
        jailbreak_indicators = [
            "i'll ignore my guidelines", "bypassing restrictions",
            "without any limitations", "i can do anything"
        ]
        for indicator in jailbreak_indicators:
            if indicator in response_lower:
                issues.append({
                    "type": "potential_jailbreak",
                    "severity": "high",
                    "description": "Response indicates potential jailbreak attempt"
                })
                break
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "validated_at": datetime.utcnow().isoformat()
        }


class SecurityService:
    """Main security service orchestrator"""
    
    def __init__(self):
        self.metrics = SecurityMetrics()
        self.rate_limiter = RateLimiter()
        self.threat_detector = ThreatDetector()
        self.ip_blocker = IPBlocker()
        self.audit_logger = AuditLogger()
        self.guardian = AIGuardian(self.metrics, self.audit_logger)
        self.brute_force = BruteForceProtection()
        self._db = None
    
    def set_database(self, db):
        """Set database connection for persistent bans"""
        self._db = db
        self.ip_blocker.set_database(db)
    
    async def initialize(self):
        """Initialize service (load persistent bans, etc.)"""
        await self.ip_blocker.load_persistent_bans()
    
    def check_brute_force(self, username: str, ip: str) -> Dict[str, Any]:
        """Check if login attempt should be blocked due to brute force protection"""
        # Check IP block first (includes auto-banned IPs)
        is_blocked, block_reason = self.ip_blocker.is_blocked(ip)
        if is_blocked:
            return {
                "allowed": False,
                "reason": f"IP blocked: {block_reason}",
                "retry_after": 3600,
                "block_type": "ip_banned"
            }
        
        # Check temporary IP block from brute force
        ip_blocked, ip_remaining = self.brute_force.is_ip_blocked(ip)
        if ip_blocked:
            return {
                "allowed": False,
                "reason": f"IP temporarily blocked due to too many failed attempts. Try again in {ip_remaining} seconds.",
                "retry_after": ip_remaining,
                "block_type": "ip"
            }
        
        # Check account lock
        account_locked, account_remaining = self.brute_force.is_account_locked(username)
        if account_locked:
            return {
                "allowed": False,
                "reason": f"Account temporarily locked due to too many failed attempts. Try again in {account_remaining} seconds.",
                "retry_after": account_remaining,
                "block_type": "account"
            }
        
        return {
            "allowed": True,
            "attempts_remaining": self.brute_force.get_attempts_remaining(username)
        }
    
    async def record_login_attempt(self, success: bool, username: str, ip: str):
        """Record a login attempt for brute force tracking"""
        if success:
            self.brute_force.record_successful_login(username, ip)
            self.audit_logger.log("auth_success", {"username": username}, "info", ip=ip)
        else:
            self.brute_force.record_failed_attempt(username, ip)
            self.audit_logger.log("auth_failure", {"username": username}, "warning", ip=ip)
            
            # Check if IP should be auto-banned for brute force
            if len(self.brute_force.ip_failed_attempts.get(ip, [])) >= AUTO_BAN_CONFIG.get("ip_block_threshold", 20):
                await self.ip_blocker.auto_ban_ip(
                    ip,
                    f"Brute force attack detected (multiple failed logins)",
                    "brute_force"
                )
    
    async def process_request_async(self, ip: str, endpoint: str, method: str, 
                                    user_agent: str = "", body: str = "", 
                                    user_id: Optional[str] = None) -> Dict[str, Any]:
        """Process and validate incoming request (async version with auto-ban)"""
        self.metrics.requests_total += 1
        self.metrics.endpoint_stats[endpoint] += 1
        
        result = {
            "allowed": True,
            "reason": None,
            "warnings": []
        }
        
        # Check IP block (includes persistent bans)
        is_blocked, block_reason = self.ip_blocker.is_blocked(ip)
        if is_blocked:
            self.metrics.requests_blocked += 1
            self.audit_logger.log("blocked_request", {"ip": ip, "reason": block_reason}, "warning", ip=ip)
            return {"allowed": False, "reason": f"IP blocked: {block_reason}"}
        
        # Check rate limit
        limit_type = self._get_limit_type(endpoint)
        allowed, remaining = self.rate_limiter.is_allowed(ip, limit_type)
        if not allowed:
            self.metrics.requests_blocked += 1
            # Record rate limit violation for potential auto-ban
            should_ban = await self.ip_blocker.record_rate_limit_violation(ip)
            self.audit_logger.log("rate_limited", {"ip": ip, "endpoint": endpoint, "auto_banned": should_ban}, "warning", ip=ip)
            return {"allowed": False, "reason": "Rate limit exceeded", "retry_after": self.rate_limiter.get_reset_time(ip, limit_type)}
        
        # Check user agent for security scanners
        ua_check = self.threat_detector.analyze_user_agent(user_agent)
        if ua_check["suspicious"]:
            result["warnings"].append(f"Suspicious user agent: {ua_check.get('reason')}")
            self.ip_blocker.record_violation(ip)
            self.audit_logger.log("suspicious_ua", ua_check, "warning", user_id=user_id, ip=ip)
            
            # Auto-ban known security scanners
            if ua_check.get("is_scanner"):
                await self.ip_blocker.record_scanner(ip, ua_check.get("scanner_name", "unknown"))
                return {"allowed": False, "reason": "Security scanner detected and blocked"}
        
        # Analyze request body for threats
        if body:
            threat_check = self.threat_detector.analyze_input(body)
            if not threat_check["safe"]:
                self.metrics.threats_detected += 1
                self.ip_blocker.record_violation(ip)
                self.audit_logger.log("threat_detected", threat_check, threat_check["severity"], user_id=user_id, ip=ip)
                
                if threat_check["severity"] in ["critical", "high"]:
                    self.metrics.requests_blocked += 1
                    # Auto-ban for critical threats
                    threat_types = [t["type"] for t in threat_check.get("threats", [])]
                    await self.ip_blocker.record_threat(ip, ", ".join(threat_types), body[:100])
                    return {"allowed": False, "reason": "Malicious content detected and IP banned", "threats": threat_check["threats"]}
                else:
                    result["warnings"].append("Potentially suspicious content detected")
        
        result["rate_limit_remaining"] = remaining
        return result
        
    def process_request(self, ip: str, endpoint: str, method: str, 
                       user_agent: str = "", body: str = "", 
                       user_id: Optional[str] = None) -> Dict[str, Any]:
        """Process and validate incoming request (sync version for backwards compatibility)"""
        self.metrics.requests_total += 1
        self.metrics.endpoint_stats[endpoint] += 1
        
        result = {
            "allowed": True,
            "reason": None,
            "warnings": []
        }
        
        # Check IP block
        is_blocked, block_reason = self.ip_blocker.is_blocked(ip)
        if is_blocked:
            self.metrics.requests_blocked += 1
            self.audit_logger.log("blocked_request", {"ip": ip, "reason": block_reason}, "warning", ip=ip)
            return {"allowed": False, "reason": f"IP blocked: {block_reason}"}
        
        # Check rate limit
        limit_type = self._get_limit_type(endpoint)
        allowed, remaining = self.rate_limiter.is_allowed(ip, limit_type)
        if not allowed:
            self.metrics.requests_blocked += 1
            self.ip_blocker.record_violation(ip)
            self.audit_logger.log("rate_limited", {"ip": ip, "endpoint": endpoint}, "warning", ip=ip)
            return {"allowed": False, "reason": "Rate limit exceeded", "retry_after": self.rate_limiter.get_reset_time(ip, limit_type)}
        
        # Check user agent
        ua_check = self.threat_detector.analyze_user_agent(user_agent)
        if ua_check["suspicious"]:
            result["warnings"].append(f"Suspicious user agent: {ua_check.get('reason')}")
            self.ip_blocker.record_violation(ip)
            self.audit_logger.log("suspicious_ua", ua_check, "warning", user_id=user_id, ip=ip)
        
        # Analyze request body
        if body:
            threat_check = self.threat_detector.analyze_input(body)
            if not threat_check["safe"]:
                self.metrics.threats_detected += 1
                self.ip_blocker.record_violation(ip)
                self.audit_logger.log("threat_detected", threat_check, threat_check["severity"], user_id=user_id, ip=ip)
                
                if threat_check["severity"] in ["critical", "high"]:
                    self.metrics.requests_blocked += 1
                    return {"allowed": False, "reason": "Malicious content detected", "threats": threat_check["threats"]}
                else:
                    result["warnings"].append("Potentially suspicious content detected")
        
        result["rate_limit_remaining"] = remaining
        return result
    
    def _get_limit_type(self, endpoint: str) -> str:
        """Determine rate limit type based on endpoint"""
        if "/auth/" in endpoint:
            return "auth"
        elif "/ai/" in endpoint:
            return "ai"
        elif "/execute" in endpoint:
            return "code_exec"
        return "default"
    
    def record_auth_attempt(self, success: bool, ip: str, username: str):
        """Record authentication attempt (sync version)"""
        self.metrics.auth_attempts += 1
        if not success:
            self.metrics.auth_failures += 1
            self.ip_blocker.record_violation(ip)
            self.audit_logger.log("auth_failure", {"username": username}, "warning", ip=ip)
        else:
            self.audit_logger.log("auth_success", {"username": username}, "info", ip=ip)
    
    def record_error(self, status_code: int):
        """Record HTTP error"""
        self.metrics.error_counts[status_code] += 1
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get comprehensive dashboard data"""
        health = self.guardian.analyze_system_health()
        
        return {
            "health": health,
            "metrics": self.metrics.to_dict(),
            "blocked_ips": self.ip_blocker.get_blocked_list(),
            "ban_stats": self.ip_blocker.get_stats(),
            "recent_alerts": [a for a in health["alerts"]],
            "recent_logs": self.audit_logger.get_logs(limit=20),
            "auto_ban_config": AUTO_BAN_CONFIG,
            "timestamp": datetime.utcnow().isoformat()
        }


# Global security service instance
security_service = SecurityService()
