from typing import List, Optional, Tuple
from sqlalchemy import and_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import select

from app.core.exceptions import NotFoundException
from app.models.department import Department
from app.models.user import User
from app.schemas.department import DepartmentCreate, DepartmentUpdate


class DepartmentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_department(self, department_create: DepartmentCreate) -> Department:
        """Create a new department."""
        department = Department(**department_create.dict())
        
        self.db.add(department)
        await self.db.commit()
        await self.db.refresh(department)
        return department

    async def get_departments(
        self,
        skip: int = 0,
        limit: int = 20,
        active_only: bool = True
    ) -> Tuple[List[Department], int]:
        """Get paginated list of departments."""
        stmt = select(Department)
        
        if active_only:
            stmt = stmt.where(Department.is_active == True)
        
        # Get total count
        count_stmt = select(func.count(Department.id))
        if active_only:
            count_stmt = count_stmt.where(Department.is_active == True)
        
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()
        
        # Get paginated results
        stmt = stmt.order_by(desc(Department.created_at)).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        departments = result.scalars().all()
        
        return list(departments), total

    async def get_department_by_id(self, department_id: int) -> Optional[Department]:
        """Get department by ID."""
        stmt = select(Department).where(Department.id == department_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_department_by_name(self, name: str) -> Optional[Department]:
        """Get department by name."""
        stmt = select(Department).where(Department.name == name)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_department(
        self,
        department_id: int,
        department_update: DepartmentUpdate
    ) -> Department:
        """Update department."""
        department = await self.get_department_by_id(department_id)
        if not department:
            raise NotFoundException("Department not found")
        
        update_data = department_update.dict(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(department, field, value)
        
        department.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(department)
        
        return department

    async def delete_department(self, department_id: int) -> None:
        """Delete department."""
        department = await self.get_department_by_id(department_id)
        if not department:
            raise NotFoundException("Department not found")
        
        # Soft delete by setting is_active to False
        department.is_active = False
        department.updated_at = datetime.utcnow()
        await self.db.commit()

    async def activate_department(self, department_id: int) -> None:
        """Activate department."""
        department = await self.get_department_by_id(department_id)
        if not department:
            raise NotFoundException("Department not found")
        
        department.is_active = True
        department.updated_at = datetime.utcnow()
        await self.db.commit()

    async def deactivate_department(self, department_id: int) -> None:
        """Deactivate department."""
        department = await self.get_department_by_id(department_id)
        if not department:
            raise NotFoundException("Department not found")
        
        department.is_active = False
        department.updated_at = datetime.utcnow()
        await self.db.commit()

    async def get_department_staff(self, department_id: int) -> List[dict]:
        """Get staff members of a department."""
        stmt = select(
            User.id,
            User.username,
            User.full_name,
            User.email,
            User.phone,
            User.is_active
        ).where(
            and_(
                User.department_id == department_id,
                User.is_municipal_staff == True
            )
        )
        
        result = await self.db.execute(stmt)
        staff = result.fetchall()
        
        return [
            {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "email": user.email,
                "phone": user.phone,
                "is_active": user.is_active
            }
            for user in staff
        ]