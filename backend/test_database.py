#!/usr/bin/env python3
"""
Database-focused test for CivicSense backend
Tests database models and basic operations
"""

import asyncio
import os
import sys
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, func
from dotenv import load_env

# Import models
from app.models.base import Base
from app.models.user import User, UserRole
from app.models.department import Department
from app.models.issue import Issue, IssueStatus, IssuePriority, IssueCategory
from app.models.comment import Comment

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/civicsense")

async def test_models():
    """Test all database models"""
    engine = create_async_engine(DATABASE_URL)
    
    # Create session factory
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    try:
        async with async_session() as session:
            print("🧪 Testing Database Models...")
            print("-" * 40)
            
            # Test 1: Create department
            dept = Department(
                name="Test Police Department",
                code="TPD",
                description="Test department for testing",
                email="test@police.gov",
                address="123 Test Street",
                city="Test City",
                state="TS",
                postal_code="12345",
                manager_name="Chief Test",
                handled_categories=["crime", "traffic"]
            )
            session.add(dept)
            await session.flush()
            print(f"✅ Department created: {dept.name}")
            
            # Test 2: Create user
            user = User(
                email="testcitizen@example.com",
                username="testcitizen",
                full_name="Test Citizen",
                role=UserRole.CITIZEN,
                hashed_password="$2b$12$testhashedpassword"
            )
            session.add(user)
            await session.flush()
            print(f"✅ User created: {user.full_name}")
            
            # Test 3: Create issue
            issue = Issue(
                title="Test Issue - Pothole",
                description="Large pothole on Main Street",
                category=IssueCategory.ROAD,
                priority=IssuePriority.HIGH,
                status=IssueStatus.OPEN,
                reporter_id=user.id,
                department_id=dept.id,
                latitude=40.7128,
                longitude=-74.0060,
                city="Test City",
                state="Test State",
                postal_code="12345"
            )
            session.add(issue)
            await session.flush()
            print(f"✅ Issue created: {issue.title}")
            
            # Test 4: Create comment
            comment = Comment(
                content="This pothole has been here for weeks!",
                user_id=user.id,
                issue_id=issue.id
            )
            session.add(comment)
            await session.flush()
            print(f"✅ Comment created: {comment.content[:30]}...")
            
            # Test 5: Query relationships
            result = await session.execute(
                select(Issue).where(Issue.department_id == dept.id)
            )
            dept_issues = result.scalars().all()
            print(f"✅ Department has {len(dept_issues)} issues")
            
            result = await session.execute(
                select(Comment).where(Comment.issue_id == issue.id)
            )
            issue_comments = result.scalars().all()
            print(f"✅ Issue has {len(issue_comments)} comments")
            
            # Test 6: Count records
            user_count = await session.execute(select(func.count(User.id)))
            dept_count = await session.execute(select(func.count(Department.id)))
            issue_count = await session.execute(select(func.count(Issue.id)))
            comment_count = await session.execute(select(func.count(Comment.id)))
            
            print(f"📊 Database Stats:")
            print(f"   Users: {user_count.scalar()}")
            print(f"   Departments: {dept_count.scalar()}")
            print(f"   Issues: {issue_count.scalar()}")
            print(f"   Comments: {comment_count.scalar()}")
            
            # Commit all changes
            await session.commit()
            print("\n🎉 All database tests passed!")
            return True
            
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False
    finally:
        await engine.dispose()

async def test_database_connection():
    """Test basic database connectivity"""
    engine = create_async_engine(DATABASE_URL)
    try:
        async with engine.begin() as conn:
            result = await conn.execute("SELECT 1")
            value = result.scalar()
            assert value == 1
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False
    finally:
        await engine.dispose()

async def main():
    """Run database tests"""
    print("🔍 Testing CivicSense Database...")
    print("=" * 50)
    
    # Test connection first
    if not await test_database_connection():
        return 1
    
    # Test models
    if not await test_models():
        return 1
    
    print("\n✅ All database tests completed successfully!")
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)