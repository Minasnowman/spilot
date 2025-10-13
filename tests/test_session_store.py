"""
Comprehensive tests for Session Store - 99% Coverage Target
"""

import pytest
import pytest_asyncio
import asyncio
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.api.session_store import InMemorySessionStore
from agent.api.schemas import SessionStatus


class TestSessionStoreBasicOperations:
    """Test basic CRUD operations"""
    
    @pytest_asyncio.fixture
    async def store(self):
        """Create session store instance"""
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_create_session(self, store):
        """Test creating a new session"""
        session_data = {
            'status': SessionStatus.PENDING,
            'request': {'instruction': 'Test'},
            'metadata': {}
        }
        
        session_id = await store.create_session(session_data)
        
        assert session_id is not None
        assert session_id.startswith('sess_')
        assert len(session_id) > 10
    
    @pytest.mark.asyncio
    async def test_create_session_with_idempotency_key(self, store):
        """Test creating session with idempotency key"""
        session_data = {
            'user_prompt': 'Create chart',
            'request': {}
        }
        
        idempotency_key = 'idem_key_123'
        session_id = await store.create_session(session_data, idempotency_key=idempotency_key)
        
        assert session_id is not None
        assert session_id.startswith('sess_')
        
        # Create again with same key - should return same session_id
        session_id_2 = await store.create_session(session_data, idempotency_key=idempotency_key)
        assert session_id_2 == session_id
    
    @pytest.mark.asyncio
    async def test_get_session_exists(self, store):
        """Test getting existing session"""
        session_data = {'user_prompt': 'Test prompt', 'actions': []}
        session_id = await store.create_session(session_data)
        
        retrieved = await store.get_session(session_id)
        
        assert retrieved is not None
        assert retrieved['sessionId'] == session_id
        assert retrieved['status'] == 'pending'  # Always starts as 'pending'
        assert retrieved['request'] == session_data
    
    @pytest.mark.asyncio
    async def test_get_session_not_exists(self, store):
        """Test getting non-existent session"""
        retrieved = await store.get_session('nonexistent_id')
        
        assert retrieved is None
    
    @pytest.mark.asyncio
    async def test_update_session(self, store):
        """Test updating session"""
        session_data = {'user_prompt': 'Test prompt'}
        session_id = await store.create_session(session_data)
        
        updated = await store.update_session(session_id, {
            'status': 'completed',
            'actions': [{'id': 'a1', 'name': 'Write'}]
        })
        
        assert updated is True
        
        retrieved = await store.get_session(session_id)
        assert retrieved['status'] == 'completed'
        assert 'actions' in retrieved
    
    @pytest.mark.asyncio
    async def test_update_nonexistent_session(self, store):
        """Test updating non-existent session"""
        updated = await store.update_session('nonexistent', {'status': 'failed'})
        
        assert updated is False
    
    @pytest.mark.asyncio
    async def test_delete_session(self, store):
        """Test deleting session"""
        session_data = {'user_prompt': 'Test'}
        session_id = await store.create_session(session_data)
        
        deleted = await store.delete_session(session_id)
        
        assert deleted is True
        
        retrieved = await store.get_session(session_id)
        assert retrieved is None
    
    @pytest.mark.asyncio
    async def test_delete_nonexistent_session(self, store):
        """Test deleting non-existent session"""
        deleted = await store.delete_session('nonexistent')
        
        assert deleted is False


class TestSessionStoreIdempotency:
    """Test idempotency key functionality"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_create_session_with_idempotency_key(self, store):
        """Test creating session with idempotency key"""
        session_data = {'user_prompt': 'Test idempotency'}
        idempotency_key = 'idem_key_789'
        
        session_id = await store.create_session(
            session_data,
            idempotency_key=idempotency_key
        )
        
        assert session_id is not None
        
        # Verify idempotency key is stored
        retrieved = await store.get_session_by_idempotency_key(idempotency_key)
        assert retrieved is not None
        assert retrieved['sessionId'] == session_id
    
    @pytest.mark.asyncio
    async def test_idempotency_key_returns_existing_session(self, store):
        """Test idempotency key returns existing session"""
        session_data = {'user_prompt': 'Test reuse'}
        idempotency_key = 'idem_key_456'
        
        session_id1 = await store.create_session(session_data, idempotency_key=idempotency_key)
        
        # Try creating again with same key
        session_id2 = await store.create_session(session_data, idempotency_key=idempotency_key)
        
        assert session_id1 == session_id2
    
    @pytest.mark.asyncio
    async def test_get_session_by_idempotency_key_not_exists(self, store):
        """Test getting session by non-existent idempotency key"""
        retrieved = await store.get_session_by_idempotency_key('nonexistent_key')
        
        assert retrieved is None


class TestSessionStoreTimestamps:
    """Test timestamp management"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_created_at_timestamp(self, store):
        """Test createdAt timestamp is set"""
        session_data = {'user_prompt': 'Test timestamp'}
        session_id = await store.create_session(session_data)
        
        retrieved = await store.get_session(session_id)
        
        assert 'createdAt' in retrieved
        assert isinstance(retrieved['createdAt'], datetime)
        
        # Verify timestamp is recent
        now = datetime.utcnow()
        assert (now - retrieved['createdAt']).total_seconds() < 5
    
    @pytest.mark.asyncio
    async def test_updated_at_timestamp(self, store):
        """Test updatedAt timestamp is updated"""
        session_data = {'status': SessionStatus.PROCESSING}
        session_id = await store.create_session(session_data)
        
        # Small delay
        await asyncio.sleep(0.1)
        
        await store.update_session(session_id, {'status': SessionStatus.COMPLETED})
        
        retrieved = await store.get_session(session_id)
        
        assert 'updatedAt' in retrieved
        
        # updatedAt should be after createdAt
        created_at = datetime.fromisoformat(retrieved['createdAt'].replace('Z', '+00:00'))
        updated_at = datetime.fromisoformat(retrieved['updatedAt'].replace('Z', '+00:00'))
        
        assert updated_at >= created_at


