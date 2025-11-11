# Testing Documentation

## Overview

Professional Writing Team MVP includes comprehensive test coverage with 125+ tests covering all major components.

## Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Shared fixtures and configuration
├── test_models.py           # Unit tests for data models (40+ tests)
├── test_tools.py            # Unit tests for tools (40+ tests)
├── test_workflow.py         # Integration tests for workflow (20+ tests)
├── test_rag.py             # Integration tests for RAG (25+ tests)
└── README.md               # Testing guide
```

## Quick Start

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run All Tests
```bash
python run_tests.py all
```

### Run Specific Test Suite
```bash
python run_tests.py models      # Data model tests
python run_tests.py tools       # Tool tests
python run_tests.py workflow    # Workflow tests
python run_tests.py rag         # RAG tests
```

### Run with Coverage
```bash
python run_tests.py coverage
```

## Test Categories

### 1. Unit Tests - Data Models (test_models.py)

Tests for core data structures:
- **WritingBrief**: Validation, serialization, edge cases
- **CriticFeedback**: Severity levels, validation, helper methods
- **QAReport**: Issue tracking, status validation, filtering
- **QAIssue**: Type validation, severity checks

**Coverage**: 40+ tests

### 2. Unit Tests - Tools (test_tools.py)

Tests for agent tools:
- **save_draft**: Draft validation, iteration tracking, length warnings
- **provide_feedback**: Feedback validation, severity handling, history management
- **final_check**: QA validation, status logic, issue categorization
- **RAG tools**: Query handling, initialization, error handling

**Coverage**: 40+ tests

### 3. Integration Tests - Workflow (test_workflow.py)

Tests for workflow orchestration:
- **Helper functions**: Context formatting, requirement formatting
- **Handoff conditions**: Draft ready, feedback ready, QA status checks
- **Handoff registration**: Agent handoff configuration
- **Workflow integration**: Happy path, revision cycles, error handling

**Coverage**: 20+ tests

### 4. Integration Tests - RAG (test_rag.py)

Tests for RAG functionality:
- **DocAgentManager**: Initialization, category management, ingestion
- **Query operations**: Single category, all categories, auto-ingestion
- **RAG tools integration**: Tool initialization, query handling
- **Agent integration**: Writer, Critic, QA agent RAG usage

**Coverage**: 25+ tests

## Test Fixtures

Shared fixtures in `conftest.py`:
- `sample_brief`: Pre-configured WritingBrief
- `sample_feedback_*`: Various feedback scenarios
- `sample_qa_*`: QA reports and issues
- `sample_context_variables`: Workflow context
- `mock_doc_agent`: Mocked DocAgent
- `mock_swarm_chat_result`: Mocked workflow result

## Running Tests

### Using Test Runner (Recommended)
```bash
python run_tests.py <command>
```

Available commands:
- `all` - Run all tests
- `unit` - Unit tests only
- `integration` - Integration tests only
- `models` - Model tests
- `tools` - Tool tests
- `workflow` - Workflow tests
- `rag` - RAG tests
- `coverage` - With coverage report
- `verbose` - Verbose output
- `quick` - Exclude slow tests

### Using pytest Directly
```bash
# All tests
pytest

# Specific file
pytest tests/test_models.py

# Specific test
pytest tests/test_models.py::TestWritingBrief::test_valid_brief_creation

# With markers
pytest -m unit
pytest -m integration

# With coverage
pytest --cov=professional_writing_team --cov-report=html
```

## Test Markers

Tests are marked for easy filtering:
- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.rag` - RAG-specific tests
- `@pytest.mark.slow` - Slow-running tests
- `@pytest.mark.models` - Model tests
- `@pytest.mark.tools` - Tool tests
- `@pytest.mark.workflow` - Workflow tests

## Coverage Reports

### Generate HTML Coverage Report
```bash
pytest --cov=professional_writing_team --cov-report=html
```

View report: Open `htmlcov/index.html` in browser

### Generate Terminal Coverage Report
```bash
pytest --cov=professional_writing_team --cov-report=term
```

### Coverage Goals
- Overall: >80%
- Critical paths: >90%
- Models: >95%
- Tools: >90%

## Continuous Integration

Tests can be integrated into CI/CD pipelines:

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
          python-version: '3.10'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          pytest --cov=professional_writing_team --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Writing New Tests

### Test Naming Convention
- Files: `test_*.py`
- Classes: `Test*`
- Functions: `test_*`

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

### Using Fixtures
```python
def test_with_fixture(sample_brief):
    """Test using shared fixture."""
    assert sample_brief.topic == "AI in Healthcare"
```

### Mocking External Dependencies
```python
@patch('module.external_function')
def test_with_mock(mock_function):
    """Test with mocked dependency."""
    mock_function.return_value = "mocked result"
    result = my_function()
    assert result == "mocked result"
```

## Troubleshooting

### Import Errors
Ensure you're in the project root:
```bash
cd professional_writing_team
pytest
```

### Missing Dependencies
Install all dependencies:
```bash
pip install -r requirements.txt
```

### Slow Tests
Run quick tests only:
```bash
pytest -m "not slow"
```

### Failed Tests
Run with verbose output:
```bash
pytest -vv
```

Show print statements:
```bash
pytest -s
```

## Best Practices

1. **Write tests first** (TDD approach when possible)
2. **Keep tests isolated** - No dependencies between tests
3. **Use fixtures** - Share common setup code
4. **Mock external services** - Don't rely on external APIs in tests
5. **Test edge cases** - Not just happy paths
6. **Keep tests fast** - Mark slow tests appropriately
7. **Clear test names** - Describe what is being tested
8. **One assertion per test** - When possible
9. **Arrange-Act-Assert** - Follow AAA pattern
10. **Update tests** - When changing implementation

## Resources

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
- [Python unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Test-Driven Development](https://en.wikipedia.org/wiki/Test-driven_development)
