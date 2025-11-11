"""
Test runner script for Professional Writing Team MVP.
Provides easy commands to run different test suites.
"""

import sys
import subprocess
from pathlib import Path


def run_command(cmd):
    """Run a command and return the result."""
    print(f"\n{'='*60}")
    print(f"Running: {' '.join(cmd)}")
    print(f"{'='*60}\n")
    result = subprocess.run(cmd, cwd=Path(__file__).parent)
    return result.returncode


def main():
    """Main test runner."""
    if len(sys.argv) < 2:
        print("""
Professional Writing Team - Test Runner

Usage:
    python run_tests.py <command>

Commands:
    all         - Run all tests
    unit        - Run unit tests only
    integration - Run integration tests only
    models      - Run model tests only
    tools       - Run tool tests only
    workflow    - Run workflow tests only
    rag         - Run RAG tests only
    coverage    - Run tests with coverage report
    verbose     - Run all tests with verbose output
    quick       - Run quick tests (exclude slow tests)

Examples:
    python run_tests.py all
    python run_tests.py unit
    python run_tests.py coverage
        """)
        return 1
    
    command = sys.argv[1].lower()
    
    # Base pytest command
    pytest_cmd = [sys.executable, "-m", "pytest"]
    
    # Command mapping
    commands = {
        "all": pytest_cmd,
        "unit": pytest_cmd + ["-m", "unit"],
        "integration": pytest_cmd + ["-m", "integration"],
        "models": pytest_cmd + ["tests/test_models.py"],
        "tools": pytest_cmd + ["tests/test_tools.py"],
        "workflow": pytest_cmd + ["tests/test_workflow.py"],
        "rag": pytest_cmd + ["tests/test_rag.py"],
        "coverage": pytest_cmd + ["--cov=professional_writing_team", "--cov-report=html", "--cov-report=term"],
        "verbose": pytest_cmd + ["-vv"],
        "quick": pytest_cmd + ["-m", "not slow"],
    }
    
    if command not in commands:
        print(f"Error: Unknown command '{command}'")
        print("Run 'python run_tests.py' without arguments to see available commands.")
        return 1
    
    return run_command(commands[command])


if __name__ == "__main__":
    sys.exit(main())
