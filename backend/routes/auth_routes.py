"""
Authentication Routes - All auth-related endpoints
Includes: register, login, email verification, password reset, PIN, passkeys, invites, whitelist
"""

from fastapi import APIRouter, HTTPException, Depends, status, Request
from datetime import datetime
import logging

from models import UserCreate, UserLogin, UserResponse, Token, User
from auth import get_password_hash, verify_password, create_access_token, get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

# These will be injected from main server
users_collection = None
auth_service = None
security_service = None
WHITELIST_ENABLED = True


def init_auth_routes(users_coll, auth_svc, security_svc, whitelist_enabled=True):
    """Initialize route dependencies"""
    global users_collection, auth_service, security_service, WHITELIST_ENABLED
    users_collection = users_coll
    auth_service = auth_svc
    security_service = security_svc
    WHITELIST_ENABLED = whitelist_enabled


# ============= Core Authentication =============

@router.post("/register", response_model=Token)
async def register(user_data: UserCreate, request: Request):
    """Register a new user (requires invite code if whitelist enabled)"""
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()
    
    # Check IP block for registration abuse
    if security_service:
        ip_blocked, remaining = security_service.brute_force.is_ip_blocked(client_ip)
        if ip_blocked:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many requests from this IP. Try again in {remaining} seconds.",
                headers={"Retry-After": str(remaining)}
            )
    
    invite_code = user_data.invite_code if hasattr(user_data, "invite_code") else None
    
    # Check whitelist
    if WHITELIST_ENABLED:
        if not invite_code:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Registration requires an invite code. This is a whitelist-only platform."
            )
        
        valid, message = await auth_service.validate_invite_code(invite_code)
        if not valid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=message
            )
    
    # Password strength validation
    password = user_data.password
    if len(password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    if not any(c.isupper() for c in password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one uppercase letter"
        )
    if not any(c.islower() for c in password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one lowercase letter"
        )
    if not any(c.isdigit() for c in password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one number"
        )
    
    # Check if username exists
    existing_user = await users_collection.find_one({"username": user_data.username})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email exists (if provided)
    email = user_data.email if hasattr(user_data, "email") else None
    if email:
        existing_email = await users_collection.find_one({"email": email})
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Create new user
    user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password)
    )
    
    user_dict = user.dict()
    if email:
        user_dict["email"] = email
        user_dict["email_verified"] = False
    
    await users_collection.insert_one(user_dict)
    
    # Mark invite code as used
    if invite_code:
        await auth_service.use_invite_code(invite_code, user.id)
    
    # Send verification email if email provided
    if email:
        await auth_service.send_verification_email(user.id, user.username, email)
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.id, "username": user.username}
    )
    
    user_response = UserResponse(
        id=user.id,
        username=user.username,
        created_at=user.created_at
    )
    
    return Token(access_token=access_token, user=user_response)


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, request: Request):
    """Login user with brute force protection"""
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    # Handle multiple IPs in x-forwarded-for
    if "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()
    
    # Check brute force protection BEFORE attempting login
    if security_service:
        brute_check = security_service.check_brute_force(credentials.username, client_ip)
        if not brute_check["allowed"]:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=brute_check["reason"],
                headers={"Retry-After": str(brute_check.get("retry_after", 60))}
            )
    
    user = await users_collection.find_one({"username": credentials.username})
    
    if not user or not verify_password(credentials.password, user['password_hash']):
        # Record failed auth attempt for brute force tracking (async for auto-ban)
        if security_service:
            await security_service.record_login_attempt(False, credentials.username, client_ip)
            # Get remaining attempts for helpful error message
            remaining = security_service.brute_force.get_attempts_remaining(credentials.username)
            detail = "Incorrect username or password"
            if remaining <= 3 and remaining > 0:
                detail += f" ({remaining} attempts remaining before lockout)"
            elif remaining == 0:
                detail = "Account locked due to too many failed attempts. Please try again later."
        else:
            detail = "Incorrect username or password"
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail
        )
    
    # Record successful auth - clears failed attempts
    if security_service:
        await security_service.record_login_attempt(True, credentials.username, client_ip)
    
    # Create access token with admin status
    access_token = create_access_token(
        data={
            "sub": user['id'], 
            "username": user['username'],
            "is_admin": user.get('is_admin', False),
            "role": user.get('role', 'user')
        }
    )
    
    user_response = UserResponse(
        id=user['id'],
        username=user['username'],
        created_at=user['created_at'],
        is_admin=user.get('is_admin', False),
        role=user.get('role', 'user')
    )
    
    return Token(access_token=access_token, user=user_response)


