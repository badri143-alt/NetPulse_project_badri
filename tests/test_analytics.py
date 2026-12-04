import json
import sqlite3
from datetime import datetime
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import AlertRow, DeviceRow
from app.repositories.analytics_repository import AnalyticsRepository
from scripts.demo_alerts import cleanup, seed


def test_analytics_orphans_and_tied_latest(tmp_path) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'analytics.db'}")
    Base.metadata.create_all(engine)
    device_id = uuid4()
    timestamp = datetime(2026, 1, 1)
    with Session(engine) as session:
        session.add(DeviceRow(device_id=device_id, name="Router", device_type="router",
                              ip_address="192.168.1.1", status="online"))
        session.add_all([
            AlertRow(device_id=device_id, message="first", timestamp=timestamp),
            AlertRow(device_id=device_id, message="latest", timestamp=timestamp),
            AlertRow(device_id=uuid4(), message="orphan", timestamp=timestamp),
        ])
        session.commit()
        result = AnalyticsRepository(session).device_analytics()
        assert result.total_alerts == 3
        assert result.alerts_per_device[0].alert_count == 2
        assert result.repeated_alert_devices[0].alert_count == 2
        assert [alert.message for alert in result.latest_alerts] == ["latest"]
    engine.dispose()


def test_demo_seed_backup_repeat_and_cleanup(tmp_path) -> None:
    database = tmp_path / "test.db"
    state = tmp_path / "demo"
    engine = create_engine(f"sqlite:///{database}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        device = DeviceRow(device_id=uuid4(), name="Router", device_type="router",
                           ip_address="192.168.1.1", status="online")
        session.add(device)
        session.add(AlertRow(device_id=device.device_id, message="real", timestamp=datetime(2026, 1, 1)))
        session.commit()
    backup, inserted = seed(database, state)
    assert inserted == 3
    with sqlite3.connect(backup) as connection:
        assert connection.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 1
    assert seed(database, state)[1] == 0
    with sqlite3.connect(database) as connection:
        connection.execute("UPDATE alerts SET message = 'changed' WHERE id = 2")
    with pytest.raises(RuntimeError, match="manifest does not match"):
        cleanup(database, state)
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 4
        manifest = json.loads((state / "alerts.json").read_text(encoding="utf-8"))
        connection.execute("UPDATE alerts SET message = ? WHERE id = 2", (manifest[0]["message"],))
    assert cleanup(database, state)[1] == 3
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT message FROM alerts").fetchall() == [("real",)]
    with pytest.raises(FileNotFoundError):
        cleanup(database, state)
    engine.dispose()