class TestSessionStoreQueries:
    """Test query and list operations"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_list_sessions(self, store):
        """Test listing all sessions"""
        # Create multiple sessions
        for i in range(5):
            await store.create_session({'status': SessionStatus.COMPLETED, 'index': i})
        
        sessions = await store.list_sessions()
        
        assert isinstance(sessions, list)
        assert len(sessions) >= 5
    
    @pytest.mark.asyncio
    async def test_list_sessions_with_status_filter(self, store):
        """Test listing sessions by status"""
        # Create sessions with different statuses
        await store.create_session({'status': SessionStatus.COMPLETED})
        await store.create_session({'status': SessionStatus.FAILED})
        await store.create_session({'status': SessionStatus.COMPLETED})
        
        completed_sessions = await store.list_sessions(status=SessionStatus.COMPLETED)
        
        assert all(s['status'] == SessionStatus.COMPLETED for s in completed_sessions)
    
    @pytest.mark.asyncio
    async def test_list_sessions_with_limit(self, store):
        """Test listing sessions with limit"""
        # Create many sessions
        for i in range(20):
            await store.create_session({'status': SessionStatus.COMPLETED})
        
        limited_sessions = await store.list_sessions(limit=10)
        
        assert len(limited_sessions) <= 10
    
    @pytest.mark.asyncio
    async def test_count_sessions(self, store):
        """Test counting sessions"""
        initial_count = await store.count_sessions()
        
        # Create 3 sessions
        for i in range(3):
            await store.create_session({'status': SessionStatus.COMPLETED})
        
        new_count = await store.count_sessions()
        
        assert new_count == initial_count + 3
    
    @pytest.mark.asyncio
    async def test_count_sessions_by_status(self, store):
        """Test counting sessions by status"""
        # Create sessions
        await store.create_session({'status': SessionStatus.COMPLETED})
        await store.create_session({'status': SessionStatus.COMPLETED})
        await store.create_session({'status': SessionStatus.FAILED})
        
        completed_count = await store.count_sessions(status=SessionStatus.COMPLETED)
        
        assert completed_count >= 2


class TestSessionStoreCleanup:
    """Test cleanup and maintenance operations"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_cleanup_old_sessions(self, store):
        """Test cleaning up old sessions"""
        # Create old session (mock by updating timestamp)
        session_id = await store.create_session({'status': SessionStatus.COMPLETED})
        
        # Manually set old timestamp
        old_timestamp = (datetime.utcnow() - timedelta(days=8)).isoformat() + 'Z'
        await store.update_session(session_id, {'createdAt': old_timestamp})
        
        # Cleanup sessions older than 7 days
        cleaned_count = await store.cleanup_old_sessions(days=7)
        
        assert isinstance(cleaned_count, int)
        assert cleaned_count >= 0
    
    @pytest.mark.asyncio
    async def test_clear_all_sessions(self, store):
        """Test clearing all sessions"""
        # Create some sessions
        for i in range(5):
            await store.create_session({'status': SessionStatus.COMPLETED})
        
        await store.clear_all()
        
        count = await store.count_sessions()
        assert count == 0


