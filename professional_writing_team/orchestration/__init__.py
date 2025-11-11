"""
Orchestration components for Professional Writing Team MVP.
"""

from .handoffs import register_all_handoffs
from .workflow import initiate_writing_workflow

__all__ = [
    "register_all_handoffs",
    "initiate_writing_workflow",
]
