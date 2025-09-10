from typing import Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import select

from app.models.user import User
from app.models.issue import Issue
from app.models.department import Department


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def notify_issue_created(self, issue: Issue) -> Dict:
        """Notify relevant parties when an issue is created."""
        notifications = []
        
        # Notify department staff
        department = await self.db.get(Department, issue.department_id)
        if department and department.is_active:
            stmt = select(User).where(
                User.department_id == department.id,
                User.is_active == True,
                User.role == "municipal_staff"
            )
            staff_members = await self.db.execute(stmt)
            
            for staff in staff_members.scalars():
                notifications.append({
                    "type": "new_issue",
                    "recipient": staff.email,
                    "subject": f"New Issue: {issue.title}",
                    "message": f"A new issue has been reported in your department: {issue.description}",
                    "issue_id": issue.id
                })
        
        return {"notifications": notifications}

    async def notify_issue_status_change(self, issue: Issue, old_status: str, new_status: str) -> Dict:
        """Notify when issue status changes."""
        notifications = []
        
        # Notify reporter
        reporter = await self.db.get(User, issue.reporter_id)
        if reporter and reporter.is_active:
            notifications.append({
                "type": "status_change",
                "recipient": reporter.email,
                "subject": f"Issue Status Update: {issue.title}",
                "message": f"Your reported issue status has changed from {old_status} to {new_status}",
                "issue_id": issue.id,
                "old_status": old_status,
                "new_status": new_status
            })
        
        return {"notifications": notifications}

    async def notify_issue_assigned(self, issue: Issue, assignee_id: int) -> Dict:
        """Notify when issue is assigned to a staff member."""
        notifications = []
        
        # Notify assignee
        assignee = await self.db.get(User, assignee_id)
        if assignee and assignee.is_active:
            notifications.append({
                "type": "issue_assigned",
                "recipient": assignee.email,
                "subject": f"Issue Assigned: {issue.title}",
                "message": f"You have been assigned to handle this issue: {issue.description}",
                "issue_id": issue.id
            })
        
        return {"notifications": notifications}

    async def notify_high_priority_issue(self, issue: Issue) -> Dict:
        """Notify about high priority issues."""
        notifications = []
        
        # Notify department heads and admins
        stmt = select(User).where(
            User.is_active == True,
            User.role.in_(["admin", "municipal_staff"])
        )
        recipients = await self.db.execute(stmt)
        
        for recipient in recipients.scalars():
            notifications.append({
                "type": "high_priority",
                "recipient": recipient.email,
                "subject": f"High Priority Issue: {issue.title}",
                "message": f"A high priority issue has been reported: {issue.description}",
                "issue_id": issue.id,
                "priority": issue.priority
            })
        
        return {"notifications": notifications}

    async def get_user_notifications(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get notifications for a specific user."""
        # This would typically query a notifications table
        # For now, returning empty list as placeholder
        return []

    async def mark_notifications_read(self, user_id: int, notification_ids: List[int]) -> Dict:
        """Mark notifications as read."""
        # This would typically update a notifications table
        return {"marked_read": len(notification_ids)}