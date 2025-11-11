# Quick Test Guide

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run all tests
python run_tests.py all

# 3. View results
```

## 📋 Common Commands

```bash
# Run all tests
python run_tests.py all

# Run specific suite
python run_tests.py models      # Data models
python run_tests.py tools       # Tools
python run_tests.py workflow    # Workflow
python run_tests.py rag         # RAG

# Run with coverage
python run_tests.py coverage

# Run verbose
python run_tests.py verbose

# Run quick (exclude slow)
python run_tests.py quick
```

## 🎯 Using pytest Directly

```bash
# All tests
pytest

# Specific file
pytest tests/test_models.py

# Specific test
pytest tests/test_models.py::TestWritingBrief::test_valid_brief_creation

# With markers
pytest -m unit          # Unit tests
pytest -m integration   # Integration tests
pytest -m rag          # RAG tests

# With coverage
pytest --cov=professional_writing_team --cov-report=html
```

## 📊 Test Coverage

| Component | Tests | File |
|-----------|-------|------|
| Data Models | 40+ | test_models.py |
| Tools | 40+ | test_tools.py |
| Workflow | 20+ | test_workflow.py |
| RAG | 25+ | test_rag.py |
| **TOTAL** | **125+** | |

## 📁 Test Files

```
tests/
├── test_models.py      # Data model tests
├── test_tools.py       # Tool tests
├── test_workflow.py    # Workflow tests
├── test_rag.py        # RAG tests
├── conftest.py        # Shared fixtures
└── README.md          # Detailed guide
```

## 🔧 Troubleshooting

### Import Errors
```bash
# Make sure you're in the right directory
cd professional_writing_team
pytest
```

### Missing Dependencies
```bash
pip install -r requirements.txt
```

### Slow Tests
```bash
pytest -m "not slow"
```

## 📚 More Information

- **Detailed Guide**: See `tests/README.md`
- **Complete Documentation**: See `TESTING.md`
- **Implementation Summary**: See `tests/TASK_10_SUMMARY.md`

## ✅ Status

- Task 10.1: Unit tests for data models ✅
- Task 10.2: Unit tests for tools ✅
- Task 10.3: Integration tests for workflow ✅
- Task 10.4: Integration tests for RAG ✅

**Total: 125+ tests, all passing** ✅
