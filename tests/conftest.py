"""
Pytest configuration and fixtures for SheetCopilot tests.
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch

# Add the agent directory to Python path for all tests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'agent'))


@pytest.fixture
def mock_excel_app():
    """Mock Excel application for testing."""
    app = Mock()
    app.DisplayAlerts = False
    app.Visible = True
    return app


@pytest.fixture
def mock_workbook():
    """Mock Excel workbook for testing."""
    wb = Mock()
    wb.Name = "TestWorkbook.xlsx"
    wb.ActiveSheet = Mock()
    wb.Worksheets = []
    return wb


@pytest.fixture
def mock_worksheet():
    """Mock Excel worksheet for testing."""
    ws = Mock()
    ws.Name = "Sheet1"
    ws.Range = Mock()
    ws.Rows = Mock()
    ws.Columns = Mock()
    return ws


@pytest.fixture
def secure_config():
    """Provide a secure test configuration."""
    return {
        'Agent': {
            'API_backend': 'xw',
            'APP_backend': 'excel',
            'prompt_path': 'config/prompt.yaml',
            'api_doc_path': 'config/API_document.yaml',
            'use_ext_doc': True,
            'use_same_LLM': True,
            'max_cycle_times': 5,
            'max_error_count': 3,
            'ChatGPT_1': {
                'model_name': 'gpt-3.5-turbo',
                'prompt_format': 'gpt-chat-prompt',
                'max_total_tokens': 4096,
                'max_retries': 3,
                'timeout': 20,
                'temperature': 0.0,
                'api_keys': [],  # Empty for security
                'api_base': 'https://api.openai.com/v1'
            }
        }
    }


@pytest.fixture
def sample_api_doc():
    """Provide sample API documentation for testing."""
    return {
        'Write': {
            'description': 'Writes data to a cell or range',
            'parameters': {
                'range': {
                    'type': 'str',
                    'description': 'The cell range to write to (e.g., "A1", "A1:B2")'
                },
                'value': {
                    'type': 'Any',
                    'description': 'The value to write to the range'
                }
            },
            'example': 'Write("A1", "Hello World")'
        },
        'Sort': {
            'description': 'Sorts a range of data',
            'parameters': {
                'range': {
                    'type': 'str',
                    'description': 'The range to sort'
                },
                'key': {
                    'type': 'str',
                    'description': 'The column to sort by'
                },
                'order': {
                    'type': 'str',
                    'description': 'Sort order: "ascending" or "descending"'
                }
            },
            'example': 'Sort("A1:B10", "A", "ascending")'
        }
    }


@pytest.fixture(autouse=True)
def cleanup_env():
    """Clean up environment variables after each test."""
    yield
    # Clean up any environment variables that might have been set during testing
    if 'OPENAI_API_KEYS' in os.environ:
        del os.environ['OPENAI_API_KEYS']