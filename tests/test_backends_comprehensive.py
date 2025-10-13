"""
Comprehensive tests for Backend implementations - 99% Coverage Target
Tests all 44 methods with snake_case naming convention
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import re

# Add parent dir to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.backends.base_backend import BaseBackend
from agent.backends.plan_only_backend import PlanOnlyBackend
from agent.backends.backend_factory import BackendFactory


class TestBaseBackendInterface:
    """Test BaseBackend abstract interface - 100% coverage"""
    
    def test_cannot_instantiate_base_backend(self):
        """Test that BaseBackend cannot be instantiated directly"""
        with pytest.raises(TypeError, match="Can't instantiate abstract class"):
            BaseBackend({})
    
    def test_base_backend_has_all_44_methods(self):
        """Test BaseBackend defines all 44 required snake_case methods"""
        required_methods = [
            # Data Operations (12)
            'write_range', 'read_range', 'copy_paste', 'cut_paste', 'auto_fill', 'delete_range',
            'get_value', 'get_row_count', 'get_column_count', 'get_used_range', 'clear_range', 'fill_down',
            # Sheet Management (6)
            'create_sheet', 'delete_sheet', 'rename_sheet', 'switch_sheet', 'get_sheet_names', 'copy_sheet',
            # Formatting (10)
            'set_format', 'set_data_type', 'merge_cells', 'unmerge_cells', 'freeze_panes', 'unfreeze_panes',
            'set_border', 'set_column_width', 'set_row_height', 'auto_fit_columns',
            # Analysis (8)
            'sort_range', 'filter_range', 'remove_duplicate', 'find', 'replace',
            'find_all', 'replace_all', 'count_if',
            # Charts (4)
            'create_chart', 'set_chart_type', 'add_trendline', 'delete_chart',
            # PivotTables (4)
            'create_pivot_table', 'add_pivot_field', 'set_pivot_filter', 'delete_pivot_table'
        ]
        
        for method in required_methods:
            assert hasattr(BaseBackend, method), f"BaseBackend missing method: {method}"
    
    def test_base_backend_has_helper_methods(self):
        """Test BaseBackend has required helper methods"""
        assert hasattr(BaseBackend, 'open_spreadsheet')
        assert hasattr(BaseBackend, 'close_spreadsheet')
        assert hasattr(BaseBackend, 'log_action')


class TestPlanOnlyBackendDataOperations:
    """Test PlanOnlyBackend Data Operations (12 methods)"""
    
    @pytest.fixture
    def backend(self):
        """Create PlanOnlyBackend instance"""
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_initialization(self, backend):
        """Test backend initialization"""
        assert isinstance(backend, BaseBackend)
        assert isinstance(backend, PlanOnlyBackend)
        assert hasattr(backend, 'session_id')
        assert hasattr(backend, 'spreadsheet_context')
    
    def test_write_range_simple(self, backend):
        """Test write_range with simple value"""
        result = backend.write_range('A1', [['Hello']])
        
        assert result['status'] == 'planned'
        assert result['action'] == 'write_range'
    
    def test_write_range_complex(self, backend):
        """Test write_range with complex 2D array"""
        values = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        result = backend.write_range('A1:C3', values)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'write_range'
    
    def test_write_range_with_options(self, backend):
        """Test write_range with value_input_option"""
        result = backend.write_range('A1', [['=SUM(B1:B10)']], value_input_option='USER_ENTERED')
        
        assert result['status'] == 'planned'
    
    def test_read_range(self, backend):
        """Test read_range returns empty list in plan mode"""
        result = backend.read_range('A1:C10')
        
        assert isinstance(result, list)
        assert len(result) == 0  # Planning mode returns empty
    
    def test_read_range_with_options(self, backend):
        """Test read_range with render options"""
        result = backend.read_range(
            'Sheet1!A1:B5',
            value_render_option='FORMATTED_VALUE',
            date_time_render_option='SERIAL_NUMBER'
        )
        
        assert isinstance(result, list)
    
    def test_copy_paste(self, backend):
        """Test copy_paste operation"""
        result = backend.copy_paste('A1:B5', 'D1')
        
        assert 'status' in result or isinstance(result, dict)
    
    def test_cut_paste(self, backend):
        """Test cut_paste operation"""
        result = backend.cut_paste('A1:B5', 'D1')
        
        assert isinstance(result, dict)
    
    def test_auto_fill(self, backend):
        """Test auto_fill operation"""
        result = backend.auto_fill('A1', 'A10', direction='down')
        
        assert isinstance(result, dict)
    
    def test_delete_range(self, backend):
        """Test delete_range operation"""
        result = backend.delete_range('A1:B10', shift='up')
        
        assert isinstance(result, dict)
    
    def test_get_value(self, backend):
        """Test get_value for single cell"""
        result = backend.get_value('A1')
        
        # Plan mode returns None or empty
        assert result is None or result == ''
    
    def test_get_row_count(self, backend):
        """Test get_row_count"""
        result = backend.get_row_count('Sheet1')
        
        assert isinstance(result, int)
    
    def test_get_column_count(self, backend):
        """Test get_column_count"""
        result = backend.get_column_count('Sheet1')
        
        assert isinstance(result, int)
    
    def test_get_used_range(self, backend):
        """Test get_used_range"""
        result = backend.get_used_range('Sheet1')
        
        assert isinstance(result, (str, dict))
    
    def test_clear_range(self, backend):
        """Test clear_range"""
        result = backend.clear_range('A1:C10')
        
        assert isinstance(result, dict)
    
    def test_fill_down(self, backend):
        """Test fill_down formula"""
        result = backend.fill_down('A1', 'A10')
        
        assert isinstance(result, dict)


class TestPlanOnlyBackendSheetManagement:
    """Test Sheet Management operations (6 methods)"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_create_sheet(self, backend):
        """Test create_sheet"""
        result = backend.create_sheet('NewSheet')
        
        assert isinstance(result, dict)
        assert result['status'] == 'planned'
    
    def test_create_sheet_with_index(self, backend):
        """Test create_sheet with specific index"""
        result = backend.create_sheet('NewSheet', index=2)
        
        assert result['status'] == 'planned'
    
    def test_delete_sheet(self, backend):
        """Test delete_sheet"""
        result = backend.delete_sheet('OldSheet')
        
        assert isinstance(result, dict)
    
    def test_rename_sheet(self, backend):
        """Test rename_sheet"""
        result = backend.rename_sheet('Sheet1', 'DataSheet')
        
        assert isinstance(result, dict)
    
    def test_switch_sheet(self, backend):
        """Test switch_sheet"""
        result = backend.switch_sheet('Sheet2')
        
        assert isinstance(result, dict)
    
    def test_get_sheet_names(self, backend):
        """Test get_sheet_names"""
        result = backend.get_sheet_names()
        
        assert isinstance(result, list)
    
    def test_copy_sheet(self, backend):
        """Test copy_sheet"""
        result = backend.copy_sheet('Sheet1', 'Sheet1_Copy')
        
        assert isinstance(result, dict)


