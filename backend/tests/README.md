# Genga Studio Backend - Test Suite

Comprehensive test suite for the Genga Studio backend API and core functionality.

## 📋 Table of Contents

- [Overview](#overview)
- [Test Structure](#test-structure)
- [Installation](#installation)
- [Running Tests](#running-tests)
- [Test Coverage](#test-coverage)
- [Writing Tests](#writing-tests)

## 🎯 Overview

This test suite provides comprehensive coverage of the Genga Studio backend, including:

- **Pydantic Models** - Data validation and serialization
- **Database Models** - SQLAlchemy ORM models and relationships
- **API Endpoints** - FastAPI route handlers
- **Business Logic** - Campaign processing and image generation
- **Utilities** - Helper functions and managers

## 📁 Test Structure

```
tests/
├── __init__.py                     # Test package initialization
├── conftest.py                     # Pytest fixtures and configuration
├── pytest.ini                      # Pytest settings
├── requirements-test.txt           # Testing dependencies
├── README.md                       # This file
│
├── test_models.py                  # Pydantic model tests
├── test_database.py                # Database model tests
├── test_api.py                     # API endpoint tests
├── test_job_manager.py             # Job management tests
├── test_subtask_manager.py         # Subtask management tests
├── test_image_utils.py             # Image utility tests
└── test_process_campaign.py        # Campaign processing tests
```

## 🚀 Installation

### 1. Install Test Dependencies

From the `backend` directory:

```bash
pip install -r tests/requirements-test.txt
```

Or if you're using a virtual environment:

```bash
# Activate your virtual environment first
source venv/bin/activate  # On Unix/macOS
# or
venv\Scripts\activate  # On Windows

# Then install dependencies
pip install -r tests/requirements-test.txt
```

### 2. Verify Installation

```bash
pytest --version
```

## 🧪 Running Tests

### Run All Tests

```bash
# From the backend directory
pytest tests/

# Or with more verbose output
pytest tests/ -v
```

### Run Specific Test Files

```bash
# Test models only
pytest tests/test_models.py

# Test API endpoints only
pytest tests/test_api.py

# Test database operations only
pytest tests/test_database.py
```

### Run Specific Test Classes or Functions

```bash
# Run a specific test class
pytest tests/test_models.py::TestProduct

# Run a specific test function
pytest tests/test_models.py::TestProduct::test_product_creation
```

### Run Tests by Markers

```bash
# Run only unit tests
pytest tests/ -m unit

# Run only API tests
pytest tests/ -m api

# Run only async tests
pytest tests/ -m asyncio
```

### Run Tests with Coverage

```bash
# Generate coverage report
pytest tests/ --cov=. --cov-report=html --cov-report=term

# View HTML coverage report
open htmlcov/index.html  # On macOS
# or
start htmlcov/index.html  # On Windows
# or
xdg-open htmlcov/index.html  # On Linux
```

### Run Tests in Parallel (Faster)

```bash
# Install pytest-xdist first
pip install pytest-xdist

# Run tests in parallel
pytest tests/ -n auto
```

## 📊 Test Coverage

The test suite covers the following components:

### Models (`test_models.py`)
- ✅ Product model validation
- ✅ TargetMarket model validation
- ✅ TargetAudience model validation
- ✅ BrandGuidelines model validation
- ✅ CampaignData model validation
- ✅ JobResponse model validation
- ✅ Enum types (JobStatus, AspectRatio)

### Database (`test_database.py`)
- ✅ Campaign CRUD operations
- ✅ Job CRUD operations
- ✅ Subtask CRUD operations
- ✅ Model relationships
- ✅ Status transitions
- ✅ JSON field handling
- ✅ Validation fields

### API Endpoints (`test_api.py`)
- ✅ Root and health endpoints
- ✅ Campaign creation
- ✅ Campaign status retrieval
- ✅ Campaign listing
- ✅ Campaign details
- ✅ Campaign deletion
- ✅ Heroes/resized/localized image endpoints
- ✅ Subtask endpoints
- ✅ Base64 image handling

### Job Manager (`test_job_manager.py`)
- ✅ Job creation
- ✅ Job progress updates
- ✅ Job completion
- ✅ Job failure handling
- ✅ Job retrieval

### Subtask Manager (`test_subtask_manager.py`)
- ✅ Hero subtask creation
- ✅ Resize subtask creation
- ✅ Localization subtask creation
- ✅ Subtask status updates
- ✅ Subtask validation updates
- ✅ Subtask retrieval by job/product

### Image Utils (`test_image_utils.py`)
- ✅ Image loading as base64
- ✅ Image path resolution
- ✅ Multiple image format support
- ✅ Error handling

### Campaign Processing (`test_process_campaign.py`)
- ✅ Campaign data loading
- ✅ Async campaign processing
- ✅ Single product processing
- ✅ Multiple product handling
- ✅ Error handling

## ✍️ Writing Tests

### Test File Naming

- Test files should start with `test_`
- Test classes should start with `Test`
- Test functions should start with `test_`

### Using Fixtures

Common fixtures are defined in `conftest.py`:

```python
def test_example(sample_campaign_data, db_session, temp_storage_dir):
    """Example test using fixtures"""
    # sample_campaign_data: Pre-configured campaign data
    # db_session: Database session for testing
    # temp_storage_dir: Temporary directory for file operations
    
    assert sample_campaign_data.campaign_name == "Test Campaign"
```

### Testing Async Functions

```python
import pytest

@pytest.mark.asyncio
async def test_async_function():
    """Test an async function"""
    result = await some_async_function()
    assert result is not None
```

### Mocking External Dependencies

```python
from unittest.mock import patch, MagicMock

@patch('module.external_dependency')
def test_with_mock(mock_dependency):
    """Test with mocked dependency"""
    mock_dependency.return_value = "mocked_value"
    
    result = function_that_uses_dependency()
    
    assert result == "expected_result"
    assert mock_dependency.called
```

### Testing API Endpoints

```python
from fastapi.testclient import TestClient
from main import app

def test_api_endpoint():
    """Test an API endpoint"""
    client = TestClient(app)
    response = client.get("/api/endpoint")
    
    assert response.status_code == 200
    assert "expected_key" in response.json()
```

## 🔧 Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r tests/requirements-test.txt
    
    - name: Run tests
      run: |
        cd backend
        pytest tests/ --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## 📝 Best Practices

1. **Test Isolation**: Each test should be independent and not rely on other tests
2. **Use Fixtures**: Leverage pytest fixtures for common setup/teardown
3. **Mock External Services**: Mock API calls, file I/O, and external dependencies
4. **Test Edge Cases**: Include tests for error conditions and boundary cases
5. **Keep Tests Fast**: Use mocks to avoid slow operations (network, disk I/O)
6. **Clear Test Names**: Use descriptive test function names that explain what is being tested
7. **Arrange-Act-Assert**: Structure tests with clear setup, execution, and verification phases

## 🐛 Troubleshooting

### Import Errors

If you get import errors, make sure you're running pytest from the `backend` directory:

```bash
cd backend
pytest tests/
```

### Database Errors

Tests use an in-memory SQLite database. If you see database errors, check that:
- SQLAlchemy is installed
- Database models are properly imported in tests

### Async Test Errors

If async tests fail, ensure `pytest-asyncio` is installed:

```bash
pip install pytest-asyncio
```

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing Guide](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites)
- [Python unittest.mock](https://docs.python.org/3/library/unittest.mock.html)

## 🤝 Contributing

When adding new features to the backend:

1. Write tests for new functionality
2. Ensure all tests pass before submitting PR
3. Aim for >80% code coverage
4. Update this README if adding new test categories

## 📄 License

Same as the main project.

