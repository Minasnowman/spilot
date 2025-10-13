"""
Test Script untuk validasi Fase 1 implementasi
Menguji backend selector, config loader, dan API server
"""

import os
import sys
import yaml
import json
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(__file__)
sys.path.insert(0, project_root)

def test_backend_factory():
    """Test BackendFactory dan backend selector"""
    print("🧪 Testing Backend Factory...")
    
    try:
        from agent.backends import BackendFactory, PlanOnlyBackend, ExcelBackend
        
        # Test plan_only backend
        config_plan_only = {'backend': 'plan_only'}
        backend_plan = BackendFactory.create_backend(config_plan_only)
        assert isinstance(backend_plan, PlanOnlyBackend), "Should create PlanOnlyBackend"
        print("✅ PlanOnlyBackend creation: OK")
        
        # Test excel backend
        config_excel = {'backend': 'excel'}
        backend_excel = BackendFactory.create_backend(config_excel)
        assert isinstance(backend_excel, ExcelBackend), "Should create ExcelBackend"
        print("✅ ExcelBackend creation: OK")
        
        # Test available backends
        available = BackendFactory.get_available_backends()
        assert 'plan_only' in available, "Should have plan_only backend"
        assert 'excel' in available, "Should have excel backend"
        print("✅ Available backends: OK")
        
        # Test validation
        is_valid, error = BackendFactory.validate_backend_config(config_plan_only)
        assert is_valid, f"plan_only config should be valid: {error}"
        print("✅ Config validation: OK")
        
        print("✅ Backend Factory: ALL TESTS PASSED\n")
        return True
        
    except Exception as e:
        print(f"❌ Backend Factory test failed: {str(e)}\n")
        return False


def test_plan_only_backend():
    """Test PlanOnlyBackend functionality"""
    print("🧪 Testing PlanOnlyBackend...")
    
    try:
        from agent.backends import PlanOnlyBackend
        
        # Create backend
        config = {'backend': 'plan_only'}
        backend = PlanOnlyBackend(config)
        
        # Test basic operations
        result = backend.open_spreadsheet('test_spreadsheet_id')
        assert result['status'] == 'planned', "Should return planned status"
        print("✅ open_spreadsheet: OK")
        
        # Test write operation
        result = backend.write_range('A1:B2', [['H1', 'H2'], ['D1', 'D2']])
        assert result['status'] == 'planned', "Should return planned status"
        print("✅ write_range: OK")
        
        # Test create sheet
        result = backend.create_sheet('Test Sheet')
        assert result['status'] == 'planned', "Should return planned status"
        print("✅ create_sheet: OK")
        
        # Test actions logging
        assert len(backend.actions_log) == 3, "Should have 3 logged actions"
        print("✅ Actions logging: OK")
        
        # Test YAML export
        yaml_output = backend.get_actions_yaml()
        actions_data = yaml.safe_load(yaml_output)
        assert actions_data['version'] == '1.0', "Should have correct version"
        assert len(actions_data['actions']) == 3, "Should have 3 actions in YAML"
        print("✅ YAML export: OK")
        
        # Test planning summary
        summary = backend.get_planning_summary()
        assert summary['total_actions'] == 3, "Should have 3 total actions"
        print("✅ Planning summary: OK")
        
        print("✅ PlanOnlyBackend: ALL TESTS PASSED\n")
        return True
        
    except Exception as e:
        print(f"❌ PlanOnlyBackend test failed: {str(e)}\n")
        return False


def test_config_loader():
    """Test config loader"""
    print("🧪 Testing Config Loader...")
    
    try:
        from agent.config.config_loader import load_config, get_backend_config, get_llm_config
        
        # Test loading config
        config_path = os.path.join(project_root, 'agent', 'config', 'config.yaml')
        config = load_config(config_path)
        assert 'Agent' in config, "Should have Agent section"
        print("✅ Config loading: OK")
        
        # Test backend config extraction
        backend_config = get_backend_config(config)
        assert 'backend' in backend_config, "Should have backend field"
        assert backend_config['backend'] == 'plan_only', "Should default to plan_only"
        print("✅ Backend config extraction: OK")
        
        # Test LLM config extraction
        llm_config = get_llm_config(config)
        assert 'primary' in llm_config, "Should have primary LLM"
        assert llm_config['primary'] == 'Gemini', "Should default to Gemini"
        print("✅ LLM config extraction: OK")
        
        print("✅ Config Loader: ALL TESTS PASSED\n")
        return True
        
    except Exception as e:
        print(f"❌ Config Loader test failed: {str(e)}\n")
        return False


