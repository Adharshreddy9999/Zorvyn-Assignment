from fastapi import APIRouter, Depends, Query

from app.core.permissions import Permission, require_permissions
from app.database import get_db
from app.models.user import User
from app.schemas.dashboard import DashboardSummary, DashboardTrends, RecentActivityItem
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    _: User = Depends(require_permissions(Permission.read_dashboard)),
    db=Depends(get_db),
):
    return dashboard_service.get_summary(db)


@router.get("/recent", response_model=list[RecentActivityItem])
def dashboard_recent(
    limit: int = Query(10, ge=1, le=50),
    _: User = Depends(require_permissions(Permission.read_dashboard)),
    db=Depends(get_db),
):
    return dashboard_service.get_recent(db, limit=limit)


@router.get("/trends", response_model=DashboardTrends)
def dashboard_trends(
    granularity: str = Query("monthly", pattern="^(weekly|monthly)$"),
    _: User = Depends(require_permissions(Permission.read_dashboard)),
    db=Depends(get_db),
):
    return dashboard_service.get_trends(db, granularity)
