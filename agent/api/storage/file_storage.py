"""
File-based Storage - JSON file persistence
Simple fallback for single-server deployments
"""

import asyncio
import json
import os
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from pathlib import Path
import logging
import aiofiles
from copy import deepcopy

from .base_storage import BaseSessionStorage

logger = logging.getLogger(__name__)


class FileStorage(BaseSessionStorage):
    """
    File-based session storage
    
    Features:
    - Persistent across restarts
    - JSON file per session
    - Directory-based organization
    - TTL management
    - Metadata indexing
    
    Limitations:
    - Single-server only
    - Not suitable for high concurrency
    - Slower than in-memory
    
    Use cases:
    - Development with persistence
    - Small deployments
    - Fallback when Redis unavailable
    """
    
    def __init__(
        self,
        storage_path: str = "./data/sessions",
        default_ttl_seconds: int = 86400
    ):
        """
        Initialize file storage
        
        Args:
            storage_path: Directory to store session files
            default_ttl_seconds: Default TTL (24 hours)
        """
        self.storage_path = Path(storage_path)
        self._default_ttl = default_ttl_seconds
        self._lock = asyncio.Lock()
        self._cleanup_task = None
        
        # Create storage directory
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"FileStorage initialized at {self.storage_path}")
    
    async def start_cleanup(self, interval_seconds: int = 300):
        """Start background cleanup task"""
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
    
    def _get_session_path(self, session_id: str) -> Path:
        """Get file path for session"""
        return self.storage_path / f"{session_id}.json"
    
    async def create(
        self,
        session_id: str,
        data: Dict[str, Any],
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """Create new session"""
        session_path = self._get_session_path(session_id)
        
        if session_path.exists():
            logger.warning(f"Session {session_id} already exists")
            return False
        
        ttl = ttl_seconds or self._default_ttl
        now = datetime.utcnow()
        
        session_data = {
            **deepcopy(data),
            '_created_at': now.isoformat(),
            '_updated_at': now.isoformat(),
            '_expires_at': (now + timedelta(seconds=ttl)).isoformat(),
            '_ttl': ttl
        }
        
        try:
            async with aiofiles.open(session_path, 'w') as f:
                await f.write(json.dumps(session_data, indent=2, default=str))
            
            logger.debug(f"Session created: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create session {session_id}: {e}")
            return False
    
    async def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            return None
        
        try:
            async with aiofiles.open(session_path, 'r') as f:
                content = await f.read()
                session = json.loads(content)
            
            # Check expiration
            expires_at = datetime.fromisoformat(session['_expires_at'])
            if datetime.utcnow() > expires_at:
                logger.debug(f"Session {session_id} expired")
                await self.delete(session_id)
                return None
            
            # Convert ISO strings back to datetime for internal fields
            session['_created_at'] = datetime.fromisoformat(session['_created_at'])
            session['_updated_at'] = datetime.fromisoformat(session['_updated_at'])
            session['_expires_at'] = expires_at
            
            # Return without internal fields
            return self._strip_internal_fields(session)
            
        except Exception as e:
            logger.error(f"Failed to get session {session_id}: {e}")
            return None
    
    async def update(
        self,
        session_id: str,
        updates: Dict[str, Any],
        merge: bool = True
    ) -> bool:
        """Update session data"""
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            logger.warning(f"Session {session_id} not found for update")
            return False
        
        try:
            # Read existing session
            async with aiofiles.open(session_path, 'r') as f:
                content = await f.read()
                session = json.loads(content)
            
            # Check expiration
            expires_at = datetime.fromisoformat(session['_expires_at'])
            if datetime.utcnow() > expires_at:
                logger.debug(f"Session {session_id} expired during update")
                await self.delete(session_id)
                return False
            
            # Update session
            if merge:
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
            
            session['_updated_at'] = datetime.utcnow().isoformat()
            
            # Write back
            async with aiofiles.open(session_path, 'w') as f:
                await f.write(json.dumps(session, indent=2, default=str))
            
            logger.debug(f"Session updated: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update session {session_id}: {e}")
            return False
    
    async def delete(self, session_id: str) -> bool:
        """Delete session"""
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            return False
        
        try:
            session_path.unlink()
            logger.debug(f"Session deleted: {session_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False
    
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
        sessions = []
        
        try:
            session_files = list(self.storage_path.glob("sess_*.json"))[:limit]
            
            for session_file in session_files:
                try:
                    async with aiofiles.open(session_file, 'r') as f:
                        content = await f.read()
                        session = json.loads(content)
                    
                    # Check expiration
                    expires_at = datetime.fromisoformat(session['_expires_at'])
                    if datetime.utcnow() > expires_at:
                        continue
                    
                    # Filter by status
                    if status and session.get('status') != status:
                        continue
                    
                    session_id = session_file.stem
                    sessions.append({
                        'sessionId': session_id,
                        **self._strip_internal_fields(session)
                    })
                    
                except Exception as e:
                    logger.warning(f"Failed to read session file {session_file}: {e}")
                    continue
            
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to list sessions: {e}")
            return []
    
    async def cleanup_expired(self) -> int:
        """Cleanup expired sessions"""
        cleaned = 0
        now = datetime.utcnow()
        
        try:
            for session_file in self.storage_path.glob("sess_*.json"):
                try:
                    async with aiofiles.open(session_file, 'r') as f:
                        content = await f.read()
                        session = json.loads(content)
                    
                    expires_at = datetime.fromisoformat(session['_expires_at'])
                    if now > expires_at:
                        session_file.unlink()
                        cleaned += 1
                        
                except Exception as e:
                    logger.warning(f"Failed to check/delete {session_file}: {e}")
            
            if cleaned > 0:
                logger.info(f"Cleaned up {cleaned} expired sessions")
            
            return cleaned
            
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
            return 0
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        total = 0
        active = 0
        expired = 0
        status_counts = {}
        now = datetime.utcnow()
        
        try:
            for session_file in self.storage_path.glob("sess_*.json"):
                total += 1
                try:
                    async with aiofiles.open(session_file, 'r') as f:
                        content = await f.read()
                        session = json.loads(content)
                    
                    expires_at = datetime.fromisoformat(session['_expires_at'])
                    if now <= expires_at:
                        active += 1
                        status = session.get('status', 'unknown')
                        status_counts[status] = status_counts.get(status, 0) + 1
                    else:
                        expired += 1
                        
                except Exception:
                    pass
            
            return {
                'storage_type': 'file',
                'storage_path': str(self.storage_path),
                'total_sessions': total,
                'active_sessions': active,
                'expired_sessions': expired,
                'status_breakdown': status_counts,
                'default_ttl_seconds': self._default_ttl
            }
            
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {'error': str(e)}
    
    async def set_ttl(self, session_id: str, ttl_seconds: int) -> bool:
        """Update TTL for session"""
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            return False
        
        try:
            async with aiofiles.open(session_path, 'r') as f:
                content = await f.read()
                session = json.loads(content)
            
            now = datetime.utcnow()
            session['_expires_at'] = (now + timedelta(seconds=ttl_seconds)).isoformat()
            session['_ttl'] = ttl_seconds
            session['_updated_at'] = now.isoformat()
            
            async with aiofiles.open(session_path, 'w') as f:
                await f.write(json.dumps(session, indent=2, default=str))
            
            logger.debug(f"TTL updated for {session_id}: {ttl_seconds}s")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update TTL for {session_id}: {e}")
            return False
    
    async def get_by_metadata(
        self,
        key: str,
        value: Any,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Query sessions by metadata"""
        results = []
        now = datetime.utcnow()
        
        try:
            for session_file in self.storage_path.glob("sess_*.json"):
                if len(results) >= limit:
                    break
                
                try:
                    async with aiofiles.open(session_file, 'r') as f:
                        content = await f.read()
                        session = json.loads(content)
                    
                    # Check expiration
                    expires_at = datetime.fromisoformat(session['_expires_at'])
                    if now > expires_at:
                        continue
                    
                    # Check metadata
                    metadata = session.get('metadata', {})
                    if metadata.get(key) == value:
                        session_id = session_file.stem
                        results.append({
                            'sessionId': session_id,
                            **self._strip_internal_fields(session)
                        })
                        
                except Exception:
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to query by metadata: {e}")
            return []
    
    # ===== Helper Methods =====
    
    def _strip_internal_fields(self, session: Dict[str, Any]) -> Dict[str, Any]:
        """Remove internal fields from session data"""
        return {
            k: v for k, v in session.items()
            if not k.startswith('_')
        }
    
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