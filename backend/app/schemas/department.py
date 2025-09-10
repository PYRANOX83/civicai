from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from uuid import UUID


class DepartmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    code: str = Field(..., min_length=1, max_length=50)
    description: str = ""
    email: EmailStr
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    handled_categories: List[str] = Field(default=[])
    manager_name: Optional[str] = None
    team_size: int = Field(default=0, ge=0)


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    handled_categories: Optional[List[str]] = None
    manager_name: Optional[str] = None
    team_size: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None
    priority: Optional[int] = Field(None, ge=1)


class DepartmentResponse(DepartmentBase):
    id: UUID
    is_active: bool
    priority: int
    created_at: str
    updated_at: str
    full_address: Optional[str]
    
    class Config:
        from_attributes = True


class DepartmentList(BaseModel):
    departments: List[DepartmentResponse]
    total: int
    page: int
    size: int


class DepartmentSummary(BaseModel):
    id: UUID
    name: str
    code: str
    email: str
    open_issues: int
    resolved_issues: int
    average_resolution_time: Optional[float]
    
    class Config:
        from_attributes = True