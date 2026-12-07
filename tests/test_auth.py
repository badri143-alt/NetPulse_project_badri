"""Tests for authentication service, JWT, and password hashing."""
import pytest
from datetime import datetime, timezone
from uuid import uuid4

from app.services.auth_service import (
    PasswordHasher_,
    JWTService,
    AuthService,
    AuthenticationError,
    AuthorizationError,
)
from app.db.models import UserRow
from sqlalchemy.orm import Session


class TestPasswordHasher:
    """Test Argon2 password hashing."""

    def test_hash_password(self):
        """Test password hashing."""
        hasher = PasswordHasher_()
        password = "MySecurePassword123!"
        hashed = hasher.hash_password(password)

        # Hash should not be the original password
        assert hashed != password
        # Hash should be non-empty
        assert len(hashed) > 0
        # Hash should start with $argon2
        assert hashed.startswith("$argon2")

    def test_verify_correct_password(self):
        """Test verifying correct password."""
        hasher = PasswordHasher_()
        password = "MySecurePassword123!"
        hashed = hasher.hash_password(password)

        assert hasher.verify_password(hashed, password) is True

    def test_verify_incorrect_password(self):
        """Test verifying incorrect password."""
        hasher = PasswordHasher_()
        password = "MySecurePassword123!"
        wrong_password = "WrongPassword456!"
        hashed = hasher.hash_password(password)

        assert hasher.verify_password(hashed, wrong_password) is False

    def test_different_passwords_produce_different_hashes(self):
        """Test that same password produces different hashes (salt)."""
        hasher = PasswordHasher_()
        password = "MySecurePassword123!"

        hash1 = hasher.hash_password(password)
        hash2 = hasher.hash_password(password)

        assert hash1 != hash2


class TestJWTService:
    """Test JWT token generation and validation."""

    @pytest.fixture
    def jwt_service(self):
        return JWTService("test-secret-key", expiration_hours=24)

    def test_create_token(self, jwt_service):
        """Test JWT token creation."""
        user_id = uuid4()
        username = "testuser"
        role = "admin"

        token = jwt_service.create_token(user_id, username, role)

        assert isinstance(token, str)
        assert len(token) > 0

    def test_verify_valid_token(self, jwt_service):
        """Test JWT token verification."""
        user_id = uuid4()
        username = "testuser"
        role = "admin"

        token = jwt_service.create_token(user_id, username, role)
        payload = jwt_service.verify_token(token)

        assert payload["sub"] == str(user_id)
        assert payload["username"] == username
        assert payload["role"] == role

    def test_verify_invalid_token(self, jwt_service):
        """Test verification of invalid token."""
        with pytest.raises(AuthenticationError):
            jwt_service.verify_token("invalid.token.here")

    def test_get_user_id_from_token(self, jwt_service):
        """Test extracting user_id from token."""
        user_id = uuid4()
        token = jwt_service.create_token(user_id, "testuser", "admin")

        extracted_id = jwt_service.get_user_id_from_token(token)
        assert extracted_id == user_id

    def test_get_role_from_token(self, jwt_service):
        """Test extracting role from token."""
        user_id = uuid4()
        role = "viewer"
        token = jwt_service.create_token(user_id, "testuser", role)

        extracted_role = jwt_service.get_role_from_token(token)
        assert extracted_role == role


