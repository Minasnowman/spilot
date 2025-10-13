"""
BaseBackend Abstract Class - Kontrak API untuk semua backend spreadsheet
Mendukung Google Sheets, Excel, dan plan_only mode
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Union
import yaml


class BaseBackend(ABC):
    """
    Abstract base class untuk semua backend spreadsheet.
    Menyediakan kontrak API yang konsisten untuk Google Sheets, Excel, dan plan_only.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inisialisasi backend dengan konfigurasi
        
        Args:
            config: Dictionary konfigurasi backend
        """
        self.config = config
        self.backend_type = config.get('backend', 'plan_only')
        self.actions_log = []  # Log semua actions untuk plan_only mode
    
    @abstractmethod
    def open_spreadsheet(self, spreadsheet_id: str, **kwargs) -> Dict[str, Any]:
        """
        Buka spreadsheet berdasarkan ID
        
        Args:
            spreadsheet_id: ID spreadsheet (Google Sheets) atau path file (Excel)
            **kwargs: Parameter tambahan (sheet_name, mode, dll)
            
        Returns:
            Dict dengan info spreadsheet yang dibuka
        """
        pass
    
    @abstractmethod
    def read_range(self, range_notation: str, **kwargs) -> List[List[Any]]:
        """
        Baca data dari range tertentu
        
        Args:
            range_notation: Notasi range (A1:C10, Sheet1!A1:C10)
            **kwargs: Parameter tambahan (value_render_option, dll)
            
        Returns:
            List 2D berisi data dari range
        """
        pass
    
    @abstractmethod
    def write_range(self, range_notation: str, values: List[List[Any]], **kwargs) -> Dict[str, Any]:
        """
        Tulis data ke range tertentu
        
        Args:
            range_notation: Notasi range target
            values: Data 2D untuk ditulis
            **kwargs: Parameter tambahan (value_input_option, dll)
            
        Returns:
            Dict dengan info hasil penulisan
        """
        pass
    
    @abstractmethod
    def append_rows(self, sheet_name: str, values: List[List[Any]], **kwargs) -> Dict[str, Any]:
        """
        Tambahkan baris baru di akhir sheet
        
        Args:
            sheet_name: Nama sheet target
            values: Data baris yang akan ditambahkan
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil append
        """
        pass
    
    @abstractmethod
    def create_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """
        Buat sheet baru
        
        Args:
            sheet_name: Nama sheet baru
            **kwargs: Parameter tambahan (index, grid_properties, dll)
            
        Returns:
            Dict dengan info sheet yang dibuat
        """
        pass
    
    @abstractmethod
    def delete_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """
        Hapus sheet
        
        Args:
            sheet_name: Nama sheet yang akan dihapus
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil penghapusan
        """
        pass
    
    @abstractmethod
    def set_format(self, range_notation: str, format_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Atur format sel/range
        
        Args:
            range_notation: Range target
            format_spec: Spesifikasi format (font, color, alignment, dll)
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info hasil formatting
        """
        pass
    
    @abstractmethod
    def apply_conditional_formatting(self, range_notation: str, condition: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Terapkan conditional formatting
        
        Args:
            range_notation: Range target
            condition: Kondisi dan format (rule, format, dll)
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info conditional formatting
        """
        pass
    
    @abstractmethod
    def create_chart(self, chart_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Buat chart/grafik
        
        Args:
            chart_spec: Spesifikasi chart (type, data_range, position, dll)
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan info chart yang dibuat
        """
        pass
    
    # ========== DATA OPERATIONS ==========
    
    @abstractmethod
    def copy_paste(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Copy source range to destination"""
        pass
    
    @abstractmethod
    def cut_paste(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Cut source range to destination"""
        pass
    
    @abstractmethod
    def set_hyperlink(self, source: str, url: str, **kwargs) -> Dict[str, Any]:
        """Set hyperlink for cell"""
        pass
    
    @abstractmethod
    def remove_hyperlink(self, source: str, **kwargs) -> Dict[str, Any]:
        """Remove hyperlink from cell"""
        pass
    
    @abstractmethod
    def auto_fill(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Auto fill from source to destination"""
        pass
    
    @abstractmethod
    def delete_range(self, source: str, shift: str, **kwargs) -> Dict[str, Any]:
        """Delete range (shift cells)"""
        pass
    
    @abstractmethod
    def clear_range(self, source: str, **kwargs) -> Dict[str, Any]:
        """Clear content and formatting"""
        pass
    
    @abstractmethod
    def insert_row(self, sheet_name: str, above_row: int = None, below_row: int = None, **kwargs) -> Dict[str, Any]:
        """Insert row at specified position"""
        pass
    
    @abstractmethod
    def insert_column(self, sheet_name: str, before_column: str = None, after_column: str = None, **kwargs) -> Dict[str, Any]:
        """Insert column at specified position"""
        pass
    
    # ========== ANALYSIS & FILTER ==========
    
    @abstractmethod
    def sort_range(self, source: str, key: str, order: str = 'asc', **kwargs) -> Dict[str, Any]:
        """Sort range by key"""
        pass
    
    @abstractmethod
    def filter_range(self, source: str, field_index: int, criteria: str, **kwargs) -> Dict[str, Any]:
        """Filter range by criteria"""
        pass
    
    @abstractmethod
    def delete_filter(self, **kwargs) -> Dict[str, Any]:
        """Delete all filters"""
        pass
    
    @abstractmethod
    def move_row(self, source: int, destination: int, **kwargs) -> Dict[str, Any]:
        """Move row to new position"""
        pass
    
    @abstractmethod
    def move_column(self, source: int, destination: int, **kwargs) -> Dict[str, Any]:
        """Move column to new position"""
        pass
    
    @abstractmethod
    def remove_duplicate(self, source: str, key: int, **kwargs) -> Dict[str, Any]:
        """Remove duplicate values by key"""
        pass
    
    # ========== FORMATTING ==========
    
    @abstractmethod
    def delete_format(self, source: str, **kwargs) -> Dict[str, Any]:
        """Delete formatting from range"""
        pass
    
    @abstractmethod
    def set_data_type(self, source: str, data_type: str, **kwargs) -> Dict[str, Any]:
        """Set data type (date, number, currency, etc)"""
        pass
    
    @abstractmethod
    def set_cell_merge(self, source: str, merge_type: str = 'merge', **kwargs) -> Dict[str, Any]:
        """Merge or unmerge cells"""
        pass
    
    @abstractmethod
    def auto_fit(self, source: str, **kwargs) -> Dict[str, Any]:
        """Auto fit column width/row height"""
        pass
    
    @abstractmethod
    def resize_row_column(self, source: str, width: float = None, height: float = None, **kwargs) -> Dict[str, Any]:
        """Resize row height or column width"""
        pass
    
    @abstractmethod
    def set_conditional_format(self, source: str, formula: str, format_spec: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Set conditional formatting with formula"""
        pass
    
    @abstractmethod
    def set_data_validation(self, source: str, validation_type: str, formula: str, **kwargs) -> Dict[str, Any]:
        """Set data validation rule"""
        pass
    
    @abstractmethod
    def set_cell_lock(self, source: str, lock: bool, **kwargs) -> Dict[str, Any]:
        """Lock or unlock cells"""
        pass
    
    @abstractmethod
    def freeze_panes(self, source: str, **kwargs) -> Dict[str, Any]:
        """Freeze rows and columns"""
        pass
    
    @abstractmethod
    def unfreeze_panes(self, sheet_name: str = None, **kwargs) -> Dict[str, Any]:
        """Unfreeze panes"""
        pass
    
    # ========== CHART OPERATIONS ==========
    
    @abstractmethod
    def set_chart_trendline(self, chart_name: str, trendline_type: List[str], **kwargs) -> Dict[str, Any]:
        """Add trendline to chart"""
        pass
    
    @abstractmethod
    def set_chart_title(self, chart_name: str, title: str, **kwargs) -> Dict[str, Any]:
        """Set chart title"""
        pass
    
    @abstractmethod
    def set_chart_has_axis(self, chart_name: str, axis: str, has_axis: bool, **kwargs) -> Dict[str, Any]:
        """Toggle chart axis visibility"""
        pass
    
    @abstractmethod
    def set_chart_axis(self, chart_name: str, axis: str, **kwargs) -> Dict[str, Any]:
        """Configure chart axis properties"""
        pass
    
    @abstractmethod
    def set_chart_has_legend(self, chart_name: str, has_legend: bool, **kwargs) -> Dict[str, Any]:
        """Toggle chart legend visibility"""
        pass
    
    @abstractmethod
    def set_chart_legend(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Configure chart legend properties"""
        pass
    
    @abstractmethod
    def set_chart_type(self, chart_name: str, chart_type: str, **kwargs) -> Dict[str, Any]:
        """Change chart type"""
        pass
    
    @abstractmethod
    def add_chart_error_bars(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Add error bars to chart"""
        pass
    
    @abstractmethod
    def remove_chart_error_bars(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Remove error bars from chart"""
        pass
    
    @abstractmethod
    def add_data_labels(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Add data labels to chart"""
        pass
    
    @abstractmethod
    def remove_data_labels(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Remove data labels from chart"""
        pass
    
    @abstractmethod
    def set_chart_marker(self, chart_name: str, **kwargs) -> Dict[str, Any]:
        """Set chart marker style"""
        pass
    
    # ========== PIVOT TABLE ==========
    
    @abstractmethod
    def create_pivot_table(self, source: str, dest_sheet: str, **kwargs) -> Dict[str, Any]:
        """Create pivot table"""
        pass
    
    @abstractmethod
    def create_chart_from_pivot_table(self, pivot_table_name: str, **kwargs) -> Dict[str, Any]:
        """Create chart from pivot table"""
        pass
    
    # ========== SHEET MANAGEMENT ==========
    
    @abstractmethod
    def remove_sheet(self, sheet_name: str, **kwargs) -> Dict[str, Any]:
        """Remove/delete sheet (alias for delete_sheet)"""
        pass
    
    def batch_update(self, requests: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """
        Eksekusi multiple operations dalam satu batch (opsional)
        Default implementation untuk backend yang tidak mendukung batch
        
        Args:
            requests: List request operations
            **kwargs: Parameter tambahan
            
        Returns:
            Dict dengan hasil batch update
        """
        results = []
        for request in requests:
            # Fallback: eksekusi satu per satu
            operation = request.get('operation')
            args = request.get('args', {})
            
            if hasattr(self, operation):
                result = getattr(self, operation)(**args)
                results.append(result)
        
        return {'batch_results': results, 'total_operations': len(requests)}
    
    def log_action(self, action_name: str, args: Dict[str, Any], result: Any = None) -> None:
        """
        Log action untuk plan_only mode dan debugging
        
        Args:
            action_name: Nama action yang dieksekusi
            args: Arguments yang digunakan
            result: Hasil eksekusi (opsional)
        """
        action_log = {
            'id': f"action_{len(self.actions_log) + 1}",
            'name': action_name,
            'args': args,
            'backend_type': self.backend_type
        }
        
        if result is not None:
            action_log['result'] = result
            
        self.actions_log.append(action_log)
    
    def get_actions_yaml(self) -> str:
        """
        Export logged actions sebagai YAML (untuk plan_only mode)
        
        Returns:
            String YAML berisi semua actions
        """
        actions_package = {
            'version': '1.0',
            'schemaVersion': '1.0',
            'actions': self.actions_log,
            'safety': {
                'requiresConfirmation': True,
                'potentialDestructiveOps': self._identify_destructive_ops()
            }
        }
        
        return yaml.dump(actions_package, default_flow_style=False, allow_unicode=True)
    
    def _identify_destructive_ops(self) -> List[str]:
        """
        Identifikasi operasi yang berpotensi destruktif
        
        Returns:
            List nama operasi destruktif
        """
        destructive_ops = []
        destructive_actions = ['delete_sheet', 'write_range', 'apply_conditional_formatting']
        
        for action in self.actions_log:
            if action['name'] in destructive_actions:
                destructive_ops.append(f"{action['name']} - {action.get('args', {})}")
        
        return destructive_ops
    
    def clear_actions_log(self) -> None:
        """Clear logged actions"""
        self.actions_log = []