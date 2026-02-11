"""
Enhanced Authentication Service
- Email verification via Resend
- Forgot password flow
- PIN quick login
- OAuth multi-provider support
- Subscription grace period management
"""

import os
import re
import uuid
import hashlib
import secrets
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Optional, List
from enum import Enum

logger = logging.getLogger(__name__)

# Constants
PIN_LENGTH = 6
PIN_EXPIRY_DAYS = 30  # Monthly expiry
INACTIVE_DAYS_WARNING = 32  # Days before grace period starts
GRACE_PERIOD_DAYS = 3  # 2 days notice + 1 day final warning
VERIFICATION_TOKEN_EXPIRY_HOURS = 24
RESET_TOKEN_EXPIRY_HOURS = 1


class AuthProvider(Enum):
    """Supported OAuth providers - inclusive of all dev communities"""
    EMAIL = "email"
    # Universal
    GOOGLE = "google"
    APPLE = "apple"
    # Git Providers (no OS wars - all welcome!)
    GITHUB = "github"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"
    CODEBERG = "codeberg"
    # Community
    DISCORD = "discord"
    REPLIT = "replit"
    # Enterprise (optional)
    MICROSOFT = "microsoft"


# OAuth Configuration Templates
OAUTH_CONFIGS = {
    "google": {
        "name": "Google",
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
        "scopes": ["openid", "email", "profile"],
        "icon": "google"
    },
    "apple": {
        "name": "Apple",
        "auth_url": "https://appleid.apple.com/auth/authorize",
        "token_url": "https://appleid.apple.com/auth/token",
        "scopes": ["name", "email"],
        "icon": "apple"
    },
    "github": {
        "name": "GitHub",
        "auth_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "userinfo_url": "https://api.github.com/user",
        "scopes": ["user:email", "read:user"],
        "icon": "github"
    },
    "gitlab": {
        "name": "GitLab",
        "auth_url": "https://gitlab.com/oauth/authorize",
        "token_url": "https://gitlab.com/oauth/token",
        "userinfo_url": "https://gitlab.com/api/v4/user",
        "scopes": ["read_user", "email"],
        "icon": "gitlab"
    },
    "bitbucket": {
        "name": "Bitbucket",
        "auth_url": "https://bitbucket.org/site/oauth2/authorize",
        "token_url": "https://bitbucket.org/site/oauth2/access_token",
        "userinfo_url": "https://api.bitbucket.org/2.0/user",
        "scopes": ["account", "email"],
        "icon": "bitbucket"
    },
    "discord": {
        "name": "Discord",
        "auth_url": "https://discord.com/api/oauth2/authorize",
        "token_url": "https://discord.com/api/oauth2/token",
        "userinfo_url": "https://discord.com/api/users/@me",
        "scopes": ["identify", "email"],
        "icon": "discord"
    },
    "replit": {
        "name": "Replit",
        "auth_url": "https://replit.com/auth",
        "icon": "replit"
    },
    "microsoft": {
        "name": "Microsoft",
        "auth_url": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
        "token_url": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        "userinfo_url": "https://graph.microsoft.com/v1.0/me",
        "scopes": ["openid", "email", "profile"],
        "icon": "microsoft"
    }
}


