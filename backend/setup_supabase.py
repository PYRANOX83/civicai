#!/usr/bin/env python3
"""
Supabase Local Database Setup Script
This script sets up the database schema for the CivicSense application
using the local Supabase instance.
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

import asyncpg
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
from app.models.base import Base
from app.models.user import User, UserRole
from app.models.department import Department
from app.models.issue import Issue, IssueCategory, IssueStatus, IssuePriority
from app.models.comment import Comment

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection URL
DATABASE_URL = settings.DATABASE_URL
# Convert SQLAlchemy URL to asyncpg format for direct asyncpg usage
ASYNCPG_URL = DATABASE_URL.replace("+asyncpg", "") if "+asyncpg" in DATABASE_URL else DATABASE_URL

async def check_database_connection():
    """Check if the database is accessible."""
    try:
        conn = await asyncpg.connect(ASYNCPG_URL)
        await conn.close()
        logger.info("✓ Database connection successful")
        return True
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        return False

async def create_tables():
    """Create all database tables."""
    try:
        engine = create_async_engine(DATABASE_URL, echo=True)
        async with engine.begin() as conn:
            logger.info("Creating database tables...")
            await conn.run_sync(Base.metadata.create_all)
            logger.info("✓ All tables created successfully")
    except Exception as e:
        logger.error(f"✗ Error creating tables: {e}")
        raise

async def create_triggers():
    """Create database triggers for updated_at timestamps."""
    trigger_function_sql = """
    CREATE OR REPLACE FUNCTION update_updated_at_column()
    RETURNS TRIGGER AS $$
    BEGIN
        NEW.updated_at = NOW();
        RETURN NEW;
    END;
    $$ language 'plpgsql';
    """
    
    triggers_sql = [
        "CREATE TRIGGER IF NOT EXISTS update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();",
        "CREATE TRIGGER IF NOT EXISTS update_departments_updated_at BEFORE UPDATE ON departments FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();",
        "CREATE TRIGGER IF NOT EXISTS update_issues_updated_at BEFORE UPDATE ON issues FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();",
        "CREATE TRIGGER IF NOT EXISTS update_comments_updated_at BEFORE UPDATE ON comments FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();"
    ]
    
    try:
        engine = create_async_engine(DATABASE_URL)
        async with engine.begin() as conn:
            logger.info("Creating database triggers...")
            
            # Create the trigger function
            await conn.execute(text(trigger_function_sql))
            
            # Create individual triggers
            for trigger_sql in triggers_sql:
                await conn.execute(text(trigger_sql))
            
            logger.info("✓ Triggers created successfully")
    except Exception as e:
        logger.error(f"✗ Error creating triggers: {e}")
        raise

async def insert_sample_data():
    """Insert sample data for testing."""
    try:
        engine = create_async_engine(DATABASE_URL)
        async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        
        async with async_session() as session:
            logger.info("Inserting sample data...")
            
            # Create departments
            departments = [
                Department(
                    name="Public Works",
                    code="PW",
                    description="Handles infrastructure and public facilities",
                    email="pw@civicsense.local",
                    phone="555-0101",
                    address="123 Main St",
                    city="New York",
                    state="NY",
                    postal_code="10001",
                    manager_name="John Manager",
                    handled_categories=["pothole", "sidewalk", "drainage"]
                ),
                Department(
                    name="Sanitation",
                    code="SAN",
                    description="Manages waste collection and disposal",
                    email="san@civicsense.local",
                    phone="555-0102",
                    address="456 Clean Ave",
                    city="New York",
                    state="NY",
                    postal_code="10002",
                    manager_name="Jane Cleaner",
                    handled_categories=["trash", "recycling"]
                ),
                Department(
                    name="Transportation",
                    code="TRA",
                    description="Manages roads and traffic systems",
                    email="trans@civicsense.local",
                    phone="555-0103",
                    address="789 Road St",
                    city="New York",
                    state="NY",
                    postal_code="10003",
                    manager_name="Mike Driver",
                    handled_categories=["traffic", "streetlight", "parking"]
                ),
                Department(
                    name="Parks & Recreation",
                    code="PAR",
                    description="Maintains public parks and recreational facilities",
                    email="parks@civicsense.local",
                    phone="555-0104",
                    address="321 Park Ave",
                    city="New York",
                    state="NY",
                    postal_code="10004",
                    manager_name="Sarah Gardener",
                    handled_categories=["parks", "graffiti"]
                ),
            ]
            
            session.add_all(departments)
            await session.commit()
            
            # Refresh to get IDs
            for dept in departments:
                await session.refresh(dept)
            
            logger.info(f"✓ Created {len(departments)} departments")
            
            # Create sample users (password: 'password123')
            from app.core.security import get_password_hash
            
            admin = User(
                email="admin@civicsense.local",
                username="admin",
                full_name="System Administrator",
                hashed_password=get_password_hash("password123"),
                is_active=True,
                is_verified=True,
                role=UserRole.ADMIN
            )
            
            citizen = User(
                email="citizen@civicsense.local",
                username="citizen",
                full_name="John Citizen",
                hashed_password=get_password_hash("password123"),
                is_active=True,
                role=UserRole.CITIZEN
            )
            
            staff = User(
                email="staff@civicsense.local",
                username="staff",
                full_name="Jane Staff",
                hashed_password=get_password_hash("password123"),
                is_active=True,
                role=UserRole.MUNICIPAL_STAFF
            )
            
            session.add_all([admin, citizen, staff])
            await session.commit()
            
            logger.info("✓ Created sample users")
            
            # Create sample issues
            issues = [
                Issue(
                    title="Pothole on Main Street",
                    description="Large pothole near the intersection of Main St and 1st Ave",
                    category=IssueCategory.POTHOLE,
                    priority=IssuePriority.HIGH,
                    latitude=40.7128,
                    longitude=-74.0060,
                    address="Main St & 1st Ave, New York, NY",
                    city="New York",
                    state="NY",
                    postal_code="10001",
                    reporter_id=citizen.id,
                    department_id=departments[0].id,
                    status=IssueStatus.REPORTED
                ),
                Issue(
                    title="Overflowing Trash Bin",
                    description="Trash bin at Central Park is overflowing and needs emptying",
                    category=IssueCategory.TRASH,
                    priority=IssuePriority.MEDIUM,
                    latitude=40.7589,
                    longitude=-73.9851,
                    address="Central Park, near entrance, New York, NY",
                    city="New York",
                    state="NY",
                    postal_code="10019",
                    reporter_id=citizen.id,
                    department_id=departments[1].id,
                    status=IssueStatus.REPORTED
                )
            ]
            
            session.add_all(issues)
            await session.commit()
            
            logger.info("✓ Created sample issues")
            
    except Exception as e:
        logger.error(f"✗ Error inserting sample data: {e}")
        raise

async def verify_setup():
    """Verify the database setup."""
    try:
        engine = create_async_engine(DATABASE_URL)
        async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        
        async with async_session() as session:
            # Count records
            from sqlalchemy import select, func
            
            user_count = await session.execute(select(func.count(User.id)))
            dept_count = await session.execute(select(func.count(Department.id)))
            issue_count = await session.execute(select(func.count(Issue.id)))
            
            logger.info("📊 Database Setup Summary:")
            logger.info(f"   Users: {user_count.scalar()}")
            logger.info(f"   Departments: {dept_count.scalar()}")
            logger.info(f"   Issues: {issue_count.scalar()}")
            
            return True
            
    except Exception as e:
        logger.error(f"✗ Error verifying setup: {e}")
        return False

async def main():
    """Main setup function."""
    logger.info("🚀 Starting CivicSense database setup...")
    
    # Check if database is accessible
    if not await check_database_connection():
        logger.error("Please ensure Supabase is running locally:")
        logger.error("  1. Run 'supabase start' in your project directory")
        logger.error("  2. Wait for all services to start")
        logger.error("  3. Then run this script again")
        return False
    
    try:
        # Create tables
        await create_tables()
        
        # Create triggers
        await create_triggers()
        
        # Insert sample data
        await insert_sample_data()
        
        # Verify setup
        await verify_setup()
        
        logger.info("✅ Database setup completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Setup failed: {e}")
        return False

if __name__ == "__main__":
    # Check if running in correct directory
    if not os.path.exists("app"):
        logger.error("Please run this script from the backend directory")
        sys.exit(1)
    
    success = asyncio.run(main())
    if success:
        logger.info("\n🎉 Your CivicSense database is ready!")
        logger.info("You can now start the backend with: uvicorn app.main:app --reload")
    else:
        sys.exit(1)