class TestPlanOnlyBackendFormatting:
    """Test Formatting operations (10 methods)"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_set_format_bold(self, backend):
        """Test set_format for bold"""
        result = backend.set_format('A1', bold=True)
        
        assert isinstance(result, dict)
    
    def test_set_format_multiple(self, backend):
        """Test set_format with multiple properties"""
        result = backend.set_format(
            'A1:B10',
            bold=True,
            italic=True,
            font_size=12,
            font_color='#FF0000',
            background_color='#FFFF00'
        )
        
        assert isinstance(result, dict)
    
    def test_set_data_type(self, backend):
        """Test set_data_type"""
        result = backend.set_data_type('A1:A10', 'NUMBER')
        
        assert isinstance(result, dict)
    
    def test_merge_cells(self, backend):
        """Test merge_cells"""
        result = backend.merge_cells('A1:B2')
        
        assert isinstance(result, dict)
    
    def test_unmerge_cells(self, backend):
        """Test unmerge_cells"""
        result = backend.unmerge_cells('A1:B2')
        
        assert isinstance(result, dict)
    
    def test_freeze_panes(self, backend):
        """Test freeze_panes"""
        result = backend.freeze_panes(rows=1, columns=1)
        
        assert isinstance(result, dict)
    
    def test_unfreeze_panes(self, backend):
        """Test unfreeze_panes"""
        result = backend.unfreeze_panes()
        
        assert isinstance(result, dict)
    
    def test_set_border(self, backend):
        """Test set_border"""
        result = backend.set_border('A1:C10', style='solid', color='#000000')
        
        assert isinstance(result, dict)
    
    def test_set_column_width(self, backend):
        """Test set_column_width"""
        result = backend.set_column_width('A', 150)
        
        assert isinstance(result, dict)
    
    def test_set_row_height(self, backend):
        """Test set_row_height"""
        result = backend.set_row_height(1, 30)
        
        assert isinstance(result, dict)
    
    def test_auto_fit_columns(self, backend):
        """Test auto_fit_columns"""
        result = backend.auto_fit_columns('A:C')
        
        assert isinstance(result, dict)


class TestPlanOnlyBackendAnalysis:
    """Test Analysis operations (8 methods)"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_sort_range_ascending(self, backend):
        """Test sort_range ascending"""
        result = backend.sort_range('A1:C10', column=1, ascending=True)
        
        assert isinstance(result, dict)
    
    def test_sort_range_descending(self, backend):
        """Test sort_range descending"""
        result = backend.sort_range('A1:C10', column=2, ascending=False)
        
        assert isinstance(result, dict)
    
    def test_filter_range(self, backend):
        """Test filter_range"""
        result = backend.filter_range('A1:C10', column=1, criteria='>10')
        
        assert isinstance(result, dict)
    
    def test_remove_duplicate(self, backend):
        """Test remove_duplicate"""
        result = backend.remove_duplicate('A1:B20', columns=[1, 2])
        
        assert isinstance(result, dict)
    
    def test_find(self, backend):
        """Test find"""
        result = backend.find('test', 'A1:Z100')
        
        assert isinstance(result, (str, dict, type(None)))
    
    def test_replace(self, backend):
        """Test replace"""
        result = backend.replace('old', 'new', 'A1:Z100')
        
        assert isinstance(result, dict)
    
    def test_find_all(self, backend):
        """Test find_all"""
        result = backend.find_all('test', 'A1:Z100')
        
        assert isinstance(result, list)
    
    def test_replace_all(self, backend):
        """Test replace_all"""
        result = backend.replace_all('old', 'new', 'A1:Z100')
        
        assert isinstance(result, dict)
    
    def test_count_if(self, backend):
        """Test count_if"""
        result = backend.count_if('A1:A100', '>10')
        
        assert isinstance(result, int)


