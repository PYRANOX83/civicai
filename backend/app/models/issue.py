from sqlalchemy import String, Text, Boolean, DateTime, Float, Integer, Enum, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from datetime import datetime
import uuid
from enum import Enum as PyEnum
from typing import Optional

from app.models.base import Base


class IssueStatus(PyEnum):
    REPORTED = "reported"
    UNDER_REVIEW = "under_review"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    REJECTED = "rejected"


class IssuePriority(PyEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class IssueCategory(PyEnum):
    POTHOLE = "pothole"
    STREETLIGHT = "streetlight"
    TRASH = "trash"
    GRAFFITI = "graffiti"
    NOISE = "noise"
    PARKING = "parking"
    SIDEWALK = "sidewalk"
    DRAINAGE = "drainage"
    TRAFFIC = "traffic"
    UTILITIES = "utilities"
    PARKS = "parks"
    OTHER = "other"


class Issue(Base):
    __tablename__ = "issues"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    # Basic information
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[IssueCategory] = mapped_column(Enum(IssueCategory), nullable=False)
    priority: Mapped[IssuePriority] = mapped_column(Enum(IssuePriority), default=IssuePriority.MEDIUM)
    status: Mapped[IssueStatus] = mapped_column(Enum(IssueStatus), default=IssueStatus.REPORTED)
    
    # Location data
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    postal_code: Mapped[str] = mapped_column(String(20))
    
    # Media files
    image_urls: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    audio_url: Mapped[Optional[str]] = mapped_column(String)
    
    # Metadata
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    additional_data: Mapped[Optional[dict]] = mapped_column(JSON)
    
    # Statistics
    upvotes: Mapped[int] = mapped_column(Integer, default=0)
    views: Mapped[int] = mapped_column(Integer, default=0)
    
    # Relationships
    reporter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id"), 
        nullable=False
    )
    assigned_to_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id")
    )
    department_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("departments.id")
    )
    
    # Timestamps for workflow
    reported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow, 
        nullable=False
    )
    under_review_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    in_progress_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Resolution details
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text)
    estimated_resolution_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    actual_resolution_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    
    # Flags
    is_anonymous: Mapped[bool] = mapped_column(Boolean, default=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    is_flagged: Mapped[bool] = mapped_column(Boolean, default=False)
    flag_reason: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    reporter: Mapped["User"] = relationship(
        "User", 
        back_populates="reported_issues", 
        foreign_keys=[reporter_id]
    )
    assigned_to: Mapped[Optional["User"]] = relationship(
        "User", 
        back_populates="assigned_issues", 
        foreign_keys=[assigned_to_id]
    )
    department: Mapped[Optional["Department"]] = relationship("Department", back_populates="issues")
    comments: Mapped[list["Comment"]] = relationship("Comment", back_populates="issue", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Issue {self.title} ({self.category.value})>"
    
    @property
    def location(self) -> dict:
        return {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "address": self.address
        }
    
    @property
    def days_since_reported(self) -> int:
        return (datetime.utcnow() - self.reported_at).days
    
    @property
    def is_overdue(self) -> bool:
        if self.estimated_resolution_time:
            return datetime.utcnow() > self.estimated_resolution_time
        return False