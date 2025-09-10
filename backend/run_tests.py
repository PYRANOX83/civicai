#!/usr/bin/env python3
"""
Simple backend test runner for CivicSense
Tests database connection and basic functionality
"""

import asyncio
import os
import sys
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
import requests

# Test configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/civicsense")
API_BASE_URL = "http://localhost:8000"

async def test_database_connection():
    """Test database connectivity"""
    try:
        engine = create_async_engine(DATABASE_URL)
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            value = result.scalar()
            assert value == 1
        await engine.dispose()
        print("✅ Database connection: PASSED")
        return True
    except Exception as e:
        print(f"❌ Database connection: FAILED - {e}")
        return False

def test_api_health():
    """Test API health endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "healthy":
                print("✅ API health check: PASSED")
                return True
        print(f"❌ API health check: FAILED - Status: {response.status_code}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ API health check: FAILED - {e}")
        return False

def test_api_docs():
    """Test API documentation accessibility"""
    try:
        response = requests.get(f"{API_BASE_URL}/docs", timeout=5)
        if response.status_code == 200:
            print("✅ API documentation: PASSED")
            return True
        print(f"❌ API documentation: FAILED - Status: {response.status_code}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ API documentation: FAILED - {e}")
        return False

async def run_all_tests():
    """Run all backend tests"""
    print("🚀 Running CivicSense Backend Tests")
    print("=" * 40)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("API Health", lambda: asyncio.create_task(test_api_health()) if asyncio.iscoroutinefunction(test_api_health) else test_api_health()),
        ("API Documentation", lambda: asyncio.create_task(test_api_docs()) if asyncio.iscoroutinefunction(test_api_docs) else test_api_docs()),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Testing {test_name}...")
        if asyncio.iscoroutinefunction(test_func):
            result = await test_func()
        else:
            result = test_func()
        
        if result:
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All backend tests passed! Your CivicSense backend is ready.")
        return True
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        return False

async def main():
    """Main test runner"""
    success = await run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)