class TestPlanOnlyBackendCharts:
    """Test Chart operations (4 methods)"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_create_chart_column(self, backend):
        """Test create_chart with column type"""
        result = backend.create_chart(
            chart_type='COLUMN',
            data_range='A1:B10',
            title='Sales Chart'
        )
        
        assert isinstance(result, dict)
    
    def test_create_chart_line(self, backend):
        """Test create_chart with line type"""
        result = backend.create_chart(
            chart_type='LINE',
            data_range='A1:C20',
            title='Trend Analysis'
        )
        
        assert isinstance(result, dict)
    
    def test_create_chart_pie(self, backend):
        """Test create_chart with pie type"""
        result = backend.create_chart(
            chart_type='PIE',
            data_range='A1:B5',
            title='Distribution'
        )
        
        assert isinstance(result, dict)
    
    def test_set_chart_type(self, backend):
        """Test set_chart_type"""
        result = backend.set_chart_type('chart_123', 'BAR')
        
        assert isinstance(result, dict)
    
    def test_add_trendline(self, backend):
        """Test add_trendline"""
        result = backend.add_trendline('chart_123', trendline_type='LINEAR')
        
        assert isinstance(result, dict)
    
    def test_delete_chart(self, backend):
        """Test delete_chart"""
        result = backend.delete_chart('chart_123')
        
        assert isinstance(result, dict)


class TestPlanOnlyBackendPivotTables:
    """Test PivotTable operations (4 methods)"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_create_pivot_table(self, backend):
        """Test create_pivot_table"""
        result = backend.create_pivot_table(
            source_range='A1:D100',
            target_location='F1'
        )
        
        assert isinstance(result, dict)
    
    def test_add_pivot_field(self, backend):
        """Test add_pivot_field"""
        result = backend.add_pivot_field(
            'pivot_1',
            field='Category',
            area='ROW'
        )
        
        assert isinstance(result, dict)
    
    def test_set_pivot_filter(self, backend):
        """Test set_pivot_filter"""
        result = backend.set_pivot_filter(
            'pivot_1',
            field='Region',
            values=['North', 'South']
        )
        
        assert isinstance(result, dict)
    
    def test_delete_pivot_table(self, backend):
        """Test delete_pivot_table"""
        result = backend.delete_pivot_table('pivot_1')
        
        assert isinstance(result, dict)


