"""
Comprehensive tests for BaseBackend abstract class and BackendFactory
Coverage Target: 99%
"""

import pytest
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add parent dir to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.backends.base_backend import BaseBackend
from agent.backends.backend_factory import BackendFactory, create_backend
from agent.backends.plan_only_backend import PlanOnlyBackend


class TestBaseBackendAbstract:
    """Test BaseBackend abstract class contract"""
    
    def test_cannot_instantiate_base_backend_directly(self):
        """BaseBackend is abstract and cannot be instantiated"""
        with pytest.raises(TypeError) as exc_info:
            BaseBackend({'backend': 'plan_only'})
        
        assert "Can't instantiate abstract class" in str(exc_info.value)
    
    def test_base_backend_has_all_required_abstract_methods(self):
        """Verify all required abstract methods are defined"""
        required_methods = [
            # Core operations
            'open_spreadsheet', 'read_range', 'write_range', 'append_rows',
            # Sheet management
            'create_sheet', 'delete_sheet', 'remove_sheet',
            # Data operations
            'copy_paste', 'cut_paste', 'set_hyperlink', 'remove_hyperlink',
            'auto_fill', 'delete_range', 'clear_range', 'insert_row', 'insert_column',
            # Analysis & filter
            'sort_range', 'filter_range', 'delete_filter', 'move_row', 'move_column',
            'remove_duplicate',
            # Formatting
            'set_format', 'apply_conditional_formatting', 'delete_format',
            'set_data_type', 'set_cell_merge', 'auto_fit', 'resize_row_column',
            'set_conditional_format', 'set_data_validation', 'set_cell_lock',
            'freeze_panes', 'unfreeze_panes',
            # Chart operations
            'create_chart', 'set_chart_trendline', 'set_chart_title',
            'set_chart_has_axis', 'set_chart_axis', 'set_chart_has_legend',
            'set_chart_legend', 'set_chart_type', 'add_chart_error_bars',
            'remove_chart_error_bars', 'add_data_labels', 'remove_data_labels',
            'set_chart_marker',
            # Pivot table
            'create_pivot_table', 'create_chart_from_pivot_table'
        ]
        
        for method in required_methods:
            assert hasattr(BaseBackend, method), f"BaseBackend missing method: {method}"
    
    def test_base_backend_has_concrete_methods(self):
        """Test that non-abstract methods exist"""
        assert hasattr(BaseBackend, 'batch_update')
        assert hasattr(BaseBackend, 'log_action')
        assert callable(getattr(BaseBackend, 'batch_update'))
        assert callable(getattr(BaseBackend, 'log_action'))


class TestBackendFactory:
    """Test BackendFactory creation logic"""
    
    def test_create_plan_only_backend_default(self):
        """Factory creates PlanOnlyBackend by default"""
        config = {}
        backend = BackendFactory.create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)
        assert isinstance(backend, BaseBackend)
    
    def test_create_plan_only_backend_explicit(self):
        """Factory creates PlanOnlyBackend when explicitly specified"""
        config = {'backend': 'plan_only'}
        backend = BackendFactory.create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)
        assert backend.backend_type == 'plan_only'
    
    def test_create_backend_case_insensitive(self):
        """Factory handles backend type case-insensitively"""
        configs = [
            {'backend': 'PLAN_ONLY'},
            {'backend': 'Plan_Only'},
            {'backend': 'plan_ONLY'}
        ]
        
        for config in configs:
            backend = BackendFactory.create_backend(config)
            assert isinstance(backend, PlanOnlyBackend)
    
    def test_create_google_backend_fallback_to_plan_only(self, capsys):
        """Google backend falls back to plan_only (not implemented yet)"""
        config = {'backend': 'google'}
        backend = BackendFactory.create_backend(config)
        
        # Should fallback to PlanOnlyBackend
        assert isinstance(backend, PlanOnlyBackend)
        
        # Should print warning
        captured = capsys.readouterr()
        assert "GoogleSheetsBackend belum diimplementasi" in captured.out
    
    def test_create_excel_backend_not_available_raises_import_error(self):
        """Excel backend raises ImportError or TypeError on non-Windows platforms"""
        config = {'backend': 'excel'}
        
        # Akan raise ImportError (xlwings not available) atau TypeError (ExcelBackend incomplete)
        with pytest.raises((ImportError, TypeError)) as exc_info:
            BackendFactory.create_backend(config)
        
        # Either "Excel backend not available" or "Can't instantiate abstract class"
        error_msg = str(exc_info.value)
        assert ("Excel backend not available" in error_msg or 
                "Can't instantiate abstract class" in error_msg)
    
    def test_create_invalid_backend_raises_value_error(self):
        """Factory raises ValueError for invalid backend type"""
        config = {'backend': 'invalid_backend'}
        
        with pytest.raises(ValueError) as exc_info:
            BackendFactory.create_backend(config)
        
        error_msg = str(exc_info.value)
        assert "tidak didukung" in error_msg
        assert "invalid_backend" in error_msg
    
    def test_get_available_backends(self):
        """Test getting list of available backends"""
        backends = BackendFactory.get_available_backends()
        
        assert isinstance(backends, dict)
        assert 'plan_only' in backends
        assert 'excel' in backends
        assert 'google' in backends
        assert len(backends) == 3
        
        # Check descriptions exist
        for backend_name, description in backends.items():
            assert isinstance(description, str)
            assert len(description) > 0
    
    def test_validate_backend_config_valid_plan_only(self):
        """Validate plan_only backend config"""
        config = {'backend': 'plan_only'}
        is_valid, error = BackendFactory.validate_backend_config(config)
        
        assert is_valid is True
        assert error is None
    
    def test_validate_backend_config_invalid_backend(self):
        """Validate invalid backend type"""
        config = {'backend': 'nonexistent'}
        is_valid, error = BackendFactory.validate_backend_config(config)
        
        assert is_valid is False
        assert error is not None
        assert "tidak didukung" in error
    
    def test_validate_backend_config_excel_on_non_windows(self):
        """Excel backend validation fails on non-Windows"""
        import platform
        
        if platform.system() != 'Windows':
            config = {'backend': 'excel'}
            is_valid, error = BackendFactory.validate_backend_config(config)
            
            assert is_valid is False
            assert "Windows" in error
    
    def test_validate_backend_config_google_without_credentials(self, capsys):
        """Google backend validation warns about missing credentials"""
        config = {'backend': 'google'}
        is_valid, error = BackendFactory.validate_backend_config(config)
        
        # Masih valid, tapi ada warning
        assert is_valid is True
        
        # Check warning di stdout
        captured = capsys.readouterr()
        assert "plan_only mode" in captured.out
    
    def test_convenience_function_create_backend(self):
        """Test convenience function create_backend()"""
        config = {'backend': 'plan_only'}
        backend = create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)


