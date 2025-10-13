"""
Comprehensive tests for PlanOnlyBackend implementation
Tests all 50+ spreadsheet operations
Coverage Target: 99%
"""

import pytest
import sys
from pathlib import Path
from typing import Dict, List, Any

# Add parent dir to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.backends.plan_only_backend import PlanOnlyBackend
from agent.backends.base_backend import BaseBackend


@pytest.fixture
def backend():
    """Create PlanOnlyBackend instance for testing"""
    config = {'backend': 'plan_only', 'test_mode': True}
    return PlanOnlyBackend(config)


class TestPlanOnlyBackendInitialization:
    """Test backend initialization"""
    
    def test_initialization_with_config(self, backend):
        """Backend initializes with config"""
        assert backend.config['backend'] == 'plan_only'
        assert backend.config['test_mode'] is True
        assert isinstance(backend, BaseBackend)
    
    def test_has_session_id(self, backend):
        """Backend generates unique session_id"""
        assert hasattr(backend, 'session_id')
        assert isinstance(backend.session_id, str)
        assert len(backend.session_id) > 0
    
    def test_has_spreadsheet_context(self, backend):
        """Backend has spreadsheet_context dict"""
        assert hasattr(backend, 'spreadsheet_context')
        assert isinstance(backend.spreadsheet_context, dict)
    
    def test_has_actions_log(self, backend):
        """Backend has actions_log from parent class"""
        assert hasattr(backend, 'actions_log')
        assert isinstance(backend.actions_log, list)


class TestCoreOperations:
    """Test core spreadsheet operations"""
    
    def test_open_spreadsheet(self, backend):
        """open_spreadsheet logs action and returns planned response"""
        result = backend.open_spreadsheet('test_sheet_id', sheet_name='Sheet1', mode='read_write')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'open_spreadsheet'
        assert result['spreadsheet_id'] == 'test_sheet_id'
        assert 'context' in result
        
        # Check context was updated
        assert backend.spreadsheet_context['spreadsheet_id'] == 'test_sheet_id'
        assert backend.spreadsheet_context['mode'] == 'read_write'
    
    def test_open_spreadsheet_default_mode(self, backend):
        """open_spreadsheet uses default mode if not specified"""
        result = backend.open_spreadsheet('test_id')
        
        assert backend.spreadsheet_context['mode'] == 'read_write'
    
    def test_read_range(self, backend):
        """read_range logs action and returns empty list"""
        result = backend.read_range('A1:C10', value_render_option='UNFORMATTED_VALUE')
        
        assert isinstance(result, list)
        assert result == []  # Planning mode returns empty data
        
        # Check action was logged
        assert len(backend.actions_log) > 0
        last_action = backend.actions_log[-1]
        assert last_action['name'] == 'read_range'
    
    def test_write_range(self, backend):
        """write_range logs action and returns planned response"""
        values = [[1, 2, 3], [4, 5, 6]]
        result = backend.write_range('A1:C2', values)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'write_range'
        assert result['range'] == 'A1:C2'
        assert result['data_size'] == '2x3'
    
    def test_write_range_empty_values(self, backend):
        """write_range handles empty values"""
        result = backend.write_range('A1', [])
        
        assert result['status'] == 'planned'
        assert result['data_size'] == '0x0'
    
    def test_append_rows(self, backend):
        """append_rows logs action correctly"""
        values = [['Name', 'Age'], ['John', 30], ['Jane', 25]]
        result = backend.append_rows('Sheet1', values)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'append_rows'
        assert result['sheet_name'] == 'Sheet1'
        assert result['rows_to_add'] == 3


class TestSheetManagement:
    """Test sheet management operations"""
    
    def test_create_sheet(self, backend):
        """create_sheet returns planned response"""
        result = backend.create_sheet('NewSheet', index=0)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'create_sheet'
        assert result['sheet_name'] == 'NewSheet'
        assert 'properties' in result
    
    def test_create_sheet_default_grid_properties(self, backend):
        """create_sheet uses default grid properties"""
        result = backend.create_sheet('Sheet2')
        
        assert result['properties']['row_count'] == 1000
        assert result['properties']['column_count'] == 26
    
    def test_delete_sheet(self, backend):
        """delete_sheet marks as DESTRUCTIVE"""
        result = backend.delete_sheet('OldSheet')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'delete_sheet'
        assert 'DESTRUCTIVE' in result['warning']
    
    def test_remove_sheet(self, backend):
        """remove_sheet (alias) marks as DESTRUCTIVE"""
        result = backend.remove_sheet('OldSheet')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'RemoveSheet'
        assert 'DESTRUCTIVE' in result['warning']


