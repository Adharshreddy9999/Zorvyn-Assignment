from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.financial_record import EntryType


class FinancialRecordCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    entry_type: EntryType
    category: str = Field(min_length=1, max_length=100)
    entry_date: date
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("category")
    @classmethod
    def strip_category(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("category cannot be empty")
        return s


class FinancialRecordUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0, max_digits=14, decimal_places=2)
    entry_type: EntryType | None = None
    category: str | None = Field(default=None, min_length=1, max_length=100)
    entry_date: date | None = None
    notes: str | None = Field(default=None, max_length=5000)


class FinancialRecordOut(BaseModel):
    id: int
    amount: Decimal
    entry_type: EntryType
    category: str
    entry_date: date
    notes: str | None
    created_by_user_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FinancialRecordList(BaseModel):
    items: list[FinancialRecordOut]
    total: int
    skip: int
    limit: int
