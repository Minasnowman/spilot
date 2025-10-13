"""
Backend Factory - Selector untuk memilih backend berdasarkan konfigurasi
Mendukung plan_only (default), google, dan excel backends
"""

from typing import Dict, Any, Optional
from .base_backend import BaseBackend
from .plan_only_backend import PlanOnlyBackend

# Optional import Excel backend (platform-specific)
try:
    from .excel_backend_clean import ExcelBackend
    EXCEL_AVAILABLE = True
except ImportError:
    ExcelBackend = None
    EXCEL_AVAILABLE = False


class BackendFactory:
    """
    Factory class untuk membuat instance backend yang sesuai
    """
    
    @staticmethod
    def create_backend(config: Dict[str, Any]) -> BaseBackend:
        """
        Buat backend instance berdasarkan konfigurasi
        
        Args:
            config: Dictionary konfigurasi yang berisi backend type
            
        Returns:
            Instance backend yang sesuai
            
        Raises:
            ValueError: Jika backend type tidak didukung
        """
        backend_type = config.get('backend', 'plan_only').lower()
        
        if backend_type == 'plan_only':
            return PlanOnlyBackend(config)
        
        elif backend_type == 'excel':
            if not EXCEL_AVAILABLE:
                raise ImportError("Excel backend not available. Install xlwings and ensure running on Windows.")
            return ExcelBackend(config)
        
        elif backend_type == 'google':
            # TODO: Implementasi GoogleSheetsBackend untuk Pola A (opsional)
            # Untuk sekarang, fallback ke plan_only untuk Google Sheets
            print("⚠️  GoogleSheetsBackend belum diimplementasi. Menggunakan plan_only mode.")
            config_copy = config.copy()
            config_copy['backend'] = 'plan_only'
            return PlanOnlyBackend(config_copy)
        
        else:
            raise ValueError(f"Backend type '{backend_type}' tidak didukung. "
                           f"Pilihan yang tersedia: plan_only, excel, google")
    
    @staticmethod
    def get_available_backends() -> Dict[str, str]:
        """
        Dapatkan daftar backend yang tersedia
        
        Returns:
            Dict dengan backend name dan deskripsi
        """
        return {
            'plan_only': 'Planning mode - menghasilkan YAML actions tanpa eksekusi (default untuk Google Sheets)',
            'excel': 'Excel backend - eksekusi langsung via xlwings (Windows only)',
            'google': 'Google Sheets backend - eksekusi via Google Sheets API (belum diimplementasi)'
        }
    
    @staticmethod
    def validate_backend_config(config: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Validasi konfigurasi backend
        
        Args:
            config: Konfigurasi untuk divalidasi
            
        Returns:
            Tuple (is_valid, error_message)
        """
        backend_type = config.get('backend', 'plan_only').lower()
        
        # Validasi backend type
        available_backends = BackendFactory.get_available_backends()
        if backend_type not in available_backends:
            return False, f"Backend '{backend_type}' tidak didukung. Tersedia: {list(available_backends.keys())}"
        
        # Validasi spesifik per backend
        if backend_type == 'excel':
            # Cek apakah di Windows (untuk xlwings)
            import platform
            if platform.system() != 'Windows':
                return False, "Excel backend hanya didukung di Windows"
        
        elif backend_type == 'google':
            # Cek konfigurasi Google Sheets API (jika diimplementasi nanti)
            if 'google_credentials' not in config and 'google_service_account' not in config:
                print("⚠️  Google backend akan menggunakan plan_only mode karena credentials tidak dikonfigurasi")
        
        return True, None


# Convenience function untuk backward compatibility
def create_backend(config: Dict[str, Any]) -> BaseBackend:
    """
    Shortcut function untuk membuat backend
    
    Args:
        config: Konfigurasi backend
        
    Returns:
        Instance backend
    """
    return BackendFactory.create_backend(config)