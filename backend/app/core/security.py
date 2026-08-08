# backend/app/core/security.py

import logging
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

logger = logging.getLogger("app.core.security")

# ─── Configuration ────────────────────────────────────────────────────────────
SECRET_KEY = "nexora-fraud-platform-secret-key-change-in-production-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours

# ─── Password Hashing ─────────────────────────────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ─── OAuth2 Scheme (optional, for protected routes) ───────────────────────────
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT access token.

    Args:
        data: Payload dict (typically {"sub": user_id, "role": role})
        expires_delta: Token expiry duration. Defaults to ACCESS_TOKEN_EXPIRE_MINUTES.

    Returns:
        Signed JWT string.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta if expires_delta else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and verify a JWT access token.

    Returns:
        Decoded payload dict, or None if token is invalid/expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        logger.warning(f"JWT decode failed: {e}")
        return None


def get_optional_current_user(token: Optional[str] = Depends(oauth2_scheme)) -> Optional[dict]:
    """
    Dependency: Returns decoded token payload, or None if no token is provided.
    Use this for optional authentication endpoints.
    """
    if not token:
        return None
    return decode_access_token(token)


def get_current_user(token: Optional[str] = Depends(oauth2_scheme)) -> dict:
    """
    Dependency: Validates JWT token and returns decoded payload.
    Raises HTTP 401 if token is missing or invalid.
    Use this for protected endpoints.
    """
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


# ─── Default Admin Credentials (Dev Only) ────────────────────────────────────
# In production, users should be stored in the database.
DEMO_USERS = {
    "admin": {
        "user_id": "admin",
        "username": "admin",
        "role": "ADMIN",
        "hashed_password": hash_password("nexora_admin_2024"),
    },
    "analyst": {
        "user_id": "analyst",
        "username": "analyst",
        "role": "ANALYST",
        "hashed_password": hash_password("nexora_analyst_2024"),
    },
    "investigator": {
        "user_id": "investigator",
        "username": "investigator",
        "role": "INVESTIGATOR",
        "hashed_password": hash_password("nexora_inv_2024"),
    },
}


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """
    Authenticate a user against the demo user store.
    In production, this should query the database.
    """
    user = DEMO_USERS.get(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user