class TestDataOperations:
    """Test data manipulation operations"""
    
    def test_copy_paste(self, backend):
        """copy_paste returns correct structure"""
        result = backend.copy_paste('A1:B5', 'D1')
        
        assert result['status'] == 'planned'
        assert result['source'] == 'A1:B5'
        assert result['destination'] == 'D1'
    
    def test_cut_paste(self, backend):
        """cut_paste returns correct structure"""
        result = backend.cut_paste('A1:B5', 'D1')
        
        assert result['status'] == 'planned'
        assert result['action'] == 'CutPaste'
    
    def test_set_hyperlink(self, backend):
        """set_hyperlink includes URL"""
        result = backend.set_hyperlink('A1', 'https://example.com')
        
        assert result['url'] == 'https://example.com'
        assert result['cell'] == 'A1'
    
    def test_remove_hyperlink(self, backend):
        """remove_hyperlink works"""
        result = backend.remove_hyperlink('A1')
        
        assert result['action'] == 'RemoveHyperlink'
        assert result['cell'] == 'A1'
    
    def test_auto_fill(self, backend):
        """auto_fill returns correct structure"""
        result = backend.auto_fill('A1', 'A10')
        
        assert result['from'] == 'A1'
        assert result['to'] == 'A10'
    
    def test_delete_range(self, backend):
        """delete_range marks as DESTRUCTIVE"""
        result = backend.delete_range('A1:B5', 'left')
        
        assert result['warning'] == 'DESTRUCTIVE'
        assert result['shift'] == 'left'
    
    def test_clear_range(self, backend):
        """clear_range returns correct structure"""
        result = backend.clear_range('A1:B5')
        
        assert result['action'] == 'Clear'
        assert result['range'] == 'A1:B5'
    
    def test_insert_row(self, backend):
        """insert_row works"""
        result = backend.insert_row('Sheet1', above_row=5)
        
        assert result['action'] == 'InsertRow'
        assert result['sheet'] == 'Sheet1'
    
    def test_insert_column(self, backend):
        """insert_column works"""
        result = backend.insert_column('Sheet1', before_column='C')
        
        assert result['action'] == 'InsertColumn'
        assert result['sheet'] == 'Sheet1'


class TestAnalysisAndFilter:
    """Test analysis and filter operations"""
    
    def test_sort_range(self, backend):
        """sort_range includes sort key and order"""
        result = backend.sort_range('A1:C10', 'A', 'desc')
        
        assert result['key'] == 'A'
        assert result['order'] == 'desc'
        assert result['range'] == 'A1:C10'
    
    def test_filter_range(self, backend):
        """filter_range includes field and criteria"""
        result = backend.filter_range('A1:C10', 0, '>5')
        
        assert result['field'] == 0
        assert result['range'] == 'A1:C10'
    
    def test_delete_filter(self, backend):
        """delete_filter works without parameters"""
        result = backend.delete_filter()
        
        assert result['action'] == 'DeleteFilter'
    
    def test_move_row(self, backend):
        """move_row includes from and to"""
        result = backend.move_row(5, 10)
        
        assert result['from'] == 5
        assert result['to'] == 10
    
    def test_move_column(self, backend):
        """move_column includes from and to"""
        result = backend.move_column(2, 5)
        
        assert result['from'] == 2
        assert result['to'] == 5
    
    def test_remove_duplicate(self, backend):
        """remove_duplicate includes key column"""
        result = backend.remove_duplicate('A1:C10', 0)
        
        assert result['key_column'] == 0
        assert result['range'] == 'A1:C10'


class TestFormatting:
    """Test formatting operations"""
    
    def test_set_format(self, backend):
        """set_format accepts format_spec dict"""
        format_spec = {'bold': True, 'color': '#FF0000'}
        result = backend.set_format('A1:B5', format_spec)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'set_format'
    
    def test_apply_conditional_formatting(self, backend):
        """apply_conditional_formatting accepts condition dict"""
        condition = {'rule': 'GREATER_THAN', 'value': 100}
        result = backend.apply_conditional_formatting('A1:A10', condition)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'apply_conditional_formatting'
    
    def test_delete_format(self, backend):
        """delete_format removes formatting"""
        result = backend.delete_format('A1:B5')
        
        assert result['action'] == 'DeleteFormat'
    
    def test_set_data_type(self, backend):
        """set_data_type includes type"""
        result = backend.set_data_type('A1:A10', 'currency')
        
        assert result['type'] == 'currency'
    
    def test_set_cell_merge(self, backend):
        """set_cell_merge includes merge type"""
        result = backend.set_cell_merge('A1:B2', 'merge')
        
        assert result['type'] == 'merge'
    
    def test_auto_fit(self, backend):
        """auto_fit works"""
        result = backend.auto_fit('A:A')
        
        assert result['action'] == 'AutoFit'
    
    def test_resize_row_column(self, backend):
        """resize_row_column accepts width and height"""
        result = backend.resize_row_column('A:A', width=150.0)
        
        assert result['action'] == 'ResizeRowColumn'
    
    def test_set_conditional_format(self, backend):
        """set_conditional_format accepts formula and format_spec"""
        format_spec = {'background': '#FF0000'}
        result = backend.set_conditional_format('A1:A10', '=A1>100', format_spec)
        
        assert result['action'] == 'SetConditionalFormat'
    
    def test_set_data_validation(self, backend):
        """set_data_validation includes validation type"""
        result = backend.set_data_validation('A1:A10', 'list', '=Sheet2!A1:A5')
        
        assert result['type'] == 'list'
    
    def test_set_cell_lock(self, backend):
        """set_cell_lock includes lock state"""
        result = backend.set_cell_lock('A1:B5', True)
        
        assert result['locked'] is True
    
    def test_freeze_panes(self, backend):
        """freeze_panes works"""
        result = backend.freeze_panes('B2')
        
        assert result['at'] == 'B2'
    
    def test_unfreeze_panes(self, backend):
        """unfreeze_panes works"""
        result = backend.unfreeze_panes('Sheet1')
        
        assert result['action'] == 'UnfreezePanes'


