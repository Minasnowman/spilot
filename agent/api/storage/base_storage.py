"""
Base Storage - Abstract interface for session persistence
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime


class BaseSessionStorage(ABC):
    """
    Abstract base class for session storage backends
    
    Supports multiple implementations:
    - InMemory (development/testing)
    - File-based (simple persistence)
    - Redis (production/distributed)
    """
    
    @abstractmethod
    async def create(
        self,
        session_id: str,
        data: Dict[str, Any],
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """
        Create new session
        
        Args:
            session_id: Unique session identifier
            data: Session data to store
            ttl_seconds: Time to live (None = use default)
            
        Returns:
            True if created successfully
        """
        pass
    
    @abstractmethod
    async def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session by ID
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None if not found/expired
        """
        pass
    
    @abstractmethod
    async def update(
        self,
        session_id: str,
        updates: Dict[str, Any],
        merge: bool = True
    ) -> bool:
        """
        Update session data
        
        Args:
            session_id: Session identifier
            updates: Fields to update
            merge: If True, merge with existing data; if False, replace
            
        Returns:
            True if updated successfully
        """
        pass
    
    @abstractmethod
    async def delete(self, session_id: str) -> bool:
        """
        Delete session
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted successfully
        """
        pass
    
    @abstractmethod
    async def exists(self, session_id: str) -> bool:
        """
        Check if session exists
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if session exists and not expired
        """
        pass
    
    @abstractmethod
    async def list_sessions(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        List sessions (for admin/debugging)
        
        Args:
            status: Filter by status (optional)
            limit: Maximum number of sessions
            
        Returns:
            List of session data
        """
        pass
    
    @abstractmethod
    async def cleanup_expired(self) -> int:
        """
        Cleanup expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        pass
    
    @abstractmethod
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics
        
        Returns:
            Statistics dict (total, active, expired, etc.)
        """
        pass
    
    @abstractmethod
    async def set_ttl(self, session_id: str, ttl_seconds: int) -> bool:
        """
        Update TTL for existing session
        
        Args:
            session_id: Session identifier
            ttl_seconds: New TTL in seconds
            
        Returns:
            True if updated successfully
        """
        pass
    
    @abstractmethod
    async def get_by_metadata(
        self,
        key: str,
        value: Any,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Query sessions by metadata field
        
        Args:
            key: Metadata key (e.g., 'userId', 'spreadsheetId')
            value: Value to match
            limit: Maximum results
            
        Returns:
            List of matching sessions
        """
        pass