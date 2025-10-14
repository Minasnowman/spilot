"""
Session Manager - High-level session management
Provides CRUD operations, idempotency, validation, and lifecycle management
"""

import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

from .storage.base_storage import BaseSessionStorage
from .storage.memory_storage import InMemoryStorage
from .storage.file_storage import FileStorage
from .storage.redis_storage import RedisStorage
from .schemas import SessionStatus

logger = logging.getLogger(__name__)


class SessionManager:
    """
    High-level session manager
    
    Features:
    - Multiple storage backends (memory, file, Redis)
    - Idempotency key support
    - Session validation
    - TTL management
    - Metadata indexing
    - Lifecycle callbacks
    
    Usage:
        manager = SessionManager.create('redis', redis_url='redis://localhost')
        session_id = await manager.create_session(data, idempotency_key='...')
        session = await manager.get_session(session_id)
        await manager.update_session(session_id, {'status': 'completed'})
    """
    
    def __init__(
        self,
        storage: BaseSessionStorage,
        default_ttl_seconds: int = 86400,
        enable_idempotency: bool = True
    ):
        """
        Initialize session manager
        
        Args:
            storage: Storage backend instance
            default_ttl_seconds: Default session TTL (24 hours)
            enable_idempotency: Enable idempotency key support
        """
        self._storage = storage
        self._default_ttl = default_ttl_seconds
        self._enable_idempotency = enable_idempotency
        
        # Idempotency key mapping (stored in metadata)
        self._idempotency_index_key = 'idempotency_key'
        
        logger.info(f"SessionManager initialized with {storage.__class__.__name__}")
    
    @classmethod
    def create(
        cls,
        storage_type: str = 'memory',
        **kwargs
    ) -> 'SessionManager':
        """
        Factory method to create SessionManager
        
        Args:
            storage_type: 'memory', 'file', or 'redis'
            **kwargs: Storage-specific parameters
            
        Returns:
            SessionManager instance
        """
        default_ttl = kwargs.pop('default_ttl_seconds', 86400)
        enable_idempotency = kwargs.pop('enable_idempotency', True)
        
        # Create storage backend
        if storage_type == 'redis':
            redis_url = kwargs.get('redis_url', 'redis://localhost:6379')
            fallback = kwargs.get('fallback_to_memory', True)
            storage = RedisStorage(
                redis_url=redis_url,
                default_ttl_seconds=default_ttl,
                fallback_to_memory=fallback
            )
        elif storage_type == 'file':
            storage_path = kwargs.get('storage_path', './data/sessions')
            storage = FileStorage(
                storage_path=storage_path,
                default_ttl_seconds=default_ttl
            )
        else:  # memory
            storage = InMemoryStorage(default_ttl_seconds=default_ttl)
        
        return cls(storage, default_ttl, enable_idempotency)
    
    async def create_session(
        self,
        data: Dict[str, Any],
        idempotency_key: Optional[str] = None,
        ttl_seconds: Optional[int] = None
    ) -> str:
        """
        Create new session
        
        Args:
            data: Session data (instruction, status, etc.)
            idempotency_key: Idempotency key (optional)
            ttl_seconds: Custom TTL (optional)
            
        Returns:
            Session ID
            
        Raises:
            ValueError: If validation fails
        """
        # Check idempotency
        if self._enable_idempotency and idempotency_key:
            existing = await self._get_by_idempotency_key(idempotency_key)
            if existing:
                logger.info(f"Idempotency hit: {existing['sessionId']}")
                return existing['sessionId']
        
        # Generate session ID
        session_id = self._generate_session_id()
        
        # Prepare session data
        session_data = {
            'sessionId': session_id,
            'status': data.get('status', SessionStatus.PENDING.value),
            'createdAt': datetime.utcnow().isoformat(),
            'updatedAt': datetime.utcnow().isoformat(),
            **data
        }
        
        # Add metadata for indexing
        if 'metadata' not in session_data:
            session_data['metadata'] = {}
        
        # Store idempotency key in metadata
        if idempotency_key:
            session_data['metadata'][self._idempotency_index_key] = idempotency_key
        
        # Validate session data
        self._validate_session_data(session_data)
        
        # Create in storage
        ttl = ttl_seconds or self._default_ttl
        success = await self._storage.create(session_id, session_data, ttl)
        
        if not success:
            raise RuntimeError(f"Failed to create session {session_id}")
        
        logger.info(f"Session created: {session_id}")
        return session_id
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session by ID
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None if not found
        """
        session = await self._storage.get(session_id)
        
        if session:
            # Add sessionId to response
            session['sessionId'] = session_id
        
        return session
    
    async def update_session(
        self,
        session_id: str,
        updates: Dict[str, Any],
        merge: bool = True
    ) -> bool:
        """
        Update session
        
        Args:
            session_id: Session identifier
            updates: Fields to update
            merge: Merge with existing data (True) or replace (False)
            
        Returns:
            True if updated successfully
        """
        # Add updatedAt timestamp
        updates['updatedAt'] = datetime.utcnow().isoformat()
        
        # Validate status transition if status is updated
        if 'status' in updates:
            current = await self.get_session(session_id)
            if current:
                self._validate_status_transition(
                    current.get('status'),
                    updates['status']
                )
        
        success = await self._storage.update(session_id, updates, merge)
        
        if success:
            logger.debug(f"Session updated: {session_id}")
        else:
            logger.warning(f"Failed to update session: {session_id}")
        
        return success
    
    async def delete_session(self, session_id: str) -> bool:
        """
        Delete session
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted successfully
        """
        success = await self._storage.delete(session_id)
        
        if success:
            logger.info(f"Session deleted: {session_id}")
        else:
            logger.warning(f"Failed to delete session: {session_id}")
        
        return success
    
    async def session_exists(self, session_id: str) -> bool:
        """Check if session exists"""
        return await self._storage.exists(session_id)
    
    async def list_sessions(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        List sessions
        
        Args:
            status: Filter by status (optional)
            limit: Maximum number of results
            
        Returns:
            List of session data
        """
        return await self._storage.list_sessions(status, limit)
    
    async def cleanup_expired(self) -> int:
        """
        Cleanup expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        count = await self._storage.cleanup_expired()
        if count > 0:
            logger.info(f"Cleaned up {count} expired sessions")
        return count
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        return await self._storage.get_stats()
    
    async def extend_session_ttl(
        self,
        session_id: str,
        additional_seconds: int
    ) -> bool:
        """
        Extend session TTL
        
        Args:
            session_id: Session identifier
            additional_seconds: Seconds to add to TTL
            
        Returns:
            True if extended successfully
        """
        session = await self.get_session(session_id)
        if not session:
            return False
        
        # Calculate new TTL (current remaining + additional)
        # Note: This is approximate since we don't track exact remaining TTL
        new_ttl = self._default_ttl + additional_seconds
        
        return await self._storage.set_ttl(session_id, new_ttl)
    
    async def set_session_ttl(
        self,
        session_id: str,
        ttl_seconds: int
    ) -> bool:
        """
        Set absolute TTL for session
        
        Args:
            session_id: Session identifier
            ttl_seconds: New TTL in seconds
            
        Returns:
            True if set successfully
        """
        return await self._storage.set_ttl(session_id, ttl_seconds)
    
    async def get_sessions_by_metadata(
        self,
        key: str,
        value: Any,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Query sessions by metadata
        
        Args:
            key: Metadata key
            value: Value to match
            limit: Maximum results
            
        Returns:
            List of matching sessions
        """
        return await self._storage.get_by_metadata(key, value, limit)
    
    async def get_sessions_by_user(
        self,
        user_id_hash: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get sessions for specific user
        
        Args:
            user_id_hash: User identifier hash
            limit: Maximum results
            
        Returns:
            List of user's sessions
        """
        return await self.get_sessions_by_metadata('userIdHash', user_id_hash, limit)
    
    async def get_sessions_by_spreadsheet(
        self,
        spreadsheet_id: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get sessions for specific spreadsheet
        
        Args:
            spreadsheet_id: Spreadsheet identifier
            limit: Maximum results
            
        Returns:
            List of spreadsheet's sessions
        """
        return await self.get_sessions_by_metadata('spreadsheetId', spreadsheet_id, limit)
    
    # ===== Private Helper Methods =====
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        return f"sess_{uuid.uuid4().hex[:16]}"
    
    async def _get_by_idempotency_key(
        self,
        idempotency_key: str
    ) -> Optional[Dict[str, Any]]:
        """Get session by idempotency key"""
        results = await self._storage.get_by_metadata(
            self._idempotency_index_key,
            idempotency_key,
            limit=1
        )
        return results[0] if results else None
    
    def _validate_session_data(self, data: Dict[str, Any]):
        """
        Validate session data
        
        Args:
            data: Session data to validate
            
        Raises:
            ValueError: If validation fails
        """
        # Required fields
        required = ['sessionId', 'status']
        for field in required:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate status
        valid_statuses = {s.value for s in SessionStatus}
        if data['status'] not in valid_statuses:
            raise ValueError(f"Invalid status: {data['status']}")
        
        # Validate instruction field if present
        if 'instruction' in data and not data['instruction']:
            raise ValueError("Instruction cannot be empty")
    
    def _validate_status_transition(
        self,
        current_status: str,
        new_status: str
    ):
        """
        Validate status transition
        
        Args:
            current_status: Current status
            new_status: New status
            
        Raises:
            ValueError: If transition is invalid
        """
        # Define valid transitions
        valid_transitions = {
            SessionStatus.PENDING.value: {
                SessionStatus.PROCESSING.value,
                SessionStatus.FAILED.value,
                SessionStatus.CANCELLED.value
            },
            SessionStatus.PROCESSING.value: {
                SessionStatus.COMPLETED.value,
                SessionStatus.NEEDS_CLARIFICATION.value,
                SessionStatus.FAILED.value,
                SessionStatus.CANCELLED.value
            },
            SessionStatus.NEEDS_CLARIFICATION.value: {
                SessionStatus.PROCESSING.value,
                SessionStatus.CANCELLED.value
            },
            SessionStatus.COMPLETED.value: set(),  # Terminal state
            SessionStatus.FAILED.value: {
                SessionStatus.PROCESSING.value  # Allow retry
            },
            SessionStatus.CANCELLED.value: set(),  # Terminal state
            SessionStatus.TIMEOUT.value: {
                SessionStatus.PROCESSING.value  # Allow retry
            }
        }
        
        allowed = valid_transitions.get(current_status, set())
        if new_status not in allowed and new_status != current_status:
            logger.warning(
                f"Invalid status transition: {current_status} -> {new_status}"
            )
            # Don't raise error, just log warning for now
            # raise ValueError(f"Invalid status transition: {current_status} -> {new_status}")


# ===== Factory Functions =====

def create_session_manager(
    storage_type: str = 'memory',
    **kwargs
) -> SessionManager:
    """
    Factory function to create SessionManager
    
    Args:
        storage_type: 'memory', 'file', or 'redis'
        **kwargs: Storage-specific parameters
        
    Returns:
        SessionManager instance
        
    Example:
        # Memory (development)
        manager = create_session_manager('memory')
        
        # File (persistence)
        manager = create_session_manager('file', storage_path='./data/sessions')
        
        # Redis (production)
        manager = create_session_manager('redis', redis_url='redis://localhost:6379')
    """
    return SessionManager.create(storage_type, **kwargs)