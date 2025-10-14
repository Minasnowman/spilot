"""
In-Memory Storage - Simple dict-based storage with TTL
For development and testing
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import logging
from copy import deepcopy

from .base_storage import BaseSessionStorage

logger = logging.getLogger(__name__)


class InMemoryStorage(BaseSessionStorage):
    """
    In-memory session storage
    
    Features:
    - Fast access (dict-based)
    - TTL management
    - Auto-cleanup of expired sessions
    - Thread-safe operations
    - Suitable for development/testing
    
    Limitations:
    - Not persistent (data lost on restart)
    - Single-process only
    - Limited scalability
    """
    
    def __init__(self, default_ttl_seconds: int = 86400):
        """
        Initialize in-memory storage
        
        Args:
            default_ttl_seconds: Default TTL (24 hours)
        """
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._metadata_index: Dict[str, Dict[Any, List[str]]] = {}
        self._default_ttl = default_ttl_seconds
        self._lock = asyncio.Lock()
        self._cleanup_task = None
        
        logger.info(f"InMemoryStorage initialized (TTL: {default_ttl_seconds}s)")
    
    async def start_cleanup(self, interval_seconds: int = 300):
        """
        Start background cleanup task
        
        Args:
            interval_seconds: Cleanup interval (default: 5 minutes)
        """
        if self._cleanup_task is None:
            self._cleanup_task = asyncio.create_task(
                self._cleanup_loop(interval_seconds)
            )
            logger.info(f"Cleanup task started (interval: {interval_seconds}s)")
    
    async def stop_cleanup(self):
        """Stop background cleanup task"""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
            self._cleanup_task = None
            logger.info("Cleanup task stopped")
    
    async def create(
        self,
        session_id: str,
        data: Dict[str, Any],
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """Create new session"""
        async with self._lock:
            if session_id in self._sessions:
                logger.warning(f"Session {session_id} already exists")
                return False
            
            ttl = ttl_seconds or self._default_ttl
            now = datetime.utcnow()
            
            session_data = {
                **deepcopy(data),
                '_created_at': now,
                '_updated_at': now,
                '_expires_at': now + timedelta(seconds=ttl),
                '_ttl': ttl
            }
            
            self._sessions[session_id] = session_data
            
            # Index metadata
            self._index_metadata(session_id, data.get('metadata', {}))
            
            logger.debug(f"Session created: {session_id}")
            return True
    
    async def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        async with self._lock:
            session = self._sessions.get(session_id)
            
            if not session:
                return None
            
            # Check expiration
            if datetime.utcnow() > session['_expires_at']:
                logger.debug(f"Session {session_id} expired")
                await self._delete_internal(session_id)
                return None
            
            # Return copy without internal fields
            return self._strip_internal_fields(session)
    
    async def update(
        self,
        session_id: str,
        updates: Dict[str, Any],
        merge: bool = True
    ) -> bool:
        """Update session data"""
        async with self._lock:
            session = self._sessions.get(session_id)
            
            if not session:
                logger.warning(f"Session {session_id} not found for update")
                return False
            
            # Check expiration
            if datetime.utcnow() > session['_expires_at']:
                logger.debug(f"Session {session_id} expired during update")
                await self._delete_internal(session_id)
                return False
            
            if merge:
                # Merge updates
                for key, value in updates.items():
                    if key.startswith('_'):
                        continue  # Skip internal fields
                    session[key] = value
            else:
                # Replace (keep internal fields)
                internal = {k: v for k, v in session.items() if k.startswith('_')}
                session.clear()
                session.update(internal)
                session.update(updates)
            
            session['_updated_at'] = datetime.utcnow()
            
            # Re-index metadata if changed
            if 'metadata' in updates:
                self._reindex_metadata(session_id, updates['metadata'])
            
            logger.debug(f"Session updated: {session_id}")
            return True
    
    async def delete(self, session_id: str) -> bool:
        """Delete session"""
        async with self._lock:
            return await self._delete_internal(session_id)
    
    async def _delete_internal(self, session_id: str) -> bool:
        """Internal delete (no lock)"""
        session = self._sessions.pop(session_id, None)
        
        if not session:
            return False
        
        # Remove from metadata index
        metadata = session.get('metadata', {})
        self._unindex_metadata(session_id, metadata)
        
        logger.debug(f"Session deleted: {session_id}")
        return True
    
    async def exists(self, session_id: str) -> bool:
        """Check if session exists"""
        session = await self.get(session_id)
        return session is not None
    
    async def list_sessions(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List sessions"""
        async with self._lock:
            sessions = []
            
            for sid, session in list(self._sessions.items())[:limit]:
                # Check expiration
                if datetime.utcnow() > session['_expires_at']:
                    continue
                
                # Filter by status
                if status and session.get('status') != status:
                    continue
                
                sessions.append({
                    'sessionId': sid,
                    **self._strip_internal_fields(session)
                })
            
            return sessions
    
    async def cleanup_expired(self) -> int:
        """Cleanup expired sessions"""
        async with self._lock:
            now = datetime.utcnow()
            expired = [
                sid for sid, session in self._sessions.items()
                if now > session['_expires_at']
            ]
            
            for session_id in expired:
                await self._delete_internal(session_id)
            
            if expired:
                logger.info(f"Cleaned up {len(expired)} expired sessions")
            
            return len(expired)
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        async with self._lock:
            now = datetime.utcnow()
            total = len(self._sessions)
            active = sum(
                1 for s in self._sessions.values()
                if now <= s['_expires_at']
            )
            expired = total - active
            
            # Status breakdown
            status_counts = {}
            for session in self._sessions.values():
                if now <= session['_expires_at']:
                    status = session.get('status', 'unknown')
                    status_counts[status] = status_counts.get(status, 0) + 1
            
            return {
                'storage_type': 'memory',
                'total_sessions': total,
                'active_sessions': active,
                'expired_sessions': expired,
                'status_breakdown': status_counts,
                'default_ttl_seconds': self._default_ttl,
                'metadata_indexes': len(self._metadata_index)
            }
    
    async def set_ttl(self, session_id: str, ttl_seconds: int) -> bool:
        """Update TTL for session"""
        async with self._lock:
            session = self._sessions.get(session_id)
            
            if not session:
                return False
            
            now = datetime.utcnow()
            session['_expires_at'] = now + timedelta(seconds=ttl_seconds)
            session['_ttl'] = ttl_seconds
            session['_updated_at'] = now
            
            logger.debug(f"TTL updated for {session_id}: {ttl_seconds}s")
            return True
    
    async def get_by_metadata(
        self,
        key: str,
        value: Any,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Query sessions by metadata"""
        async with self._lock:
            if key not in self._metadata_index:
                return []
            
            session_ids = self._metadata_index[key].get(value, [])
            results = []
            
            for session_id in session_ids[:limit]:
                session = self._sessions.get(session_id)
                if session and datetime.utcnow() <= session['_expires_at']:
                    results.append({
                        'sessionId': session_id,
                        **self._strip_internal_fields(session)
                    })
            
            return results
    
    # ===== Helper Methods =====
    
    def _strip_internal_fields(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Remove internal fields from session data"""
        return {
            k: v for k, v in session.items()
            if not k.startswith('_')
        }
    
    def _index_metadata(self, session_id: str, metadata: Dict[str, Any]):
        """Add session to metadata index"""
        for key, value in metadata.items():
            if key not in self._metadata_index:
                self._metadata_index[key] = {}
            
            if value not in self._metadata_index[key]:
                self._metadata_index[key][value] = []
            
            if session_id not in self._metadata_index[key][value]:
                self._metadata_index[key][value].append(session_id)
    
    def _unindex_metadata(self, session_id: str, metadata: Dict[str, Any]):
        """Remove session from metadata index"""
        for key, value in metadata.items():
            if key in self._metadata_index and value in self._metadata_index[key]:
                try:
                    self._metadata_index[key][value].remove(session_id)
                    if not self._metadata_index[key][value]:
                        del self._metadata_index[key][value]
                except ValueError:
                    pass
    
    def _reindex_metadata(self, session_id: str, new_metadata: Dict[str, Any]):
        """Re-index metadata for session"""
        session = self._sessions.get(session_id)
        if session:
            old_metadata = session.get('metadata', {})
            self._unindex_metadata(session_id, old_metadata)
            self._index_metadata(session_id, new_metadata)
    
    async def _cleanup_loop(self, interval_seconds: int):
        """Background cleanup loop"""
        while True:
            try:
                await asyncio.sleep(interval_seconds)
                await self.cleanup_expired()
            except asyncio.CancelledError:
                logger.info("Cleanup loop cancelled")
                break
            except Exception as e:
                logger.error(f"Cleanup loop error: {e}")