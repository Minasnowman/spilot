"""
Setup verification script for Professional Writing Team MVP.
Run this script to verify that the project is set up correctly.
"""

import sys
from pathlib import Path

def verify_structure():
    """Verify project directory structure."""
    print("Checking project structure...")
    
    required_dirs = [
        "agents",
        "config",
        "core",
        "examples",
        "knowledge_base",
        "models",
        "orchestration",
        "output",
        "rag",
        "tools",
        "ui",
    ]
    
    base_path = Path(__file__).parent
    missing_dirs = []
    
    for dir_name in required_dirs:
        dir_path = base_path / dir_name
        if not dir_path.exists():
            missing_dirs.append(dir_name)
        else:
            print(f"  ✓ {dir_name}/")
    
    if missing_dirs:
        print(f"\n  ✗ Missing directories: {', '.join(missing_dirs)}")
        return False
    
    print("  ✓ All required directories exist\n")
    return True


def verify_config_files():
    """Verify configuration files."""
    print("Checking configuration files...")
    
    try:
        from config import validate_config
        if validate_config():
            return True
        else:
            print("  ✗ Configuration validation failed")
            return False
    except Exception as e:
        print(f"  ✗ Error loading configuration: {e}")
        return False


def verify_env():
    """Verify environment configuration."""
    print("\nChecking environment configuration...")
    
    base_path = Path(__file__).parent
    env_file = base_path / ".env"
    env_template = base_path / ".env.template"
    
    if not env_template.exists():
        print("  ✗ .env.template not found")
        return False
    else:
        print("  ✓ .env.template exists")
    
    if not env_file.exists():
        print("  ⚠ .env file not found")
        print("    Please copy .env.template to .env and configure your API keys")
        return False
    else:
        print("  ✓ .env file exists")
        
        # Try to validate API keys
        try:
            from config import config
            if config.validate():
                print("  ✓ API keys are configured\n")
                return True
            else:
                print("  ✗ API keys validation failed\n")
                return False
        except Exception as e:
            print(f"  ✗ Error validating API keys: {e}\n")
            return False


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("Professional Writing Team MVP - Setup Verification")
    print("=" * 60 + "\n")
    
    checks = [
        ("Project Structure", verify_structure),
        ("Configuration Files", verify_config_files),
        ("Environment Variables", verify_env),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"Error during {check_name} check: {e}\n")
            results.append((check_name, False))
    
    print("=" * 60)
    print("Verification Summary")
    print("=" * 60)
    
    all_passed = True
    for check_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {check_name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✓ All checks passed! Setup is complete.")
        print("\nNext steps:")
        print("1. Ensure your .env file has valid Gemini API keys")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Continue with task 2: Core data models implementation")
        return 0
    else:
        print("\n✗ Some checks failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
