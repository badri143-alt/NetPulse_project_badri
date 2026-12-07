"""Script to create demo accounts for testing."""
import os
import sys
from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path

# Add parent directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, DATABASE_URL
from app.db.models import UserRow
from app.services.auth_service import PasswordHasher_

# Demo credentials
DEMO_ACCOUNTS = [
    {
        "username": "admin_user",
        "email": "admin@netpulse.local",
        "password": "AdminPassword123!",
        "role": "admin",
    },
    {
        "username": "viewer_user",
        "email": "viewer@netpulse.local",
        "password": "ViewerPassword123!",
        "role": "viewer",
    },
]


def create_demo_accounts():
    """Create demo accounts in database."""
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    hasher = PasswordHasher_()
    created_count = 0

    try:
        for account in DEMO_ACCOUNTS:
            # Check if user already exists
            existing = session.query(UserRow).filter(
                (UserRow.username == account["username"]) | (UserRow.email == account["email"])
            ).first()

            if existing:
                print(f"[SKIP] User '{account['username']}' already exists")
                continue

            # Create user
            user = UserRow(
                user_id=uuid4(),
                username=account["username"],
                email=account["email"],
                hashed_password=hasher.hash_password(account["password"]),
                role=account["role"],
                is_active=True,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            session.add(user)
            created_count += 1
            print(f"[OK] Created user: {account['username']} ({account['role']})")

        session.commit()
        print(f"\n[OK] Demo accounts setup complete! {created_count} new user(s) created.")
        print("\n[INFO] Demo Credentials:")
        for account in DEMO_ACCOUNTS:
            print(f"  Username: {account['username']}")
            print(f"  Password: {account['password']}")
            print(f"  Role: {account['role']}")
            print()

    except Exception as e:
        session.rollback()
        print(f"[ERROR] Error creating demo accounts: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    create_demo_accounts()
