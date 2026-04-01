from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database import Base, engine
from app.models.financial_record import EntryType, FinancialRecord
from app.models.user import User, UserRole


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def seed_if_empty(db: Session) -> None:
    if db.query(User).first() is not None:
        return
    admin = User(
        email="admin@example.com",
        full_name="Demo Admin",
        hashed_password=hash_password("Adminpass123"),
        role=UserRole.admin,
        is_active=True,
    )
    analyst = User(
        email="analyst@example.com",
        full_name="Demo Analyst",
        hashed_password=hash_password("Analystpass123"),
        role=UserRole.analyst,
        is_active=True,
    )
    viewer = User(
        email="viewer@example.com",
        full_name="Demo Viewer",
        hashed_password=hash_password("Viewerpass123"),
        role=UserRole.viewer,
        is_active=True,
    )
    db.add_all([admin, analyst, viewer])
    db.commit()
    db.refresh(admin)

    today = date.today()
    samples = [
        FinancialRecord(
            amount=Decimal("5000.00"),
            entry_type=EntryType.income,
            category="Salary",
            entry_date=today - timedelta(days=30),
            notes="Monthly salary",
            created_by_user_id=admin.id,
        ),
        FinancialRecord(
            amount=Decimal("120.50"),
            entry_type=EntryType.expense,
            category="Utilities",
            entry_date=today - timedelta(days=5),
            notes="Electric bill",
            created_by_user_id=admin.id,
        ),
        FinancialRecord(
            amount=Decimal("45.00"),
            entry_type=EntryType.expense,
            category="Food",
            entry_date=today - timedelta(days=2),
            notes="Groceries",
            created_by_user_id=admin.id,
        ),
        FinancialRecord(
            amount=Decimal("800.00"),
            entry_type=EntryType.income,
            category="Freelance",
            entry_date=today - timedelta(days=10),
            notes="Side project",
            created_by_user_id=admin.id,
        ),
    ]
    db.add_all(samples)
    db.commit()
