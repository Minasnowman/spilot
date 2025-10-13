"""
ExcelBackend - Clean implementation dengan BaseBackend interface
Wrapper untuk xwAPI.py dengan fallback ke plan_only mode
"""

try:
    from xlwings import constants as win32c
    import win32api
    import win32com.client as win32
    XLWINGS_AVAILABLE = True
except ImportError:
    XLWINGS_AVAILABLE = False
    win32c = None
    win32 = None

from .base_backend import BaseBackend
from typing import Any, Optional, List, Dict
import os


class ExcelBackend(BaseBackend):
    """
    Excel backend dengan implementasi BaseBackend interface
    Fallback ke plan_only mode jika xlwings tidak tersedia
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inisialisasi ExcelBackend
        
        Args:
            config: Konfigurasi backend
        """
        super().__init__(config)
        
        # Check xlwings availability
        if not XLWINGS_AVAILABLE:
            print("⚠️  xlwings tidak tersedia. ExcelBackend akan menggunakan plan_only mode.")
            self.backend_type = 'plan_only'
        
        # Initialize Excel connection (jika xlwings tersedia)
        self.__excel = None
        self.__currentWB = None
        
        # Load original xwAPI if available
        if XLWINGS_AVAILABLE:
            try:
                from ..Agent.xwAPI import xwBackend
                self._xw_backend = xwBackend()
            except ImportError:
                print("⚠️  xwAPI tidak dapat dimuat. Menggunakan plan_only mode.")
                self._xw_backend = None
                self.backend_type = 'plan_only'
        else:
            self._xw_backend = None
    
    def open_spreadsheet(self, spreadsheet_id: str, **kwargs) -> Dict[str, Any]:
        """
        Buka Excel file
        
        Args:
            spreadsheet_id: Path ke file Excel
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info file yang dibuka
        """
        action_args = {
            'spreadsheet_id': spreadsheet_id,
            'sheet_name': kwargs.get('sheet_name'),
            'mode': kwargs.get('mode', 'read_write')
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('open_spreadsheet', action_args)
            return {'status': 'planned', 'action': 'open_spreadsheet', 'file_path': spreadsheet_id}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.openExcel(spreadsheet_id)
            self.log_action('open_spreadsheet', action_args, 'success')
            return {'status': 'success', 'action': 'open_spreadsheet', 'file_path': spreadsheet_id}
        except Exception as e:
            self.log_action('open_spreadsheet', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'open_spreadsheet', 'error': str(e)}
    
    def read_range(self, range_notation: str, **kwargs) -> List[List[Any]]:
        """
        Baca data dari range Excel
        
        Args:
            range_notation: Notasi range Excel (A1:C10)
            **kwargs: Parameter tambahan
            
        Returns:
            List 2D berisi data
        """
        action_args = {
            'range_notation': range_notation,
            'value_render_option': kwargs.get('value_render_option', 'FORMATTED_VALUE')
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('read_range', action_args)
            return []
        
        try:
            # Gunakan xwAPI original
            range_obj = self._xw_backend.toRange(range_notation)
            data = range_obj.Value
            self.log_action('read_range', action_args, 'success')
            return data if data else []
        except Exception as e:
            self.log_action('read_range', {**action_args, 'error': str(e)})
            return []
    
    def write_range(self, range_notation: str, values: List[List[Any]], **kwargs) -> Dict[str, Any]:
        """
        Tulis data ke range Excel
        
        Args:
            range_notation: Range target
            values: Data untuk ditulis
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'range_notation': range_notation,
            'values': values,
            'rows_count': len(values),
            'cols_count': len(values[0]) if values else 0,
            'value_input_option': kwargs.get('value_input_option', 'USER_ENTERED')
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('write_range', action_args)
            return {'status': 'planned', 'action': 'write_range', 'range': range_notation}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.Write(range_notation, values)
            self.log_action('write_range', action_args, 'success')
            return {'status': 'success', 'action': 'write_range', 'range': range_notation}
        except Exception as e:
            self.log_action('write_range', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'write_range', 'error': str(e)}
    
    def append_rows(self, sheet_name: str, values: List[List[Any]], **kwargs) -> Dict[str, Any]:
        """
        Tambah baris di akhir sheet
        
        Args:
            sheet_name: Nama sheet
            values: Data baris baru
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'sheet_name': sheet_name,
            'values': values,
            'rows_count': len(values),
            'insert_data_option': kwargs.get('insert_data_option', 'INSERT_ROWS')
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('append_rows', action_args)
            return {'status': 'planned', 'action': 'append_rows', 'sheet_name': sheet_name}
        
        try:
            # Implementasi append menggunakan Excel API
            # Cari baris terakhir dan tulis data
            if hasattr(self._xw_backend, 'activeWB') and self._xw_backend.activeWB:
                sheet = self._xw_backend.activeWB.Sheets(sheet_name)
                last_row = sheet.UsedRange.Rows.Count + 1
                
                for i, row_data in enumerate(values):
                    for j, cell_value in enumerate(row_data):
                        sheet.Cells(last_row + i, j + 1).Value = cell_value
                
                self.log_action('append_rows', action_args, 'success')
                return {'status': 'success', 'action': 'append_rows', 'rows_added': len(values)}
            else:
                raise Exception("Excel workbook tidak aktif")
                
        except Exception as e:
            self.log_action('append_rows', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'append_rows', 'error': str(e)}
    
    def create_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """
        Buat sheet baru
        
        Args:
            sheet_name: Nama sheet baru
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'sheet_name': sheet_name,
            'index': kwargs.get('index'),
            'grid_properties': kwargs.get('grid_properties', {
                'row_count': 1000,
                'column_count': 26
            })
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('create_sheet', action_args)
            return {'status': 'planned', 'action': 'create_sheet', 'sheet_name': sheet_name}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.CreateSheet(sheet_name)
            self.log_action('create_sheet', action_args, 'success')
            return {'status': 'success', 'action': 'create_sheet', 'sheet_name': sheet_name}
        except Exception as e:
            self.log_action('create_sheet', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'create_sheet', 'error': str(e)}
    
    def delete_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """
        Hapus sheet (DESTRUCTIVE)
        
        Args:
            sheet_name: Nama sheet yang akan dihapus
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'sheet_name': sheet_name,
            'confirm_deletion': kwargs.get('confirm_deletion', False)
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('delete_sheet', action_args)
            return {'status': 'planned', 'action': 'delete_sheet', 'sheet_name': sheet_name, 'warning': 'DESTRUCTIVE_OPERATION'}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.DeleteSheet(sheet_name)
            self.log_action('delete_sheet', action_args, 'success')
            return {'status': 'success', 'action': 'delete_sheet', 'sheet_name': sheet_name}
        except Exception as e:
            self.log_action('delete_sheet', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'delete_sheet', 'error': str(e)}
    
    def set_format(self, range_notation: str, format_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Atur format sel/range
        
        Args:
            range_notation: Range target
            format_spec: Spesifikasi format
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'range_notation': range_notation,
            'format_spec': format_spec,
            'include_default': kwargs.get('include_default', False)
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('set_format', action_args)
            return {'status': 'planned', 'action': 'set_format', 'range': range_notation}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.SetFormat(range_notation, format_spec)
            self.log_action('set_format', action_args, 'success')
            return {'status': 'success', 'action': 'set_format', 'range': range_notation}
        except Exception as e:
            self.log_action('set_format', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'set_format', 'error': str(e)}
    
    def apply_conditional_formatting(self, range_notation: str, condition: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Terapkan conditional formatting
        
        Args:
            range_notation: Range target
            condition: Kondisi dan format
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'range_notation': range_notation,
            'condition': condition,
            'priority': kwargs.get('priority', 0)
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('apply_conditional_formatting', action_args)
            return {'status': 'planned', 'action': 'apply_conditional_formatting', 'range': range_notation}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.SetConditionalFormat(range_notation, condition)
            self.log_action('apply_conditional_formatting', action_args, 'success')
            return {'status': 'success', 'action': 'apply_conditional_formatting', 'range': range_notation}
        except Exception as e:
            self.log_action('apply_conditional_formatting', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'apply_conditional_formatting', 'error': str(e)}
    
    def create_chart(self, chart_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Buat chart/grafik
        
        Args:
            chart_spec: Spesifikasi chart
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil
        """
        action_args = {
            'chart_spec': chart_spec,
            'position': kwargs.get('position', {}),
            'chart_id': kwargs.get('chart_id', f"chart_{len(self.actions_log) + 1}")
        }
        
        if not XLWINGS_AVAILABLE or not self._xw_backend:
            self.log_action('create_chart', action_args)
            return {'status': 'planned', 'action': 'create_chart', 'chart_type': chart_spec.get('type', 'unknown')}
        
        try:
            # Gunakan xwAPI original
            self._xw_backend.CreateChart(chart_spec)
            self.log_action('create_chart', action_args, 'success')
            return {'status': 'success', 'action': 'create_chart', 'chart_type': chart_spec.get('type')}
        except Exception as e:
            self.log_action('create_chart', {**action_args, 'error': str(e)})
            return {'status': 'error', 'action': 'create_chart', 'error': str(e)}