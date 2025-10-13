"""
PlanOnlyBackend - Backend yang hanya menghasilkan rencana YAML tanpa eksekusi
Digunakan untuk Google Sheets Add-on dengan Apps Script executor
"""

from typing import Dict, List, Any, Optional
from .base_backend import BaseBackend
import uuid
from datetime import datetime


class PlanOnlyBackend(BaseBackend):
    """
    Backend yang hanya merencanakan actions tanpa mengeksekusi.
    Cocok untuk Pola B (Apps Script executor) pada Google Sheets Add-on.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inisialisasi PlanOnlyBackend
        
        Args:
            config: Konfigurasi backend
        """
        super().__init__(config)
        self.session_id = str(uuid.uuid4())
        self.spreadsheet_context = {}
    
    def open_spreadsheet(self, spreadsheet_id: str, **kwargs) -> Dict[str, Any]:
        """
        Plan: Buka spreadsheet (tidak eksekusi, hanya log)
        
        Args:
            spreadsheet_id: ID Google Sheets atau path Excel
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'spreadsheet_id': spreadsheet_id,
            'sheet_name': kwargs.get('sheet_name'),
            'mode': kwargs.get('mode', 'read_write')
        }
        
        self.log_action('open_spreadsheet', action_args)
        
        # Simulasi context untuk planning
        self.spreadsheet_context = {
            'spreadsheet_id': spreadsheet_id,
            'opened_at': datetime.now().isoformat(),
            'mode': action_args['mode']
        }
        
        return {
            'status': 'planned',
            'action': 'open_spreadsheet',
            'spreadsheet_id': spreadsheet_id,
            'context': self.spreadsheet_context
        }
    
    def read_range(self, range_notation: str, **kwargs) -> List[List[Any]]:
        """
        Plan: Baca data dari range
        
        Args:
            range_notation: Notasi range (A1:C10)
            **kwargs: Parameter tambahan
            
        Returns:
            List kosong (planning mode)
        """
        action_args = {
            'range_notation': range_notation,
            'value_render_option': kwargs.get('value_render_option', 'FORMATTED_VALUE'),
            'date_time_render_option': kwargs.get('date_time_render_option', 'SERIAL_NUMBER')
        }
        
        self.log_action('read_range', action_args)
        
        # Return empty data untuk planning
        return []
    
    def write_range(self, range_notation: str, values: List[List[Any]], **kwargs) -> Dict[str, Any]:
        """
        Plan: Tulis data ke range
        
        Args:
            range_notation: Range target
            values: Data untuk ditulis
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'range_notation': range_notation,
            'values': values,
            'value_input_option': kwargs.get('value_input_option', 'USER_ENTERED'),
            'rows_count': len(values),
            'cols_count': len(values[0]) if values else 0
        }
        
        self.log_action('write_range', action_args)
        
        return {
            'status': 'planned',
            'action': 'write_range',
            'range': range_notation,
            'data_size': f"{action_args['rows_count']}x{action_args['cols_count']}"
        }
    
    def append_rows(self, sheet_name: str, values: List[List[Any]], **kwargs) -> Dict[str, Any]:
        """
        Plan: Tambah baris di akhir sheet
        
        Args:
            sheet_name: Nama sheet
            values: Data baris baru
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'sheet_name': sheet_name,
            'values': values,
            'value_input_option': kwargs.get('value_input_option', 'USER_ENTERED'),
            'insert_data_option': kwargs.get('insert_data_option', 'INSERT_ROWS'),
            'rows_count': len(values)
        }
        
        self.log_action('append_rows', action_args)
        
        return {
            'status': 'planned',
            'action': 'append_rows',
            'sheet_name': sheet_name,
            'rows_to_add': len(values)
        }
    
    def create_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """
        Plan: Buat sheet baru
        
        Args:
            sheet_name: Nama sheet baru
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'sheet_name': sheet_name,
            'index': kwargs.get('index'),
            'grid_properties': kwargs.get('grid_properties', {
                'row_count': 1000,
                'column_count': 26
            })
        }
        
        self.log_action('create_sheet', action_args)
        
        return {
            'status': 'planned',
            'action': 'create_sheet',
            'sheet_name': sheet_name,
            'properties': action_args['grid_properties']
        }
    
    def delete_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """
        Plan: Hapus sheet (DESTRUCTIVE)
        
        Args:
            sheet_name: Nama sheet yang akan dihapus
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'sheet_name': sheet_name,
            'confirm_deletion': kwargs.get('confirm_deletion', False)
        }
        
        self.log_action('delete_sheet', action_args)
        
        return {
            'status': 'planned',
            'action': 'delete_sheet',
            'sheet_name': sheet_name,
            'warning': 'DESTRUCTIVE_OPERATION - Requires confirmation'
        }
    
    def set_format(self, range_notation: str, format_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Plan: Atur format sel/range
        
        Args:
            range_notation: Range target
            format_spec: Spesifikasi format
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'range_notation': range_notation,
            'format_spec': format_spec,
            'include_default': kwargs.get('include_default', False)
        }
        
        self.log_action('set_format', action_args)
        
        return {
            'status': 'planned',
            'action': 'set_format',
            'range': range_notation,
            'format_types': list(format_spec.keys())
        }
    
    def apply_conditional_formatting(self, range_notation: str, condition: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Plan: Terapkan conditional formatting
        
        Args:
            range_notation: Range target
            condition: Kondisi dan format
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'range_notation': range_notation,
            'condition': condition,
            'priority': kwargs.get('priority', 0)
        }
        
        self.log_action('apply_conditional_formatting', action_args)
        
        return {
            'status': 'planned',
            'action': 'apply_conditional_formatting',
            'range': range_notation,
            'condition_type': condition.get('type', 'unknown')
        }
    
    def create_chart(self, chart_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Plan: Buat chart/grafik
        
        Args:
            chart_spec: Spesifikasi chart
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info rencana
        """
        action_args = {
            'chart_spec': chart_spec,
            'position': kwargs.get('position', {}),
            'chart_id': kwargs.get('chart_id', f"chart_{len(self.actions_log) + 1}")
        }
        
        self.log_action('create_chart', action_args)
        
        return {
            'status': 'planned',
            'action': 'create_chart',
            'chart_type': chart_spec.get('type', 'unknown'),
            'data_range': chart_spec.get('data_range'),
            'chart_id': action_args['chart_id']
        }
    
    def get_planning_summary(self) -> Dict[str, Any]:
        """
        Dapatkan ringkasan planning session
        
        Returns:
            Dict dengan ringkasan actions yang direncanakan
        """
        destructive_count = len([a for a in self.actions_log 
                               if a['name'] in ['delete_sheet', 'write_range']])
        
        return {
            'session_id': self.session_id,
            'total_actions': len(self.actions_log),
            'destructive_actions': destructive_count,
            'requires_confirmation': destructive_count > 0,
            'spreadsheet_context': self.spreadsheet_context,
            'actions_summary': [
                {
                    'id': action['id'],
                    'name': action['name'],
                    'args_summary': self._summarize_args(action['args'])
                }
                for action in self.actions_log
            ]
        }
    
    def _summarize_args(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Buat ringkasan arguments untuk display
        
        Args:
            args: Arguments lengkap
            
        Returns:
            Dict dengan ringkasan arguments
        """
        summary = {}
        
        # Key arguments yang penting untuk ditampilkan
        important_keys = [
            'range_notation', 'sheet_name', 'spreadsheet_id',
            'rows_count', 'cols_count', 'chart_type', 'condition_type'
        ]
        
        for key in important_keys:
            if key in args:
                summary[key] = args[key]
        
        # Tambahkan info ukuran data jika ada values
        if 'values' in args and args['values']:
            summary['data_preview'] = f"{len(args['values'])} rows"
        
        return summary
    
    # ========== DATA OPERATIONS ==========
    
    def copy_paste(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Plan: Copy range"""
        self.log_action('CopyPaste', {'source': source, 'destination': destination})
        return {'status': 'planned', 'action': 'CopyPaste', 'source': source, 'destination': destination}
    
    def cut_paste(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Plan: Cut and paste range"""
        self.log_action('CutPaste', {'source': source, 'destination': destination})
        return {'status': 'planned', 'action': 'CutPaste', 'source': source, 'destination': destination}
    
    def set_hyperlink(self, source: str, url: str, **kwargs) -> Dict[str, Any]:
        """Plan: Set hyperlink"""
        self.log_action('SetHyperlink', {'source': source, 'url': url})
        return {'status': 'planned', 'action': 'SetHyperlink', 'cell': source, 'url': url}
    
    def remove_hyperlink(self, source: str, **kwargs) -> Dict[str, Any]:
        """Plan: Remove hyperlink"""
        self.log_action('RemoveHyperlink', {'source': source})
        return {'status': 'planned', 'action': 'RemoveHyperlink', 'cell': source}
    
    def auto_fill(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Plan: Auto fill"""
        self.log_action('AutoFill', {'source': source, 'destination': destination})
        return {'status': 'planned', 'action': 'AutoFill', 'from': source, 'to': destination}
    
    def delete_range(self, source: str, shift: str, **kwargs) -> Dict[str, Any]:
        """Plan: Delete range"""
        self.log_action('Delete', {'source': source, 'shift': shift})
        return {'status': 'planned', 'action': 'Delete', 'range': source, 'shift': shift, 'warning': 'DESTRUCTIVE'}
    
    def clear_range(self, source: str, **kwargs) -> Dict[str, Any]:
        """Plan: Clear range"""
        self.log_action('Clear', {'source': source})
        return {'status': 'planned', 'action': 'Clear', 'range': source}
    
    def insert_row(self, sheet_name: str, above_row: int = None, below_row: int = None, **kwargs) -> Dict[str, Any]:
        """Plan: Insert row"""
        self.log_action('InsertRow', {'sheetName': sheet_name, 'aboveRow': above_row, 'belowRow': below_row})
        return {'status': 'planned', 'action': 'InsertRow', 'sheet': sheet_name}
    
    def insert_column(self, sheet_name: str, before_column: str = None, after_column: str = None, **kwargs) -> Dict[str, Any]:
        """Plan: Insert column"""
        self.log_action('InsertColumn', {'sheetName': sheet_name, 'beforeColumn': before_column, 'afterColumn': after_column})
        return {'status': 'planned', 'action': 'InsertColumn', 'sheet': sheet_name}
    
    # ========== ANALYSIS & FILTER ==========
    
    def sort_range(self, source: str, key: str, order: str = 'asc', **kwargs) -> Dict[str, Any]:
        """Plan: Sort range"""
        self.log_action('Sort', {'source': source, 'key1': key, 'order': order})
        return {'status': 'planned', 'action': 'Sort', 'range': source, 'key': key, 'order': order}
    
    def filter_range(self, source: str, field_index: int, criteria: str, **kwargs) -> Dict[str, Any]:
        """Plan: Filter range"""
        self.log_action('Filter', {'source': source, 'fieldIndex': field_index, 'criteria': criteria})
        return {'status': 'planned', 'action': 'Filter', 'range': source, 'field': field_index}
    
    def delete_filter(self, **kwargs) -> Dict[str, Any]:
        """Plan: Delete filter"""
        self.log_action('DeleteFilter', {})
        return {'status': 'planned', 'action': 'DeleteFilter'}
    
    def move_row(self, source: int, destination: int, **kwargs) -> Dict[str, Any]:
        """Plan: Move row"""
        self.log_action('MoveRow', {'source': source, 'destination': destination})
        return {'status': 'planned', 'action': 'MoveRow', 'from': source, 'to': destination}
    
    def move_column(self, source: int, destination: int, **kwargs) -> Dict[str, Any]:
        """Plan: Move column"""
        self.log_action('MoveColumn', {'source': source, 'destination': destination})
        return {'status': 'planned', 'action': 'MoveColumn', 'from': source, 'to': destination}
    
    def remove_duplicate(self, source: str, key: int, **kwargs) -> Dict[str, Any]:
        """Plan: Remove duplicates"""
        self.log_action('RemoveDuplicate', {'source': source, 'key': key})
        return {'status': 'planned', 'action': 'RemoveDuplicate', 'range': source, 'key_column': key}
    
    # ========== FORMATTING ==========
    
    def delete_format(self, source: str, **kwargs) -> Dict[str, Any]:
        """Plan: Delete formatting"""
        self.log_action('DeleteFormat', {'source': source})
        return {'status': 'planned', 'action': 'DeleteFormat', 'range': source}
    
    def set_data_type(self, source: str, data_type: str, **kwargs) -> Dict[str, Any]:
        """Plan: Set data type"""
        self.log_action('SetDataType', {'source': source, 'dataType': data_type})
        return {'status': 'planned', 'action': 'SetDataType', 'range': source, 'type': data_type}
    
    def set_cell_merge(self, source: str, merge_type: str = 'merge', **kwargs) -> Dict[str, Any]:
        """Plan: Merge cells"""
        self.log_action('SetCellMerge', {'source': source, 'mergeType': merge_type})
        return {'status': 'planned', 'action': 'SetCellMerge', 'range': source, 'type': merge_type}
    
    def auto_fit(self, source: str, **kwargs) -> Dict[str, Any]:
        """Plan: Auto fit"""
        self.log_action('AutoFit', {'source': source})
        return {'status': 'planned', 'action': 'AutoFit', 'range': source}
    
    def resize_row_column(self, source: str, width: float = None, height: float = None, **kwargs) -> Dict[str, Any]:
        """Plan: Resize row/column"""
        self.log_action('ResizeRowColumn', {'source': source, 'width': width, 'height': height})
        return {'status': 'planned', 'action': 'ResizeRowColumn', 'range': source}
    
    def set_conditional_format(self, source: str, formula: str, format_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Plan: Set conditional format"""
        self.log_action('SetConditionalFormat', {'source': source, 'formula': formula, **format_spec})
        return {'status': 'planned', 'action': 'SetConditionalFormat', 'range': source}
    
    def set_data_validation(self, source: str, validation_type: str, formula: str, **kwargs) -> Dict[str, Any]:
        """Plan: Set data validation"""
        self.log_action('SetDataValidation', {'source': source, 'type': validation_type, 'formula': formula})
        return {'status': 'planned', 'action': 'SetDataValidation', 'range': source, 'type': validation_type}
    
    def set_cell_lock(self, source: str, lock: bool, **kwargs) -> Dict[str, Any]:
        """Plan: Lock/unlock cells"""
        self.log_action('SetCellLock', {'source': source, 'lock': lock})
        return {'status': 'planned', 'action': 'SetCellLock', 'range': source, 'locked': lock}
    
    def freeze_panes(self, source: str, **kwargs) -> Dict[str, Any]:
        """Plan: Freeze panes"""
        self.log_action('FreezePanes', {'source': source})
        return {'status': 'planned', 'action': 'FreezePanes', 'at': source}
    
    def unfreeze_panes(self, sheet_name: str = None, **kwargs) -> Dict[str, Any]:
        """Plan: Unfreeze panes"""
        self.log_action('UnfreezePanes', {'sheetName': sheet_name})
        return {'status': 'planned', 'action': 'UnfreezePanes', 'sheet': sheet_name}
    
    # ========== CHART OPERATIONS ==========
    
    def set_chart_trendline(self, chart_name: str, trendline_type: List[str], **kwargs) -> Dict[str, Any]:
        """Plan: Set chart trendline"""
        self.log_action('SetChartTrendline', {'chartName': chart_name, 'trendlineType': trendline_type})
        return {'status': 'planned', 'action': 'SetChartTrendline', 'chart': chart_name}
    
    def set_chart_title(self, chart_name: str, title: str, **kwargs) -> Dict[str, Any]:
        """Plan: Set chart title"""
        self.log_action('SetChartTitle', {'chartName': chart_name, 'title': title})
        return {'status': 'planned', 'action': 'SetChartTitle', 'chart': chart_name, 'title': title}
    
    def set_chart_has_axis(self, chart_name: str, axis: str, has_axis: bool, **kwargs) -> Dict[str, Any]:
        """Plan: Toggle chart axis"""
        self.log_action('SetChartHasAxis', {'chartName': chart_name, 'axis': axis, 'hasAxis': has_axis})
        return {'status': 'planned', 'action': 'SetChartHasAxis', 'chart': chart_name}
    
    def set_chart_axis(self, chart_name: str, axis: str, **kwargs) -> Dict[str, Any]:
        """Plan: Configure chart axis"""
        self.log_action('SetChartAxis', {'chartName': chart_name, 'axis': axis, **kwargs})
        return {'status': 'planned', 'action': 'SetChartAxis', 'chart': chart_name, 'axis': axis}
    
    def set_chart_has_legend(self, chart_name: str, has_legend: bool, **kwargs) -> Dict[str, Any]:
        """Plan: Toggle chart legend"""
        self.log_action('SetChartHasLegend', {'chartName': chart_name, 'hasLegend': has_legend})
        return {'status': 'planned', 'action': 'SetChartHasLegend', 'chart': chart_name}
    
    def set_chart_legend(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Configure chart legend"""
        self.log_action('SetChartLegend', {'chartName': chart_name, **kwargs})
        return {'status': 'planned', 'action': 'SetChartLegend', 'chart': chart_name}
    
    def set_chart_type(self, chart_name: str, chart_type: str, **kwargs) -> Dict[str, Any]:
        """Plan: Change chart type"""
        self.log_action('SetChartType', {'chartName': chart_name, 'chartType': chart_type})
        return {'status': 'planned', 'action': 'SetChartType', 'chart': chart_name, 'type': chart_type}
    
    def add_chart_error_bars(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Add error bars"""
        self.log_action('AddChartErrorBars', {'chartName': chart_name})
        return {'status': 'planned', 'action': 'AddChartErrorBars', 'chart': chart_name}
    
    def remove_chart_error_bars(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Remove error bars"""
        self.log_action('RemoveChartErrorBars', {'chartName': chart_name})
        return {'status': 'planned', 'action': 'RemoveChartErrorBars', 'chart': chart_name}
    
    def add_data_labels(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Add data labels"""
        self.log_action('AddDataLabels', {'chartName': chart_name})
        return {'status': 'planned', 'action': 'AddDataLabels', 'chart': chart_name}
    
    def remove_data_labels(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Remove data labels"""
        self.log_action('RemoveDataLabels', {'chartName': chart_name})
        return {'status': 'planned', 'action': 'RemoveDataLabels', 'chart': chart_name}
    
    def set_chart_marker(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Set chart marker"""
        self.log_action('SetChartMarker', {'chartName': chart_name, **kwargs})
        return {'status': 'planned', 'action': 'SetChartMarker', 'chart': chart_name}
    
    # ========== PIVOT TABLE ==========
    
    def create_pivot_table(self, source: str, dest_sheet: str, **kwargs) -> Dict[str, Any]:
        """Plan: Create pivot table"""
        self.log_action('CreatePivotTable', {'source': source, 'destSheet': dest_sheet})
        return {'status': 'planned', 'action': 'CreatePivotTable', 'source': source, 'dest': dest_sheet}
    
    def create_chart_from_pivot_table(self, pivot_table_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Create chart from pivot"""
        self.log_action('CreateChartFromPivotTable', {'pivotTableName': pivot_table_name})
        return {'status': 'planned', 'action': 'CreateChartFromPivotTable', 'pivot': pivot_table_name}
    
    # ========== SHEET MANAGEMENT ==========
    
    def remove_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """Plan: Remove sheet"""
        self.log_action('RemoveSheet', {'sheetName': sheet_name})
        return {'status': 'planned', 'action': 'RemoveSheet', 'sheet': sheet_name, 'warning': 'DESTRUCTIVE'}