class TestPlanOnlyBackendHelpers:
    """Test helper methods and utilities"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_open_spreadsheet(self, backend):
        """Test open_spreadsheet"""
        result = backend.open_spreadsheet('1abc123xyz')
        
        assert result['status'] == 'planned'
        assert result['spreadsheet_id'] == '1abc123xyz'
    
    def test_open_spreadsheet_with_sheet_name(self, backend):
        """Test open_spreadsheet with specific sheet"""
        result = backend.open_spreadsheet('1abc123', sheet_name='DataSheet')
        
        assert result['status'] == 'planned'
    
    def test_close_spreadsheet(self, backend):
        """Test close_spreadsheet"""
        backend.open_spreadsheet('1abc123')
        result = backend.close_spreadsheet()
        
        assert isinstance(result, dict)
    
    def test_log_action(self, backend):
        """Test log_action helper"""
        backend.log_action('test_action', {'param1': 'value1'})
        
        # Should not raise error
        assert True


class TestBackendFactory:
    """Test BackendFactory - 100% coverage"""
    
    def test_create_plan_only_backend(self):
        """Test creating plan_only backend"""
        config = {'backend': 'plan_only'}
        backend = BackendFactory.create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)
    
    def test_create_backend_default(self):
        """Test default backend creation"""
        config = {}
        backend = BackendFactory.create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)
    
    def test_create_excel_backend_not_available(self):
        """Test Excel backend when not available"""
        config = {'backend': 'excel'}
        
        with pytest.raises(ImportError, match="Excel backend not available"):
            BackendFactory.create_backend(config)
    
    def test_create_google_backend_fallback(self):
        """Test Google backend falls back to plan_only"""
        config = {'backend': 'google'}
        backend = BackendFactory.create_backend(config)
        
        # Should fallback to plan_only
        assert isinstance(backend, PlanOnlyBackend)
    
    def test_unsupported_backend_type(self):
        """Test unsupported backend type"""
        config = {'backend': 'invalid_backend'}
        
        with pytest.raises(ValueError, match="tidak didukung"):
            BackendFactory.create_backend(config)
    
    def test_get_available_backends(self):
        """Test get_available_backends"""
        backends = BackendFactory.get_available_backends()
        
        assert 'plan_only' in backends
        assert 'excel' in backends
        assert 'google' in backends
        assert isinstance(backends, dict)
    
    def test_validate_backend_config_valid(self):
        """Test validate_backend_config with valid config"""
        config = {'backend': 'plan_only'}
        is_valid, error = BackendFactory.validate_backend_config(config)
        
        assert is_valid is True
        assert error is None
    
    def test_validate_backend_config_invalid(self):
        """Test validate_backend_config with invalid backend"""
        config = {'backend': 'invalid'}
        is_valid, error = BackendFactory.validate_backend_config(config)
        
        assert is_valid is False
        assert error is not None
    
    @patch('platform.system', return_value='Linux')
    def test_validate_excel_on_non_windows(self, mock_platform):
        """Test Excel backend validation on non-Windows"""
        config = {'backend': 'excel'}
        is_valid, error = BackendFactory.validate_backend_config(config)
        
        assert is_valid is False
        assert 'Windows' in error
    
    def test_convenience_function(self):
        """Test convenience create_backend function"""
        from agent.backends.backend_factory import create_backend
        
        config = {'backend': 'plan_only'}
        backend = create_backend(config)
        
        assert isinstance(backend, PlanOnlyBackend)


class TestBackendEdgeCases:
    """Test edge cases and error handling"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_write_range_empty_values(self, backend):
        """Test write_range with empty values"""
        result = backend.write_range('A1', [[]])
        
        assert isinstance(result, dict)
    
    def test_write_range_large_dataset(self, backend):
        """Test write_range with large dataset"""
        large_data = [[i*j for j in range(100)] for i in range(100)]
        result = backend.write_range('A1:CV100', large_data)
        
        assert isinstance(result, dict)
    
    def test_read_range_invalid_notation(self, backend):
        """Test read_range with various notations"""
        # Should handle gracefully
        result = backend.read_range('Sheet1!A1:Z100')
        assert isinstance(result, list)
    
    def test_operations_before_open_spreadsheet(self, backend):
        """Test operations can run without opening spreadsheet (plan mode)"""
        result = backend.write_range('A1', [['Test']])
        
        assert isinstance(result, dict)
    
    def test_multiple_operations_sequence(self, backend):
        """Test sequence of operations"""
        backend.open_spreadsheet('1abc')
        backend.create_sheet('DataSheet')
        backend.write_range('A1', [['Header']])
        backend.set_format('A1', bold=True)
        result = backend.close_spreadsheet()
        
        assert isinstance(result, dict)
    
    def test_case_insensitive_backend_type(self):
        """Test backend type is case insensitive"""
        configs = [
            {'backend': 'PLAN_ONLY'},
            {'backend': 'Plan_Only'},
            {'backend': 'plan_ONLY'}
        ]
        
        for config in configs:
            backend = BackendFactory.create_backend(config)
            assert isinstance(backend, PlanOnlyBackend)


