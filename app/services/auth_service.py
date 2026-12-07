"""Authentication and authorization service with JWT and Argon2."""
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
from typing import Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy.orm import Session

from app.db.models import UserRow


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass


class AuthorizationError(Exception):
    """Raised when user lacks required permissions."""
    pass


class PasswordHasher_:
    """Password hashing with Argon2."""

    def __init__(self):
        self.hasher = PasswordHasher()

    def hash_password(self, password: str) -> str:
        """Hash password using Argon2."""
        return self.hasher.hash(password)

    def verify_password(self, hashed_password: str, password: str) -> bool:
        """Verify password against hash."""
        try:
            self.hasher.verify(hashed_password, password)
            return True
        except VerifyMismatchError:
            return False


class JWTService:
    """JWT token generation and validation."""

    def __init__(self, secret_key: str, algorithm: str = "HS256", expiration_hours: int = 100):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expiration_hours = expiration_hours

    def create_token(self, user_id: UUID, username: str, role: str) -> str:
        """Generate JWT access token."""
        payload = {
            "sub": str(user_id),
            "username": username,
            "role": role,
            "exp": datetime.now(timezone.utc) + timedelta(hours=self.expiration_hours),
            "iat": datetime.now(timezone.utc),
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str) -> dict:
        """Verify and decode JWT token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthenticationError("Invalid token")

    def get_user_id_from_token(self, token: str) -> UUID:
        """Extract user_id from token."""
        payload = self.verify_token(token)
        return UUID(payload["sub"])

    def get_role_from_token(self, token: str) -> str:
        """Extract role from token."""
        payload = self.verify_token(token)
        return payload["role"]


class AuthService:
    """Authentication service combining password hashing and JWT."""

    def __init__(self, secret_key: str, expiration_hours: int = 100):
        self.password_hasher = PasswordHasher_()
        self.jwt_service = JWTService(secret_key, expiration_hours=expiration_hours)

    def register_user(
        self,
        session: Session,
        username: str,
        email: str,
        password: str,
        role: str = "viewer",
    ) -> UserRow:
        """Register new user with hashed password."""
        # Check if user exists
        existing = session.query(UserRow).filter(
            (UserRow.username == username) | (UserRow.email == email)
        ).first()
        if existing:
            raise ValueError("User already exists")

        hashed_password = self.password_hasher.hash_password(password)
        now = datetime.now(timezone.utc)

        user = UserRow(
            user_id=uuid4(),
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=role,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user

    def authenticate_user(self, session: Session, username: str, password: str) -> tuple[UserRow, str]:
        """Authenticate user and return user object and JWT token."""
        user = session.query(UserRow).filter(UserRow.username == username).first()
        if not user or not user.is_active:
            raise AuthenticationError("Invalid username or password")

        if not self.password_hasher.verify_password(user.hashed_password, password):
            raise AuthenticationError("Invalid username or password")

        token = self.jwt_service.create_token(user.user_id, user.username, user.role)
        return user, token

    def verify_token(self, token: str) -> dict:
        """Verify JWT token."""
        return self.jwt_service.verify_token(token)

    def get_user_from_token(self, session: Session, token: str) -> UserRow:
        """Get user object from JWT token."""
        payload = self.jwt_service.verify_token(token)
        user_id = UUID(payload["sub"])
        user = session.query(UserRow).filter(UserRow.user_id == user_id).first()
        if not user or not user.is_active:
            raise AuthenticationError("User not found or inactive")
        return user

    def require_role(self, token: str, required_roles: list[str]) -> None:
        """Check if token has required role."""
        payload = self.jwt_service.verify_token(token)
        role = payload["role"]
        if role not in required_roles:
            raise AuthorizationError(f"This operation requires one of: {', '.join(required_roles)}")
