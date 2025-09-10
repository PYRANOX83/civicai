from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin_user, get_current_municipal_user, get_db_session
from app.models.user import User
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/overview")
async def get_analytics_overview(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get high-level analytics overview."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    overview = await analytics_service.get_overview_analytics(start_date, end_date)
    return overview


@router.get("/issues/trends")
async def get_issue_trends(
    days: int = Query(30, ge=1, le=365),
    group_by: str = Query("day", regex="^(day|week|month)$"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get issue reporting trends over time."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    trends = await analytics_service.get_issue_trends(
        start_date, end_date, group_by
    )
    return trends


@router.get("/issues/categories")
async def get_category_analytics(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get analytics by issue categories."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    categories = await analytics_service.get_category_analytics(
        start_date, end_date
    )
    return categories


@router.get("/issues/departments")
async def get_department_analytics(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get analytics by departments."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    departments = await analytics_service.get_department_analytics(
        start_date, end_date
    )
    return departments


@router.get("/issues/response-times")
async def get_response_time_analytics(
    days: int = Query(30, ge=1, le=365),
    department_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get response time analytics."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    response_times = await analytics_service.get_response_time_analytics(
        start_date, end_date, department_id
    )
    return response_times


@router.get("/issues/resolution-times")
async def get_resolution_time_analytics(
    days: int = Query(30, ge=1, le=365),
    department_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get resolution time analytics."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    resolution_times = await analytics_service.get_resolution_time_analytics(
        start_date, end_date, department_id
    )
    return resolution_times


@router.get("/users/activity")
async def get_user_activity_analytics(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Get user activity analytics (admin only)."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    activity = await analytics_service.get_user_activity_analytics(
        start_date, end_date
    )
    return activity


@router.get("/geographic")
async def get_geographic_analytics(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get geographic distribution analytics."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    geographic = await analytics_service.get_geographic_analytics(
        start_date, end_date
    )
    return geographic


@router.get("/export")
async def export_analytics(
    format: str = Query("json", regex="^(json|csv)$"),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Export analytics data (admin only)."""
    analytics_service = AnalyticsService(db)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    export_data = await analytics_service.export_analytics(
        start_date, end_date, format
    )
    return export_data