class TestAuthService:
    """Test complete authentication service."""

    @pytest.fixture
    def auth_service(self):
        return AuthService("test-secret-key", expiration_hours=24)

    @pytest.fixture
    def db_session(self, test_db):
        """Get test database session."""
        return test_db

    def test_register_user(self, auth_service, db_session):
        """Test user registration."""
        user = auth_service.register_user(
            db_session,
            username="newuser",
            email="newuser@test.com",
            password="SecurePass123!",
            role="viewer",
        )

        assert user.username == "newuser"
        assert user.email == "newuser@test.com"
        assert user.role == "viewer"
        assert user.is_active is True
        # Password should be hashed
        assert user.hashed_password != "SecurePass123!"
        assert user.hashed_password.startswith("$argon2")

    def test_register_duplicate_username(self, auth_service, db_session):
        """Test registration fails for duplicate username."""
        # Register first user
        auth_service.register_user(
            db_session,
            username="duplicate",
            email="user1@test.com",
            password="SecurePass123!",
        )

        # Try to register with same username
        with pytest.raises(ValueError):
            auth_service.register_user(
                db_session,
                username="duplicate",
                email="user2@test.com",
                password="SecurePass123!",
            )

    def test_register_duplicate_email(self, auth_service, db_session):
        """Test registration fails for duplicate email."""
        # Register first user
        auth_service.register_user(
            db_session,
            username="user1",
            email="duplicate@test.com",
            password="SecurePass123!",
        )

        # Try to register with same email
        with pytest.raises(ValueError):
            auth_service.register_user(
                db_session,
                username="user2",
                email="duplicate@test.com",
                password="SecurePass123!",
            )

    def test_authenticate_user_success(self, auth_service, db_session):
        """Test successful user authentication."""
        # Register user
        auth_service.register_user(
            db_session,
            username="testuser",
            email="testuser@test.com",
            password="SecurePass123!",
        )

        # Authenticate
        user, token = auth_service.authenticate_user(db_session, "testuser", "SecurePass123!")

        assert user.username == "testuser"
        assert isinstance(token, str)
        assert len(token) > 0

    def test_authenticate_user_wrong_password(self, auth_service, db_session):
        """Test authentication fails with wrong password."""
        auth_service.register_user(
            db_session,
            username="testuser",
            email="testuser@test.com",
            password="SecurePass123!",
        )

        with pytest.raises(AuthenticationError):
            auth_service.authenticate_user(db_session, "testuser", "WrongPassword!")

    def test_authenticate_user_not_found(self, auth_service, db_session):
        """Test authentication fails for non-existent user."""
        with pytest.raises(AuthenticationError):
            auth_service.authenticate_user(db_session, "nonexistent", "password")

    def test_get_user_from_token(self, auth_service, db_session):
        """Test retrieving user from JWT token."""
        # Register and authenticate
        auth_service.register_user(
            db_session,
            username="testuser",
            email="testuser@test.com",
            password="SecurePass123!",
        )
        _, token = auth_service.authenticate_user(db_session, "testuser", "SecurePass123!")

        # Get user from token
        user = auth_service.get_user_from_token(db_session, token)
        assert user.username == "testuser"

    def test_require_role_success(self, auth_service, db_session):
        """Test role verification succeeds for correct role."""
        auth_service.register_user(
            db_session,
            username="admin",
            email="admin@test.com",
            password="SecurePass123!",
            role="admin",
        )
        _, token = auth_service.authenticate_user(db_session, "admin", "SecurePass123!")

        # Should not raise
        auth_service.require_role(token, ["admin"])

    def test_require_role_failure(self, auth_service, db_session):
        """Test role verification fails for wrong role."""
        auth_service.register_user(
            db_session,
            username="viewer",
            email="viewer@test.com",
            password="SecurePass123!",
            role="viewer",
        )
        _, token = auth_service.authenticate_user(db_session, "viewer", "SecurePass123!")

        # Should raise
        with pytest.raises(AuthorizationError):
            auth_service.require_role(token, ["admin"])

    def test_require_role_multiple_options(self, auth_service, db_session):
        """Test role verification with multiple acceptable roles."""
        auth_service.register_user(
            db_session,
            username="viewer",
            email="viewer@test.com",
            password="SecurePass123!",
            role="viewer",
        )
        _, token = auth_service.authenticate_user(db_session, "viewer", "SecurePass123!")

        # Should not raise - viewer is in the list
        auth_service.require_role(token, ["admin", "viewer"])
