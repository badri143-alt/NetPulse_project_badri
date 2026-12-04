from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.models import DeviceAnalyticsResponse
from app.repositories.analytics_repository import AnalyticsRepository

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/devices", response_model=DeviceAnalyticsResponse)
def device_analytics(
    session: Session = Depends(get_session, scope="function"),
) -> DeviceAnalyticsResponse:
    return AnalyticsRepository(session).device_analytics()
