from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

from app.db.database import Session, get_session
from app.repositories.contracts import DeviceRepository
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService
from app.services.auth_service import AuthService, AuthenticationError, AuthorizationError
from app.db.models import UserRow
import os


def get_device_service(
    session: Session = Depends(get_session, scope="function"),
) -> DeviceService:
    repository: DeviceRepository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


# Security
security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-12345")
auth_service = AuthService(SECRET_KEY, expiration_hours=100)


async def get_current_user(
    request=Depends(security),
    session: Session = Depends(get_session),
) -> UserRow:
    """Get current authenticated user from Bearer token."""
    try:
        user = auth_service.get_user_from_token(session, request.credentials)
        return user
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


async def require_admin(current_user: UserRow = Depends(get_current_user)) -> UserRow:
    """Require Admin role."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


async def require_viewer(current_user: UserRow = Depends(get_current_user)) -> UserRow:
    """Require Viewer or Admin role."""
    if current_user.role not in ["admin", "viewer"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewer access required",
        )
    return current_user