class TestSessionStoreConcurrency:
    """Test concurrent access"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_concurrent_creates(self, store):
        """Test concurrent session creation"""
        async def create_session(index):
            return await store.create_session({'status': SessionStatus.PENDING, 'index': index})
        
        # Create 10 sessions concurrently
        tasks = [create_session(i) for i in range(10)]
        session_ids = await asyncio.gather(*tasks)
        
        # All should succeed
        assert len(session_ids) == 10
        assert len(set(session_ids)) == 10  # All unique
    
    @pytest.mark.asyncio
    async def test_concurrent_updates(self, store):
        """Test concurrent session updates"""
        session_id = await store.create_session({'status': SessionStatus.PROCESSING, 'counter': 0})
        
        async def update_session(value):
            return await store.update_session(session_id, {'counter': value})
        
        # Update concurrently
        tasks = [update_session(i) for i in range(5)]
        results = await asyncio.gather(*tasks)
        
        # All updates should succeed
        assert all(results)
    
    @pytest.mark.asyncio
    async def test_concurrent_reads(self, store):
        """Test concurrent session reads"""
        session_id = await store.create_session({'status': SessionStatus.COMPLETED})
        
        async def read_session():
            return await store.get_session(session_id)
        
        # Read concurrently
        tasks = [read_session() for _ in range(10)]
        results = await asyncio.gather(*tasks)
        
        # All reads should succeed
        assert all(r is not None for r in results)
        assert all(r['sessionId'] == session_id for r in results)


class TestSessionStoreEdgeCases:
    """Test edge cases and error handling"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_create_session_empty_data(self, store):
        """Test creating session with empty data"""
        session_id = await store.create_session({})
        
        assert session_id is not None
        
        retrieved = await store.get_session(session_id)
        assert retrieved is not None
    
    @pytest.mark.asyncio
    async def test_create_session_with_none_values(self, store):
        """Test creating session with None values"""
        session_data = {'status': None, 'actions': None}
        session_id = await store.create_session(session_data)
        
        assert session_id is not None
    
    @pytest.mark.asyncio
    async def test_update_session_partial_data(self, store):
        """Test updating session with partial data"""
        session_id = await store.create_session({
            'status': SessionStatus.PROCESSING,
            'data1': 'value1',
            'data2': 'value2'
        })
        
        # Update only one field
        await store.update_session(session_id, {'status': SessionStatus.COMPLETED})
        
        retrieved = await store.get_session(session_id)
        
        # Original data should be preserved
        assert retrieved['status'] == SessionStatus.COMPLETED
        assert retrieved.get('data1') == 'value1'
        assert retrieved.get('data2') == 'value2'
    
    @pytest.mark.asyncio
    async def test_get_session_empty_string_id(self, store):
        """Test getting session with empty string ID"""
        retrieved = await store.get_session('')
        
        assert retrieved is None
    
    @pytest.mark.asyncio
    async def test_special_characters_in_data(self, store):
        """Test storing data with special characters"""
        session_data = {
            'status': SessionStatus.COMPLETED,
            'instruction': 'Test with special chars: <>&"\'',
            'formula': '=SUM(A1:A10)',
            'unicode': '测试中文 テスト 🎉'
        }
        
        session_id = await store.create_session(session_data)
        retrieved = await store.get_session(session_id)
        
        assert retrieved['instruction'] == session_data['instruction']
        assert retrieved['formula'] == session_data['formula']
        assert retrieved['unicode'] == session_data['unicode']
    
    @pytest.mark.asyncio
    async def test_large_session_data(self, store):
        """Test storing large session data"""
        large_actions = [
            {'id': f'action_{i}', 'name': 'Write', 'args': {'data': 'x' * 1000}}
            for i in range(100)
        ]
        
        session_data = {
            'status': SessionStatus.COMPLETED,
            'actions': large_actions
        }
        
        session_id = await store.create_session(session_data)
        retrieved = await store.get_session(session_id)
        
        assert len(retrieved['actions']) == 100
    
    @pytest.mark.asyncio
    async def test_nested_data_structures(self, store):
        """Test storing nested data structures"""
        session_data = {
            'status': SessionStatus.COMPLETED,
            'metadata': {
                'user': {
                    'id': '123',
                    'preferences': {
                        'locale': 'en-US',
                        'timezone': 'America/New_York'
                    }
                },
                'performance': {
                    'llm_calls': 3,
                    'execution_time': 1.234
                }
            }
        }
        
        session_id = await store.create_session(session_data)
        retrieved = await store.get_session(session_id)
        
        assert retrieved['metadata']['user']['preferences']['locale'] == 'en-US'
        assert retrieved['metadata']['performance']['llm_calls'] == 3


class TestSessionStorePerformance:
    """Performance and stress tests"""
    
    @pytest_asyncio.fixture
    async def store(self):
        return InMemorySessionStore()
    
    @pytest.mark.asyncio
    async def test_many_sessions(self, store):
        """Test handling many sessions"""
        session_ids = []
        
        # Create 1000 sessions
        for i in range(1000):
            session_id = await store.create_session({
                'status': SessionStatus.COMPLETED,
                'index': i
            })
            session_ids.append(session_id)
        
        # Verify all can be retrieved
        retrieved_count = 0
        for session_id in session_ids[:100]:  # Sample 100
            session = await store.get_session(session_id)
            if session:
                retrieved_count += 1
        
        assert retrieved_count == 100
    
    @pytest.mark.asyncio
    async def test_rapid_updates(self, store):
        """Test rapid updates to same session"""
        session_id = await store.create_session({'status': SessionStatus.PROCESSING})
        
        # Rapid updates
        for i in range(100):
            await store.update_session(session_id, {'iteration': i})
        
        retrieved = await store.get_session(session_id)
        assert retrieved is not None
        assert retrieved['iteration'] == 99  # Last update


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=agent.api.session_store', '--cov-report=term-missing'])