class TestBackendIntegration:
    """Integration tests for complete workflows"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_complete_data_entry_workflow(self, backend):
        """Test complete data entry workflow"""
        # Open spreadsheet
        backend.open_spreadsheet('1abc123')
        
        # Create sheet
        backend.create_sheet('SalesData')
        backend.switch_sheet('SalesData')
        
        # Write headers
        backend.write_range('A1:C1', [['Date', 'Product', 'Sales']])
        
        # Format headers
        backend.set_format('A1:C1', bold=True, background_color='#E0E0E0')
        
        # Write data
        data = [
            ['2024-01-01', 'Product A', 100],
            ['2024-01-02', 'Product B', 150],
            ['2024-01-03', 'Product C', 120]
        ]
        backend.write_range('A2:C4', data)
        
        # Sort by sales
        backend.sort_range('A1:C4', column=3, ascending=False)
        
        # Create chart
        backend.create_chart('COLUMN', 'A1:C4', 'Sales Chart')
        
        # Success if no exceptions
        assert True
    
    def test_complete_analysis_workflow(self, backend):
        """Test complete analysis workflow"""
        backend.open_spreadsheet('1xyz789')
        
        # Read data
        backend.read_range('A1:D100')
        
        # Filter
        backend.filter_range('A1:D100', column=2, criteria='>1000')
        
        # Remove duplicates
        backend.remove_duplicate('A1:D100', columns=[1])
        
        # Count
        count = backend.count_if('D1:D100', '>500')
        
        # Create pivot
        backend.create_pivot_table('A1:D100', 'F1')
        backend.add_pivot_field('pivot_1', 'Category', 'ROW')
        
        assert isinstance(count, int)
    
    def test_complete_formatting_workflow(self, backend):
        """Test complete formatting workflow"""
        backend.open_spreadsheet('1format')
        
        # Merge title
        backend.merge_cells('A1:E1')
        backend.write_range('A1', [['Monthly Report']])
        backend.set_format('A1', bold=True, font_size=16)
        
        # Freeze panes
        backend.freeze_panes(rows=1, columns=0)
        
        # Set column widths
        backend.set_column_width('A', 100)
        backend.set_column_width('B', 150)
        
        # Set borders
        backend.set_border('A1:E10', style='solid')
        
        assert True
    
    def test_batch_operations(self, backend):
        """Test batch operations"""
        backend.open_spreadsheet('1batch')
        
        # Batch write
        for i in range(10):
            backend.write_range(f'A{i+1}', [[f'Value {i}']])
        
        # Batch format
        for col in ['A', 'B', 'C', 'D', 'E']:
            backend.set_column_width(col, 100)
        
        # Batch create sheets
        for name in ['Jan', 'Feb', 'Mar', 'Apr']:
            backend.create_sheet(name)
        
        assert True
    
    def test_error_recovery(self, backend):
        """Test operations continue after simulated errors"""
        try:
            backend.open_spreadsheet('1abc')
            backend.write_range('A1', [['Test']])
            # Even with errors in plan mode, operations should not fail
            backend.delete_sheet('NonExistentSheet')
            backend.write_range('B1', [['Continue']])
        except Exception as e:
            pytest.fail(f"Should not raise exception in plan mode: {e}")
        
        assert True


# Performance and stress tests
class TestBackendPerformance:
    """Performance and stress tests"""
    
    @pytest.fixture
    def backend(self):
        config = {'backend': 'plan_only'}
        return PlanOnlyBackend(config)
    
    def test_many_operations(self, backend):
        """Test handling many operations"""
        backend.open_spreadsheet('1perf')
        
        for i in range(100):
            backend.write_range(f'A{i+1}', [[f'Row {i}']])
        
        assert True
    
    def test_large_range_operations(self, backend):
        """Test operations on large ranges"""
        backend.read_range('A1:ZZ10000')
        backend.clear_range('A1:ZZ10000')
        backend.sort_range('A1:ZZ10000', column=1, ascending=True)
        
        assert True


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=agent.backends', '--cov-report=term-missing'])