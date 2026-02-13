"""
Advanced Authentication Service for KSR Shiesty Vibes IDE
Features:
- Email verification on signup
- Password reset flow
- WebAuthn/Passkeys support
- PIN backup authentication
- Whitelist/invite-only registration
- Security alerts via email
"""

import os
import asyncio
import secrets
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from pydantic import BaseModel, EmailStr, Field
import resend
import uuid
import json
import base64

logger = logging.getLogger(__name__)

# Initialize Resend
resend.api_key = os.environ.get('RESEND_API_KEY')
SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'noreply@shadowcitadel.black')
APP_NAME = "KSR Shiesty Vibes IDE"
APP_URL = os.environ.get('APP_URL', 'https://submission-hub-9.preview.emergentagent.com')


# ============= Pydantic Models =============

class InviteCode(BaseModel):
    code: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    max_uses: int = 1
    uses: int = 0
    used_by: List[str] = []
    is_active: bool = True

class EmailInvite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    token: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    used: bool = False

class VerificationToken(BaseModel):
    user_id: str
    token: str
    type: str  # 'email_verification', 'password_reset', 'pin_setup'
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    used: bool = False

class WebAuthnCredential(BaseModel):
    id: str
    user_id: str
    credential_id: str
    public_key: str
    sign_count: int = 0
    device_name: str = "Unknown Device"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_used: Optional[datetime] = None

class UserPIN(BaseModel):
    user_id: str
    pin_hash: str
    attempts: int = 0
    locked_until: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============= Email Templates =============

def get_verification_email_html(username: str, verification_link: str) -> str:
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; background-color: #0f172a; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #0f172a; padding: 40px 20px;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; border: 1px solid #334155;">
                        <tr>
                            <td style="padding: 40px; text-align: center;">
                                <h1 style="color: #a855f7; font-size: 28px; margin: 0 0 10px 0;">👑 {APP_NAME}</h1>
                                <p style="color: #94a3b8; font-size: 14px; margin: 0;">Shadow Citadel Security</p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 0 40px 40px;">
                                <h2 style="color: #f1f5f9; font-size: 22px; margin: 0 0 20px 0;">Welcome, {username}!</h2>
                                <p style="color: #cbd5e1; font-size: 16px; line-height: 1.6; margin: 0 0 30px 0;">
                                    Your account has been created. Please verify your email to activate your access to the Shadow Citadel.
                                </p>
                                <table cellpadding="0" cellspacing="0" style="margin: 0 auto;">
                                    <tr>
                                        <td style="background: linear-gradient(135deg, #a855f7 0%, #6366f1 100%); border-radius: 8px;">
                                            <a href="{verification_link}" style="display: inline-block; padding: 16px 32px; color: #ffffff; text-decoration: none; font-weight: 600; font-size: 16px;">
                                                ✓ Verify Email
                                            </a>
                                        </td>
                                    </tr>
                                </table>
                                <p style="color: #64748b; font-size: 13px; margin: 30px 0 0 0;">
                                    This link expires in 24 hours. If you didn't create this account, ignore this email.
                                </p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 20px 40px; border-top: 1px solid #334155; text-align: center;">
                                <p style="color: #475569; font-size: 12px; margin: 0;">
                                    🔒 Secured by Shadow Citadel • {datetime.utcnow().year}
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


