#!/usr/bin/env python3
"""
Comprehensive backend test suite for CivicSense
Tests database connection, API endpoints, authentication, and data flow
"""

import asyncio
import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
import os
from datetime import datetime
import uuid

# Test configuration
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/civicsense_test")
BASE_API_URL = "http://localhost:8000"

# Import app components
from app.main import app
from app.core.config import settings
from app.models.base import Base
from app.models.user import User, UserRole
from app.models.issue import Issue, IssueStatus, IssuePriority, IssueCategory
from app.models.department import Department
from app.models.comment import Comment


class BackendTester:
    """Comprehensive backend testing class"""
    
    def __init__(self):
        self.engine = create_async_engine(TEST_DATABASE_URL)
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
        
    async def setup_database(self):
        """Create test database tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✓ Database tables created")
    
    async def teardown_database(self):
        """Drop test database tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        print("✓ Database tables dropped")
    
    async def test_database_connection(self):
        """Test database connectivity"""
        try:
            async with self.async_session() as session:
                result = await session.execute(text("SELECT 1"))
                assert result.scalar() == 1
            print("✓ Database connection successful")
            return True
        except Exception as e:
            print(f"✗ Database connection failed: {e}")
            return False
    
    async def test_user_operations(self):
        """Test user creation and retrieval"""
        try:
            async with self.async_session() as session:
                # Create test user
                test_user = User(
                    email="test@example.com",
                    username="testuser",
                    full_name="Test User",
                    role=UserRole.CITIZEN,
                    hashed_password="hashed_password_here"
                )
                session.add(test_user)
                await session.commit()
                
                # Retrieve user
                result = await session.execute(
                    text("SELECT * FROM users WHERE email = :email"),
                    {"email": "test@example.com"}
                )
                user = result.first()
                assert user is not None
                print("✓ User operations successful")
                return True
        except Exception as e:
            print(f"✗ User operations failed: {e}")
            return False
    
    async def test_department_operations(self):
        """Test department creation and retrieval"""
        try:
            async with self.async_session() as session:
                # Create test department
                test_dept = Department(
                    name="Test Department",
                    code="TEST",
                    description="Test department for testing",
                    email="test@dept.com",
                    address="123 Test St",
                    city="Test City",
                    state="TS",
                    postal_code="12345",
                    manager_name="Test Manager"
                )
                session.add(test_dept)
                await session.commit()
                
                # Retrieve department
                result = await session.execute(
                    text("SELECT * FROM departments WHERE code = :code"),
                    {"code": "TEST"}
                )
                dept = result.first()
                assert dept is not None
                print("✓ Department operations successful")
                return True
        except Exception as e:
            print(f"✗ Department operations failed: {e}")
            return False
    
    async def test_issue_operations(self):
        """Test issue creation and retrieval"""
        try:
            async with self.async_session() as session:
                # Create test user and department first
                test_user = User(
                    email="issue_test@example.com",
                    username="issuetest",
                    full_name="Issue Test User",
                    role=UserRole.CITIZEN,
                    hashed_password="hashed_password_here"
                )
                test_dept = Department(
                    name="Issue Department",
                    code="ISSUE",
                    description="Issue test department",
                    email="issue@dept.com",
                    address="456 Issue St",
                    city="Issue City",
                    state="IS",
                    postal_code="67890",
                    manager_name="Issue Manager"
                )
                session.add_all([test_user, test_dept])
                await session.commit()
                
                # Create test issue
                test_issue = Issue(
                    title="Test Issue",
                    description="This is a test issue",
                    category=IssueCategory.OTHER,
                    priority=IssuePriority.MEDIUM,
                    status=IssueStatus.OPEN,
                    reporter_id=test_user.id,
                    department_id=test_dept.id,
                    latitude=40.7128,
                    longitude=-74.0060,
                    city="Test City",
                    state="Test State",
                    postal_code="12345"
                )
                session.add(test_issue)
                await session.commit()
                
                # Retrieve issue
                result = await session.execute(
                    text("SELECT * FROM issues WHERE title = :title"),
                    {"title": "Test Issue"}
                )
                issue = result.first()
                assert issue is not None
                print("✓ Issue operations successful")
                return True
        except Exception as e:
            print(f"✗ Issue operations failed: {e}")
            return False
    
    async def test_comment_operations(self):
        """Test comment creation and retrieval"""
        try:
            async with self.async_session() as session:
                # Create test user, department, and issue first
                test_user = User(
                    email="comment_test@example.com",
                    username="commenttest",
                    full_name="Comment Test User",
                    role=UserRole.CITIZEN,
                    hashed_password="hashed_password_here"
                )
                test_dept = Department(
                    name="Comment Department",
                    code="COMMENT",
                    description="Comment test department",
                    email="comment@dept.com",
                    address="789 Comment St",
                    city="Comment City",
                    state="CO",
                    postal_code="11111",
                    manager_name="Comment Manager"
                )
                session.add_all([test_user, test_dept])
                await session.flush()
                
                test_issue = Issue(
                    title="Comment Test Issue",
                    description="This is a comment test issue",
                    category=IssueCategory.OTHER,
                    priority=IssuePriority.LOW,
                    status=IssueStatus.OPEN,
                    reporter_id=test_user.id,
                    department_id=test_dept.id,
                    latitude=40.7128,
                    longitude=-74.0060,
                    city="Test City",
                    state="Test State",
                    postal_code="12345"
                )
                session.add(test_issue)
                await session.commit()
                
                # Create test comment
                test_comment = Comment(
                    content="This is a test comment",
                    user_id=test_user.id,
                    issue_id=test_issue.id
                )
                session.add(test_comment)
                await session.commit()
                
                # Retrieve comment
                result = await session.execute(
                    text("SELECT * FROM comments WHERE content = :content"),
                    {"content": "This is a test comment"}
                )
                comment = result.first()
                assert comment is not None
                print("✓ Comment operations successful")
                return True
        except Exception as e:
            print(f"✗ Comment operations failed: {e}")
            return False
    
    async def test_api_health_check(self):
        """Test API health endpoint"""
        try:
            async with httpx.AsyncClient(base_url=BASE_API_URL) as client:
                response = await client.get("/health")
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "healthy"
            print("✓ API health check successful")
            return True
        except Exception as e:
            print(f"✗ API health check failed: {e}")
            return False
    
    async def test_api_endpoints(self):
        """Test basic API endpoints"""
        try:
            async with httpx.AsyncClient(base_url=BASE_API_URL) as client:
                # Test root endpoint
                response = await client.get("/")
                assert response.status_code == 200
                
                # Test docs endpoint
                response = await client.get("/docs")
                assert response.status_code == 200
                
                # Test OpenAPI schema
                response = await client.get("/openapi.json")
                assert response.status_code == 200
            print("✓ API endpoints accessible")
            return True
        except Exception as e:
            print(f"✗ API endpoints test failed: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting comprehensive backend tests...")
        print("=" * 50)
        
        # Setup
        await self.setup_database()
        
        # Run tests
        tests = [
            ("Database Connection", self.test_database_connection),
            ("User Operations", self.test_user_operations),
            ("Department Operations", self.test_department_operations),
            ("Issue Operations", self.test_issue_operations),
            ("Comment Operations", self.test_comment_operations),
            ("API Health Check", self.test_api_health_check),
            ("API Endpoints", self.test_api_endpoints),
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running {test_name}...")
            if await test_func():
                passed += 1
        
        # Cleanup
        await self.teardown_database()
        
        # Results
        print("\n" + "=" * 50)
        print(f"🎯 Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! Backend is working correctly.")
        else:
            print("⚠️  Some tests failed. Please check the logs above.")
        
        return passed == total


async def main():
    """Main test runner"""
    tester = BackendTester()
    success = await tester.run_all_tests()
    
    if success:
        exit(0)
    else:
        exit(1)


if __name__ == "__main__":
    asyncio.run(main())