@router.post("/bootstrap")
async def bootstrap_admin():
    """
    Bootstrap the first admin user if no users exist.
    This endpoint only works when the database is empty.
    """
    # Check if any users exist
    user_count = await users_collection.count_documents({})
    
    if user_count > 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bootstrap not allowed - users already exist"
        )
    
    # Create the default admin user
    admin_user = User(
        username="kingshadowreaper",
        password_hash=get_password_hash("KSR2024!")
    )
    
    user_dict = admin_user.dict()
    user_dict["is_admin"] = True
    
    await users_collection.insert_one(user_dict)
    
    logger.info("✅ Bootstrap complete - admin user created")
    
    return {
        "success": True,
        "message": "Admin user 'kingshadowreaper' created successfully",
        "username": "kingshadowreaper"
    }


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    user = await users_collection.find_one({"id": current_user['id']})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=user['id'],
        username=user['username'],
        created_at=user['created_at'],
        is_admin=user.get('is_admin', False),
        role=user.get('role', 'user')
    )


# ============= Email Verification =============

@router.post("/verify-email")
async def verify_email(data: dict):
    """Verify email with token"""
    token = data.get("token")
    if not token:
        raise HTTPException(status_code=400, detail="Token required")
    
    success, message = await auth_service.verify_email(token)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@router.post("/forgot-password")
async def forgot_password(data: dict):
    """Request password reset email"""
    email = data.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    result = await auth_service.send_password_reset_email(email)
    return result


