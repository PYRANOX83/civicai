from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from app.models.issue import IssueStatus, IssuePriority, IssueCategory


class IssueLocation(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: str = Field(..., min_length=1)
    city: str = Field(..., min_length=1)
    state: str = Field(..., min_length=1)
    postal_code: Optional[str] = None


class IssueCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=10)
    category: IssueCategory
    priority: IssuePriority = IssuePriority.MEDIUM
    location: IssueLocation
    tags: List[str] = Field(default=[])
    is_anonymous: bool = False
    is_public: bool = True
    additional_data: Optional[Dict[str, Any]] = None


class IssueUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    category: Optional[IssueCategory] = None
    priority: Optional[IssuePriority] = None
    status: Optional[IssueStatus] = None
    tags: Optional[List[str]] = None
    assigned_to_id: Optional[UUID] = None
    department_id: Optional[UUID] = None
    resolution_notes: Optional[str] = None
    estimated_resolution_time: Optional[datetime] = None
    is_public: Optional[bool] = None
    is_flagged: Optional[bool] = None
    flag_reason: Optional[str] = None


class IssueResponse(BaseModel):
    id: UUID
    title: str
    description: str
    category: IssueCategory
    priority: IssuePriority
    status: IssueStatus
    location: IssueLocation
    image_urls: List[str]
    audio_url: Optional[str]
    tags: List[str]
    upvotes: int
    views: int
    is_anonymous: bool
    is_public: bool
    is_flagged: bool
    resolution_notes: Optional[str]
    estimated_resolution_time: Optional[datetime]
    actual_resolution_time: Optional[datetime]
    days_since_reported: int
    is_overdue: bool
    
    # Relationships
    reporter_id: UUID
    assigned_to_id: Optional[UUID]
    department_id: Optional[UUID]
    
    # Timestamps
    reported_at: datetime
    under_review_at: Optional[datetime]
    in_progress_at: Optional[datetime]
    resolved_at: Optional[datetime]
    closed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class IssueList(BaseModel):
    issues: List[IssueResponse]
    total: int
    page: int
    size: int


class IssueFilter(BaseModel):
    category: Optional[IssueCategory] = None
    status: Optional[IssueStatus] = None
    priority: Optional[IssuePriority] = None
    city: Optional[str] = None
    state: Optional[str] = None
    reporter_id: Optional[UUID] = None
    assigned_to_id: Optional[UUID] = None
    department_id: Optional[UUID] = None
    is_public: Optional[bool] = None
    is_anonymous: Optional[bool] = None
    tags: Optional[List[str]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


class IssueSummary(BaseModel):
    total_issues: int
    open_issues: int
    in_progress_issues: int
    resolved_issues: int
    by_category: Dict[str, int]
    by_priority: Dict[str, int]
    by_status: Dict[str, int]


class IssueUpvote(BaseModel):
    action: str = Field(..., pattern="^(upvote|downvote)$")


class IssueMedia(BaseModel):
    image_urls: List[str] = []
    audio_url: Optional[str] = None