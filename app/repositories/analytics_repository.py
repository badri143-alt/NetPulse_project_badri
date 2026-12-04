from datetime import timezone

from sqlalchemy import and_, case, func, or_, select
from sqlalchemy.orm import Session, aliased

from app.db.models import AlertRow, DeviceRow
from app.models import (
    AlertAnalyticsDevice,
    DeviceAnalyticsResponse,
    DeviceTypeAnalytics,
    LatestDeviceAlert,
)


class AnalyticsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def device_analytics(self) -> DeviceAnalyticsResponse:
        counts = self.session.execute(
            select(
                func.count(DeviceRow.device_id),
                func.coalesce(func.sum(case((DeviceRow.status == "online", 1), else_=0)), 0),
                func.coalesce(func.sum(case((DeviceRow.status == "offline", 1), else_=0)), 0),
            )
        ).one()
        groups = self.session.execute(
            select(DeviceRow.device_type, DeviceRow.status, func.count(DeviceRow.device_id))
            .where(or_(DeviceRow.status == "online", DeviceRow.status == "offline"))
            .group_by(DeviceRow.device_type, DeviceRow.status)
            .order_by(DeviceRow.device_type, DeviceRow.status)
        ).all()
        breakdown: dict[str, DeviceTypeAnalytics] = {}
        for device_type, status, count in groups:
            if device_type not in breakdown:
                breakdown[device_type] = DeviceTypeAnalytics(device_type=device_type, online=0, offline=0)
            if status == "online":
                breakdown[device_type].online = count
            else:
                breakdown[device_type].offline = count

        per_device = (
            select(DeviceRow.device_id, DeviceRow.name, func.count(AlertRow.id).label("alert_count"))
            .outerjoin(AlertRow, DeviceRow.device_id == AlertRow.device_id)
            .group_by(DeviceRow.device_id, DeviceRow.name)
            .order_by(DeviceRow.name, DeviceRow.device_id)
        )
        repeated = (
            select(DeviceRow.device_id, DeviceRow.name, func.count(AlertRow.id).label("alert_count"))
            .join(AlertRow, DeviceRow.device_id == AlertRow.device_id)
            .group_by(DeviceRow.device_id, DeviceRow.name)
            .having(func.count(AlertRow.id) > 1)
            .order_by(func.count(AlertRow.id).desc(), DeviceRow.name, DeviceRow.device_id)
        )
        newer = aliased(AlertRow)
        latest_id = (
            select(newer.id)
            .where(newer.device_id == AlertRow.device_id)
            .order_by(newer.timestamp.desc(), newer.id.desc())
            .limit(1)
            .correlate(AlertRow)
            .scalar_subquery()
        )
        latest = (
            select(AlertRow.id, AlertRow.device_id, DeviceRow.name, AlertRow.message, AlertRow.timestamp)
            .join(DeviceRow, and_(DeviceRow.device_id == AlertRow.device_id, AlertRow.id == latest_id))
            .order_by(AlertRow.timestamp.desc(), AlertRow.id.desc())
        )

        def alert_counts(statement):
            return [
                AlertAnalyticsDevice(device_id=row.device_id, name=row.name, alert_count=row.alert_count)
                for row in self.session.execute(statement)
            ]

        latest_alerts = []
        for row in self.session.execute(latest):
            timestamp = row.timestamp
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
            latest_alerts.append(
                LatestDeviceAlert(id=row.id, device_id=row.device_id, name=row.name,
                                  message=row.message, timestamp=timestamp)
            )

        return DeviceAnalyticsResponse(
            total_devices=counts[0],
            online_count=counts[1],
            offline_count=counts[2],
            by_type=list(breakdown.values()),
            total_alerts=self.session.scalar(select(func.count(AlertRow.id))) or 0,
            alerts_per_device=alert_counts(per_device),
            repeated_alert_devices=alert_counts(repeated),
            latest_alerts=latest_alerts,
        )
