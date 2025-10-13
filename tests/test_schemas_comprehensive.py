"""
Comprehensive tests for API Schemas - 99% Coverage Target
"""

import pytest
import sys
from pathlib import Path
from pydantic import ValidationError
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.api.schemas import (
    PlanRequest,
    PlanResponse,
    SessionResponse,
    RespondRequest,
    Action,
    ActionPackage,
    SheetContext,
    SessionStatus,
    ErrorResponse,
    ErrorDetail
)


class TestSheetContext:
    """Test SheetContext schema"""
    
    def test_valid_sheet_context(self):
        """Test creating valid sheet context"""
        context = SheetContext(
            activeSheet='Sheet1',
            selectedRange='A1:B10',
            sheetNames=['Sheet1', 'Sheet2'],
            cellValues={}
        )
        
        assert context.activeSheet == 'Sheet1'
        assert context.selectedRange == 'A1:B10'
        assert len(context.sheetNames) == 2
    
    def test_sheet_context_minimal(self):
        """Test sheet context with minimal fields"""
        context = SheetContext(
            activeSheet='Sheet1',
            selectedRange='A1',
            sheetNames=['Sheet1'],
            cellValues={}
        )
        
        assert context.activeSheet == 'Sheet1'
    
    def test_sheet_context_with_cell_values(self):
        """Test sheet context with cell values"""
        context = SheetContext(
            activeSheet='Sheet1',
            selectedRange='A1:B2',
            sheetNames=['Sheet1'],
            cellValues={'A1': 'Header', 'B1': 'Value'}
        )
        
        assert 'A1' in context.cellValues
        assert context.cellValues['A1'] == 'Header'
    
    def test_sheet_context_missing_required_fields(self):
        """Test sheet context with missing required fields"""
        with pytest.raises(ValidationError):
            SheetContext(
                activeSheet='Sheet1'
                # Missing selectedRange, sheetNames, cellValues
            )


class TestAction:
    """Test Action schema"""
    
    def test_valid_action(self):
        """Test creating valid action"""
        action = Action(
            id='action_1',
            name='write_range',
            args={'range': 'A1', 'values': [['Test']]}
        )
        
        assert action.id == 'action_1'
        assert action.name == 'write_range'
        assert action.args['range'] == 'A1'
    
    def test_action_with_dependencies(self):
        """Test action with dependencies"""
        action = Action(
            id='action_2',
            name='sort_range',
            args={'range': 'A1:C10', 'column': 1},
            deps=['action_1']
        )
        
        assert len(action.deps) == 1
        assert action.deps[0] == 'action_1'
    
    def test_action_without_deps(self):
        """Test action without deps (optional)"""
        action = Action(
            id='action_1',
            name='write_range',
            args={}
        )
        
        assert action.deps is None or action.deps == []
    
    def test_action_with_empty_args(self):
        """Test action with empty args"""
        action = Action(
            id='action_1',
            name='get_sheet_names',
            args={}
        )
        
        assert action.args == {}
    
    def test_action_missing_required_fields(self):
        """Test action with missing required fields"""
        with pytest.raises(ValidationError):
            Action(
                id='action_1'
                # Missing name and args
            )


class TestActionPackage:
    """Test ActionPackage schema"""
    
    def test_valid_action_package(self):
        """Test creating valid action package"""
        package = ActionPackage(
            version='1.0',
            actions=[
                Action(id='a1', name='write_range', args={}),
                Action(id='a2', name='create_chart', args={})
            ]
        )
        
        assert package.version == '1.0'
        assert len(package.actions) == 2
    
    def test_action_package_with_notes(self):
        """Test action package with notes"""
        package = ActionPackage(
            version='1.0',
            actions=[],
            notes='This is a test package'
        )
        
        assert package.notes == 'This is a test package'
    
    def test_action_package_with_safety(self):
        """Test action package with safety settings"""
        package = ActionPackage(
            version='1.0',
            actions=[
                Action(id='a1', name='delete_range', args={'range': 'A1:Z100'})
            ],
            safety={
                'requiresConfirmation': True,
                'potentialDestructiveOps': ['delete_range']
            }
        )
        
        assert package.safety['requiresConfirmation'] is True
        assert 'delete_range' in package.safety['potentialDestructiveOps']
    
    def test_action_package_empty_actions(self):
        """Test action package with no actions"""
        package = ActionPackage(
            version='1.0',
            actions=[]
        )
        
        assert len(package.actions) == 0
    
    def test_action_package_invalid_version(self):
        """Test action package with invalid version"""
        # Version should be validated
        package = ActionPackage(
            version='999.0',
            actions=[]
        )
        
        # Should accept but may want to validate in business logic
        assert package.version == '999.0'


