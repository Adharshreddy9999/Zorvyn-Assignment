from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.financial_record import EntryType, FinancialRecord
from app.schemas.dashboard import (
    CategoryTotal,
    DashboardSummary,
    DashboardTrends,
    RecentActivityItem,
    TrendPoint,
)


def _active_records_filter():
    return FinancialRecord.deleted_at.is_(None)


def get_summary(db: Session) -> DashboardSummary:
    q_income = (
        select(func.coalesce(func.sum(FinancialRecord.amount), 0))
        .where(_active_records_filter())
        .where(FinancialRecord.entry_type == EntryType.income)
    )
    q_expense = (
        select(func.coalesce(func.sum(FinancialRecord.amount), 0))
        .where(_active_records_filter())
        .where(FinancialRecord.entry_type == EntryType.expense)
    )
    q_count = select(func.count()).select_from(FinancialRecord).where(_active_records_filter())

    total_income = Decimal(str(db.execute(q_income).scalar_one()))
    total_expense = Decimal(str(db.execute(q_expense).scalar_one()))
    record_count = db.execute(q_count).scalar_one()

    cat_stmt = (
        select(
            FinancialRecord.category,
            FinancialRecord.entry_type,
            func.coalesce(func.sum(FinancialRecord.amount), 0),
        )
        .where(_active_records_filter())
        .group_by(FinancialRecord.category, FinancialRecord.entry_type)
        .order_by(FinancialRecord.category)
    )
    rows = db.execute(cat_stmt).all()
    category_totals = [
        CategoryTotal(category=r[0], entry_type=r[1], total=Decimal(str(r[2]))) for r in rows
    ]

    return DashboardSummary(
        total_income=total_income,
        total_expense=total_expense,
        net_balance=total_income - total_expense,
        record_count=record_count,
        category_totals=category_totals,
    )


def get_recent(db: Session, limit: int = 10) -> list[RecentActivityItem]:
    stmt = (
        select(FinancialRecord)
        .where(_active_records_filter())
        .order_by(FinancialRecord.entry_date.desc(), FinancialRecord.id.desc())
        .limit(limit)
    )
    rows = db.execute(stmt).scalars().all()
    return [
        RecentActivityItem(
            id=r.id,
            amount=r.amount,
            entry_type=r.entry_type,
            category=r.category,
            entry_date=r.entry_date,
            notes=r.notes,
            created_at=r.created_at,
        )
        for r in rows
    ]


def get_trends(db: Session, granularity: str) -> DashboardTrends:
    if granularity not in ("weekly", "monthly"):
        granularity = "monthly"

    stmt = select(FinancialRecord).where(_active_records_filter())
    records = db.execute(stmt).scalars().all()
    buckets: dict[date, dict[str, Decimal]] = defaultdict(
        lambda: {"income": Decimal("0"), "expense": Decimal("0")}
    )

    for r in records:
        d = r.entry_date
        if granularity == "monthly":
            key = date(d.year, d.month, 1)
        else:
            iso = d.isocalendar()
            key = date.fromisocalendar(iso.year, iso.week, 1)

        if r.entry_type == EntryType.income:
            buckets[key]["income"] += r.amount
        else:
            buckets[key]["expense"] += r.amount

    points: list[TrendPoint] = []
    for period_start in sorted(buckets.keys()):
        inc = buckets[period_start]["income"]
        exp = buckets[period_start]["expense"]
        points.append(
            TrendPoint(
                period_start=period_start,
                income=inc,
                expense=exp,
                net=inc - exp,
            )
        )

    return DashboardTrends(granularity=granularity, points=points)
