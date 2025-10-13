# SheetCopilot Testing Framework

This directory contains comprehensive security-focused tests for the SheetCopilot system.

## Overview

The testing framework is designed to validate the security improvements implemented in the SheetCopilot codebase, particularly:

1. **Security Validation**: Ensures that `eval()` has been replaced with safe function dispatch
2. **API Security**: Validates that only whitelisted functions can be executed
3. **Input Sanitization**: Tests that malicious inputs are properly rejected
4. **Secret Management**: Verifies that API keys are loaded from environment variables
5. **Configuration Validation**: Ensures proper configuration structure and security

## Test Files

### `test_security.py`
Contains security-focused tests including:
- **TestSecurityValidation**: Tests for secure API dispatch and input validation
- **TestSecretManagement**: Tests for proper API key handling
- **TestInputValidation**: Tests for input sanitization

### `test_utils.py`
Contains utility and functionality tests including:
- **TestStateMachine**: Tests for the state machine implementation
- **TestPromptConstruction**: Tests for API documentation parsing
- **TestConfigurationHandling**: Tests for configuration loading
- **TestAPIMapping**: Tests for API function mapping
- **TestErrorHandling**: Tests for error scenarios
- **TestDataValidation**: Tests for data validation

### `conftest.py`
Pytest configuration file containing:
- Common fixtures for mocking Excel components
- Test configuration setup
- Environment cleanup

## Setup and Installation

### Prerequisites
1. Python 3.8 or higher
2. PowerShell (for Windows environment)

### Install Testing Dependencies
```powershell
# Navigate to the tests directory
cd tests

# Install testing requirements
pip install -r requirements.txt
```

## Running Tests

### Run All Tests
```powershell
pytest -v
```

### Run Security Tests Only
```powershell
pytest test_security.py -v
```

### Run Utility Tests Only
```powershell
pytest test_utils.py -v
```

### Run with Coverage Report
```powershell
pytest --cov=../agent --cov-report=html --cov-report=term
```

### Run Security Analysis
```powershell
# Run bandit security scanner on the agent code
bandit -r ../agent/ -f json -o security_report.json
```

## Environment Variables for Testing

### For Secret Management Tests
Set the `OPENAI_API_KEYS` environment variable for testing:

```powershell
# PowerShell
$env:OPENAI_API_KEYS="sk-test-key1,sk-test-key2"

# Or permanently set it
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEYS', 'sk-test-key1,sk-test-key2', [System.EnvironmentVariableTarget]::User)
```

```bash
# Linux/Mac
export OPENAI_API_KEYS="sk-test-key1,sk-test-key2"
```

## Security Test Coverage

### 1. eval() Replacement Validation
- Tests that the `Process` method uses safe API dispatch
- Validates that malicious code strings are rejected
- Ensures `ast.literal_eval` is used for argument parsing

### 2. API Whitelist Enforcement
- Tests that only mapped API functions can be called
- Validates error messages for unknown functions
- Ensures proper function name validation

### 3. Input Sanitization
- Tests rejection of malicious function arguments
- Validates regex patterns used for parsing
- Ensures safe argument evaluation

### 4. Secret Management
- Tests API key loading from environment variables
- Validates warnings when keys are in config files
- Ensures proper error handling for missing keys

## Security Best Practices Validated

### ✅ Code Injection Prevention
- No `eval()` usage anywhere in the codebase
- Safe function dispatch using predefined mappings
- Argument parsing with `ast.literal_eval` only

### ✅ API Security
- Whitelisted function execution only
- Proper input validation and sanitization
- Clear error messages for security violations

### ✅ Secret Management
- API keys loaded from environment variables
- No hardcoded secrets in configuration files
- Proper warnings and error handling

### ✅ Input Validation
- Range validation for Excel operations
- Function name format validation
- Argument type and structure validation

## Continuous Integration

To integrate these tests into a CI/CD pipeline:

```yaml
# Example GitHub Actions workflow
name: Security Tests
on: [push, pull_request]
jobs:
  security-tests:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          cd tests
          pip install -r requirements.txt
      - name: Run security tests
        run: |
          cd tests
          pytest test_security.py -v
      - name: Run security scan
        run: |
          bandit -r agent/ -f json -o security_report.json
```

## Reporting Issues

If security tests fail, they indicate potential security vulnerabilities. Common issues:

1. **eval() Usage Detected**: Check for any remaining `eval()` calls in the code
2. **API Whitelist Violation**: Ensure all API functions are properly mapped
3. **Input Sanitization Failure**: Verify that input validation is comprehensive
4. **Secret Exposure**: Check that no API keys are hardcoded in files

## Extending the Test Suite

To add new security tests:

1. Add test methods to appropriate test classes
2. Use the provided fixtures for consistent mocking
3. Follow the naming convention: `test_security_aspect_name`
4. Include both positive and negative test cases
5. Document the security concern being tested

## Security Scanning

The test suite includes integration with `bandit` for automated security scanning:

```powershell
# Run comprehensive security scan
bandit -r ../agent/ -ll -f json -o bandit_report.json

# View results
type bandit_report.json
```

This provides additional security validation beyond the unit tests.