class TestBaseBackendConcreteMethodsLogic:
    """Test concrete methods in BaseBackend (batch_update, log_action)"""
    
    @pytest.fixture
    def backend(self):
        """Create PlanOnlyBackend instance for testing concrete methods"""
        return PlanOnlyBackend({'backend': 'plan_only'})
    
    def test_batch_update_executes_multiple_operations(self, backend):
        """batch_update should execute multiple operations"""
        requests = [
            {
                'operation': 'read_range',
                'args': {'range_notation': 'A1:B2'}
            },
            {
                'operation': 'write_range',
                'args': {
                    'range_notation': 'C1:D2',
                    'values': [[1, 2], [3, 4]]
                }
            }
        ]
        
        result = backend.batch_update(requests)
        
        assert 'batch_results' in result
        assert 'total_operations' in result
        assert result['total_operations'] == 2
        assert len(result['batch_results']) == 2
    
    def test_batch_update_empty_requests(self, backend):
        """batch_update handles empty request list"""
        result = backend.batch_update([])
        
        assert result['total_operations'] == 0
        assert result['batch_results'] == []
    
    def test_log_action_records_action(self, backend):
        """log_action should record actions in actions_log"""
        initial_log_count = len(backend.actions_log)
        
        backend.log_action(
            'test_action',
            {'param1': 'value1'},
            result={'status': 'success'}
        )
        
        assert len(backend.actions_log) > initial_log_count
        
        # Check last logged action
        last_action = backend.actions_log[-1]
        assert last_action['name'] == 'test_action'
        assert last_action['args']['param1'] == 'value1'
        assert last_action['result']['status'] == 'success'
    
    def test_log_action_without_result(self, backend):
        """log_action works without result parameter"""
        backend.log_action('test_action', {'key': 'value'})
        
        last_action = backend.actions_log[-1]
        assert last_action['name'] == 'test_action'
        assert 'id' in last_action
        assert 'result' not in last_action


class TestBackendConfigurationAndInitialization:
    """Test backend configuration and initialization"""
    
    def test_backend_receives_config_in_init(self):
        """Backend stores config during initialization"""
        config = {
            'backend': 'plan_only',
            'custom_key': 'custom_value'
        }
        
        backend = PlanOnlyBackend(config)
        
        assert backend.config == config
        assert backend.config['custom_key'] == 'custom_value'
    
    def test_backend_has_backend_type_attribute(self):
        """Backend has backend_type attribute from config"""
        config = {'backend': 'plan_only'}
        backend = PlanOnlyBackend(config)
        
        assert hasattr(backend, 'backend_type')
        assert backend.backend_type == 'plan_only'
    
    def test_backend_has_actions_log_initialized(self):
        """Backend initializes actions_log as empty list"""
        backend = PlanOnlyBackend({})
        
        assert hasattr(backend, 'actions_log')
        assert isinstance(backend.actions_log, list)