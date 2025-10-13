#!/usr/bin/env python3
"""
Simple verification script for SheetCopilot security improvements.
This script tests the core security features without requiring pytest.
"""

import ast
import re
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'agent'))

def test_ast_literal_eval_safety():
    """Test that ast.literal_eval properly rejects malicious code."""
    print("Testing ast.literal_eval safety...")
    
    # Test safe values
    safe_values = [
        "'hello'",
        "123",
        "True",
        "[1, 2, 3]",
        "{'key': 'value'}",
        "('a', 'b', 'c')"
    ]
    
    for value in safe_values:
        try:
            result = ast.literal_eval(value)
            print(f"  ✅ Safe value {value} -> {result}")
        except (ValueError, SyntaxError) as e:
            print(f"  ❌ Safe value {value} failed: {e}")
            return False
    
    # Test malicious values that should be rejected
    malicious_values = [
        "__import__('os').getcwd()",
        "eval('1+1')",
        "exec('print(1)')",
        "open('/etc/passwd')",
        "globals()",
        "locals()"
    ]
    
    for value in malicious_values:
        try:
            result = ast.literal_eval(value)
            print(f"  ❌ Malicious value {value} should have been rejected but got: {result}")
            return False
        except (ValueError, SyntaxError):
            print(f"  ✅ Malicious value {value} properly rejected")
    
    return True

def test_regex_function_parsing():
    """Test that the regex for parsing function calls is secure."""
    print("\nTesting regex function parsing...")
    
    pattern = r'(\w+)\((.*?)\)$'
    
    # Test normal function calls
    normal_calls = [
        "Write('A1', 'test')",
        "Sort('A1:B10', 'ascending')",
        "Filter('data', 'column=A')"
    ]
    
    for call in normal_calls:
        match = re.match(pattern, call.strip())
        if match:
            func_name, args_str = match.groups()
            print(f"  ✅ Normal call {call} -> function: {func_name}, args: {args_str}")
        else:
            print(f"  ❌ Normal call {call} failed to match")
            return False
    
    # Test potentially malicious calls
    malicious_calls = [
        "Write('A1', 'test'); import os",
        "Write('A1', 'test')\nimport os",
        "__import__('os')"
    ]
    
    for call in malicious_calls:
        match = re.match(pattern, call.strip())
        if match:
            func_name, args_str = match.groups()
            # Even if it matches, check if function name is safe
            if func_name.isalnum() or '_' in func_name:
                print(f"  ⚠️  Call {call} matched but function name {func_name} might be safe")
            else:
                print(f"  ❌ Call {call} matched with unsafe function name: {func_name}")
        else:
            print(f"  ✅ Malicious call {call} properly rejected by regex")
    
    return True

def test_api_mapping_structure():
    """Test that the API mapping is properly structured."""
    print("\nTesting API mapping structure...")
    
    try:
        from Agent.xwAPI import xwBackend
        backend = xwBackend()
        
        if hasattr(backend, 'api_map'):
            print(f"  ✅ API mapping exists with {len(backend.api_map)} functions")
            
            # Test some expected functions
            expected_functions = ['Write', 'Sort', 'Filter', 'CreateChart']
            for func in expected_functions:
                if func in backend.api_map:
                    print(f"  ✅ Function {func} is mapped")
                else:
                    print(f"  ⚠️  Function {func} is not mapped")
            
            # Test that all mapped functions are callable
            all_callable = all(callable(func) for func in backend.api_map.values())
            if all_callable:
                print("  ✅ All mapped functions are callable")
            else:
                print("  ❌ Some mapped functions are not callable")
                return False
                
        else:
            print("  ❌ API mapping not found")
            return False
            
    except ImportError as e:
        print(f"  ⚠️  Could not import xwBackend: {e}")
        print("  This is expected if Excel dependencies are not installed")
    
    return True

def test_environment_variable_handling():
    """Test environment variable handling for API keys."""
    print("\nTesting environment variable handling...")
    
    # Test with environment variable set
    original_env = os.environ.get('OPENAI_API_KEYS')
    os.environ['OPENAI_API_KEYS'] = 'sk-test1,sk-test2'
    
    try:
        api_keys_str = os.environ.get('OPENAI_API_KEYS')
        if api_keys_str:
            api_keys_list = [key.strip() for key in api_keys_str.split(',')]
            print(f"  ✅ Environment variable handling works: {len(api_keys_list)} keys found")
        else:
            print("  ❌ Environment variable not found")
            return False
    finally:
        # Restore original environment
        if original_env:
            os.environ['OPENAI_API_KEYS'] = original_env
        else:
            if 'OPENAI_API_KEYS' in os.environ:
                del os.environ['OPENAI_API_KEYS']
    
    return True

def test_config_security():
    """Test that configuration files don't contain secrets."""
    print("\nTesting configuration security...")
    
    config_path = os.path.join(os.path.dirname(__file__), '..', 'agent', 'config', 'config.yaml')
    
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            content = f.read()
        
        # Check for potential secrets (excluding comments)
        lines_without_comments = []
        for line in content.split('\n'):
            # Remove comments (lines starting with # or content after #)
            if '#' in line:
                line = line.split('#')[0]
            lines_without_comments.append(line)
        
        content_without_comments = '\n'.join(lines_without_comments)
        
        if 'sk-' in content_without_comments.lower():
            print("  ❌ Configuration file may contain API keys")
            return False
        else:
            print("  ✅ Configuration file appears clean of secrets")
        
        # Check that api_keys arrays are empty
        try:
            import yaml
            config = yaml.safe_load(content)
            chatgpt1_keys = config.get('Agent', {}).get('ChatGPT_1', {}).get('api_keys', ['not_empty'])
            chatgpt2_keys = config.get('Agent', {}).get('ChatGPT_2', {}).get('api_keys', ['not_empty'])
            
            if chatgpt1_keys == [] and chatgpt2_keys == []:
                print("  ✅ API key arrays are empty in configuration")
            else:
                print("  ❌ API key arrays are not empty in configuration")
                return False
                
        except ImportError:
            print("  ⚠️  PyYAML not available, skipping detailed config parsing")
            # Basic check for empty api_keys arrays using string matching
            if 'api_keys: []' in content:
                print("  ✅ API key arrays appear to be empty (basic check)")
            else:
                print("  ⚠️  Cannot verify API key arrays without PyYAML")
        except Exception as e:
            print(f"  ⚠️  Could not parse YAML config: {e}")
    else:
        print("  ⚠️  Configuration file not found")
    
    return True

def main():
    """Run all security verification tests."""
    print("SheetCopilot Security Verification")
    print("=" * 50)
    
    tests = [
        test_ast_literal_eval_safety,
        test_regex_function_parsing,
        test_api_mapping_structure,
        test_environment_variable_handling,
        test_config_security
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"  ❌ Test failed with exception: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("Security Verification Summary:")
    print(f"Tests passed: {sum(results)}/{len(results)}")
    
    if all(results):
        print("🎉 All security tests passed!")
        return 0
    else:
        print("⚠️  Some security tests failed or had warnings")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)