class TestPlanRequest:
    """Test PlanRequest schema"""
    
    def test_valid_plan_request(self):
        """Test creating valid plan request"""
        request = PlanRequest(
            instruction='Sort data by column A',
            spreadsheetId='1abc123xyz',
            sheetContext=SheetContext(
                activeSheet='Sheet1',
                selectedRange='A1:C10',
                sheetNames=['Sheet1'],
                cellValues={}
            )
        )
        
        assert request.instruction == 'Sort data by column A'
        assert request.spreadsheetId == '1abc123xyz'
        assert request.sheetContext.activeSheet == 'Sheet1'
    
    def test_plan_request_with_locale(self):
        """Test plan request with locale"""
        request = PlanRequest(
            instruction='Sort data',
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
    
    def test_plan_request_with_timezone(self):
        """Test plan request with timezone"""
        request = PlanRequest(
            instruction='Create report',
            spreadsheetId='1abc',
            sheetContext=SheetContext(
                activeSheet='Sheet1',
                selectedRange='A1',
                sheetNames=['Sheet1'],
                cellValues={}
            ),
            timezone='Asia/Jakarta'
        )
        
        assert request.timezone == 'Asia/Jakarta'
    
    def test_plan_request_with_user_id_hash(self):
        """Test plan request with user ID hash"""
        request = PlanRequest(
            instruction='Test',
            spreadsheetId='1abc',
            sheetContext=SheetContext(
                activeSheet='Sheet1',
                selectedRange='A1',
                sheetNames=['Sheet1'],
                cellValues={}
            ),
            userIdHash='hash_user_123'
        )
        
        assert request.userIdHash == 'hash_user_123'
    
    def test_plan_request_missing_required_fields(self):
        """Test plan request with missing required fields"""
        with pytest.raises(ValidationError):
            PlanRequest(
                instruction='Test'
                # Missing spreadsheetId and sheetContext
            )
    
    def test_plan_request_empty_instruction(self):
        """Test plan request with empty instruction"""
        with pytest.raises(ValidationError):
            PlanRequest(
                instruction='',  # Empty
                spreadsheetId='1abc',
                sheetContext=SheetContext(
                    activeSheet='Sheet1',
                    selectedRange='A1',
                    sheetNames=['Sheet1'],
                    cellValues={}
                )
            )


class TestPlanResponse:
    """Test PlanResponse schema"""
    
    def test_valid_plan_response(self):
        """Test creating valid plan response"""
        response = PlanResponse(
            sessionId='sess_abc123',
            status=SessionStatus.PROCESSING,
            message='Planning in progress'
        )
        
        assert response.sessionId == 'sess_abc123'
        assert response.status == SessionStatus.PROCESSING
        assert response.message == 'Planning in progress'
    
    def test_plan_response_without_message(self):
        """Test plan response without message"""
        response = PlanResponse(
            sessionId='sess_123',
            status=SessionStatus.COMPLETED
        )
        
        assert response.message is None
    
    def test_plan_response_all_statuses(self):
        """Test plan response with different statuses"""
        statuses = [
            SessionStatus.PENDING,
            SessionStatus.PROCESSING,
            SessionStatus.COMPLETED,
            SessionStatus.NEEDS_CLARIFICATION,
            SessionStatus.FAILED
        ]
        
        for status in statuses:
            response = PlanResponse(
                sessionId='sess_test',
                status=status
            )
            assert response.status == status


class TestSessionResponse:
    """Test SessionResponse schema"""
    
    def test_valid_session_response_completed(self):
        """Test completed session response"""
        response = SessionResponse(
            sessionId='sess_123',
            status=SessionStatus.COMPLETED,
            createdAt='2024-01-01T00:00:00Z',
            actions=ActionPackage(
                version='1.0',
                actions=[
                    Action(id='a1', name='write_range', args={})
                ]
            )
        )
        
        assert response.sessionId == 'sess_123'
        assert response.status == SessionStatus.COMPLETED
        assert response.actions is not None
        assert len(response.actions.actions) == 1
    
    def test_session_response_with_clarification(self):
        """Test session response needing clarification"""
        response = SessionResponse(
            sessionId='sess_456',
            status=SessionStatus.NEEDS_CLARIFICATION,
            createdAt='2024-01-01T00:00:00Z',
            clarificationQuestion='Which column to sort?'
        )
        
        assert response.status == SessionStatus.NEEDS_CLARIFICATION
        assert response.clarificationQuestion == 'Which column to sort?'
    
    def test_session_response_with_error(self):
        """Test session response with error"""
        response = SessionResponse(
            sessionId='sess_789',
            status=SessionStatus.FAILED,
            createdAt='2024-01-01T00:00:00Z',
            error=ErrorDetail(
                code='LLM_ERROR',
                message='LLM service unavailable',
                retryable=True
            )
        )
        
        assert response.status == SessionStatus.FAILED
        assert response.error is not None
        assert response.error.code == 'LLM_ERROR'
        assert response.error.retryable is True
    
    def test_session_response_with_metadata(self):
        """Test session response with metadata"""
        response = SessionResponse(
            sessionId='sess_meta',
            status=SessionStatus.COMPLETED,
            createdAt='2024-01-01T00:00:00Z',
            metadata={'model_used': 'gemini-pro', 'execution_time': 1.5}
        )
        
        assert 'model_used' in response.metadata
        assert response.metadata['execution_time'] == 1.5
    
    def test_session_response_with_yaml_preview(self):
        """Test session response with YAML preview"""
        response = SessionResponse(
            sessionId='sess_yaml',
            status=SessionStatus.COMPLETED,
            createdAt='2024-01-01T00:00:00Z',
            yamlPreview='version: "1.0"\nactions: []'
        )
        
        assert response.yamlPreview is not None
        assert 'version' in response.yamlPreview
    
    def test_session_response_timestamps(self):
        """Test session response with both timestamps"""
        response = SessionResponse(
            sessionId='sess_time',
            status=SessionStatus.COMPLETED,
            createdAt='2024-01-01T00:00:00Z',
            updatedAt='2024-01-01T00:00:05Z'
        )
        
        assert response.createdAt == '2024-01-01T00:00:00Z'
        assert response.updatedAt == '2024-01-01T00:00:05Z'


class TestRespondRequest:
    """Test RespondRequest schema"""
    
    def test_valid_respond_request(self):
        """Test creating valid respond request"""
        request = RespondRequest(
            sessionId='sess_123',
            answer='Column A'
        )
        
        assert request.sessionId == 'sess_123'
        assert request.answer == 'Column A'
    
    def test_respond_request_long_answer(self):
        """Test respond request with long answer"""
        long_answer = 'A' * 1000
        request = RespondRequest(
            sessionId='sess_456',
            answer=long_answer
        )
        
        assert len(request.answer) == 1000
    
    def test_respond_request_missing_fields(self):
        """Test respond request with missing fields"""
        with pytest.raises(ValidationError):
            RespondRequest(
                sessionId='sess_123'
                # Missing answer
            )


class TestErrorResponse:
    """Test ErrorResponse schema"""
    
    def test_valid_error_response(self):
        """Test creating valid error response"""
        error = ErrorResponse(
            error=ErrorDetail(
                code='VALIDATION_ERROR',
                message='Invalid input',
                retryable=False
            )
        )
        
        assert error.error.code == 'VALIDATION_ERROR'
        assert error.error.message == 'Invalid input'
        assert error.error.retryable is False
    
    def test_error_response_with_details(self):
        """Test error response with additional details"""
        error = ErrorResponse(
            error=ErrorDetail(
                code='RATE_LIMIT',
                message='Too many requests',
                retryable=True,
                details={'limit': 60, 'window': '1 minute'}
            )
        )
        
        assert error.error.details is not None
        assert error.error.details['limit'] == 60
    
    def test_error_detail_retryable(self):
        """Test error detail with retryable flag"""
        detail = ErrorDetail(
            code='TEMPORARY_ERROR',
            message='Service temporarily unavailable',
            retryable=True
        )
        
        assert detail.retryable is True
    
    def test_error_detail_not_retryable(self):
        """Test error detail with non-retryable flag"""
        detail = ErrorDetail(
            code='INVALID_API_KEY',
            message='API key is invalid',
            retryable=False
        )
        
        assert detail.retryable is False


class TestSessionStatus:
    """Test SessionStatus enum"""
    
    def test_all_status_values(self):
        """Test all session status values"""
        assert SessionStatus.PENDING == 'pending'
        assert SessionStatus.PROCESSING == 'processing'
        assert SessionStatus.COMPLETED == 'completed'
        assert SessionStatus.NEEDS_CLARIFICATION == 'needs_clarification'
        assert SessionStatus.FAILED == 'failed'
        assert SessionStatus.CANCELLED == 'cancelled'
        assert SessionStatus.TIMEOUT == 'timeout'
    
    def test_status_in_response(self):
        """Test status values in response schemas"""
        for status in [SessionStatus.PENDING, SessionStatus.PROCESSING, 
                       SessionStatus.COMPLETED, SessionStatus.FAILED]:
            response = SessionResponse(
                sessionId='sess_test',
                status=status,
                createdAt='2024-01-01T00:00:00Z'
            )
            assert response.status == status


class TestSchemaValidation:
    """Test schema validation edge cases"""
    
    def test_extra_fields_ignored(self):
        """Test that extra fields are handled properly"""
        # Pydantic by default ignores extra fields
        request_data = {
            'instruction': 'Test',
            'spreadsheetId': '1abc',
            'sheetContext': {
                'activeSheet': 'Sheet1',
                'selectedRange': 'A1',
                'sheetNames': ['Sheet1'],
                'cellValues': {}
            },
            'extraField': 'should be ignored'
        }
        
        request = PlanRequest(**request_data)
        assert request.instruction == 'Test'
    
    def test_type_coercion(self):
        """Test type coercion in schemas"""
        # Pydantic does some type coercion
        request = PlanRequest(
            instruction='Test',
            spreadsheetId=12345,  # Int instead of string
            sheetContext=SheetContext(
                activeSheet='Sheet1',
                selectedRange='A1',
                sheetNames=['Sheet1'],
                cellValues={}
            )
        )
        
        # Should be coerced to string
        assert isinstance(request.spreadsheetId, str)
    
    def test_nested_validation(self):
        """Test nested schema validation"""
        with pytest.raises(ValidationError):
            PlanRequest(
                instruction='Test',
                spreadsheetId='1abc',
                sheetContext={
                    'activeSheet': 'Sheet1'
                    # Missing required fields
                }
            )
    
    def test_optional_fields_none(self):
        """Test optional fields can be None"""
        response = SessionResponse(
            sessionId='sess_123',
            status=SessionStatus.PROCESSING,
            createdAt='2024-01-01T00:00:00Z',
            actions=None,
            clarificationQuestion=None,
            error=None
        )
        
        assert response.actions is None
        assert response.clarificationQuestion is None
        assert response.error is None


class TestSchemaSerializationDeserialization:
    """Test schema serialization and deserialization"""
    
    def test_action_package_to_dict(self):
        """Test converting action package to dict"""
        package = ActionPackage(
            version='1.0',
            actions=[
                Action(id='a1', name='write_range', args={'range': 'A1'})
            ]
        )
        
        package_dict = package.dict()
        
        assert isinstance(package_dict, dict)
        assert package_dict['version'] == '1.0'
        assert len(package_dict['actions']) == 1
    
    def test_action_package_to_json(self):
        """Test converting action package to JSON"""
        package = ActionPackage(
            version='1.0',
            actions=[
                Action(id='a1', name='write_range', args={})
            ]
        )
        
        json_str = package.json()
        
        assert isinstance(json_str, str)
        assert '"version": "1.0"' in json_str
    
    def test_plan_request_from_dict(self):
        """Test creating plan request from dict"""
        data = {
            'instruction': 'Sort data',
            'spreadsheetId': '1abc',
            'sheetContext': {
                'activeSheet': 'Sheet1',
                'selectedRange': 'A1:B10',
                'sheetNames': ['Sheet1'],
                'cellValues': {}
            },
            'locale': 'en-US'
        }
        
        request = PlanRequest(**data)
        
        assert request.instruction == 'Sort data'
        assert request.locale == 'en-US'
    
    def test_session_response_serialization_roundtrip(self):
        """Test serialization and deserialization roundtrip"""
        original = SessionResponse(
            sessionId='sess_123',
            status=SessionStatus.COMPLETED,
            createdAt='2024-01-01T00:00:00Z',
            actions=ActionPackage(
                version='1.0',
                actions=[Action(id='a1', name='write_range', args={})]
            ),
            metadata={'key': 'value'}
        )
        
        # Serialize
        json_str = original.json()
        
        # Deserialize
        data = original.parse_raw(json_str)
        
        assert data.sessionId == original.sessionId
        assert data.status == original.status


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=agent.api.schemas', '--cov-report=term-missing'])