def get_password_reset_email_html(username: str, reset_link: str) -> str:
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; background-color: #0f172a; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #0f172a; padding: 40px 20px;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; border: 1px solid #334155;">
                        <tr>
                            <td style="padding: 40px; text-align: center;">
                                <h1 style="color: #a855f7; font-size: 28px; margin: 0 0 10px 0;">🔐 Password Reset</h1>
                                <p style="color: #94a3b8; font-size: 14px; margin: 0;">{APP_NAME}</p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 0 40px 40px;">
                                <h2 style="color: #f1f5f9; font-size: 22px; margin: 0 0 20px 0;">Hey {username},</h2>
                                <p style="color: #cbd5e1; font-size: 16px; line-height: 1.6; margin: 0 0 30px 0;">
                                    We received a request to reset your password. Click the button below to create a new password.
                                </p>
                                <table cellpadding="0" cellspacing="0" style="margin: 0 auto;">
                                    <tr>
                                        <td style="background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); border-radius: 8px;">
                                            <a href="{reset_link}" style="display: inline-block; padding: 16px 32px; color: #ffffff; text-decoration: none; font-weight: 600; font-size: 16px;">
                                                🔑 Reset Password
                                            </a>
                                        </td>
                                    </tr>
                                </table>
                                <p style="color: #fca5a5; font-size: 13px; margin: 30px 0 0 0;">
                                    ⚠️ This link expires in 1 hour. If you didn't request this, secure your account immediately.
                                </p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 20px 40px; border-top: 1px solid #334155; text-align: center;">
                                <p style="color: #475569; font-size: 12px; margin: 0;">
                                    🛡️ Shadow Citadel Security Team
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


def get_security_alert_email_html(username: str, alert_type: str, details: Dict) -> str:
    alert_colors = {
        "login_new_device": "#f59e0b",
        "password_changed": "#22c55e",
        "failed_login_attempts": "#ef4444",
        "account_locked": "#ef4444",
        "suspicious_activity": "#ef4444"
    }
    color = alert_colors.get(alert_type, "#a855f7")
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; background-color: #0f172a; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #0f172a; padding: 40px 20px;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; border: 1px solid {color};">
                        <tr>
                            <td style="padding: 40px; text-align: center; border-bottom: 2px solid {color};">
                                <h1 style="color: {color}; font-size: 28px; margin: 0 0 10px 0;">🚨 Security Alert</h1>
                                <p style="color: #94a3b8; font-size: 14px; margin: 0;">{APP_NAME}</p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 40px;">
                                <h2 style="color: #f1f5f9; font-size: 20px; margin: 0 0 20px 0;">{alert_type.replace('_', ' ').title()}</h2>
                                <p style="color: #cbd5e1; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                                    Hello {username}, we detected the following activity on your account:
                                </p>
                                <table width="100%" style="background-color: #1e293b; border-radius: 8px; margin: 0 0 20px 0;">
                                    <tr>
                                        <td style="padding: 20px;">
                                            <p style="color: #94a3b8; font-size: 14px; margin: 0 0 10px 0;">
                                                <strong>Time:</strong> {details.get('timestamp', datetime.utcnow().isoformat())}
                                            </p>
                                            <p style="color: #94a3b8; font-size: 14px; margin: 0 0 10px 0;">
                                                <strong>IP Address:</strong> {details.get('ip', 'Unknown')}
                                            </p>
                                            <p style="color: #94a3b8; font-size: 14px; margin: 0;">
                                                <strong>Details:</strong> {details.get('message', 'No additional details')}
                                            </p>
                                        </td>
                                    </tr>
                                </table>
                                <p style="color: #fca5a5; font-size: 14px; margin: 0;">
                                    If this wasn't you, please secure your account immediately by changing your password.
                                </p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 20px 40px; border-top: 1px solid #334155; text-align: center;">
                                <p style="color: #475569; font-size: 12px; margin: 0;">
                                    🛡️ Shadow Citadel Security • Automated Alert
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