@router.post("/reset-password")
async def reset_password(data: dict):
    """Reset password with token"""
    token = data.get("token")
    new_password = data.get("new_password")
    
    if not token or not new_password:
        raise HTTPException(status_code=400, detail="Token and new password required")
    
    if len(new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    new_hash = get_password_hash(new_password)
    success, message = await auth_service.reset_password(token, new_hash)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@router.post("/resend-verification")
async def resend_verification(current_user: dict = Depends(get_current_user)):
    """Resend email verification"""
    user = await users_collection.find_one({"id": current_user['id']}, {"_id": 0})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.get("email"):
        raise HTTPException(status_code=400, detail="No email associated with account")
    
    if user.get("email_verified"):
        return {"success": True, "message": "Email already verified"}
    
    result = await auth_service.send_verification_email(user['id'], user['username'], user['email'])
    return result


# ============= PIN Authentication =============

@router.post("/pin/setup")
async def setup_pin(data: dict, current_user: dict = Depends(get_current_user)):
    """Set up PIN for account"""
    pin = data.get("pin")
    
    if not pin or len(pin) < 4 or len(pin) > 8:
        raise HTTPException(status_code=400, detail="PIN must be 4-8 digits")
    
    if not pin.isdigit():
        raise HTTPException(status_code=400, detail="PIN must contain only numbers")
    
    result = await auth_service.setup_pin(current_user['id'], pin)
    return result


@router.post("/pin/verify")
async def verify_pin(data: dict, current_user: dict = Depends(get_current_user)):
    """Verify PIN for sensitive operations"""
    pin = data.get("pin")
    
    if not pin:
        raise HTTPException(status_code=400, detail="PIN required")
    
    success, message = await auth_service.verify_pin(current_user['id'], pin)
    
    if not success:
        raise HTTPException(status_code=401, detail=message)
    
    return {"success": True, "message": message}


# ============= WebAuthn/Passkeys =============

@router.post("/passkey/register")
async def register_passkey(data: dict, current_user: dict = Depends(get_current_user)):
    """Register a new passkey/WebAuthn credential"""
    credential_data = {
        "credential_id": data.get("credential_id"),
        "public_key": data.get("public_key"),
        "device_name": data.get("device_name", "Unknown Device")
    }
    
    if not credential_data["credential_id"] or not credential_data["public_key"]:
        raise HTTPException(status_code=400, detail="Credential ID and public key required")
    
    result = await auth_service.register_webauthn_credential(current_user['id'], credential_data)
    return result


@router.get("/passkey/credentials")
async def get_passkeys(current_user: dict = Depends(get_current_user)):
    """Get all registered passkeys for user"""
    credentials = await auth_service.get_user_credentials(current_user['id'])
    return {"success": True, "credentials": credentials}


@router.delete("/passkey/{credential_id}")
async def delete_passkey(credential_id: str, current_user: dict = Depends(get_current_user)):
    """Delete a passkey"""
    success = await auth_service.delete_credential(current_user['id'], credential_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Credential not found")
    
    return {"success": True, "message": "Passkey deleted"}


# ============= Invite System =============

@router.post("/invite/generate")
async def generate_invite_code(data: dict, current_user: dict = Depends(get_current_user)):
    """Generate an invite code"""
    max_uses = data.get("max_uses", 1)
    expires_days = data.get("expires_days", 30)
    
    result = await auth_service.generate_invite_code(current_user['id'], max_uses, expires_days)
    return {"success": True, "invite": result}


@router.post("/invite/send-email")
async def send_email_invite(data: dict, current_user: dict = Depends(get_current_user)):
    """Send an email invitation"""
    email = data.get("email")
    
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    # Get current user's username
    user = await users_collection.find_one({"id": current_user['id']}, {"_id": 0})
    
    result = await auth_service.send_email_invite(email, user['username'], current_user['id'])
    
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Failed to send invite"))
    
    return result


@router.post("/invite/validate")
async def validate_invite(data: dict):
    """Validate an invite code or email invite token"""
    invite_code = data.get("invite_code")
    email_token = data.get("email_token")
    
    if invite_code:
        valid, message = await auth_service.validate_invite_code(invite_code)
        return {"valid": valid, "message": message, "type": "invite_code"}
    
    if email_token:
        valid, message, email = await auth_service.validate_email_invite(email_token)
        return {"valid": valid, "message": message, "type": "email_invite", "email": email}
    
    raise HTTPException(status_code=400, detail="Invite code or email token required")


@router.get("/invite/list")
async def list_invites(current_user: dict = Depends(get_current_user)):
    """List all invite codes"""
    invites = await auth_service.get_all_invites(current_user['id'])
    return {"success": True, "invites": invites}


@router.post("/invite/deactivate")
async def deactivate_invite(data: dict, current_user: dict = Depends(get_current_user)):
    """Deactivate an invite code"""
    code = data.get("code")
    
    if not code:
        raise HTTPException(status_code=400, detail="Invite code required")
    
    success = await auth_service.deactivate_invite(code)
    
    if not success:
        raise HTTPException(status_code=404, detail="Invite code not found")
    
    return {"success": True, "message": "Invite deactivated"}


@router.get("/whitelist/status")
async def get_whitelist_status(current_user: dict = Depends(get_current_user)):
    """Get whitelist status and statistics"""
    stats = await auth_service.get_whitelist_status()
    return {"success": True, **stats}


# ============= Enhanced Auth: Email Verification, Forgot Password, PIN =============

enhanced_auth_service = None

def init_enhanced_auth(db):
    """Initialize enhanced auth service"""
    global enhanced_auth_service
    from enhanced_auth_service import EnhancedAuthService
    enhanced_auth_service = EnhancedAuthService(db)


@router.post("/verify-email/send")
async def send_verification_email(
    data: dict,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Send email verification link"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    email = data.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    base_url = str(request.base_url).rstrip("/")
    success = await enhanced_auth_service.send_verification_email(
        user_id=current_user["id"],
        username=current_user["username"],
        email=email,
        base_url=base_url
    )
    
    return {"success": success, "message": "Verification email sent" if success else "Failed to send email"}


@router.post("/verify-email/confirm")
async def confirm_email_verification(data: dict):
    """Confirm email with verification token"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    token = data.get("token")
    if not token:
        raise HTTPException(status_code=400, detail="Verification token required")
    
    result = await enhanced_auth_service.verify_email_token(token)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


@router.post("/forgot-password")
async def forgot_password(data: dict, request: Request):
    """Request password reset email"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    email = data.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    base_url = str(request.base_url).rstrip("/")
    await enhanced_auth_service.send_password_reset_email(email, base_url)
    
    # Always return success to not reveal if email exists
    return {"success": True, "message": "If this email exists, a reset link has been sent"}


@router.post("/reset-password")
async def reset_password(data: dict):
    """Reset password with token"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    token = data.get("token")
    new_password = data.get("new_password")
    
    if not token or not new_password:
        raise HTTPException(status_code=400, detail="Token and new password required")
    
    if len(new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    result = await enhanced_auth_service.reset_password(token, new_password)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


# ============= PIN Quick Login =============

@router.post("/pin/set")
async def set_pin(data: dict, current_user: dict = Depends(get_current_user)):
    """Set or update 6-digit PIN for quick login"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    pin = data.get("pin")
    if not pin:
        raise HTTPException(status_code=400, detail="PIN required")
    
    result = await enhanced_auth_service.set_pin(current_user["id"], pin)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


@router.post("/pin/verify")
async def verify_pin(data: dict):
    """Verify PIN for quick login - returns access token"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    user_id = data.get("user_id")
    pin = data.get("pin")
    
    if not user_id or not pin:
        raise HTTPException(status_code=400, detail="User ID and PIN required")
    
    result = await enhanced_auth_service.verify_pin(user_id, pin)
    
    if not result["success"]:
        raise HTTPException(status_code=401, detail=result["error"])
    
    # Get user and create token
    user = await users_collection.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    access_token = create_access_token(
        data={
            "sub": user["id"],
            "username": user["username"],
            "is_admin": user.get("is_admin", False),
            "role": user.get("role", "user")
        }
    )
    
    return {
        "success": True,
        "access_token": access_token,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "is_admin": user.get("is_admin", False)
        }
    }


@router.get("/pin/status")
async def get_pin_status(current_user: dict = Depends(get_current_user)):
    """Get PIN status for current user"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    status = await enhanced_auth_service.get_pin_status(current_user["id"])
    return {"success": True, **status}


# ============= OAuth Providers =============

@router.get("/oauth/providers")
async def get_oauth_providers():
    """Get list of available OAuth providers"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    providers = enhanced_auth_service.get_oauth_providers()
    return {"success": True, "providers": providers}


@router.get("/oauth/connections")
async def get_oauth_connections(current_user: dict = Depends(get_current_user)):
    """Get user's linked OAuth accounts"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    connections = await enhanced_auth_service.get_user_oauth_connections(current_user["id"])
    return {"success": True, "connections": connections}


# ============= Subscription Status =============

@router.get("/subscription/status")
async def get_subscription_status(current_user: dict = Depends(get_current_user)):
    """Get subscription status with grace period info"""
    if not enhanced_auth_service:
        raise HTTPException(status_code=500, detail="Enhanced auth not initialized")
    
    status = await enhanced_auth_service.check_subscription_status(current_user["id"])
    return {"success": True, **status}
