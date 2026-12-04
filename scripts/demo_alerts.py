"""Back up NetPulse and add or remove a small, traceable alert demonstration."""
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE = PROJECT_ROOT / "netpulse.db"
STATE_DIR = PROJECT_ROOT / ".netpulse-demo"
MARKER = "[Hands-on 7 demo"


def backup_database(database: Path, state_dir: Path) -> Path:
    if not database.is_file():
        raise FileNotFoundError(f"Database not found: {database}")
    state_dir.mkdir(exist_ok=True)
    backup = state_dir / f"netpulse-backup-{uuid4().hex}.db"
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as source:
        with sqlite3.connect(backup) as destination:
            source.backup(destination)
            if destination.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise RuntimeError(f"Backup integrity check failed: {backup}")
    return backup


def seed(database: Path = DATABASE, state_dir: Path = STATE_DIR) -> tuple[Path, int]:
    manifest_path = state_dir / "alerts.json"
    backup = backup_database(database, state_dir)
    with sqlite3.connect(database) as connection:
        connection.execute("BEGIN IMMEDIATE")
        if manifest_path.exists():
            saved = json.loads(manifest_path.read_text(encoding="utf-8"))
            if not isinstance(saved, list) or not saved:
                raise ValueError("Invalid demo manifest; no changes made.")
            for alert in saved:
                row = connection.execute(
                    "SELECT device_id, message, timestamp FROM alerts WHERE id = ?", (alert["id"],)
                ).fetchone()
                if row != (alert["device_id"], alert["message"], alert["timestamp"]):
                    raise RuntimeError("Demo manifest does not match the database; no changes made.")
            return backup, 0
        if connection.execute(
            "SELECT 1 FROM alerts WHERE message LIKE ? LIMIT 1", (MARKER + "%",)
        ).fetchone():
            raise RuntimeError("Demo-marked alerts exist without a manifest; no changes made.")
        devices = connection.execute(
            "SELECT device_id FROM devices ORDER BY device_id LIMIT 2"
        ).fetchall()
        if not devices:
            raise RuntimeError("At least one existing device is required.")
        timestamp = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(sep=" ", timespec="microseconds")
        run_id = uuid4().hex
        targets = [devices[0][0], devices[0][0], devices[-1][0]]
        saved = []
        for index, device_id in enumerate(targets, 1):
            message = f"{MARKER} {run_id}] Demo alert {index}"
            cursor = connection.execute(
                "INSERT INTO alerts (device_id, message, timestamp) VALUES (?, ?, ?)",
                (device_id, message, timestamp),
            )
            saved.append({"id": cursor.lastrowid, "device_id": device_id, "message": message, "timestamp": timestamp})
        with manifest_path.open("x", encoding="utf-8") as file:
            json.dump(saved, file, indent=2)
        try:
            connection.commit()
        except Exception:
            manifest_path.unlink()
            raise
    return backup, len(saved)


def cleanup(database: Path = DATABASE, state_dir: Path = STATE_DIR) -> tuple[Path, int]:
    manifest_path = state_dir / "alerts.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Demo manifest not found: {manifest_path}")
    saved = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(saved, list) or not saved:
        raise ValueError("Invalid demo manifest; no changes made.")
    backup = backup_database(database, state_dir)
    with sqlite3.connect(database) as connection:
        connection.execute("BEGIN IMMEDIATE")
        for alert in saved:
            if not alert["message"].startswith(MARKER):
                raise ValueError("Invalid demo marker; no changes made.")
            row = connection.execute(
                "SELECT device_id, message, timestamp FROM alerts WHERE id = ?", (alert["id"],)
            ).fetchone()
            if row != (alert["device_id"], alert["message"], alert["timestamp"]):
                raise RuntimeError("Demo manifest does not match the database; no changes made.")
        for alert in saved:
            connection.execute("DELETE FROM alerts WHERE id = ?", (alert["id"],))
    manifest_path.unlink()
    return backup, len(saved)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seed", "cleanup"))
    action = parser.parse_args().action
    backup, count = seed() if action == "seed" else cleanup()
    print(f"Backup: {backup}")
    print(f"{'Inserted' if action == 'seed' else 'Removed'} demo alerts: {count}")


if __name__ == "__main__":
    main()
