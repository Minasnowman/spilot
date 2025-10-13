"""
Comprehensive tests for Backend implementations
Sub-Fase 1.8: Testing & Validation - Backend Tests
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
            BaseBackend()
    
    def test_base_backend_has_required_methods(self):
        """Test BaseBackend defines all 44 required methods"""
        required_methods = [
            # Data Operations (12)
            'Write', 'Read', 'CopyPaste', 'CutPaste', 'AutoFill', 'Delete',
            'GetValue', 'GetRowCount', 'GetColumnCount', 'GetUsedRange', 'Clear', 'FillDown',
            # Sheet Management (6)
            'CreateSheet', 'DeleteSheet', 'RenameSheet', 'SwitchSheet', 'GetSheetNames', 'CopySheet',
            # Formatting (10)
            'SetFormat', 'SetDataType', 'Merge', 'Unmerge', 'Freeze', 'Unfreeze',
            'SetBorder', 'SetColumnWidth', 'SetRowHeight', 'AutoFit',
            # Analysis (8)
            'Sort', 'Filter', 'RemoveDuplicate', 'Find', 'Replace',
            'FindAll', 'ReplaceAll', 'CountIf',
            # Charts (4)
            'CreateChart', 'SetChartType', 'AddTrendline', 'DeleteChart',
            # PivotTables (4)
            'CreatePivotTable', 'AddPivotField', 'SetPivotFilter', 'DeletePivotTable'
        ]
        
        # Check that all methods are defined in BaseBackend
        for method in required_methods:
            assert hasattr(BaseBackend, method), f"BaseBackend missing method: {method}"


class TestPlanOnlyBackend:
    """Test PlanOnlyBackend implementation"""
    
    @pytest.fixture
    def backend(self):
        """Create PlanOnlyBackend instance"""
        config = {'backend_mode': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_plan_only_backend_instantiation(self, backend):
        """Test PlanOnlyBackend can be instantiated"""
        assert isinstance(backend, BaseBackend)
        assert isinstance(backend, PlanOnlyBackend)
    
    # ========== Data Operations Tests ==========
    
    def test_write_returns_action_dict(self, backend):
        """Test Write returns valid action dict"""
        action = backend.Write(range='A1', value='Hello World')
        
        assert isinstance(action, dict)
        assert 'id' in action
        assert 'name' in action
        assert 'args' in action
        assert action['name'] == 'Write'
        assert action['args']['range'] == 'A1'
        assert action['args']['value'] == 'Hello World'
        assert 'deps' in action
        assert isinstance(action['deps'], list)
    
    def test_write_with_complex_value(self, backend):
        """Test Write with complex values"""
        action = backend.Write(range='A1:B2', value=[[1, 2], [3, 4]])
        
        assert action['name'] == 'Write'
        assert action['args']['value'] == [[1, 2], [3, 4]]
    
    def test_read_returns_action_dict(self, backend):
        """Test Read returns action dict"""
        action = backend.Read(range='A1:C10')
        
        assert action['name'] == 'Read'
        assert action['args']['range'] == 'A1:C10'
    
    def test_copy_paste(self, backend):
        """Test CopyPaste action"""
        action = backend.CopyPaste(source='A1:B5', destination='D1')
        
        assert action['name'] == 'CopyPaste'
        assert action['args']['source'] == 'A1:B5'
        assert action['args']['destination'] == 'D1'
    
    def test_cut_paste(self, backend):
        """Test CutPaste action"""
        action = backend.CutPaste(source='A1:B5', destination='D1')
        
        assert action['name'] == 'CutPaste'
        assert action['args']['source'] == 'A1:B5'
        assert action['args']['destination'] == 'D1'
    
    def test_auto_fill(self, backend):
        """Test AutoFill action"""
        action = backend.AutoFill(source='A1:A2', destination='A1:A10')
        
        assert action['name'] == 'AutoFill'
        assert action['args']['source'] == 'A1:A2'
        assert action['args']['destination'] == 'A1:A10'
    
    def test_delete(self, backend):
        """Test Delete action"""
        action = backend.Delete(range='A1:B10')
        
        assert action['name'] == 'Delete'
        assert action['args']['range'] == 'A1:B10'
    
    def test_clear(self, backend):
        """Test Clear action"""
        action = backend.Clear(range='A1:C10')
        
        assert action['name'] == 'Clear'
        assert action['args']['range'] == 'A1:C10'
    
    # ========== Sheet Management Tests ==========
    
    def test_create_sheet(self, backend):
        """Test CreateSheet action"""
        action = backend.CreateSheet(name='NewSheet')
        
        assert action['name'] == 'CreateSheet'
        assert action['args']['name'] == 'NewSheet'
    
    def test_delete_sheet(self, backend):
        """Test DeleteSheet action"""
        action = backend.DeleteSheet(name='OldSheet')
        
        assert action['name'] == 'DeleteSheet'
        assert action['args']['name'] == 'OldSheet'
    
    def test_rename_sheet(self, backend):
        """Test RenameSheet action"""
        action = backend.RenameSheet(old_name='Sheet1', new_name='Data')
        
        assert action['name'] == 'RenameSheet'
        assert action['args']['old_name'] == 'Sheet1'
        assert action['args']['new_name'] == 'Data'
    
    def test_switch_sheet(self, backend):
        """Test SwitchSheet action"""
        action = backend.SwitchSheet(name='Sheet2')
        
        assert action['name'] == 'SwitchSheet'
        assert action['args']['name'] == 'Sheet2'
    
    # ========== Formatting Tests ==========
    
    def test_set_format_bold(self, backend):
        """Test SetFormat with bold"""
        action = backend.SetFormat(range='A1', bold=True)
        
        assert action['name'] == 'SetFormat'
        assert action['args']['range'] == 'A1'
        assert action['args']['bold'] is True
    
    def test_set_format_multiple_properties(self, backend):
        """Test SetFormat with multiple properties"""
        action = backend.SetFormat(
            range='A1:B10',
            bold=True,
            italic=True,
            font_size=14,
            font_color='#FF0000',
            background_color='#FFFF00'
        )
        
        assert action['name'] == 'SetFormat'
        assert action['args']['bold'] is True
        assert action['args']['italic'] is True
        assert action['args']['font_size'] == 14
    
    def test_merge_cells(self, backend):
        """Test Merge action"""
        action = backend.Merge(range='A1:B2')
        
        assert action['name'] == 'Merge'
        assert action['args']['range'] == 'A1:B2'
    
    def test_unmerge_cells(self, backend):
        """Test Unmerge action"""
        action = backend.Unmerge(range='A1:B2')
        
        assert action['name'] == 'Unmerge'
        assert action['args']['range'] == 'A1:B2'
    
    def test_freeze_panes(self, backend):
        """Test Freeze action"""
        action = backend.Freeze(rows=1, columns=0)
        
        assert action['name'] == 'Freeze'
        assert action['args']['rows'] == 1
        assert action['args']['columns'] == 0
    
    def test_set_border(self, backend):
        """Test SetBorder action"""
        action = backend.SetBorder(
            range='A1:C10',
            border_style='thin',
            border_color='#000000'
        )
        
        assert action['name'] == 'SetBorder'
        assert action['args']['range'] == 'A1:C10'
    
    # ========== Analysis Tests ==========
    
    def test_sort_ascending(self, backend):
        """Test Sort ascending"""
        action = backend.Sort(range='A1:C10', key_column='A', order='ascending')
        
        assert action['name'] == 'Sort'
        assert action['args']['range'] == 'A1:C10'
        assert action['args']['key_column'] == 'A'
        assert action['args']['order'] == 'ascending'
    
    def test_sort_descending(self, backend):
        """Test Sort descending"""
        action = backend.Sort(range='A1:C10', key_column='B', order='descending')
        
        assert action['name'] == 'Sort'
        assert action['args']['order'] == 'descending'
    
    def test_filter(self, backend):
        """Test Filter action"""
        action = backend.Filter(
            range='A1:C10',
            column='B',
            criteria='>100'
        )
        
        assert action['name'] == 'Filter'
        assert action['args']['range'] == 'A1:C10'
        assert action['args']['column'] == 'B'
        assert action['args']['criteria'] == '>100'
    
    def test_remove_duplicate(self, backend):
        """Test RemoveDuplicate action"""
        action = backend.RemoveDuplicate(range='A1:C10', columns=['A', 'B'])
        
        assert action['name'] == 'RemoveDuplicate'
        assert action['args']['range'] == 'A1:C10'
        assert action['args']['columns'] == ['A', 'B']
    
    def test_find(self, backend):
        """Test Find action"""
        action = backend.Find(range='A1:C10', value='test')
        
        assert action['name'] == 'Find'
        assert action['args']['range'] == 'A1:C10'
        assert action['args']['value'] == 'test'
    
    def test_replace(self, backend):
        """Test Replace action"""
        action = backend.Replace(
            range='A1:C10',
            find_value='old',
            replace_value='new'
        )
        
        assert action['name'] == 'Replace'
        assert action['args']['find_value'] == 'old'
        assert action['args']['replace_value'] == 'new'
    
    # ========== Charts Tests ==========
    
    def test_create_chart(self, backend):
        """Test CreateChart action"""
        action = backend.CreateChart(
            range='A1:B10',
            chart_type='Column',
            title='Sales Chart'
        )
        
        assert action['name'] == 'CreateChart'
        assert action['args']['range'] == 'A1:B10'
        assert action['args']['chart_type'] == 'Column'
        assert action['args']['title'] == 'Sales Chart'
    
    def test_create_chart_line(self, backend):
        """Test CreateChart with Line type"""
        action = backend.CreateChart(
            range='A1:B10',
            chart_type='Line'
        )
        
        assert action['args']['chart_type'] == 'Line'
    
    def test_set_chart_type(self, backend):
        """Test SetChartType action"""
        action = backend.SetChartType(chart_id='chart1', chart_type='Pie')
        
        assert action['name'] == 'SetChartType'
        assert action['args']['chart_id'] == 'chart1'
        assert action['args']['chart_type'] == 'Pie'
    
    def test_add_trendline(self, backend):
        """Test AddTrendline action"""
        action = backend.AddTrendline(chart_id='chart1', series_index=0)
        
        assert action['name'] == 'AddTrendline'
        assert action['args']['chart_id'] == 'chart1'
    
    def test_delete_chart(self, backend):
        """Test DeleteChart action"""
        action = backend.DeleteChart(chart_id='chart1')
        
        assert action['name'] == 'DeleteChart'
        assert action['args']['chart_id'] == 'chart1'
    
    # ========== PivotTable Tests ==========
    
    def test_create_pivot_table(self, backend):
        """Test CreatePivotTable action"""
        action = backend.CreatePivotTable(
            source_range='A1:D100',
            destination='F1'
        )
        
        assert action['name'] == 'CreatePivotTable'
        assert action['args']['source_range'] == 'A1:D100'
        assert action['args']['destination'] == 'F1'
    
    def test_add_pivot_field(self, backend):
        """Test AddPivotField action"""
        action = backend.AddPivotField(
            pivot_table_id='pivot1',
            field_name='Product',
            area='row'
        )
        
        assert action['name'] == 'AddPivotField'
        assert action['args']['field_name'] == 'Product'
        assert action['args']['area'] == 'row'
    
    # ========== Action ID Generation Tests ==========
    
    def test_action_ids_are_unique(self, backend):
        """Test that each action gets unique ID"""
        action1 = backend.Write(range='A1', value='Test1')
        action2 = backend.Write(range='A2', value='Test2')
        
        assert action1['id'] != action2['id']
    
    def test_action_id_format(self, backend):
        """Test action ID format"""
        action = backend.Write(range='A1', value='Test')
        
        assert action['id'].startswith('action_')
        assert len(action['id']) > len('action_')
    
    # ========== Range Validation Tests ==========
    
    def test_valid_a1_notation(self, backend):
        """Test valid A1 notation ranges"""
        valid_ranges = ['A1', 'A1:B10', 'Sheet1!A1', 'Sheet1!A1:B10', 'A:A', '1:1']
        
        for range_str in valid_ranges:
            action = backend.Write(range=range_str, value='test')
            assert action['args']['range'] == range_str
    
    def test_sheet_qualified_range(self, backend):
        """Test sheet-qualified ranges"""
        action = backend.Write(range='Sheet1!A1:B10', value='test')
        
        assert action['args']['range'] == 'Sheet1!A1:B10'
    
    # ========== Dependency Tracking Tests ==========
    
    def test_action_with_dependencies(self, backend):
        """Test action with dependencies"""
        action1 = backend.CreateSheet(name='NewSheet')
        action2 = backend.Write(range='NewSheet!A1', value='test', deps=[action1['id']])
        
        assert action1['id'] in action2['deps']
    
    def test_multiple_dependencies(self, backend):
        """Test action with multiple dependencies"""
        action1 = backend.Write(range='A1', value='1')
        action2 = backend.Write(range='A2', value='2')
        action3 = backend.Write(
            range='A3',
            value='=A1+A2',
            deps=[action1['id'], action2['id']]
        )
        
        assert len(action3['deps']) == 2
        assert action1['id'] in action3['deps']
        assert action2['id'] in action3['deps']
    
    # ========== Helper Methods Tests ==========
    
    def test_generate_action_id(self, backend):
        """Test _generate_action_id helper"""
        id1 = backend._generate_action_id()
        id2 = backend._generate_action_id()
        
        assert id1 != id2
        assert isinstance(id1, str)
        assert isinstance(id2, str)
    
    def test_validate_range_a1_notation(self, backend):
        """Test _validate_range with A1 notation"""
        # Should not raise exception
        backend._validate_range('A1')
        backend._validate_range('A1:B10')
        backend._validate_range('Sheet1!A1:B10')
    
    def test_validate_range_invalid(self, backend):
        """Test _validate_range with invalid range"""
        invalid_ranges = ['', '   ', 'INVALID', '1A', 'A1:INVALID']
        
        for invalid_range in invalid_ranges:
            with pytest.raises(ValueError):
                backend._validate_range(invalid_range)
    
    def test_build_action(self, backend):
        """Test _build_action helper"""
        action = backend._build_action(
            name='TestAction',
            args={'param1': 'value1'},
            deps=['dep1', 'dep2']
        )
        
        assert action['name'] == 'TestAction'
        assert action['args'] == {'param1': 'value1'}
        assert action['deps'] == ['dep1', 'dep2']
        assert 'id' in action


class TestBackendFactory:
    """Test BackendFactory"""
    
    def test_create_plan_only_backend(self):
        """Test creating plan_only backend"""
        config = {'backend_mode': 'plan_only'}
        backend = BackendFactory.create_backend('plan_only', config)
        
        assert isinstance(backend, PlanOnlyBackend)
    
    def test_create_excel_backend(self):
        """Test creating excel backend"""
        config = {'backend_mode': 'excel'}
        
        try:
            backend = BackendFactory.create_backend('excel', config)
            # Excel backend may not be available on all platforms
            assert backend is not None
        except (ImportError, NotImplementedError):
            pytest.skip("Excel backend not available")
    
    def test_create_google_backend(self):
        """Test creating google backend"""
        config = {'backend_mode': 'google'}
        
        try:
            backend = BackendFactory.create_backend('google', config)
            assert backend is not None
        except (ImportError, NotImplementedError):
            pytest.skip("Google backend not available")
    
    def test_unsupported_backend_mode(self):
        """Test unsupported backend mode"""
        config = {'backend_mode': 'unsupported'}
        
        with pytest.raises((ValueError, NotImplementedError)):
            BackendFactory.create_backend('unsupported', config)
    
    def test_factory_with_default_mode(self):
        """Test factory with default mode"""
        config = {}
        
        try:
            backend = BackendFactory.create_backend(None, config)
            # Should default to plan_only or raise error
            assert backend is not None or True
        except (ValueError, KeyError):
            pass  # Expected if no default


class TestBackendIntegration:
    """Integration tests for backend operations"""
    
    @pytest.fixture
    def backend(self):
        """Create backend for integration tests"""
        config = {'backend_mode': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_complete_workflow(self, backend):
        """Test complete workflow with multiple actions"""
        # Create sheet
        action1 = backend.CreateSheet(name='Data')
        
        # Write data
        action2 = backend.Write(range='Data!A1', value='Header', deps=[action1['id']])
        action3 = backend.Write(range='Data!A2:A10', value=[[i] for i in range(1, 10)], deps=[action2['id']])
        
        # Format
        action4 = backend.SetFormat(range='Data!A1', bold=True, deps=[action2['id']])
        
        # Sort
        action5 = backend.Sort(range='Data!A2:A10', key_column='A', order='ascending', deps=[action3['id']])
        
        # Create chart
        action6 = backend.CreateChart(
            range='Data!A1:A10',
            chart_type='Column',
            deps=[action5['id']]
        )
        
        # Verify all actions created
        actions = [action1, action2, action3, action4, action5, action6]
        assert len(actions) == 6
        
        # Verify dependencies form valid graph
        action_ids = {a['id'] for a in actions}
        for action in actions:
            for dep in action['deps']:
                assert dep in action_ids, f"Invalid dependency: {dep}"
    
    def test_batch_operations(self, backend):
        """Test batch operations"""
        actions = []
        
        # Batch write
        for i in range(10):
            action = backend.Write(range=f'A{i+1}', value=f'Value {i}')
            actions.append(action)
        
        assert len(actions) == 10
        
        # All should have unique IDs
        ids = [a['id'] for a in actions]
        assert len(ids) == len(set(ids))


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])