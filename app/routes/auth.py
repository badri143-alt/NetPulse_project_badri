"""Authentication endpoints: login, register, token verification."""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.services.auth_service import AuthService, AuthenticationError, AuthorizationError
import os

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Get secret key from environment (or use default for development)
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-12345")
auth_service = AuthService(SECRET_KEY, expiration_hours=100)


class RegisterRequest(BaseModel):
    """User registration request."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: str = Field(default="viewer", pattern="^(admin|viewer)$")


class RegisterResponse(BaseModel):
    """User registration response."""
    user_id: str
    username: str
    email: str
    role: str
    message: str = "User registered successfully"


class LoginRequest(BaseModel):
    """User login request."""
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=8)


class LoginResponse(BaseModel):
    """User login response."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    role: str


class TokenVerifyRequest(BaseModel):
    """Token verification request."""
    token: str


class TokenVerifyResponse(BaseModel):
    """Token verification response."""
    valid: bool
    user_id: str
    username: str
    role: str
    expires_in: str


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, db: Session = Depends(get_session)):
    """Register new user with email and password."""
    try:
        user = auth_service.register_user(
            db,
            username=request.username,
            email=request.email,
            password=request.password,
            role=request.role,
        )
        return RegisterResponse(
            user_id=str(user.user_id),
            username=user.username,
            email=user.email,
            role=user.role,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_session)):
    """Login with username and password, return JWT token."""
    try:
        user, token = auth_service.authenticate_user(db, request.username, request.password)
        return LoginResponse(
            access_token=token,
            user_id=str(user.user_id),
            username=user.username,
            role=user.role,
        )
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/verify", response_model=TokenVerifyResponse)
async def verify_token(request: TokenVerifyRequest):
    """Verify JWT token and return token claims."""
    try:
        payload = auth_service.verify_token(request.token)
        return TokenVerifyResponse(
            valid=True,
            user_id=payload["sub"],
            username=payload["username"],
            role=payload["role"],
            expires_in=str(payload["exp"]),
        )
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
