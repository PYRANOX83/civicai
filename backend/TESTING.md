# CivicSense Backend Testing Guide

This guide provides instructions for testing your CivicSense backend after database setup.

## 📋 Prerequisites

1. **Database Setup Complete**: Ensure your Supabase/PostgreSQL database is set up successfully
2. **Environment Variables**: Make sure your `.env` file has the correct database connection string
3. **Dependencies Installed**: Required packages are listed in `requirements.txt`

## 🧪 Test Files Overview

### 1. `test_database.py` - Database Model Tests
- **Purpose**: Tests database models and relationships
- **Requirements**: Only database connection needed
- **Usage**: `python test_database.py`

### 2. `run_tests.py` - Basic Backend Tests
- **Purpose**: Tests database connection and API endpoints
- **Requirements**: Database running, FastAPI server optional
- **Usage**: `python run_tests.py`

### 3. `test_backend.py` - Comprehensive Tests
- **Purpose**: Full backend testing suite
- **Requirements**: Database running and FastAPI server running
- **Usage**: `python test_backend.py`

## 🚀 Running the Tests

### Quick Database Test (Recommended First)
```bash
cd backend
python test_database.py
```

### Basic Backend Test
```bash
cd backend
python run_tests.py
```

### Full Backend Test (Requires API Server)
1. **Start the FastAPI server in one terminal**:
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Run the comprehensive tests in another terminal**:
   ```bash
   cd backend
   python test_backend.py
   ```

## 🔍 What Each Test Checks

### test_database.py
- ✅ Database connection
- ✅ All model creation (User, Department, Issue, Comment)
- ✅ Model relationships
- ✅ Database statistics

### run_tests.py
- ✅ Database connectivity
- ✅ API health endpoint (`/health`)
- ✅ API documentation (`/docs`)
- ✅ Basic HTTP connectivity

### test_backend.py
- ✅ All database operations
- ✅ User CRUD operations
- ✅ Issue management
- ✅ Department management
- ✅ Comment system
- ✅ API endpoint testing
- ✅ Authentication flow

## 🛠️ Troubleshooting

### Database Connection Issues
```bash
# Check your .env file
cat .env

# Test database connection manually
python -c "import asyncio; from test_database import test_database_connection; asyncio.run(test_database_connection())"
```

### API Server Not Starting
```bash
# Check if port 8000 is available
netstat -an | findstr 8000

# Try different port
uvicorn app.main:app --reload --port 8001
```

### Missing Dependencies
```bash
# Install test dependencies
pip install httpx pytest requests

# Or install all dependencies
pip install -r requirements.txt
```

## 📊 Expected Test Results

### Successful Output Example
```
🔍 Testing CivicSense Database...
==================================================
✅ Database connection successful
🧪 Testing Database Models...
----------------------------------------
✅ Department created: Test Police Department
✅ User created: Test Citizen
✅ Issue created: Test Issue - Pothole
✅ Comment created: This pothole has been here for weeks!...
✅ Department has 1 issues
✅ Issue has 1 comments
📊 Database Stats:
   Users: 1
   Departments: 1
   Issues: 1
   Comments: 1

🎉 All database tests passed!
✅ All database tests completed successfully!
```

### Failed Test Output
If any test fails, you'll see:
- ❌ indicators for failed tests
- Specific error messages
- Suggestions for fixing the issues

## 🔄 Re-running Tests

After making changes to your backend:

1. **Restart the FastAPI server** (if running)
2. **Re-run the tests** using the commands above
3. **Check the specific test file** for detailed error messages

## 📞 Support

If tests continue to fail:
1. Check the error messages carefully
2. Verify your `.env` configuration
3. Ensure your database is accessible
4. Check the application logs for more details

Happy testing! 🎉