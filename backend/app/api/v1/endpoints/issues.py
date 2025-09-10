from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_municipal_user, get_db_session
from app.models.user import User
from app.models.issue import IssueStatus, IssuePriority, IssueCategory
from app.schemas.issue import (
    IssueCreate,
    IssueUpdate,
    IssueResponse,
    IssueList,
    IssueFilterParams,
    IssueLocation,
    IssueSummary
)
from app.services.issue_service import IssueService
from app.services.file_service import FileService

router = APIRouter()


@router.post("/", response_model=IssueResponse)
async def create_issue(
    issue_create: IssueCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Create a new issue."""
    issue_service = IssueService(db)
    issue = await issue_service.create_issue(issue_create, current_user.id)
    return IssueResponse.from_orm(issue)


@router.get("/", response_model=IssueList)
async def get_issues(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[IssueStatus] = Query(None, alias="status"),
    priority: Optional[IssuePriority] = Query(None),
    category: Optional[IssueCategory] = Query(None),
    department_id: Optional[int] = Query(None),
    lat: Optional[float] = Query(None),
    lng: Optional[float] = Query(None),
    radius_km: Optional[float] = Query(5.0, ge=0),
    db: AsyncSession = Depends(get_db_session)
):
    """Get paginated list of issues with optional filters."""
    issue_service = IssueService(db)
    
    filter_params = IssueFilterParams(
        status=status_filter,
        priority=priority,
        category=category,
        department_id=department_id,
        lat=lat,
        lng=lng,
        radius_km=radius_km
    )
    
    issues, total = await issue_service.get_issues(
        skip=skip,
        limit=limit,
        filters=filter_params
    )
    
    return IssueList(
        items=[IssueResponse.from_orm(issue) for issue in issues],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/map", response_model=List[IssueLocation])
async def get_issues_for_map(
    lat: Optional[float] = Query(None),
    lng: Optional[float] = Query(None),
    radius_km: Optional[float] = Query(10.0, ge=0),
    db: AsyncSession = Depends(get_db_session)
):
    """Get issues for map display with location data."""
    issue_service = IssueService(db)
    
    filter_params = IssueFilterParams(
        lat=lat,
        lng=lng,
        radius_km=radius_km
    )
    
    issues = await issue_service.get_issues_for_map(filter_params)
    return [IssueLocation.from_orm(issue) for issue in issues]


@router.get("/summary", response_model=IssueSummary)
async def get_issues_summary(
    db: AsyncSession = Depends(get_db_session)
):
    """Get summary statistics for issues."""
    issue_service = IssueService(db)
    summary = await issue_service.get_issues_summary()
    return summary


@router.get("/my", response_model=IssueList)
async def get_my_issues(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Get current user's reported issues."""
    issue_service = IssueService(db)
    issues, total = await issue_service.get_user_issues(
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    return IssueList(
        items=[IssueResponse.from_orm(issue) for issue in issues],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/assigned", response_model=IssueList)
async def get_assigned_issues(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get issues assigned to current municipal user."""
    issue_service = IssueService(db)
    issues, total = await issue_service.get_assigned_issues(
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    return IssueList(
        items=[IssueResponse.from_orm(issue) for issue in issues],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Get issue by ID."""
    issue_service = IssueService(db)
    issue = await issue_service.get_issue_by_id(issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    return IssueResponse.from_orm(issue)


@router.put("/{issue_id}", response_model=IssueResponse)
async def update_issue(
    issue_id: int,
    issue_update: IssueUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Update issue (reporter or municipal staff)."""
    issue_service = IssueService(db)
    issue = await issue_service.get_issue_by_id(issue_id)
    
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    # Check permissions
    if current_user.id != issue.reporter_id and not current_user.is_municipal_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    updated_issue = await issue_service.update_issue(issue_id, issue_update)
    return IssueResponse.from_orm(updated_issue)


@router.delete("/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_issue(
    issue_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Delete issue (only by reporter or admin)."""
    issue_service = IssueService(db)
    issue = await issue_service.get_issue_by_id(issue_id)
    
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    # Check permissions
    if current_user.id != issue.reporter_id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    await issue_service.delete_issue(issue_id)


@router.post("/{issue_id}/upload")
async def upload_issue_images(
    issue_id: int,
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Upload images for an issue."""
    issue_service = IssueService(db)
    file_service = FileService()
    
    issue = await issue_service.get_issue_by_id(issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    # Check permissions
    if current_user.id != issue.reporter_id and not current_user.is_municipal_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    uploaded_urls = []
    for file in files:
        if file.content_type and file.content_type.startswith('image/'):
            file_url = await file_service.upload_issue_image(file, issue_id)
            uploaded_urls.append(file_url)
    
    # Update issue with new image URLs
    updated_issue = await issue_service.add_issue_images(issue_id, uploaded_urls)
    
    return {"message": "Images uploaded successfully", "urls": uploaded_urls}


@router.post("/{issue_id}/upvote")
async def upvote_issue(
    issue_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Upvote an issue."""
    issue_service = IssueService(db)
    
    issue = await issue_service.get_issue_by_id(issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    await issue_service.upvote_issue(issue_id, current_user.id)
    return {"message": "Issue upvoted successfully"}


@router.post("/{issue_id}/assign")
async def assign_issue(
    issue_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Assign issue to a municipal user."""
    issue_service = IssueService(db)
    
    issue = await issue_service.get_issue_by_id(issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    
    updated_issue = await issue_service.assign_issue(issue_id, user_id)
    return IssueResponse.from_orm(updated_issue)