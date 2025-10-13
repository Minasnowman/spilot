"""
Comprehensive tests for Backend implementations - FIXED VERSION
Sub-Fase 1.8: Testing & Validation - Backend Tests
Updated to use snake_case method names per Python PEP 8 standard
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# Add parent dir to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.backends.base_backend import BaseBackend
from agent.backends.plan_only_backend import PlanOnlyBackend
from agent.backends.backend_factory import BackendFactory


class TestBaseBackend:
    """Test BaseBackend abstract interface"""
    
    def test_cannot_instantiate_base_backend(self):
        """Test that BaseBackend cannot be instantiated directly"""
        with pytest.raises(TypeError):
            BaseBackend({'backend': 'test'})
    
    def test_base_backend_has_core_methods(self):
        """Test BaseBackend defines core methods (snake_case)"""
        required_methods = [
            # Core data operations
            'write_range', 'read_range', 'open_spreadsheet',
            # Sheet management
            'create_sheet', 'delete_sheet',
            # Formatting
            'set_format', 'freeze_panes',
            # Analysis
            'sort_range', 'filter_range',
            # Charts
            'create_chart',
            # Utility
            'log_action', 'get_actions_yaml'
        ]
        
        # Check that core methods are defined in BaseBackend
        for method in required_methods:
            assert hasattr(BaseBackend, method), f"BaseBackend missing method: {method}"


class TestPlanOnlyBackend:
    """Test PlanOnlyBackend implementation"""
    
    @pytest.fixture
    def backend(self):
        """Create PlanOnlyBackend instance"""
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_plan_only_backend_instantiation(self, backend):
        """Test PlanOnlyBackend can be instantiated"""
        assert isinstance(backend, BaseBackend)
        assert isinstance(backend, PlanOnlyBackend)
    
    # ========== Data Operations Tests ==========
    
    def test_write_range_returns_dict(self, backend):
        """Test write_range returns proper response dict"""
        result = backend.write_range("A1", [["Hello World"]])
        
        assert isinstance(result, dict)
        assert result['status'] == 'planned'
        assert result['action'] == 'write_range'
        assert 'range' in result
        
        # Check logged action
        assert len(backend.actions_log) == 1
        logged = backend.actions_log[0]
        assert logged['name'] == 'write_range'
        assert 'args' in logged
    
    def test_write_range_with_complex_value(self, backend):
        """Test write_range with 2D array"""
        result = backend.write_range('A1:B2', [[1, 2], [3, 4]])
        
        assert result['status'] == 'planned'
        assert result['action'] == 'write_range'
        
        logged = backend.actions_log[0]
        assert logged['args']['values'] == [[1, 2], [3, 4]]
    
    def test_read_range_returns_list(self, backend):
        """Test read_range returns empty list (planning mode)"""
        result = backend.read_range('A1:C10')
        
        assert isinstance(result, list)
        assert len(result) == 0  # Planning mode returns empty
        
        # Check logged action
        assert len(backend.actions_log) == 1
        logged = backend.actions_log[0]
        assert logged['name'] == 'read_range'
        assert logged['args']['range_notation'] == 'A1:C10'
    
    def test_copy_paste(self, backend):
        """Test copy_paste action"""
        result = backend.copy_paste(source='A1:B5', destination='D1')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'copy_paste'
        
        logged = backend.actions_log[0]
        assert logged['name'] == 'copy_paste'
        assert logged['args']['source'] == 'A1:B5'
        assert logged['args']['destination'] == 'D1'
    
    def test_cut_paste(self, backend):
        """Test cut_paste action"""
        result = backend.cut_paste(source='A1:B5', destination='D1')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'cut_paste'
    
    def test_auto_fill(self, backend):
        """Test auto_fill action"""
        result = backend.auto_fill(source='A1:A2', destination='A1:A10')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'auto_fill'
    
    def test_delete_range(self, backend):
        """Test delete_range action"""
        result = backend.delete_range(range_notation='A1:B10')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'delete_range'
    
    def test_clear_range(self, backend):
        """Test clear_range action"""
        result = backend.clear_range(range_notation='A1:C10')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'clear_range'
    
    # ========== Sheet Management Tests ==========
    
    def test_create_sheet(self, backend):
        """Test create_sheet action"""
        result = backend.create_sheet(sheet_name='NewSheet')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'create_sheet'
        assert result['sheet_name'] == 'NewSheet'
        
        logged = backend.actions_log[0]
        assert logged['name'] == 'create_sheet'
        assert logged['args']['sheet_name'] == 'NewSheet'
    
    def test_delete_sheet(self, backend):
        """Test delete_sheet action"""
        result = backend.delete_sheet(sheet_name='OldSheet')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'delete_sheet'
    
    def test_remove_sheet(self, backend):
        """Test remove_sheet action (alias for delete)"""
        result = backend.remove_sheet(sheet_name='ToRemove')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'remove_sheet'
    
    # ========== Formatting Tests ==========
    
    def test_set_format(self, backend):
        """Test set_format action"""
        result = backend.set_format(
            range_notation='A1',
            bold=True,
            italic=False,
            font_size=12
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'set_format'
        
        logged = backend.actions_log[0]
        assert logged['args']['bold'] is True
    
    def test_set_cell_merge(self, backend):
        """Test set_cell_merge action"""
        result = backend.set_cell_merge(
            range_notation='A1:B2',
            merge_type='MERGE_ALL'
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'set_cell_merge'
    
    def test_freeze_panes(self, backend):
        """Test freeze_panes action"""
        result = backend.freeze_panes(
            source='A1:C10',
            freeze_rows=1,
            freeze_cols=0
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'freeze_panes'
    
    def test_unfreeze_panes(self, backend):
        """Test unfreeze_panes action"""
        result = backend.unfreeze_panes(source='A1')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'unfreeze_panes'
    
    # ========== Analysis Tests ==========
    
    def test_sort_range(self, backend):
        """Test sort_range action"""
        result = backend.sort_range(
            source='A1:C10',
            key='A',
            order='asc'
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'sort_range'
        
        logged = backend.actions_log[0]
        assert logged['args']['key'] == 'A'
        assert logged['args']['order'] == 'asc'
    
    def test_filter_range(self, backend):
        """Test filter_range action"""
        result = backend.filter_range(
            source='A1:C10',
            field_index=1,
            criteria='>100'
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'filter_range'
    
    def test_remove_duplicate(self, backend):
        """Test remove_duplicate action"""
        result = backend.remove_duplicate(
            source='A1:C10',
            column_indices=[0, 1]
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'remove_duplicate'
    
    # ========== Charts Tests ==========
    
    def test_create_chart(self, backend):
        """Test create_chart action"""
        chart_spec = {
            'type': 'COLUMN',
            'title': 'Sales Chart',
            'ranges': ['A1:B10']
        }
        
        result = backend.create_chart(chart_spec=chart_spec)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'create_chart'
        
        logged = backend.actions_log[0]
        assert logged['args']['chart_spec']['type'] == 'COLUMN'
    
    def test_set_chart_type(self, backend):
        """Test set_chart_type action"""
        result = backend.set_chart_type(
            chart_id='chart1',
            chart_type='PIE'
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'set_chart_type'
    
    # ========== PivotTable Tests ==========
    
    def test_create_pivot_table(self, backend):
        """Test create_pivot_table action"""
        result = backend.create_pivot_table(
            source='A1:D100',
            dest_sheet='PivotSheet'
        )
        
        assert result['status'] == 'planned'
        assert result['action'] == 'create_pivot_table'
    
    # ========== Action Logging Tests ==========
    
    def test_actions_are_logged(self, backend):
        """Test that actions are properly logged"""
        backend.write_range('A1', [['Test']])
        backend.create_sheet('NewSheet')
        backend.sort_range('A1:C10', 'A', 'asc')
        
        assert len(backend.actions_log) == 3
        assert backend.actions_log[0]['name'] == 'write_range'
        assert backend.actions_log[1]['name'] == 'create_sheet'
        assert backend.actions_log[2]['name'] == 'sort_range'
    
    def test_action_ids_are_sequential(self, backend):
        """Test that action IDs are sequential"""
        backend.write_range('A1', [['Test1']])
        backend.write_range('A2', [['Test2']])
        backend.write_range('A3', [['Test3']])
        
        assert backend.actions_log[0]['id'] == 'action_1'
        assert backend.actions_log[1]['id'] == 'action_2'
        assert backend.actions_log[2]['id'] == 'action_3'
    
    def test_get_actions_yaml(self, backend):
        """Test YAML export of actions"""
        backend.write_range('A1', [['Test']])
        backend.create_sheet('NewSheet')
        
        yaml_output = backend.get_actions_yaml()
        
        assert isinstance(yaml_output, str)
        assert 'version' in yaml_output
        assert 'actions' in yaml_output
        assert 'write_range' in yaml_output
        assert 'create_sheet' in yaml_output
    
    def test_clear_actions_log(self, backend):
        """Test clearing the actions log"""
        backend.write_range('A1', [['Test']])
        backend.create_sheet('NewSheet')
        
        assert len(backend.actions_log) == 2
        
        backend.clear_actions_log()
        
        assert len(backend.actions_log) == 0


class TestBackendFactory:
    """Test BackendFactory"""
    
    def test_create_plan_only_backend(self):
        """Test creating plan_only backend"""
        config = {'backend': 'plan_only'}
        backend = BackendFactory.create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)
    
    def test_create_excel_backend_when_available(self):
        """Test creating excel backend (skip if xlwings not available)"""
        try:
            import xlwings
            config = {'backend': 'excel'}
            backend = BackendFactory.create_backend(config)
            # Should create ExcelBackend if xlwings available
            assert backend is not None
        except ImportError:
            pytest.skip("xlwings not installed")
    
    def test_unsupported_backend_mode(self):
        """Test unsupported backend mode"""
        config = {'backend': 'unsupported_mode'}
        
        with pytest.raises(ValueError, match="Unsupported backend"):
            BackendFactory.create_backend(config)
    
    def test_factory_with_default_mode(self):
        """Test factory defaults to plan_only"""
        config = {}  # No backend specified
        backend = BackendFactory.create_backend(config)
        
        # Should default to plan_only
        assert isinstance(backend, PlanOnlyBackend)


class TestBackendIntegration:
    """Integration tests for backend workflows"""
    
    @pytest.fixture
    def backend(self):
        """Create PlanOnlyBackend instance"""
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_complete_workflow(self, backend):
        """Test complete workflow: open, write, read, format"""
        # Open spreadsheet
        backend.open_spreadsheet('test_spreadsheet_123')
        
        # Write data
        backend.write_range('A1:B2', [[1, 2], [3, 4]])
        
        # Read data
        backend.read_range('A1:B2')
        
        # Format
        backend.set_format('A1:B2', bold=True, font_size=12)
        
        # Create chart
        chart_spec = {
            'type': 'COLUMN',
            'ranges': ['A1:B2']
        }
        backend.create_chart(chart_spec=chart_spec)
        
        # Check all actions logged
        assert len(backend.actions_log) == 5
        
        # Check YAML export works
        yaml_output = backend.get_actions_yaml()
        assert 'open_spreadsheet' in yaml_output
        assert 'write_range' in yaml_output
        assert 'read_range' in yaml_output
        assert 'set_format' in yaml_output
        assert 'create_chart' in yaml_output
    
    def test_batch_operations(self, backend):
        """Test batch operations logging"""
        # Perform multiple writes
        for i in range(5):
            backend.write_range(f'A{i+1}', [[f'Value {i}']])
        
        assert len(backend.actions_log) == 5
        
        # All should be write_range
        for action in backend.actions_log:
            assert action['name'] == 'write_range'
        
        # IDs should be sequential
        assert backend.actions_log[0]['id'] == 'action_1'
        assert backend.actions_log[4]['id'] == 'action_5'


# Run tests
if __name__ == '__main__':
    pytest.main([__file__, '-v'])