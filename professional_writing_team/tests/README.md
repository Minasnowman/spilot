# Testing Guide

This directory contains unit and integration tests for the Professional Writing Team MVP.

## Test Structure

```
tests/
├── __init__.py
├── test_models.py          # Unit tests for data models
├── test_tools.py           # Unit tests for tools
├── test_workflow.py        # Integration tests for workflow (TODO)
└── test_rag.py            # Integration tests for RAG (TODO)
```

## Running Tests

### Quick Start - Using Test Runner Script
```bash
# Run all tests
python run_tests.py all

# Run unit tests only
python run_tests.py unit

# Run integration tests only
python run_tests.py integration

# Run specific test suites
python run_tests.py models
python run_tests.py tools
python run_tests.py workflow
python run_tests.py rag

# Run with coverage report
python run_tests.py coverage

# Run verbose
python run_tests.py verbose

# Run quick tests (exclude slow)
python run_tests.py quick
```

### Using pytest directly

#### Run all tests
```bash
pytest
```

#### Run specific test file
```bash
pytest tests/test_models.py
pytest tests/test_tools.py
pytest tests/test_workflow.py
pytest tests/test_rag.py
```

#### Run specific test class
```bash
pytest tests/test_models.py::TestWritingBrief
pytest tests/test_tools.py::TestSaveDraft
pytest tests/test_workflow.py::TestWorkflowIntegration
pytest tests/test_rag.py::TestDocAgentManager
```

#### Run specific test
```bash
pytest tests/test_models.py::TestWritingBrief::test_valid_brief_creation
pytest tests/test_tools.py::TestSaveDraft::test_save_draft_success
```

#### Run with coverage
```bash
pytest --cov=professional_writing_team --cov-report=html
# Open htmlcov/index.html to view coverage report
```

#### Run with verbose output
```bash
pytest -v
pytest -vv  # Extra verbose
```

#### Run tests matching a pattern
```bash
pytest -k "test_brief"
pytest -k "test_feedback"
pytest -k "test_workflow"
```

#### Run tests by marker
```bash
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m rag          # RAG tests only
pytest -m "not slow"   # Exclude slow tests
```

## Test Categories

### Unit Tests (test_models.py, test_tools.py)
- Test individual components in isolation
- Fast execution
- No external dependencies
- Mock external services

### Integration Tests (test_workflow.py, test_rag.py)
- Test component interactions
- May require setup/teardown
- Test real workflows
- May use actual LLM calls (with mocking recommended)

## Writing Tests

### Test Naming Convention
- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`

### Example Test Structure
```python
class TestMyComponent:
    """Test cases for MyComponent."""
    
    def test_success_case(self):
        """Test successful operation."""
        # Arrange
        component = MyComponent()
        
        # Act
        result = component.do_something()
        
        # Assert
        assert result == expected_value
    
    def test_error_case(self):
        """Test error handling."""
        component = MyComponent()
        
        with pytest.raises(ValueError):
            component.do_invalid_thing()
```

## Test Coverage

Current test coverage:
- ✅ Data Models (WritingBrief, CriticFeedback, QAReport, QAIssue) - 40+ tests
- ✅ Tools (save_draft, provide_feedback, final_check, RAG tools) - 40+ tests
- ✅ Workflow orchestration (handoffs, conditions, integration) - 20+ tests
- ✅ RAG integration (DocAgentManager, queries, agent integration) - 25+ tests

**Total: 125+ comprehensive tests**

## Dependencies

Required packages (in requirements.txt):
- pytest>=7.4.0
- pytest-cov>=4.1.0

## CI/CD Integration

Tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run tests
  run: |
    pip install -r requirements.txt
    pytest --cov=professional_writing_team --cov-report=xml
```

## Troubleshooting

### Import Errors
Make sure you're running pytest from the project root:
```bash
cd professional_writing_team
pytest
```

### Missing Dependencies
Install test dependencies:
```bash
pip install -r requirements.txt
```

### Slow Tests
Run only fast unit tests:
```bash
pytest -m "not slow"
```