class EnhancedAuthService:
    """Enhanced authentication with email, PIN, OAuth, and subscription management"""
    
    def __init__(self, db, resend_api_key: str = None):
        self.db = db
        self.users = db.users
        self.verification_tokens = db.verification_tokens
        self.reset_tokens = db.password_reset_tokens
        self.pins = db.user_pins
        self.oauth_connections = db.oauth_connections
        self.subscription_alerts = db.subscription_alerts
        
        self.resend_api_key = resend_api_key or os.environ.get("RESEND_API_KEY")
        self.from_email = "KSR Shiesty Vibes <noreply@shadowcitadel.black>"
        self.admin_email = "kingshadowreaper@shadowcitadel.black"
    
    # ==================== Email Verification ====================
    
    async def create_verification_token(self, user_id: str, email: str) -> str:
        """Create email verification token"""
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=VERIFICATION_TOKEN_EXPIRY_HOURS)
        
        await self.verification_tokens.update_one(
            {"user_id": user_id},
            {"$set": {
                "user_id": user_id,
                "email": email,
                "token": token,
                "expires_at": expires_at.isoformat(),
                "created_at": datetime.now(timezone.utc).isoformat()
            }},
            upsert=True
        )
        
        return token
    
    async def send_verification_email(self, user_id: str, username: str, email: str, base_url: str) -> bool:
        """Send verification email via Resend"""
        if not self.resend_api_key:
            logger.warning("Resend API key not configured")
            return False
        
        try:
            import resend
            resend.api_key = self.resend_api_key
            
            token = await self.create_verification_token(user_id, email)
            verify_url = f"{base_url}/verify-email?token={token}"
            
            resend.Emails.send({
                "from": self.from_email,
                "to": [email],
                "subject": "🔐 Verify Your KSR Shiesty Vibes Account",
                "html": f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #1a1a2e; color: #fff; padding: 40px; border-radius: 10px;">
                    <h1 style="color: #a855f7;">Welcome to KSR Shiesty Vibes IDE! 🎮</h1>
                    <p>Hey <strong>{username}</strong>,</p>
                    <p>Thanks for joining the crew! Click below to verify your email and start building:</p>
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{verify_url}" style="background: linear-gradient(135deg, #a855f7, #ec4899); color: white; padding: 15px 40px; text-decoration: none; border-radius: 25px; font-weight: bold; display: inline-block;">
                            Verify Email
                        </a>
                    </div>
                    <p style="color: #888; font-size: 12px;">This link expires in 24 hours.</p>
                    <p style="color: #888; font-size: 12px;">If you didn't create this account, ignore this email.</p>
                    <hr style="border-color: #333; margin: 30px 0;">
                    <p style="color: #666; font-size: 11px;">— KSR Shiesty Vibes IDE | Make Coding a Sport 🏆</p>
                </div>
                """
            })
            
            logger.info(f"Verification email sent to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send verification email: {e}")
            return False
    
    async def verify_email_token(self, token: str) -> Dict:
        """Verify email token and activate account"""
        record = await self.verification_tokens.find_one({"token": token})
        
        if not record:
            return {"success": False, "error": "Invalid verification token"}
        
        expires_at = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
        if datetime.now(timezone.utc) > expires_at:
            return {"success": False, "error": "Verification token expired"}
        
        # Update user as verified
        await self.users.update_one(
            {"id": record["user_id"]},
            {"$set": {
                "email_verified": True,
                "email": record["email"],
                "verified_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        
        # Delete used token
        await self.verification_tokens.delete_one({"token": token})
        
        return {"success": True, "message": "Email verified successfully"}
    
    # ==================== Forgot Password ====================
    
    async def create_password_reset_token(self, email: str) -> Optional[str]:
        """Create password reset token"""
        user = await self.users.find_one({"email": email})
        if not user:
            return None  # Don't reveal if email exists
        
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=RESET_TOKEN_EXPIRY_HOURS)
        
        await self.reset_tokens.update_one(
            {"user_id": user["id"]},
            {"$set": {
                "user_id": user["id"],
                "email": email,
                "token": token,
                "expires_at": expires_at.isoformat(),
                "created_at": datetime.now(timezone.utc).isoformat()
            }},
            upsert=True
        )
        
        return token
    
    async def send_password_reset_email(self, email: str, base_url: str) -> bool:
        """Send password reset email"""
        if not self.resend_api_key:
            logger.warning("Resend API key not configured")
            return False
        
        try:
            import resend
            resend.api_key = self.resend_api_key
            
            token = await self.create_password_reset_token(email)
            if not token:
                # Still return True to not reveal if email exists
                return True
            
            reset_url = f"{base_url}/reset-password?token={token}"
            
            resend.Emails.send({
                "from": self.from_email,
                "to": [email],
                "subject": "🔑 Reset Your Password - KSR Shiesty Vibes",
                "html": f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #1a1a2e; color: #fff; padding: 40px; border-radius: 10px;">
                    <h1 style="color: #a855f7;">Password Reset Request</h1>
                    <p>Someone requested a password reset for your account. If this was you, click below:</p>
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{reset_url}" style="background: linear-gradient(135deg, #a855f7, #ec4899); color: white; padding: 15px 40px; text-decoration: none; border-radius: 25px; font-weight: bold; display: inline-block;">
                            Reset Password
                        </a>
                    </div>
                    <p style="color: #f87171; font-size: 12px;">⚠️ This link expires in 1 hour.</p>
                    <p style="color: #888; font-size: 12px;">If you didn't request this, ignore this email. Your password won't change.</p>
                    <hr style="border-color: #333; margin: 30px 0;">
                    <p style="color: #666; font-size: 11px;">— KSR Shiesty Vibes IDE Security Team</p>
                </div>
                """
            })
            
            logger.info(f"Password reset email sent to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send reset email: {e}")
            return False
    
    async def reset_password(self, token: str, new_password: str) -> Dict:
        """Reset password with token"""
        from auth import get_password_hash
        
        record = await self.reset_tokens.find_one({"token": token})
        
        if not record:
            return {"success": False, "error": "Invalid reset token"}
        
        expires_at = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
        if datetime.now(timezone.utc) > expires_at:
            return {"success": False, "error": "Reset token expired"}
        
        # Update password
        password_hash = get_password_hash(new_password)
        await self.users.update_one(
            {"id": record["user_id"]},
            {"$set": {
                "password_hash": password_hash,
                "password_updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        
        # Invalidate all existing PINs for security
        await self.pins.delete_many({"user_id": record["user_id"]})
        
        # Delete used token
        await self.reset_tokens.delete_one({"token": token})
        
        return {"success": True, "message": "Password reset successfully"}
    
    # ==================== PIN Quick Login ====================
    
    def _hash_pin(self, pin: str, salt: str) -> str:
        """Hash PIN with salt"""
        return hashlib.sha256(f"{pin}{salt}".encode()).hexdigest()
    
    async def set_pin(self, user_id: str, pin: str) -> Dict:
        """Set or update user's PIN"""
        if len(pin) != PIN_LENGTH or not pin.isdigit():
            return {"success": False, "error": f"PIN must be {PIN_LENGTH} digits"}
        
        salt = secrets.token_hex(16)
        pin_hash = self._hash_pin(pin, salt)
        expires_at = datetime.now(timezone.utc) + timedelta(days=PIN_EXPIRY_DAYS)
        
        await self.pins.update_one(
            {"user_id": user_id},
            {"$set": {
                "user_id": user_id,
                "pin_hash": pin_hash,
                "salt": salt,
                "expires_at": expires_at.isoformat(),
                "created_at": datetime.now(timezone.utc).isoformat(),
                "last_used": None
            }},
            upsert=True
        )
        
        return {
            "success": True, 
            "message": "PIN set successfully",
            "expires_at": expires_at.isoformat()
        }
    
    async def verify_pin(self, user_id: str, pin: str) -> Dict:
        """Verify PIN for quick login"""
        record = await self.pins.find_one({"user_id": user_id})
        
        if not record:
            return {"success": False, "error": "No PIN set for this account"}
        
        # Check expiry
        expires_at = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
        if datetime.now(timezone.utc) > expires_at:
            return {"success": False, "error": "PIN expired. Please set a new PIN."}
        
        # Verify PIN
        pin_hash = self._hash_pin(pin, record["salt"])
        if pin_hash != record["pin_hash"]:
            return {"success": False, "error": "Invalid PIN"}
        
        # Update last used
        await self.pins.update_one(
            {"user_id": user_id},
            {"$set": {"last_used": datetime.now(timezone.utc).isoformat()}}
        )
        
        return {"success": True, "message": "PIN verified"}
    
    async def get_pin_status(self, user_id: str) -> Dict:
        """Get PIN status for user"""
        record = await self.pins.find_one({"user_id": user_id}, {"_id": 0, "pin_hash": 0, "salt": 0})
        
        if not record:
            return {"has_pin": False}
        
        expires_at = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        days_remaining = (expires_at - now).days
        
        return {
            "has_pin": True,
            "expires_at": record["expires_at"],
            "days_remaining": max(0, days_remaining),
            "expired": now > expires_at
        }
    
    # ==================== Subscription Grace Period ====================
    
    async def check_subscription_status(self, user_id: str) -> Dict:
        """Check subscription and handle grace period"""
        user = await self.users.find_one({"id": user_id})
        if not user:
            return {"error": "User not found"}
        
        subscription = await self.db.user_subscriptions.find_one({"user_id": user_id})
        if not subscription:
            return {
                "tier": "free",
                "active": False,
                "in_grace_period": False
            }
        
        # Check last activity
        last_active = user.get("last_active")
        if last_active:
            last_active_dt = datetime.fromisoformat(last_active.replace("Z", "+00:00"))
            days_inactive = (datetime.now(timezone.utc) - last_active_dt).days
        else:
            days_inactive = 0
        
        # Grace period logic
        in_grace_period = False
        grace_days_remaining = 0
        
        if days_inactive >= INACTIVE_DAYS_WARNING:
            in_grace_period = True
            grace_days_remaining = max(0, GRACE_PERIOD_DAYS - (days_inactive - INACTIVE_DAYS_WARNING))
        
        return {
            "tier": subscription.get("tier", "free"),
            "active": subscription.get("active", False),
            "days_inactive": days_inactive,
            "in_grace_period": in_grace_period,
            "grace_days_remaining": grace_days_remaining,
            "can_use_ide": subscription.get("can_use_ide", False),
            "can_list_apps": subscription.get("can_list_apps", False)
        }
    
    async def send_grace_period_warning(self, user_id: str, days_remaining: int) -> bool:
        """Send grace period warning email"""
        if not self.resend_api_key:
            return False
        
        user = await self.users.find_one({"id": user_id})
        if not user or not user.get("email"):
            return False
        
        try:
            import resend
            resend.api_key = self.resend_api_key
            
            if days_remaining == 2:
                subject = "⚠️ Action Required: Your KSR Account Needs Attention"
                message = "Your account has been inactive for 32 days. Your apps will be delisted in 3 days if no action is taken."
            elif days_remaining == 1:
                subject = "🚨 Final Warning: Apps Will Be Delisted Tomorrow"
                message = "This is your final warning. Your apps will be delisted in 24 hours unless you log in or renew."
            else:
                subject = "📋 Your Apps Have Been Delisted"
                message = "Your apps have been temporarily delisted. You can still download them locally, via email, or push to GitHub. Renew for $5 to rebuild, $7 to relist."
            
            resend.Emails.send({
                "from": self.from_email,
                "to": [user["email"]],
                "subject": subject,
                "html": f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #1a1a2e; color: #fff; padding: 40px; border-radius: 10px;">
                    <h1 style="color: #f59e0b;">Account Notice</h1>
                    <p>Hey <strong>{user.get('username', 'there')}</strong>,</p>
                    <p>{message}</p>
                    <div style="background: #2d2d44; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <h3 style="color: #a855f7; margin-top: 0;">Your Options:</h3>
                        <ul style="color: #ccc;">
                            <li>Log in to reset your activity timer</li>
                            <li>Download your projects locally</li>
                            <li>Push to your GitHub repository</li>
                            <li>Renew: $5/mo to build, $7/mo to list</li>
                        </ul>
                    </div>
                    <p style="color: #888; font-size: 12px;">You retain full ownership of your apps. No money owed - no risk!</p>
                    <hr style="border-color: #333; margin: 30px 0;">
                    <p style="color: #666; font-size: 11px;">— KSR Shiesty Vibes IDE</p>
                </div>
                """
            })
            
            # Record alert sent
            await self.subscription_alerts.insert_one({
                "user_id": user_id,
                "type": f"grace_period_{days_remaining}",
                "sent_at": datetime.now(timezone.utc).isoformat()
            })
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send grace period warning: {e}")
            return False
    
    # ==================== OAuth Helpers ====================
    
    def get_oauth_providers(self) -> List[Dict]:
        """Get list of available OAuth providers"""
        return [
            {
                "id": provider_id,
                "name": config["name"],
                "icon": config.get("icon", provider_id),
                "enabled": bool(os.environ.get(f"{provider_id.upper()}_CLIENT_ID"))
            }
            for provider_id, config in OAUTH_CONFIGS.items()
        ]
    
    async def link_oauth_account(
        self, 
        user_id: str, 
        provider: str, 
        provider_user_id: str,
        provider_email: str = None,
        provider_username: str = None,
        access_token: str = None
    ) -> Dict:
        """Link OAuth provider to user account"""
        
        await self.oauth_connections.update_one(
            {"user_id": user_id, "provider": provider},
            {"$set": {
                "user_id": user_id,
                "provider": provider,
                "provider_user_id": provider_user_id,
                "provider_email": provider_email,
                "provider_username": provider_username,
                "linked_at": datetime.now(timezone.utc).isoformat()
            }},
            upsert=True
        )
        
        return {"success": True, "message": f"{provider} account linked"}
    
    async def get_user_oauth_connections(self, user_id: str) -> List[Dict]:
        """Get all OAuth connections for a user"""
        cursor = self.oauth_connections.find(
            {"user_id": user_id},
            {"_id": 0, "access_token": 0}
        )
        return await cursor.to_list(length=20)
    
    async def find_user_by_oauth(self, provider: str, provider_user_id: str) -> Optional[Dict]:
        """Find user by OAuth connection"""
        connection = await self.oauth_connections.find_one({
            "provider": provider,
            "provider_user_id": provider_user_id
        })
        
        if connection:
            user = await self.users.find_one({"id": connection["user_id"]}, {"_id": 0, "password_hash": 0})
            return user
        
        return None
