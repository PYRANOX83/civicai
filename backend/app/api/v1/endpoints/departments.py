from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin_user, get_current_municipal_user, get_db_session
from app.models.user import User
from app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse,
    DepartmentList
)
from app.services.department_service import DepartmentService

router = APIRouter()


@router.get("/", response_model=DepartmentList)
async def get_departments(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db_session)
):
    """Get paginated list of departments."""
    department_service = DepartmentService(db)
    departments, total = await department_service.get_departments(
        skip=skip,
        limit=limit,
        active_only=active_only
    )
    
    return DepartmentList(
        items=[DepartmentResponse.from_orm(dept) for dept in departments],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{department_id}", response_model=DepartmentResponse)
async def get_department(
    department_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Get department by ID."""
    department_service = DepartmentService(db)
    department = await department_service.get_department_by_id(department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    return DepartmentResponse.from_orm(department)


@router.post("/", response_model=DepartmentResponse)
async def create_department(
    department_create: DepartmentCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new department (admin only)."""
    department_service = DepartmentService(db)
    
    # Check if department name already exists
    existing = await department_service.get_department_by_name(department_create.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department name already exists"
        )
    
    department = await department_service.create_department(department_create)
    return DepartmentResponse.from_orm(department)


@router.put("/{department_id}", response_model=DepartmentResponse)
async def update_department(
    department_id: int,
    department_update: DepartmentUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Update department (admin only)."""
    department_service = DepartmentService(db)
    department = await department_service.get_department_by_id(department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    updated_department = await department_service.update_department(
        department_id, department_update
    )
    return DepartmentResponse.from_orm(updated_department)


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(
    department_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Delete department (admin only)."""
    department_service = DepartmentService(db)
    department = await department_service.get_department_by_id(department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    await department_service.delete_department(department_id)


@router.post("/{department_id}/activate")
async def activate_department(
    department_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Activate department (admin only)."""
    department_service = DepartmentService(db)
    department = await department_service.get_department_by_id(department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    await department_service.activate_department(department_id)
    return {"message": "Department activated successfully"}


@router.post("/{department_id}/deactivate")
async def deactivate_department(
    department_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin_user)
):
    """Deactivate department (admin only)."""
    department_service = DepartmentService(db)
    department = await department_service.get_department_by_id(department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    await department_service.deactivate_department(department_id)
    return {"message": "Department deactivated successfully"}


@router.get("/{department_id}/staff")
async def get_department_staff(
    department_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_municipal_user)
):
    """Get staff members of a department (municipal users only)."""
    department_service = DepartmentService(db)
    department = await department_service.get_department_by_id(department_id)
    
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    
    staff = await department_service.get_department_staff(department_id)
    return staff