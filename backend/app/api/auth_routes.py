# backend/app/api/auth_routes.py

import logging
from fastapi import APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from pydantic import BaseModel
from typing import Optional

from app.core.security import (
    authenticate_user,
    create_access_token,
    decode_access_token,
    DEMO_USERS,
)

logger = logging.getLogger("app.api.auth_routes")

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: str
    username: str
    role: str


class LoginRequest(BaseModel):
    username: str
    password: str


class UserInfoResponse(BaseModel):
    user_id: str
    username: str
    role: str


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    """
    Authenticates user credentials and returns a JWT access token.
    
    Demo credentials:
    - admin / nexora_admin_2024
    - analyst / nexora_analyst_2024
    - investigator / nexora_inv_2024
    """
    user = authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = {
        "sub": user["user_id"],
        "username": user["username"],
        "role": user["role"],
    }
    access_token = create_access_token(data=token_data)

    logger.info(f"User '{payload.username}' logged in successfully (role={user['role']})")

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user["user_id"],
        username=user["username"],
        role=user["role"],
    )


@router.post("/login/form", response_model=TokenResponse)
def login_form(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2-compatible form login endpoint (for Swagger UI testing).
    """
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = {
        "sub": user["user_id"],
        "username": user["username"],
        "role": user["role"],
    }
    access_token = create_access_token(data=token_data)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user["user_id"],
        username=user["username"],
        role=user["role"],
    )


@router.get("/me")
def get_current_user_info(authorization: Optional[str] = None):
    """
    Returns current user info from token. Pass token in Authorization header.
    
    This endpoint is lenient — returns demo user list if no token provided.
    """
    if not authorization or not authorization.startswith("Bearer "):
        # Return demo user list for development convenience
        return {
            "message": "No token provided. Demo users available.",
            "demo_users": [
                {"username": "admin", "password": "nexora_admin_2024", "role": "ADMIN"},
                {"username": "analyst", "password": "nexora_analyst_2024", "role": "ANALYST"},
                {"username": "investigator", "password": "nexora_inv_2024", "role": "INVESTIGATOR"},
            ],
        }

    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    return {
        "user_id": payload.get("sub"),
        "username": payload.get("username"),
        "role": payload.get("role"),
    }


@router.get("/users")
def list_demo_users():
    """
    Returns list of available demo user accounts.
    For development use only.
    """
    return {
        "users": [
            {"username": u["username"], "role": u["role"]}
            for u in DEMO_USERS.values()
        ]
    }
