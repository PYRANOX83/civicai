from sqlalchemy import String, Text, Boolean, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.models.base import Base


class Department(Base):
    __tablename__ = "departments"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    # Basic information
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text)
    
    # Contact information
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(50))
    website: Mapped[str] = mapped_column(String(255))
    
    # Address
    address: Mapped[str] = mapped_column(Text)
    city: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100))
    postal_code: Mapped[str] = mapped_column(String(20))
    
    # Categories this department handles
    handled_categories: Mapped[list[str]] = mapped_column(ARRAY(String), default=[])
    
    # Department settings
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    priority: Mapped[int] = mapped_column(default=1, nullable=False)
    
    # Team information
    manager_name: Mapped[str] = mapped_column(String(255))
    team_size: Mapped[int] = mapped_column(default=0)
    
    # Relationships
    issues: Mapped[list["Issue"]] = relationship("Issue", back_populates="department")
    
    def __repr__(self) -> str:
        return f"<Department {self.name} ({self.code})>"
    
    @property
    def full_address(self) -> str:
        return f"{self.address}, {self.city}, {self.state} {self.postal_code}"