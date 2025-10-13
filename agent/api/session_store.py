"""
Session Store - In-memory + Redis support
TTL, idempotency, concurrent access handling
"""

import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseSessionStore(ABC):
    """Abstract base class untuk session store"""
    
    @abstractmethod
    async def create_session(self, request_data: Dict[str, Any], idempotency_key: Optional[str] = None) -> str:
        """Create new session, return session ID"""
        pass
    
    @abstractmethod
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        pass
    
    @abstractmethod
    async def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """Update session"""
        pass
    
    @abstractmethod
    async def delete_session(self, session_id: str) -> bool:
        """Delete session"""
        pass
    
    @abstractmethod
    async def get_session_by_idempotency_key(self, key: str) -> Optional[Dict[str, Any]]:
        """Get session by idempotency key"""
        pass


class InMemorySessionStore(BaseSessionStore):
    """
    In-memory session store (dev mode)
    Simple dict dengan TTL cleanup
    """
    
    def __init__(self, ttl_seconds: int = 86400):  # 24 hours default
        """
        Initialize in-memory store
        
        Args:
            ttl_seconds: Time to live untuk sessions
        """
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.idempotency_keys: Dict[str, str] = {}  # key -> session_id
        self.ttl_seconds = ttl_seconds
        self.lock = asyncio.Lock()
        
        # Start cleanup task
        asyncio.create_task(self._cleanup_expired())
        
        logger.info(f"InMemorySessionStore initialized (TTL: {ttl_seconds}s)")
    
    async def create_session(self, request_data: Dict[str, Any], idempotency_key: Optional[str] = None) -> str:
        """
        Create new session
        
        Args:
            request_data: Request data to store
            idempotency_key: Idempotency key (optional)
            
        Returns:
            Session ID
        """
        async with self.lock:
            # Check idempotency
            if idempotency_key and idempotency_key in self.idempotency_keys:
                existing_session_id = self.idempotency_keys[idempotency_key]
                logger.info(f"Idempotency hit: returning existing session {existing_session_id}")
                return existing_session_id
            
            # Generate session ID
            session_id = f"sess_{uuid.uuid4().hex[:16]}"
            
            # Create session
            session = {
                'sessionId': session_id,
                'status': 'pending',
                'request': request_data,
                'createdAt': datetime.utcnow(),
                'expiresAt': datetime.utcnow() + timedelta(seconds=self.ttl_seconds),
                'updatedAt': datetime.utcnow(),
                'idempotencyKey': idempotency_key,
                'metadata': {}
            }
            
            self.sessions[session_id] = session
            
            if idempotency_key:
                self.idempotency_keys[idempotency_key] = session_id
            
            logger.info(f"Session created: {session_id}")
            return session_id
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session by ID
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None
        """
        async with self.lock:
            session = self.sessions.get(session_id)
            
            if not session:
                return None
            
            # Check expiration
            if datetime.utcnow() > session['expiresAt']:
                logger.info(f"Session {session_id} expired")
                del self.sessions[session_id]
                if session.get('idempotencyKey'):
                    self.idempotency_keys.pop(session['idempotencyKey'], None)
                return None
            
            return session
    
    async def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update session
        
        Args:
            session_id: Session ID
            updates: Dict of fields to update
            
        Returns:
            True if updated
        """
        async with self.lock:
            session = self.sessions.get(session_id)
            
            if not session:
                return False
            
            # Update fields
            for key, value in updates.items():
                session[key] = value
            
            session['updatedAt'] = datetime.utcnow()
            
            logger.debug(f"Session {session_id} updated")
            return True
    
    async def delete_session(self, session_id: str) -> bool:
        """
        Delete session
        
        Args:
            session_id: Session ID
            
        Returns:
            True if deleted
        """
        async with self.lock:
            session = self.sessions.pop(session_id, None)
            
            if not session:
                return False
            
            # Remove idempotency key
            if session.get('idempotencyKey'):
                self.idempotency_keys.pop(session['idempotencyKey'], None)
            
            logger.info(f"Session {session_id} deleted")
            return True
    
    async def get_session_by_idempotency_key(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Get session by idempotency key
        
        Args:
            key: Idempotency key
            
        Returns:
            Session data or None
        """
        async with self.lock:
            session_id = self.idempotency_keys.get(key)
            if session_id:
                return await self.get_session(session_id)
            return None
    
    async def _cleanup_expired(self):
        """Background task untuk cleanup expired sessions"""
        while True:
            try:
                await asyncio.sleep(300)  # Run every 5 minutes
                
                async with self.lock:
                    now = datetime.utcnow()
                    expired = [
                        sid for sid, session in self.sessions.items()
                        if now > session['expiresAt']
                    ]
                    
                    for session_id in expired:
                        session = self.sessions.pop(session_id)
                        if session.get('idempotencyKey'):
                            self.idempotency_keys.pop(session['idempotencyKey'], None)
                    
                    if expired:
                        logger.info(f"Cleaned up {len(expired)} expired sessions")
                        
            except Exception as e:
                logger.error(f"Cleanup task error: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get store statistics"""
        return {
            'type': 'in_memory',
            'total_sessions': len(self.sessions),
            'total_idempotency_keys': len(self.idempotency_keys),
            'ttl_seconds': self.ttl_seconds
        }


class RedisSessionStore(BaseSessionStore):
    """
    Redis-based session store (production)
    Persistent, scalable, distributed
    """
    
    def __init__(self, redis_url: str, ttl_seconds: int = 86400):
        """
        Initialize Redis store
        
        Args:
            redis_url: Redis connection URL
            ttl_seconds: Time to live
        """
        self.redis_url = redis_url
        self.ttl_seconds = ttl_seconds
        
        # TODO: Initialize Redis client (redis-py or aioredis)
        # For now, fallback to in-memory
        logger.warning("Redis not implemented yet, using in-memory fallback")
        self.fallback = InMemorySessionStore(ttl_seconds)
    
    async def create_session(self, request_data: Dict[str, Any], idempotency_key: Optional[str] = None) -> str:
        """Create session in Redis"""
        # TODO: Implement Redis
        return await self.fallback.create_session(request_data, idempotency_key)
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session from Redis"""
        # TODO: Implement Redis
        return await self.fallback.get_session(session_id)
    
    async def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """Update session in Redis"""
        # TODO: Implement Redis
        return await self.fallback.update_session(session_id, updates)
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete session from Redis"""
        # TODO: Implement Redis
        return await self.fallback.delete_session(session_id)
    
    async def get_session_by_idempotency_key(self, key: str) -> Optional[Dict[str, Any]]:
        """Get session by idempotency key from Redis"""
        # TODO: Implement Redis
        return await self.fallback.get_session_by_idempotency_key(key)


def create_session_store(store_type: str = 'memory', **kwargs) -> BaseSessionStore:
    """
    Factory untuk create session store
    
    Args:
        store_type: 'memory' or 'redis'
        **kwargs: Additional params (redis_url, ttl_seconds, etc)
        
    Returns:
        Session store instance
    """
    if store_type == 'redis':
        redis_url = kwargs.get('redis_url', 'redis://localhost:6379')
        ttl = kwargs.get('ttl_seconds', 86400)
        return RedisSessionStore(redis_url, ttl)
    else:
        ttl = kwargs.get('ttl_seconds', 86400)
        return InMemorySessionStore(ttl)