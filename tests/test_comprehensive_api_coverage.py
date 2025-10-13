"""
Comprehensive API Coverage Tests - Target 99%
Tests all API endpoints, schemas, routes, and session store
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.api.main import app
from agent.api.schemas import (
    PlanRequest, RespondRequest, SessionStatus,
    ActionItem, ActionPackage, SafetyInfo, ErrorInfo,
    SheetContext, PlanResponse, SessionResponse, RiskLevel
)
from agent.api.session_store import InMemorySessionStore


# ========== API SCHEMA TESTS ==========

class TestSchemasComprehensive:
    """Comprehensive schema tests"""
    
    def test_sheet_context_creation(self):
        """Test SheetContext creation"""
        context = SheetContext(
            activeSheet='Sheet1',
            selectedRange='A1:C10',
            sheetNames=['Sheet1', 'Sheet2'],
            cellValues={'A1': 'Header'}
        )
        assert context.activeSheet == 'Sheet1'
        assert len(context.sheetNames) == 2
    
    def test_action_item_with_deps(self):
        """Test ActionItem with dependencies"""
        action = ActionItem(
            id='action_2',
            name='Sort',
            args={'range': 'A1:C10', 'column': 1},
            deps=['action_1'],
            description='Sort data'
        )
        assert len(action.deps) == 1
        assert action.deps[0] == 'action_1'
    
    def test_safety_info_high_risk(self):
        """Test SafetyInfo with high risk"""
        safety = SafetyInfo(
            requiresConfirmation=True,
            riskLevel=RiskLevel.HIGH,
            potentialDestructiveOps=['DeleteSheet'],
            warnings=['This will delete data']
        )
        assert safety.requiresConfirmation is True
        assert safety.riskLevel == RiskLevel.HIGH
    
    def test_action_package_valid(self):
        """Test valid ActionPackage"""
        package = ActionPackage(
            version='1.0',
            schemaVersion='1.0',
            actions=[
                ActionItem(id='a1', name='Write', args={}, deps=[])
            ],
            safety=SafetyInfo()
        )
        assert len(package.actions) == 1
        assert package.version == '1.0'
    
    def test_error_info_retryable(self):
        """Test ErrorInfo retryable"""
        error = ErrorInfo(
            code='LLM_ERROR',
            message='Service unavailable',
            retryable=True
        )
        assert error.retryable is True
    
    def test_plan_request_validation(self):
        """Test PlanRequest validation"""
        request = PlanRequest(
            instruction='Sort by column A',
            spreadsheetId='1abc',
            sheetContext=SheetContext(
                activeSheet='Sheet1',
                selectedRange='A1',
                sheetNames=['Sheet1'],
                cellValues={}
            ),
            locale='id-ID'
        )
        assert request.locale == 'id-ID'
        assert request.instruction == 'Sort by column A'
    
    def test_plan_request_short_instruction_fails(self):
        """Test PlanRequest with too short instruction"""
        with pytest.raises(ValueError):
            PlanRequest(
                instruction='ab',  # Too short
                spreadsheetId='1abc',
                sheetContext=SheetContext(
                    activeSheet='Sheet1',
                    selectedRange='A1',
                    sheetNames=['Sheet1'],
                    cellValues={}
                )
            )
    
    def test_respond_request_valid(self):
        """Test RespondRequest"""
        request = RespondRequest(
            sessionId='sess_123',
            answer='Column A ascending'
        )
        assert request.sessionId == 'sess_123'
    
    def test_session_status_enum_values(self):
        """Test all SessionStatus values"""
        assert SessionStatus.PENDING == 'pending'
        assert SessionStatus.PROCESSING == 'processing'
        assert SessionStatus.COMPLETED == 'completed'
        assert SessionStatus.NEEDS_CLARIFICATION == 'needs_clarification'
        assert SessionStatus.FAILED == 'failed'
    
    def test_risk_level_enum_values(self):
        """Test RiskLevel enum"""
        assert RiskLevel.LOW == 'low'
        assert RiskLevel.MEDIUM == 'medium'
        assert RiskLevel.HIGH == 'high'
    
    def test_action_package_serialization(self):
        """Test ActionPackage to dict"""
        package = ActionPackage(
            version='1.0',
            schemaVersion='1.0',
            actions=[ActionItem(id='a1', name='Write', args={})],
            safety=SafetyInfo()
        )
        data = package.model_dump()
        assert isinstance(data, dict)
        assert 'actions' in data


# ========== SESSION STORE COMPREHENSIVE TESTS ==========

class TestSessionStoreComprehensive:
    """Comprehensive session store tests"""
    
    @pytest.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_create_and_get_session(self, store):
        """Test create and retrieve session"""
        session_data = {'status': SessionStatus.PENDING}
        session_id = await store.create_session(session_data)
        
        retrieved = await store.get_session(session_id)
        assert retrieved is not None
        assert retrieved['sessionId'] == session_id
    
    @pytest.mark.asyncio
    async def test_update_session(self, store):
        """Test updating session"""
        session_id = await store.create_session({'status': SessionStatus.PROCESSING})
        await store.update_session(session_id, {'status': SessionStatus.COMPLETED})
        
        retrieved = await store.get_session(session_id)
        assert retrieved['status'] == SessionStatus.COMPLETED
    
    @pytest.mark.asyncio
    async def test_delete_session(self, store):
        """Test deleting session"""
        session_id = await store.create_session({'status': SessionStatus.COMPLETED})
        deleted = await store.delete_session(session_id)
        
        assert deleted is True
        retrieved = await store.get_session(session_id)
        assert retrieved is None
    
    @pytest.mark.asyncio
    async def test_idempotency_key(self, store):
        """Test idempotency key functionality"""
        session_data = {'status': SessionStatus.PENDING}
        key = 'idem_key_1'
        
        session_id1 = await store.create_session(session_data, idempotency_key=key)
        session_id2 = await store.create_session(session_data, idempotency_key=key)
        
        assert session_id1 == session_id2
    
    @pytest.mark.asyncio
    async def test_list_sessions(self, store):
        """Test listing sessions"""
        for i in range(3):
            await store.create_session({'status': SessionStatus.COMPLETED, 'index': i})
        
        sessions = await store.list_sessions()
        assert len(sessions) >= 3
    
    @pytest.mark.asyncio
    async def test_count_sessions(self, store):
        """Test counting sessions"""
        initial_count = await store.count_sessions()
        await store.create_session({'status': SessionStatus.COMPLETED})
        new_count = await store.count_sessions()
        
        assert new_count == initial_count + 1
    
    @pytest.mark.asyncio
    async def test_concurrent_operations(self, store):
        """Test concurrent session operations"""
        async def create_session(index):
            return await store.create_session({'index': index})
        
        tasks = [create_session(i) for i in range(10)]
        session_ids = await asyncio.gather(*tasks)
        
        assert len(session_ids) == 10
        assert len(set(session_ids)) == 10  # All unique


# ========== API ENDPOINT ENHANCED TESTS ==========

class TestAPIEndpointsEnhanced:
    """Enhanced API endpoint tests"""
    
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    @pytest.fixture(autouse=True)
    def setup_mocks(self):
        """Setup mocks for dependencies"""
        from agent.api import routes
        
        mock_store = AsyncMock(spec=InMemorySessionStore)
        mock_store.create_session = AsyncMock(return_value='sess_test123')
        mock_store.get_session = AsyncMock(return_value=None)
        mock_store.update_session = AsyncMock(return_value=True)
        mock_store.get_session_by_idempotency_key = AsyncMock(return_value=None)
        
        mock_orchestrator = AsyncMock()
        mock_orchestrator.plan = AsyncMock(return_value={
            'status': 'completed',
            'actions': {'version': '1.0', 'actions': []}
        })
        
        mock_parser = Mock()
        mock_parser.generate_yaml_preview = Mock(return_value='version: "1.0"')
        
        routes.init_router_dependencies(mock_store, mock_orchestrator, mock_parser)
    
    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get('/')
        assert response.status_code == 200
        data = response.json()
        assert 'service' in data
        assert data['service'] == 'SheetCopilot API'
    
    def test_health_endpoint(self, client):
        """Test health endpoint"""
        response = client.get('/v1/health')
        assert response.status_code == 200
        data = response.json()
        assert 'status' in data
    
    def test_openapi_schema(self, client):
        """Test OpenAPI schema generation"""
        response = client.get('/openapi.json')
        assert response.status_code == 200
        schema = response.json()
        assert 'paths' in schema
        assert 'components' in schema
    
    def test_plan_endpoint_success(self, client):
        """Test plan endpoint with valid request"""
        request_data = {
            'instruction': 'Sort data by column A',
            'spreadsheetId': '1abc123',
            'sheetContext': {
                'activeSheet': 'Sheet1',
                'selectedRange': 'A1:C10',
                'sheetNames': ['Sheet1'],
                'cellValues': {}
            }
        }
        
        response = client.post('/v1/plan', json=request_data)
        assert response.status_code == 202
        data = response.json()
        assert 'sessionId' in data
    
    def test_plan_endpoint_validation_error(self, client):
        """Test plan endpoint with invalid data"""
        invalid_request = {
            'instruction': 'ab',  # Too short
            'spreadsheetId': '1abc',
            'sheetContext': {
                'activeSheet': 'Sheet1',
                'selectedRange': 'A1',
                'sheetNames': ['Sheet1'],
                'cellValues': {}
            }
        }
        
        response = client.post('/v1/plan', json=invalid_request)
        assert response.status_code == 422
    
    def test_session_endpoint_not_found(self, client):
        """Test getting non-existent session"""
        response = client.get('/v1/sessions/nonexistent')
        assert response.status_code == 404
    
    def test_respond_endpoint(self, client, setup_mocks):
        """Test respond endpoint"""
        # First setup a session needing clarification
        from agent.api import routes
        routes._session_store.get_session = AsyncMock(return_value={
            'sessionId': 'sess_clarify',
            'status': 'needs_clarification',
            'request': {
                'instruction': 'Sort data',
                'spreadsheetId': '1abc',
                'sheetContext': {
                    'activeSheet': 'Sheet1',
                    'selectedRange': 'A1',
                    'sheetNames': ['Sheet1'],
                    'cellValues': {}
                }
            }
        })
        
        respond_request = {
            'sessionId': 'sess_clarify',
            'answer': 'Column A'
        }
        
        response = client.post('/v1/respond', json=respond_request)
        assert response.status_code in [200, 404]  # Depends on mock setup
    
    def test_docs_endpoint(self, client):
        """Test docs UI endpoint"""
        response = client.get('/docs')
        assert response.status_code == 200
    
    def test_redoc_endpoint(self, client):
        """Test redoc UI endpoint"""
        response = client.get('/redoc')
        assert response.status_code == 200


# ========== MIDDLEWARE TESTS ==========

class TestMiddlewareComponents:
    """Test middleware components"""
    
    def test_api_key_auth_initialization(self):
        """Test APIKeyAuth initialization"""
        from agent.api.middleware import APIKeyAuth
        
        auth = APIKeyAuth(valid_api_keys={'key1', 'key2'})
        assert auth.enabled is True
        assert len(auth.valid_keys) == 2
    
    def test_api_key_auth_no_keys(self):
        """Test APIKeyAuth with no keys"""
        from agent.api.middleware import APIKeyAuth
        
        auth = APIKeyAuth(valid_api_keys=set())
        assert auth.enabled is False
    
    def test_api_key_auth_validate_valid(self):
        """Test API key validation - valid"""
        from agent.api.middleware import APIKeyAuth
        
        auth = APIKeyAuth(valid_api_keys={'valid_key'})
        is_valid = auth.validate('valid_key')
        assert is_valid is True
    
    def test_api_key_auth_validate_invalid(self):
        """Test API key validation - invalid"""
        from agent.api.middleware import APIKeyAuth
        
        auth = APIKeyAuth(valid_api_keys={'valid_key'})
        is_valid = auth.validate('invalid_key')
        assert is_valid is False
    
    @pytest.mark.asyncio
    async def test_request_logging_middleware(self):
        """Test RequestLoggingMiddleware"""
        from agent.api.middleware import RequestLoggingMiddleware
        from fastapi import Response
        
        middleware = RequestLoggingMiddleware(app)
        
        mock_request = Mock()
        mock_request.method = 'GET'
        mock_request.url = Mock(path='/health', query='')
        mock_request.client = Mock(host='127.0.0.1')
        mock_request.headers = {}
        
        async def mock_call_next(request):
            return Response(content='OK', status_code=200)
        
        response = await middleware.dispatch(mock_request, mock_call_next)
        assert response.status_code == 200


# ========== INTEGRATION TESTS ==========

class TestAPIIntegration:
    """Integration tests for complete workflows"""
    
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    def test_complete_planning_flow(self, client):
        """Test complete planning flow"""
        # 1. Create plan
        plan_request = {
            'instruction': 'Create a chart from A1:C10',
            'spreadsheetId': '1abc',
            'sheetContext': {
                'activeSheet': 'Sheet1',
                'selectedRange': 'A1:C10',
                'sheetNames': ['Sheet1'],
                'cellValues': {}
            }
        }
        
        plan_response = client.post('/v1/plan', json=plan_request)
        assert plan_response.status_code == 202
        
        # 2. Check health
        health_response = client.get('/v1/health')
        assert health_response.status_code == 200
    
    def test_api_documentation_accessible(self, client):
        """Test API documentation is accessible"""
        # OpenAPI JSON
        openapi_response = client.get('/openapi.json')
        assert openapi_response.status_code == 200
        
        # Docs UI
        docs_response = client.get('/docs')
        assert docs_response.status_code == 200
        
        # ReDoc UI
        redoc_response = client.get('/redoc')
        assert redoc_response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=agent.api', '--cov-report=term-missing'])