def get_invite_email_html(inviter: str, invite_link: str, invite_code: str = None) -> str:
    code_section = ""
    if invite_code:
        code_section = f"""
                                <table width="100%" style="background-color: #1e293b; border-radius: 8px; margin: 20px 0;">
                                    <tr>
                                        <td style="padding: 20px; text-align: center;">
                                            <p style="color: #94a3b8; font-size: 12px; margin: 0 0 8px 0;">YOUR INVITE CODE</p>
                                            <p style="color: #a855f7; font-size: 24px; font-family: monospace; font-weight: bold; margin: 0; letter-spacing: 2px;">
                                                {invite_code}
                                            </p>
                                            <p style="color: #64748b; font-size: 11px; margin: 8px 0 0 0;">Copy this code to register manually</p>
                                        </td>
                                    </tr>
                                </table>
        """
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; background-color: #0f172a; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #0f172a; padding: 40px 20px;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; border: 1px solid #a855f7;">
                        <tr>
                            <td style="padding: 40px; text-align: center;">
                                <h1 style="color: #a855f7; font-size: 28px; margin: 0 0 10px 0;">👑 You're Invited</h1>
                                <p style="color: #94a3b8; font-size: 14px; margin: 0;">{APP_NAME}</p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 0 40px 40px;">
                                <h2 style="color: #f1f5f9; font-size: 22px; margin: 0 0 20px 0;">Welcome to the Shadow Citadel</h2>
                                <p style="color: #cbd5e1; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                                    <strong style="color: #a855f7;">{inviter}</strong> has invited you to join {APP_NAME} - an elite AI-powered development environment.
                                </p>
                                <table cellpadding="0" cellspacing="0" style="margin: 0 auto;">
                                    <tr>
                                        <td style="background: linear-gradient(135deg, #a855f7 0%, #6366f1 100%); border-radius: 8px;">
                                            <a href="{invite_link}" style="display: inline-block; padding: 16px 32px; color: #ffffff; text-decoration: none; font-weight: 600; font-size: 16px;">
                                                🚀 Accept Invitation
                                            </a>
                                        </td>
                                    </tr>
                                </table>
                                {code_section}
                                <p style="color: #64748b; font-size: 13px; margin: 30px 0 0 0;">
                                    This invite expires in 7 days. Access is exclusive and by invitation only.
                                </p>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 20px 40px; border-top: 1px solid #334155; text-align: center;">
                                <p style="color: #475569; font-size: 12px; margin: 0;">
                                    🔒 Whitelist-Only Access • Shadow Citadel
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


# ============= Auth Service Class =============