class TestChartOperations:
    """Test chart operations"""
    
    def test_create_chart(self, backend):
        """create_chart accepts chart_spec"""
        chart_spec = {'type': 'line', 'data_range': 'A1:B10'}
        result = backend.create_chart(chart_spec)
        
        assert result['status'] == 'planned'
        assert result['action'] == 'create_chart'
    
    def test_set_chart_trendline(self, backend):
        """set_chart_trendline accepts trendline types"""
        result = backend.set_chart_trendline('Chart1', ['linear'])
        
        assert result['chart'] == 'Chart1'
    
    def test_set_chart_title(self, backend):
        """set_chart_title includes title"""
        result = backend.set_chart_title('Chart1', 'Sales Report')
        
        assert result['title'] == 'Sales Report'
    
    def test_set_chart_has_axis(self, backend):
        """set_chart_has_axis toggles axis visibility"""
        result = backend.set_chart_has_axis('Chart1', 'x', True)
        
        assert result['chart'] == 'Chart1'
    
    def test_set_chart_axis(self, backend):
        """set_chart_axis configures axis"""
        result = backend.set_chart_axis('Chart1', 'y', min_value=0, max_value=100)
        
        assert result['axis'] == 'y'
    
    def test_set_chart_has_legend(self, backend):
        """set_chart_has_legend toggles legend"""
        result = backend.set_chart_has_legend('Chart1', True)
        
        assert result['chart'] == 'Chart1'
    
    def test_set_chart_legend(self, backend):
        """set_chart_legend configures legend"""
        result = backend.set_chart_legend('Chart1', position='bottom')
        
        assert result['chart'] == 'Chart1'
    
    def test_set_chart_type(self, backend):
        """set_chart_type changes chart type"""
        result = backend.set_chart_type('Chart1', 'bar')
        
        assert result['type'] == 'bar'
    
    def test_add_chart_error_bars(self, backend):
        """add_chart_error_bars works"""
        result = backend.add_chart_error_bars('Chart1')
        
        assert result['action'] == 'AddChartErrorBars'
    
    def test_remove_chart_error_bars(self, backend):
        """remove_chart_error_bars works"""
        result = backend.remove_chart_error_bars('Chart1')
        
        assert result['action'] == 'RemoveChartErrorBars'
    
    def test_add_data_labels(self, backend):
        """add_data_labels works"""
        result = backend.add_data_labels('Chart1')
        
        assert result['action'] == 'AddDataLabels'
    
    def test_remove_data_labels(self, backend):
        """remove_data_labels works"""
        result = backend.remove_data_labels('Chart1')
        
        assert result['action'] == 'RemoveDataLabels'
    
    def test_set_chart_marker(self, backend):
        """set_chart_marker works"""
        result = backend.set_chart_marker('Chart1', style='circle', size=10)
        
        assert result['action'] == 'SetChartMarker'


class TestPivotTable:
    """Test pivot table operations"""
    
    def test_create_pivot_table(self, backend):
        """create_pivot_table includes source and destination"""
        result = backend.create_pivot_table('A1:D10', 'PivotSheet')
        
        assert result['source'] == 'A1:D10'
        assert result['dest'] == 'PivotSheet'
    
    def test_create_chart_from_pivot_table(self, backend):
        """create_chart_from_pivot_table works"""
        result = backend.create_chart_from_pivot_table('PivotTable1')
        
        assert result['pivot'] == 'PivotTable1'


class TestHelperMethods:
    """Test helper and utility methods"""
    
    def test_get_planning_summary(self, backend):
        """get_planning_summary returns summary of actions"""
        # Perform some actions first
        backend.read_range('A1:B5')
        backend.write_range('C1:D5', [[1, 2]])
        backend.create_sheet('NewSheet')
        
        summary = backend.get_planning_summary()
        
        assert 'session_id' in summary
        assert 'total_actions' in summary
        assert summary['total_actions'] >= 3
        assert 'actions_summary' in summary
        assert isinstance(summary['actions_summary'], list)
        assert 'destructive_actions' in summary
        assert 'requires_confirmation' in summary
    
    def test_get_planning_summary_empty(self, backend):
        """get_planning_summary works with no actions"""
        backend.actions_log = []  # Clear any existing logs
        summary = backend.get_planning_summary()
        
        assert summary['total_actions'] == 0