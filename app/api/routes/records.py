from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.permissions import Permission, require_permissions
from app.database import get_db
from app.models.financial_record import EntryType, FinancialRecord
from app.models.user import User
from app.schemas.financial import (
    FinancialRecordCreate,
    FinancialRecordList,
    FinancialRecordOut,
    FinancialRecordUpdate,
)

router = APIRouter(prefix="/records", tags=["financial-records"])


def _apply_record_filters(
    stmt,
    *,
    entry_date_from: date | None,
    entry_date_to: date | None,
    category: str | None,
    entry_type: EntryType | None,
    q: str | None,
):
    stmt = stmt.where(FinancialRecord.deleted_at.is_(None))
    if entry_date_from is not None:
        stmt = stmt.where(FinancialRecord.entry_date >= entry_date_from)
    if entry_date_to is not None:
        stmt = stmt.where(FinancialRecord.entry_date <= entry_date_to)
    if category:
        stmt = stmt.where(FinancialRecord.category.ilike(f"%{category.strip()}%"))
    if entry_type is not None:
        stmt = stmt.where(FinancialRecord.entry_type == entry_type)
    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                FinancialRecord.notes.ilike(term),
                FinancialRecord.category.ilike(term),
            )
        )
    return stmt


@router.get("", response_model=FinancialRecordList)
def list_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    entry_date_from: date | None = None,
    entry_date_to: date | None = None,
    category: str | None = None,
    entry_type: EntryType | None = None,
    q: str | None = Query(None, description="Search in notes and category"),
    _: User = Depends(require_permissions(Permission.read_records)),
    db: Session = Depends(get_db),
):
    base = select(FinancialRecord)
    filtered = _apply_record_filters(
        base,
        entry_date_from=entry_date_from,
        entry_date_to=entry_date_to,
        category=category,
        entry_type=entry_type,
        q=q,
    )
    count_stmt = select(func.count()).select_from(filtered.subquery())
    total_count = db.execute(count_stmt).scalar_one()

    page_stmt = filtered.order_by(
        FinancialRecord.entry_date.desc(), FinancialRecord.id.desc()
    ).offset(skip).limit(limit)
    rows = db.execute(page_stmt).scalars().all()
    return FinancialRecordList(
        items=[FinancialRecordOut.model_validate(r) for r in rows],
        total=total_count,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=FinancialRecordOut, status_code=status.HTTP_201_CREATED)
def create_record(
    body: FinancialRecordCreate,
    current: User = Depends(require_permissions(Permission.write_records)),
    db: Session = Depends(get_db),
):
    rec = FinancialRecord(
        amount=body.amount,
        entry_type=body.entry_type,
        category=body.category.strip(),
        entry_date=body.entry_date,
        notes=body.notes,
        created_by_user_id=current.id,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.get("/{record_id}", response_model=FinancialRecordOut)
def get_record(
    record_id: int,
    _: User = Depends(require_permissions(Permission.read_records)),
    db: Session = Depends(get_db),
):
    rec = db.get(FinancialRecord, record_id)
    if not rec or rec.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return rec


@router.patch("/{record_id}", response_model=FinancialRecordOut)
def update_record(
    record_id: int,
    body: FinancialRecordUpdate,
    _: User = Depends(require_permissions(Permission.write_records)),
    db: Session = Depends(get_db),
):
    rec = db.get(FinancialRecord, record_id)
    if not rec or rec.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    data = body.model_dump(exclude_unset=True)
    if "category" in data and data["category"] is not None:
        data["category"] = data["category"].strip()
    for k, v in data.items():
        setattr(rec, k, v)
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    _: User = Depends(require_permissions(Permission.write_records)),
    db: Session = Depends(get_db),
):
    rec = db.get(FinancialRecord, record_id)
    if not rec or rec.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    rec.deleted_at = datetime.utcnow()
    db.commit()
    return None