class AdvancedAuthService:
    """Comprehensive authentication service with all security features"""
    
    def __init__(self, db):
        self.db = db
        self.users = db.users
        self.tokens = db.verification_tokens
        self.invites = db.invite_codes
        self.email_invites = db.email_invites
        self.webauthn_credentials = db.webauthn_credentials
        self.user_pins = db.user_pins
        self.security_logs = db.security_logs
        
    # ============= Invite System =============
    
    async def generate_invite_code(self, created_by: str, max_uses: int = 1, expires_days: int = 30) -> Dict:
        """Generate an invite code for whitelist registration"""
        code = f"KSR-{secrets.token_hex(4).upper()}-{secrets.token_hex(4).upper()}"
        
        invite = {
            "code": code,
            "created_by": created_by,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(days=expires_days) if expires_days > 0 else None,
            "max_uses": max_uses,
            "uses": 0,
            "used_by": [],
            "is_active": True
        }
        
        await self.invites.insert_one(invite)
        logger.info(f"Generated invite code: {code} by {created_by}")
        
        return {"code": code, "expires_at": invite["expires_at"].isoformat() if invite["expires_at"] else None, "max_uses": max_uses}
    
    async def validate_invite_code(self, code: str) -> tuple[bool, str]:
        """Validate an invite code"""
        invite = await self.invites.find_one({"code": code, "is_active": True})
        
        if not invite:
            return False, "Invalid invite code"
        
        if invite.get("expires_at") and datetime.utcnow() > invite["expires_at"]:
            return False, "Invite code has expired"
        
        if invite["uses"] >= invite["max_uses"]:
            return False, "Invite code has reached maximum uses"
        
        return True, "Valid"
    
    async def use_invite_code(self, code: str, user_id: str) -> bool:
        """Mark invite code as used"""
        result = await self.invites.update_one(
            {"code": code, "is_active": True},
            {
                "$inc": {"uses": 1},
                "$push": {"used_by": user_id}
            }
        )
        return result.modified_count > 0
    
    async def send_email_invite(self, email: str, inviter_username: str, inviter_id: str) -> Dict:
        """Send an email invitation with both link and invite code"""
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(days=7)
        
        # Generate an invite code for this email invite
        invite_code = f"KSR-{secrets.token_hex(4).upper()}-{secrets.token_hex(4).upper()}"
        
        # Store the email invite
        email_invite = {
            "id": str(uuid.uuid4()),
            "email": email,
            "token": token,
            "invite_code": invite_code,
            "created_by": inviter_id,
            "created_at": datetime.utcnow(),
            "expires_at": expires_at,
            "used": False
        }
        
        await self.email_invites.insert_one(email_invite)
        
        # Also create an invite code entry
        code_entry = {
            "code": invite_code,
            "created_by": inviter_id,
            "created_at": datetime.utcnow(),
            "expires_at": expires_at,
            "max_uses": 1,
            "uses": 0,
            "used_by": [],
            "is_active": True,
            "email_linked": email
        }
        await self.invites.insert_one(code_entry)
        
        # Send invite email with both link and code
        invite_link = f"{APP_URL}/register?invite={token}"
        
        try:
            await asyncio.to_thread(
                resend.Emails.send,
                {
                    "from": SENDER_EMAIL,
                    "to": [email],
                    "subject": f"🔑 You're Invited to {APP_NAME}",
                    "html": get_invite_email_html(inviter_username, invite_link, invite_code)
                }
            )
            logger.info(f"Invite email sent to {email} with code {invite_code}")
            return {"success": True, "message": f"Invitation sent to {email}", "invite_code": invite_code}
        except Exception as e:
            logger.error(f"Failed to send invite email: {e}")
            return {"success": False, "error": str(e)}
    
    async def validate_email_invite(self, token: str) -> tuple[bool, str, Optional[str]]:
        """Validate an email invite token"""
        invite = await self.email_invites.find_one({"token": token, "used": False})
        
        if not invite:
            return False, "Invalid or already used invite", None
        
        if datetime.utcnow() > invite["expires_at"]:
            return False, "Invite has expired", None
        
        return True, "Valid", invite["email"]
    
    # ============= Email Verification =============
    
    async def create_verification_token(self, user_id: str, token_type: str, hours_valid: int = 24) -> str:
        """Create a verification token"""
        token = secrets.token_urlsafe(32)
        
        token_doc = {
            "user_id": user_id,
            "token": token,
            "type": token_type,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=hours_valid),
            "used": False
        }
        
        await self.tokens.insert_one(token_doc)
        return token
    
    async def send_verification_email(self, user_id: str, username: str, email: str) -> Dict:
        """Send email verification"""
        token = await self.create_verification_token(user_id, "email_verification", 24)
        verification_link = f"{APP_URL}/verify-email?token={token}"
        
        try:
            await asyncio.to_thread(
                resend.Emails.send,
                {
                    "from": SENDER_EMAIL,
                    "to": [email],
                    "subject": f"✓ Verify your {APP_NAME} account",
                    "html": get_verification_email_html(username, verification_link)
                }
            )
            logger.info(f"Verification email sent to {email}")
            return {"success": True, "message": "Verification email sent"}
        except Exception as e:
            logger.error(f"Failed to send verification email: {e}")
            return {"success": False, "error": str(e)}
    
    async def verify_email(self, token: str) -> tuple[bool, str]:
        """Verify email with token"""
        token_doc = await self.tokens.find_one({
            "token": token,
            "type": "email_verification",
            "used": False
        })
        
        if not token_doc:
            return False, "Invalid or expired verification token"
        
        if datetime.utcnow() > token_doc["expires_at"]:
            return False, "Verification token has expired"
        
        # Mark token as used
        await self.tokens.update_one(
            {"token": token},
            {"$set": {"used": True}}
        )
        
        # Mark user as verified
        await self.users.update_one(
            {"id": token_doc["user_id"]},
            {"$set": {"email_verified": True, "verified_at": datetime.utcnow()}}
        )
        
        return True, "Email verified successfully"
    
    # ============= Password Reset =============
    
    async def send_password_reset_email(self, email: str) -> Dict:
        """Send password reset email"""
        user = await self.users.find_one({"email": email}, {"_id": 0})
        
        if not user:
            # Don't reveal if email exists
            return {"success": True, "message": "If the email exists, a reset link has been sent"}
        
        token = await self.create_verification_token(user["id"], "password_reset", 1)  # 1 hour
        reset_link = f"{APP_URL}/reset-password?token={token}"
        
        try:
            await asyncio.to_thread(
                resend.Emails.send,
                {
                    "from": SENDER_EMAIL,
                    "to": [email],
                    "subject": f"🔑 Reset your {APP_NAME} password",
                    "html": get_password_reset_email_html(user["username"], reset_link)
                }
            )
            logger.info(f"Password reset email sent to {email}")
            return {"success": True, "message": "If the email exists, a reset link has been sent"}
        except Exception as e:
            logger.error(f"Failed to send reset email: {e}")
            return {"success": False, "error": str(e)}
    
    async def reset_password(self, token: str, new_password_hash: str) -> tuple[bool, str]:
        """Reset password with token"""
        token_doc = await self.tokens.find_one({
            "token": token,
            "type": "password_reset",
            "used": False
        })
        
        if not token_doc:
            return False, "Invalid or expired reset token"
        
        if datetime.utcnow() > token_doc["expires_at"]:
            return False, "Reset token has expired"
        
        # Mark token as used
        await self.tokens.update_one(
            {"token": token},
            {"$set": {"used": True}}
        )
        
        # Update password
        await self.users.update_one(
            {"id": token_doc["user_id"]},
            {"$set": {"password_hash": new_password_hash, "updated_at": datetime.utcnow()}}
        )
        
        # Get user for alert
        user = await self.users.find_one({"id": token_doc["user_id"]}, {"_id": 0})
        if user and user.get("email"):
            await self.send_security_alert(user["id"], user["username"], user["email"], "password_changed", {
                "message": "Your password was successfully changed"
            })
        
        return True, "Password reset successfully"
    
    # ============= PIN Authentication =============
    
    async def setup_pin(self, user_id: str, pin: str) -> Dict:
        """Set up PIN for user"""
        # Hash the PIN
        pin_hash = hashlib.sha256(f"{user_id}:{pin}".encode()).hexdigest()
        
        pin_doc = {
            "user_id": user_id,
            "pin_hash": pin_hash,
            "attempts": 0,
            "locked_until": None,
            "created_at": datetime.utcnow()
        }
        
        await self.user_pins.update_one(
            {"user_id": user_id},
            {"$set": pin_doc},
            upsert=True
        )
        
        return {"success": True, "message": "PIN set up successfully"}
    
    async def verify_pin(self, user_id: str, pin: str) -> tuple[bool, str]:
        """Verify user PIN"""
        pin_doc = await self.user_pins.find_one({"user_id": user_id})
        
        if not pin_doc:
            return False, "PIN not set up"
        
        # Check if locked
        if pin_doc.get("locked_until") and datetime.utcnow() < pin_doc["locked_until"]:
            remaining = (pin_doc["locked_until"] - datetime.utcnow()).seconds // 60
            return False, f"PIN locked. Try again in {remaining} minutes"
        
        # Verify PIN
        pin_hash = hashlib.sha256(f"{user_id}:{pin}".encode()).hexdigest()
        
        if pin_hash == pin_doc["pin_hash"]:
            # Reset attempts on success
            await self.user_pins.update_one(
                {"user_id": user_id},
                {"$set": {"attempts": 0, "locked_until": None}}
            )
            return True, "PIN verified"
        else:
            # Increment failed attempts
            attempts = pin_doc.get("attempts", 0) + 1
            update = {"$set": {"attempts": attempts}}
            
            if attempts >= 5:
                update["$set"]["locked_until"] = datetime.utcnow() + timedelta(minutes=30)
            
            await self.user_pins.update_one({"user_id": user_id}, update)
            
            if attempts >= 5:
                return False, "Too many failed attempts. PIN locked for 30 minutes"
            
            return False, f"Incorrect PIN. {5 - attempts} attempts remaining"
    
    # ============= WebAuthn/Passkeys =============
    
    async def register_webauthn_credential(self, user_id: str, credential_data: Dict) -> Dict:
        """Register a WebAuthn credential (passkey)"""
        credential = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "credential_id": credential_data["credential_id"],
            "public_key": credential_data["public_key"],
            "sign_count": 0,
            "device_name": credential_data.get("device_name", "Unknown Device"),
            "created_at": datetime.utcnow(),
            "last_used": None
        }
        
        await self.webauthn_credentials.insert_one(credential)
        logger.info(f"WebAuthn credential registered for user {user_id}")
        
        return {"success": True, "credential_id": credential["id"], "device_name": credential["device_name"]}
    
    async def get_user_credentials(self, user_id: str) -> List[Dict]:
        """Get all WebAuthn credentials for a user"""
        cursor = self.webauthn_credentials.find(
            {"user_id": user_id},
            {"_id": 0, "public_key": 0}  # Don't expose public key
        )
        return await cursor.to_list(length=10)
    
    async def update_credential_sign_count(self, credential_id: str, sign_count: int) -> bool:
        """Update sign count after successful authentication"""
        result = await self.webauthn_credentials.update_one(
            {"credential_id": credential_id},
            {
                "$set": {
                    "sign_count": sign_count,
                    "last_used": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0
    
    async def delete_credential(self, user_id: str, credential_id: str) -> bool:
        """Delete a WebAuthn credential"""
        result = await self.webauthn_credentials.delete_one({
            "user_id": user_id,
            "id": credential_id
        })
        return result.deleted_count > 0
    
    # ============= Security Alerts =============
    
    async def send_security_alert(self, user_id: str, username: str, email: str, 
                                   alert_type: str, details: Dict, ip: str = None) -> Dict:
        """Send security alert email"""
        details["timestamp"] = datetime.utcnow().isoformat()
        details["ip"] = ip or "Unknown"
        
        # Log the alert
        await self.security_logs.insert_one({
            "user_id": user_id,
            "alert_type": alert_type,
            "details": details,
            "created_at": datetime.utcnow()
        })
        
        try:
            await asyncio.to_thread(
                resend.Emails.send,
                {
                    "from": SENDER_EMAIL,
                    "to": [email],
                    "subject": f"🚨 Security Alert - {APP_NAME}",
                    "html": get_security_alert_email_html(username, alert_type, details)
                }
            )
            logger.info(f"Security alert sent to {email}: {alert_type}")
            return {"success": True}
        except Exception as e:
            logger.error(f"Failed to send security alert: {e}")
            return {"success": False, "error": str(e)}
    
    # ============= Admin Functions =============
    
    async def get_all_invites(self, admin_id: str) -> List[Dict]:
        """Get all invite codes (admin only)"""
        cursor = self.invites.find({}, {"_id": 0}).sort("created_at", -1)
        invites = await cursor.to_list(length=100)
        
        for invite in invites:
            for key in ["created_at", "expires_at"]:
                if isinstance(invite.get(key), datetime):
                    invite[key] = invite[key].isoformat()
        
        return invites
    
    async def deactivate_invite(self, code: str) -> bool:
        """Deactivate an invite code"""
        result = await self.invites.update_one(
            {"code": code},
            {"$set": {"is_active": False}}
        )
        return result.modified_count > 0
    
    async def get_whitelist_status(self) -> Dict:
        """Get whitelist status and stats"""
        total_invites = await self.invites.count_documents({})
        active_invites = await self.invites.count_documents({"is_active": True})
        email_invites_sent = await self.email_invites.count_documents({})
        email_invites_used = await self.email_invites.count_documents({"used": True})
        
        return {
            "whitelist_enabled": True,
            "total_invite_codes": total_invites,
            "active_invite_codes": active_invites,
            "email_invites_sent": email_invites_sent,
            "email_invites_used": email_invites_used
        }
