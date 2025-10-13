# Backend selector module for SheetCopilot
from .base_backend import BaseBackend
from .plan_only_backend import PlanOnlyBackend
from .backend_factory import BackendFactory, create_backend

# Optional imports (platform-specific)
try:
    from .excel_backend_clean import ExcelBackend
    _excel_available = True
except ImportError:
    ExcelBackend = None
    _excel_available = False

__all__ = [
    'BaseBackend',
    'PlanOnlyBackend', 
    'ExcelBackend',
    'BackendFactory',
    'create_backend'
]