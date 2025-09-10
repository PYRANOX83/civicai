from typing import Optional
from sqlalchemy import and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import select

from app.models.department import Department
from app.models.issue import IssueCategory


class RoutingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def route_issue(
        self,
        category: IssueCategory,
        latitude: float,
        longitude: float
    ) -> Optional[Department]:
        """Route issue to the most appropriate department based on category and location."""
        
        # First, find departments that handle this category
        stmt = select(Department).where(
            and_(
                Department.is_active == True,
                or_(
                    Department.handled_categories.contains([category.value]),
                    Department.handled_categories == []  # Handle all categories
                )
            )
        )
        
        result = await self.db.execute(stmt)
        departments = result.scalars().all()
        
        if not departments:
            return None
        
        # For now, return the first matching department
        # In production, implement more sophisticated routing based on:
        # - Geographic boundaries
        # - Current workload
        # - Response time metrics
        # - Department capacity
        
        return departments[0]

    async def get_department_for_category(self, category: IssueCategory) -> Optional[Department]:
        """Get department that handles a specific category."""
        stmt = select(Department).where(
            and_(
                Department.is_active == True,
                Department.handled_categories.contains([category.value])
            )
        ).limit(1)
        
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_department_routing_rules(
        self,
        department_id: int,
        handled_categories: list
    ) -> bool:
        """Update department's routing rules."""
        from sqlalchemy.sql import update
        
        stmt = update(Department).where(
            Department.id == department_id
        ).values(
            handled_categories=handled_categories
        )
        
        result = await self.db.execute(stmt)
        await self.db.commit()
        
        return result.rowcount > 0