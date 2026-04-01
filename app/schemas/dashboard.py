from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.financial_record import EntryType


class CategoryTotal(BaseModel):
    category: str
    entry_type: EntryType
    total: Decimal


class RecentActivityItem(BaseModel):
    id: int
    amount: Decimal
    entry_type: EntryType
    category: str
    entry_date: date
    notes: str | None
    created_at: datetime


class DashboardSummary(BaseModel):
    total_income: Decimal
    total_expense: Decimal
    net_balance: Decimal
    record_count: int
    category_totals: list[CategoryTotal]


class TrendPoint(BaseModel):
    period_start: date
    income: Decimal
    expense: Decimal
    net: Decimal


class DashboardTrends(BaseModel):
    granularity: str
    points: list[TrendPoint]
