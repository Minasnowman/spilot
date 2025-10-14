"""
Redis Storage - Production-grade distributed storage
For scalable, multi-server deployments
"""

import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import logging
from copy import deepcopy

from .base_storage import BaseSessionStorage

logger = logging.getLogger(__name__)


class RedisStorage(BaseSessionStorage):
    """
    Redis-based session storage
    
    Features:
    - Distributed/multi-server support
    - Persistent across restarts
    - Built-in TTL management
    - High performance
    - Scalable
    
    Requirements:
    - redis>=4.5.0 or redis[hiredis]>=4.5.0
    
    Use cases:
    - Production deployments
    - Multi-server setups
    - High concurrency
    - Cloud deployments
    """
    
    def __init__(
        self,
        redis_url: str = "redis://localhost:6379",
        default_ttl_seconds: int = 86400,
        key_prefix: str = "sheetcopilot:session:",
        fallback_to_memory: bool = True
    ):
        """
        Initialize Redis storage
        
        Args:
            redis_url: Redis connection URL
            default_ttl_seconds: Default TTL (24 hours)
            key_prefix: Prefix for Redis keys
            fallback_to_memory: Fallback to memory if Redis unavailable
        """
        self.redis_url = redis_url
        self._default_ttl = default_ttl_seconds
        self._key_prefix = key_prefix
        self._fallback_to_memory = fallback_to_memory
        self._redis_client = None
        self._fallback = None
        
        # Try to import redis
        try:
            import redis.asyncio as redis_async
            self._redis_module = redis_async
            self._redis_available = True
        except ImportError:
            logger.warning("redis package not installed, using in-memory fallback")
            self._redis_available = False
        
        # Initialize connection
        if self._redis_available:
            self._init_redis()
        else:
            self._init_fallback()
    
    def _init_redis(self):
        """Initialize Redis connection"""
        try:
            self._redis_client = self._redis_module.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=5
            )
            logger.info(f"Redis storage initialized: {self.redis_url}")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            if self._fallback_to_memory:
                self._init_fallback()
    
    def _init_fallback(self):
        """Initialize in-memory fallback"""
        from .memory_storage import InMemoryStorage
        self._fallback = InMemoryStorage(self._default_ttl)
        logger.warning("Using in-memory storage as fallback")
    
    def _make_key(self, session_id: str) -> str:
        """Generate Redis key for session"""
        return f"{self._key_prefix}{session_id}"
    
    def _make_metadata_key(self, key: str, value: Any) -> str:
        """Generate Redis key for metadata index"""
        return f"{self._key_prefix}meta:{key}:{value}"
    
    async def _ensure_connected(self) -> bool:
        """Ensure Redis is connected"""
        if self._fallback:
            return False
        
        try:
            await self._redis_client.ping()
            return True
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            if self._fallback_to_memory and not self._fallback:
                self._init_fallback()
            return False
    
    async def create(
        self,
        session_id: str,
        data: Dict[str, Any],
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """Create new session"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.create(session_id, data, ttl_seconds)
        
        if not await self._ensure_connected():
            return False
        
        try:
            key = self._make_key(session_id)
            ttl = ttl_seconds or self._default_ttl
            now = datetime.utcnow()
            
            # Check if already exists
            if await self._redis_client.exists(key):
                logger.warning(f"Session {session_id} already exists")
                return False
            
            session_data = {
                **deepcopy(data),
                '_created_at': now.isoformat(),
                '_updated_at': now.isoformat(),
                '_expires_at': (now + timedelta(seconds=ttl)).isoformat(),
                '_ttl': ttl
            }
            
            # Store session with TTL
            await self._redis_client.setex(
                key,
                ttl,
                json.dumps(session_data, default=str)
            )
            
            # Index metadata
            await self._index_metadata(session_id, data.get('metadata', {}), ttl)
            
            logger.debug(f"Session created in Redis: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create session in Redis: {e}")
            return False
    
    async def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.get(session_id)
        
        if not await self._ensure_connected():
            return None
        
        try:
            key = self._make_key(session_id)
            data = await self._redis_client.get(key)
            
            if not data:
                return None
            
            session = json.loads(data)
            
            # Return without internal fields
            return self._strip_internal_fields(session)
            
        except Exception as e:
            logger.error(f"Failed to get session from Redis: {e}")
            return None
    
    async def update(
        self,
        session_id: str,
        updates: Dict[str, Any],
        merge: bool = True
    ) -> bool:
        """Update session data"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.update(session_id, updates, merge)
        
        if not await self._ensure_connected():
            return False
        
        try:
            key = self._make_key(session_id)
            data = await self._redis_client.get(key)
            
            if not data:
                logger.warning(f"Session {session_id} not found for update")
                return False
            
            session = json.loads(data)
            
            # Update session
            if merge:
                for k, v in updates.items():
                    if k.startswith('_'):
                        continue
                    session[k] = v
            else:
                internal = {k: v for k, v in session.items() if k.startswith('_')}
                session.clear()
                session.update(internal)
                session.update(updates)
            
            session['_updated_at'] = datetime.utcnow().isoformat()
            
            # Get remaining TTL
            ttl = await self._redis_client.ttl(key)
            if ttl < 0:
                ttl = self._default_ttl
            
            # Save with updated TTL
            await self._redis_client.setex(
                key,
                ttl,
                json.dumps(session, default=str)
            )
            
            # Re-index metadata if changed
            if 'metadata' in updates:
                old_metadata = json.loads(data).get('metadata', {})
                await self._unindex_metadata(session_id, old_metadata)
                await self._index_metadata(session_id, updates['metadata'], ttl)
            
            logger.debug(f"Session updated in Redis: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update session in Redis: {e}")
            return False
    
    async def delete(self, session_id: str) -> bool:
        """Delete session"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.delete(session_id)
        
        if not await self._ensure_connected():
            return False
        
        try:
            key = self._make_key(session_id)
            
            # Get session to unindex metadata
            data = await self._redis_client.get(key)
            if data:
                session = json.loads(data)
                metadata = session.get('metadata', {})
                await self._unindex_metadata(session_id, metadata)
            
            # Delete session
            result = await self._redis_client.delete(key)
            
            logger.debug(f"Session deleted from Redis: {session_id}")
            return result > 0
            
        except Exception as e:
            logger.error(f"Failed to delete session from Redis: {e}")
            return False
    
    async def exists(self, session_id: str) -> bool:
        """Check if session exists"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.exists(session_id)
        
        if not await self._ensure_connected():
            return False
        
        try:
            key = self._make_key(session_id)
            return await self._redis_client.exists(key) > 0
        except Exception as e:
            logger.error(f"Failed to check session existence: {e}")
            return False
    
    async def list_sessions(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List sessions"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.list_sessions(status, limit)
        
        if not await self._ensure_connected():
            return []
        
        try:
            # Scan for session keys
            sessions = []
            pattern = f"{self._key_prefix}*"
            
            cursor = 0
            while True:
                cursor, keys = await self._redis_client.scan(
                    cursor,
                    match=pattern,
                    count=100
                )
                
                for key in keys:
                    if len(sessions) >= limit:
                        break
                    
                    # Skip metadata keys
                    if ':meta:' in key:
                        continue
                    
                    try:
                        data = await self._redis_client.get(key)
                        if data:
                            session = json.loads(data)
                            
                            # Filter by status
                            if status and session.get('status') != status:
                                continue
                            
                            session_id = key.replace(self._key_prefix, '')
                            sessions.append({
                                'sessionId': session_id,
                                **self._strip_internal_fields(session)
                            })
                    except Exception:
                        continue
                
                if cursor == 0 or len(sessions) >= limit:
                    break
            
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to list sessions: {e}")
            return []
    
    async def cleanup_expired(self) -> int:
        """Cleanup expired sessions (Redis handles this automatically)"""
        # Redis auto-expires keys with TTL
        logger.info("Redis handles TTL expiration automatically")
        return 0
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        # Fallback if Redis unavailable
        if self._fallback:
            stats = await self._fallback.get_stats()
            stats['redis_fallback'] = True
            return stats
        
        if not await self._ensure_connected():
            return {'error': 'Redis not connected'}
        
        try:
            # Count sessions
            pattern = f"{self._key_prefix}*"
            cursor = 0
            total = 0
            
            while True:
                cursor, keys = await self._redis_client.scan(
                    cursor,
                    match=pattern,
                    count=1000
                )
                # Exclude metadata keys
                total += len([k for k in keys if ':meta:' not in k])
                
                if cursor == 0:
                    break
            
            # Get Redis info
            info = await self._redis_client.info('memory')
            
            return {
                'storage_type': 'redis',
                'redis_url': self.redis_url,
                'total_sessions': total,
                'default_ttl_seconds': self._default_ttl,
                'used_memory': info.get('used_memory_human', 'N/A'),
                'connected_clients': info.get('connected_clients', 0)
            }
            
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {'error': str(e)}
    
    async def set_ttl(self, session_id: str, ttl_seconds: int) -> bool:
        """Update TTL for session"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.set_ttl(session_id, ttl_seconds)
        
        if not await self._ensure_connected():
            return False
        
        try:
            key = self._make_key(session_id)
            result = await self._redis_client.expire(key, ttl_seconds)
            
            if result:
                # Update _ttl in session data
                data = await self._redis_client.get(key)
                if data:
                    session = json.loads(data)
                    now = datetime.utcnow()
                    session['_ttl'] = ttl_seconds
                    session['_expires_at'] = (now + timedelta(seconds=ttl_seconds)).isoformat()
                    session['_updated_at'] = now.isoformat()
                    
                    await self._redis_client.setex(
                        key,
                        ttl_seconds,
                        json.dumps(session, default=str)
                    )
                
                logger.debug(f"TTL updated for {session_id}: {ttl_seconds}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to set TTL: {e}")
            return False
    
    async def get_by_metadata(
        self,
        key: str,
        value: Any,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Query sessions by metadata"""
        # Fallback if Redis unavailable
        if self._fallback:
            return await self._fallback.get_by_metadata(key, value, limit)
        
        if not await self._ensure_connected():
            return []
        
        try:
            # Get session IDs from metadata index
            meta_key = self._make_metadata_key(key, value)
            session_ids = await self._redis_client.smembers(meta_key)
            
            results = []
            for session_id in list(session_ids)[:limit]:
                session = await self.get(session_id)
                if session:
                    results.append({
                        'sessionId': session_id,
                        **session
                    })
            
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
    
    async def _index_metadata(
        self,
        session_id: str,
        metadata: Dict[str, Any],
        ttl: int
    ):
        """Add session to metadata indexes"""
        try:
            for key, value in metadata.items():
                meta_key = self._make_metadata_key(key, value)
                await self._redis_client.sadd(meta_key, session_id)
                await self._redis_client.expire(meta_key, ttl)
        except Exception as e:
            logger.warning(f"Failed to index metadata: {e}")
    
    async def _unindex_metadata(
        self,
        session_id: str,
        metadata: Dict[str, Any]
    ):
        """Remove session from metadata indexes"""
        try:
            for key, value in metadata.items():
                meta_key = self._make_metadata_key(key, value)
                await self._redis_client.srem(meta_key, session_id)
        except Exception as e:
            logger.warning(f"Failed to unindex metadata: {e}")
    
    async def close(self):
        """Close Redis connection"""
        if self._redis_client:
            await self._redis_client.close()
            logger.info("Redis connection closed")