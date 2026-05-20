# Integration Tests

This directory contains comprehensive integration tests for the Enterprise Support Agent system.

## Test Files

### 1. test_order_flow.py
Tests complete order query flow including:
- Order lookup with valid IDs
- Follow-up questions using session context
- Refund validation (within and exceeding limits)
- Order not found scenarios
- Multiple orders in same session
- Session isolation between users

**Test Count**: 7 tests

### 2. test_policy_flow.py
Tests complete policy query flow through hybrid RAG including:
- Refund policy queries
- Shipping policy queries
- Warranty policy queries
- Irrelevant query handling
- Policy follow-up questions
- Combined order and policy queries
- Multiple policy queries in same session
- Natural language response verification

**Test Count**: 8 tests

### 3. test_session_flow.py
Tests session management with multiple concurrent users including:
- Session creation
- Session history growth
- Session isolation (multiple users)
- Context preservation across turns
- Chronological order preservation
- Concurrent sessions without interference
- Session persistence across query types
- Empty session handling

**Test Count**: 8 tests

## Running Tests

### Run All Integration Tests
```bash
pytest tests/integration/ -v
```

### Run Specific Test File
```bash
# Using pytest
pytest tests/integration/test_order_flow.py -v

# Direct execution
python tests/integration/test_order_flow.py
```

### Run Specific Test
```bash
pytest tests/integration/test_order_flow.py::test_order_lookup_valid_id -v
```

### Run with Coverage
```bash
pytest tests/integration/ --cov=core --cov=tools -v
```

## Test Requirements

### Dependencies
- pytest
- pytest-asyncio
- All project dependencies (see requirements.txt)

### Environment
- Virtual environment activated
- Environment variables configured (.env file)
- Database initialized (for db_tools tests)
- ChromaDB populated (for RAG tests)

## Test Structure

Each test file follows this structure:

```python
import pytest
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.support_agent import chat_with_agent, sessions

@pytest.mark.asyncio
async def test_something():
    """Test description"""
    session_id = "test_session_1"
    
    # Clear session
    sessions.pop(session_id, None)
    
    # Test logic
    response = await chat_with_agent(session_id, "Test message")
    
    # Assertions
    assert "expected" in response
    
    print(f"✅ Test passed")

def run_tests():
    """Run all tests in this file"""
    # Test execution logic
    pass

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
```

## Test Coverage

### Order Flow Tests
- ✅ Valid order lookup
- ✅ Follow-up questions with context
- ✅ Refund validation (within limit)
- ✅ Refund validation (exceeding limit)
- ✅ Order not found handling
- ✅ Multiple orders per session
- ✅ Session isolation

### Policy Flow Tests
- ✅ Refund policy queries
- ✅ Shipping policy queries
- ✅ Warranty policy queries
- ✅ Irrelevant query handling
- ✅ Policy follow-up questions
- ✅ Combined order and policy
- ✅ Multiple policy queries
- ✅ Natural language formatting

### Session Flow Tests
- ✅ Session creation
- ✅ History growth
- ✅ Multi-user isolation
- ✅ Context preservation
- ✅ Chronological order
- ✅ Concurrent sessions
- ✅ Query type persistence
- ✅ Empty session handling

## Expected Results

All tests should pass with output similar to:

```
======================================================================
INTEGRATION TEST: Order Query Flow
======================================================================

Running: Order lookup with valid ID
✅ Order lookup with valid ID successful

Running: Follow-up question with context
✅ Follow-up question with context successful

...

======================================================================
TEST SUMMARY
======================================================================
Passed: 7/7
Failed: 0/7

✅ ALL ORDER FLOW TESTS PASSED
======================================================================
```

## Troubleshooting

### Tests Fail with Import Errors
- Ensure virtual environment is activated
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check that project root is in Python path

### Tests Fail with Database Errors
- Ensure database is initialized: `python data/database/db_manager.py`
- Check database path in configuration
- Verify database has test data

### Tests Fail with RAG Errors
- Ensure ChromaDB is populated: `python core/ingestor.py`
- Check that knowledge base exists in `database/knowledge_base/`
- Verify Groq API key is set in .env file

### Tests Timeout
- Check internet connection (for LLM API calls)
- Verify Groq API key is valid
- Increase timeout in pytest configuration

## Best Practices

1. **Clean State**: Each test clears session data before running
2. **Isolation**: Tests don't depend on each other
3. **Assertions**: Clear, specific assertions with helpful messages
4. **Output**: Tests print success messages for visibility
5. **Error Handling**: Tests catch and report errors clearly

## Adding New Tests

To add a new integration test:

1. Create a new test file or add to existing file
2. Follow the test structure pattern
3. Use `@pytest.mark.asyncio` for async tests
4. Clear session data at start of test
5. Add clear assertions and print statements
6. Update this README with new test description

Example:
```python
@pytest.mark.asyncio
async def test_new_feature():
    """Test description"""
    session_id = "test_new_feature"
    sessions.pop(session_id, None)
    
    response = await chat_with_agent(session_id, "Test input")
    
    assert "expected output" in response
    print(f"✅ New feature test passed")
```

## Continuous Integration

These tests are designed to run in CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run Integration Tests
  run: |
    source .venv/bin/activate
    pytest tests/integration/ -v --cov=core --cov=tools
```

## Test Maintenance

- Review tests after major refactors
- Update assertions if response format changes
- Add tests for new features
- Remove tests for deprecated features
- Keep test documentation up to date

## Contact

For questions about integration tests, see:
- `TASKS_COMPLETION_FINAL.md` - Complete task documentation
- `NEXT_STEPS.md` - Deployment guide
- Project README - General project information