def test_api_contract():
    """Test API contract YAML"""
    print("🧪 Testing API Contract...")
    
    try:
        contract_path = os.path.join(project_root, 'docs', 'api_contract.yaml')
        
        with open(contract_path, 'r', encoding='utf-8') as file:
            contract = yaml.safe_load(file)
        
        # Test basic structure
        assert 'api' in contract, "Should have api section"
        assert contract['api']['version'] == '1.0', "Should have version 1.0"
        assert contract['api']['basePath'] == '/v1', "Should have /v1 base path"
        print("✅ API structure: OK")
        
        # Test endpoints
        endpoints = contract['api']['endpoints']
        endpoint_names = [ep['name'] for ep in endpoints]
        assert 'plan' in endpoint_names, "Should have plan endpoint"
        assert 'getSession' in endpoint_names, "Should have getSession endpoint"
        assert 'respond' in endpoint_names, "Should have respond endpoint"
        print("✅ API endpoints: OK")
        
        # Test models
        assert 'models' in contract, "Should have models section"
        models = contract['models']
        assert 'PlanRequest' in models, "Should have PlanRequest model"
        assert 'ActionPackage' in models, "Should have ActionPackage model"
        print("✅ API models: OK")
        
        # Test security
        assert 'security' in contract, "Should have security section"
        security = contract['security']
        assert 'headers' in security, "Should have security headers"
        print("✅ API security: OK")
        
        print("✅ API Contract: ALL TESTS PASSED\n")
        return True
        
    except Exception as e:
        print(f"❌ API Contract test failed: {str(e)}\n")
        return False


def test_api_server():
    """Test API server creation"""
    print("🧪 Testing API Server...")
    
    try:
        from api.server import create_app
        
        # Create app
        app = create_app()
        assert app is not None, "Should create Flask app"
        print("✅ App creation: OK")
        
        # Test with test client
        with app.test_client() as client:
            # Test health endpoint
            response = client.get('/v1/health')
            assert response.status_code == 200, "Health endpoint should return 200"
            
            health_data = response.get_json()
            assert 'status' in health_data, "Should have status field"
            assert health_data['status'] == 'healthy', "Should be healthy"
            print("✅ Health endpoint: OK")
            
            # Test plan endpoint (should fail without data)
            response = client.post('/v1/plan')
            assert response.status_code == 400, "Should return 400 for empty request"
            print("✅ Plan endpoint validation: OK")
            
            # Test plan endpoint with valid data
            plan_data = {
                'instruction': 'Buat sheet baru dengan nama Test',
                'spreadsheetId': 'test_123'
            }
            response = client.post('/v1/plan', 
                                 data=json.dumps(plan_data),
                                 content_type='application/json')
            assert response.status_code == 200, "Should return 200 for valid request"
            
            plan_response = response.get_json()
            assert 'sessionId' in plan_response, "Should have sessionId"
            assert plan_response['status'] == 'processing', "Should be processing"
            print("✅ Plan endpoint: OK")
        
        print("✅ API Server: ALL TESTS PASSED\n")
        return True
        
    except Exception as e:
        print(f"❌ API Server test failed: {str(e)}\n")
        return False


def main():
    """Run all tests"""
    print("🚀 Starting Phase 1 Implementation Tests")
    print("=" * 50)
    
    test_results = []
    
    # Run tests
    test_results.append(("Backend Factory", test_backend_factory()))
    test_results.append(("PlanOnly Backend", test_plan_only_backend()))
    test_results.append(("Config Loader", test_config_loader()))
    test_results.append(("API Contract", test_api_contract()))
    test_results.append(("API Server", test_api_server()))
    
    # Summary
    print("=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<20}: {status}")
        if result:
            passed += 1
    
    print("=" * 50)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Phase 1 implementation is ready.")
        print("\n📋 Next Steps:")
        print("1. Set environment variables: GEMINI_API_KEY, OPENAI_API_KEYS")
        print("2. Start API server: python api/server.py")
        print("3. Begin Phase 2: Apps Script integration")
    else:
        print("⚠️  Some tests failed. Please fix issues before proceeding.")
    
    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)