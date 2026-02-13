from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from pathlib import Path
import os

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Security configurations
# JWT_SECRET should be set in production via environment variable
# If not set, generate a secure random key (but warn in logs)
_default_secret = os.environ.get('JWT_SECRET')
if not _default_secret or _default_secret == 'super-secret-jwt-key-change-in-production-f8e9a7b6c5d4e3f2a1b0c9d8e7f6a5b4':
    import secrets
    import warnings
    _default_secret = secrets.token_urlsafe(64)
    warnings.warn(
        "JWT_SECRET not properly configured! Using a randomly generated secret. "
        "This will invalidate all tokens on server restart. "
        "Set JWT_SECRET environment variable for production use.",
        RuntimeWarning
    )
SECRET_KEY = _default_secret
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 1  # Reduced from 7 days for security

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> dict:
    """Decode and verify a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Dependency to get current authenticated user"""
    token = credentials.credentials
    payload = decode_token(token)
    user_id: str = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {
        "id": user_id, 
        "username": payload.get("username"),
        "is_admin": payload.get("is_admin", False),
        "role": payload.get("role", "user")
    }