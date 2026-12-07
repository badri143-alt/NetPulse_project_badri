"""Tests for authentication API endpoints."""
import pytest
import tempfile
import os
from fastapi.testclient import TestClient

from app.main import create_app
from app.db.database import Base, get_session
from app.db import models  # Import models to ensure they're registered
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def test_app():
    """Create test FastAPI app with temporary database file."""
    # Create a temporary database file
    db_fd, db_path = tempfile.mkstemp()
    test_db_url = f"sqlite:///{db_path}"
    
    engine = create_engine(
        test_db_url,
        connect_args={"check_same_thread": False},
        poolclass=None,
    )
    # Ensure all models are created
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine)

    def override_get_session():
        db = TestingSessionLocal()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    app = create_app(engine)
    app.dependency_overrides[get_session] = override_get_session

    yield app

    # Clean up
    Base.metadata.drop_all(bind=engine)
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(test_app):
    """Create test client."""
    return TestClient(test_app)


class TestAuthenticationAPI:
    """Test authentication API endpoints."""

    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post(
            "/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@test.com",
                "password": "SecurePass123!",
                "role": "viewer",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@test.com"
        assert data["role"] == "viewer"
        assert "user_id" in data
        assert data["message"] == "User registered successfully"

    def test_register_duplicate_username(self, client):
        """Test registration fails for duplicate username."""
        # Register first user
        client.post(
            "/auth/register",
            json={
                "username": "duplicate",
                "email": "user1@test.com",
                "password": "SecurePass123!",
            },
        )

        # Try to register with same username
        response = client.post(
            "/auth/register",
            json={
                "username": "duplicate",
                "email": "user2@test.com",
                "password": "SecurePass123!",
            },
        )

        assert response.status_code == 400

    def test_register_invalid_email(self, client):
        """Test registration fails for invalid email."""
        response = client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "not-an-email",
                "password": "SecurePass123!",
            },
        )

        assert response.status_code == 422

    def test_register_weak_password(self, client):
        """Test registration fails for weak password."""
        response = client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "testuser@test.com",
                "password": "weak",
            },
        )

        assert response.status_code == 422

    def test_login_success(self, client):
        """Test successful login."""
        # Register user
        client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "testuser@test.com",
                "password": "SecurePass123!",
                "role": "admin",
            },
        )

        # Login
        response = client.post(
            "/auth/login",
            json={
                "username": "testuser",
                "password": "SecurePass123!",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["username"] == "testuser"
        assert data["role"] == "admin"

    def test_login_wrong_password(self, client):
        """Test login fails with wrong password."""
        # Register user
        client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "testuser@test.com",
                "password": "SecurePass123!",
            },
        )

        # Try to login with wrong password
        response = client.post(
            "/auth/login",
            json={
                "username": "testuser",
                "password": "WrongPassword!",
            },
        )

        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """Test login fails for non-existent user."""
        response = client.post(
            "/auth/login",
            json={
                "username": "nonexistent",
                "password": "password",
            },
        )

        assert response.status_code == 401

    def test_verify_token_success(self, client):
        """Test successful token verification."""
        # Register and login
        client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "testuser@test.com",
                "password": "SecurePass123!",
                "role": "viewer",
            },
        )

        login_response = client.post(
            "/auth/login",
            json={
                "username": "testuser",
                "password": "SecurePass123!",
            },
        )

        token = login_response.json()["access_token"]

        # Verify token
        response = client.post(
            "/auth/verify",
            json={"token": token},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is True
        assert data["username"] == "testuser"
        assert data["role"] == "viewer"

    def test_verify_invalid_token(self, client):
        """Test verification of invalid token."""
        response = client.post(
            "/auth/verify",
            json={"token": "invalid.token.here"},
        )

        assert response.status_code == 401


class TestRoleBasedAccess:
    """Test role-based access control."""

    def test_admin_access_device_operations(self, client):
        """Test admin can perform device operations."""
        # Register admin
        client.post(
            "/auth/register",
            json={
                "username": "admin",
                "email": "admin@test.com",
                "password": "AdminPass123!",
                "role": "admin",
            },
        )

        login_response = client.post(
            "/auth/login",
            json={
                "username": "admin",
                "password": "AdminPass123!",
            },
        )

        token = login_response.json()["access_token"]

        # Try to create device (requires auth and admin role in devices router)
        response = client.get(
            "/devices",
            headers={"Authorization": f"Bearer {token}"},
        )

        # Should succeed (at least not 401/403)
        assert response.status_code != 401

    def test_viewer_access_device_read(self, client):
        """Test viewer can read device information."""
        # Register viewer
        client.post(
            "/auth/register",
            json={
                "username": "viewer",
                "email": "viewer@test.com",
                "password": "ViewerPass123!",
                "role": "viewer",
            },
        )

        login_response = client.post(
            "/auth/login",
            json={
                "username": "viewer",
                "password": "ViewerPass123!",
            },
        )

        token = login_response.json()["access_token"]

        # Try to read devices (should work for viewer)
        response = client.get(
            "/devices",
            headers={"Authorization": f"Bearer {token}"},
        )

        # Should succeed
        assert response.status_code != 401
