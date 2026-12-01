from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.schemas import DashboardStats, TrendPoint, DepartmentAttendanceStat, LowAttendanceAlert
from backend.app.analytics.analytics_service import analytics_service
from backend.app.api.deps import require_any_authenticated, require_faculty_or_admin

router = APIRouter()

@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard_kpis(db: Session = Depends(get_db), current_user = Depends(require_any_authenticated)):
    data = analytics_service.get_dashboard_summary(db)
    return DashboardStats(**data)

@router.get("/daily", response_model=List[TrendPoint])
def get_daily_trends_endpoint(days: int = 14, db: Session = Depends(get_db), current_user = Depends(require_any_authenticated)):
    data = analytics_service.get_daily_trends(db, days=days)
    return [TrendPoint(**d) for d in data]

@router.get("/departments", response_model=List[DepartmentAttendanceStat])
def get_department_stats(db: Session = Depends(get_db), current_user = Depends(require_any_authenticated)):
    data = analytics_service.get_department_analytics(db)
    return [DepartmentAttendanceStat(**d) for d in data]

@router.get("/low-attendance", response_model=List[LowAttendanceAlert])
def get_low_attendance_warnings(threshold: float = 75.0, db: Session = Depends(get_db), current_user = Depends(require_faculty_or_admin)):
    data = analytics_service.get_low_attendance_students(db, threshold=threshold)
    return [LowAttendanceAlert(**d) for d in data]

