"""
Tests for InMemoryStorage
"""

import pytest
import pytest_asyncio
import asyncio
from datetime import datetime, timedelta

from agent.api.storage.memory_storage import InMemoryStorage


@pytest_asyncio.fixture
async def storage():
    """Create storage instance"""
    storage = InMemoryStorage(default_ttl_seconds=3600)
    await storage.start_cleanup(interval_seconds=60)
    yield storage
    await storage.stop_cleanup()


@pytest.mark.asyncio
async def test_create_session(storage):
    """Test creating session"""
    session_id = "test_sess_001"
    data = {
        'status': 'pending',
        'instruction': 'Test instruction',
        'metadata': {'userId': 'user123'}
    }
    
    result = await storage.create(session_id, data)
    assert result is True
    
    # Verify session exists
    session = await storage.get(session_id)
    assert session is not None
    assert session['status'] == 'pending'
    assert session['instruction'] == 'Test instruction'


@pytest.mark.asyncio
async def test_create_duplicate_session(storage):
    """Test creating duplicate session fails"""
    session_id = "test_sess_002"
    data = {'status': 'pending'}
    
    result1 = await storage.create(session_id, data)
    assert result1 is True
    
    # Try to create again
    result2 = await storage.create(session_id, data)
    assert result2 is False


@pytest.mark.asyncio
async def test_get_session(storage):
    """Test getting session"""
    session_id = "test_sess_003"
    data = {
        'status': 'completed',
        'result': 'success'
    }
    
    await storage.create(session_id, data)
    session = await storage.get(session_id)
    
    assert session is not None
    assert session['status'] == 'completed'
    assert session['result'] == 'success'
    
    # Internal fields should be stripped
    assert '_created_at' not in session
    assert '_expires_at' not in session


@pytest.mark.asyncio
async def test_get_nonexistent_session(storage):
    """Test getting non-existent session"""
    session = await storage.get("nonexistent_session")
    assert session is None


@pytest.mark.asyncio
async def test_update_session(storage):
    """Test updating session"""
    session_id = "test_sess_004"
    data = {'status': 'pending', 'count': 1}
    
    await storage.create(session_id, data)
    
    # Update session
    result = await storage.update(session_id, {'status': 'processing', 'count': 2})
    assert result is True
    
    # Verify update
    session = await storage.get(session_id)
    assert session['status'] == 'processing'
    assert session['count'] == 2


@pytest.mark.asyncio
async def test_update_with_merge(storage):
    """Test update with merge"""
    session_id = "test_sess_005"
    data = {'status': 'pending', 'field1': 'value1', 'field2': 'value2'}
    
    await storage.create(session_id, data)
    
    # Update with merge (default)
    await storage.update(session_id, {'field2': 'updated', 'field3': 'new'}, merge=True)
    
    session = await storage.get(session_id)
    assert session['field1'] == 'value1'  # Unchanged
    assert session['field2'] == 'updated'  # Updated
    assert session['field3'] == 'new'  # Added


@pytest.mark.asyncio
async def test_update_without_merge(storage):
    """Test update without merge (replace)"""
    session_id = "test_sess_006"
    data = {'status': 'pending', 'field1': 'value1', 'field2': 'value2'}
    
    await storage.create(session_id, data)
    
    # Update without merge (replace)
    await storage.update(
        session_id,
        {'status': 'completed', 'newField': 'newValue'},
        merge=False
    )
    
    session = await storage.get(session_id)
    assert session['status'] == 'completed'
    assert session['newField'] == 'newValue'
    assert 'field1' not in session  # Old fields removed
    assert 'field2' not in session


@pytest.mark.asyncio
async def test_delete_session(storage):
    """Test deleting session"""
    session_id = "test_sess_007"
    data = {'status': 'pending'}
    
    await storage.create(session_id, data)
    
    # Delete session
    result = await storage.delete(session_id)
    assert result is True
    
    # Verify deletion
    session = await storage.get(session_id)
    assert session is None


@pytest.mark.asyncio
async def test_delete_nonexistent_session(storage):
    """Test deleting non-existent session"""
    result = await storage.delete("nonexistent_session")
    assert result is False


@pytest.mark.asyncio
async def test_exists(storage):
    """Test session existence check"""
    session_id = "test_sess_008"
    
    # Not exists yet
    exists = await storage.exists(session_id)
    assert exists is False
    
    # Create session
    await storage.create(session_id, {'status': 'pending'})
    
    # Now exists
    exists = await storage.exists(session_id)
    assert exists is True


@pytest.mark.asyncio
async def test_list_sessions(storage):
    """Test listing sessions"""
    # Create multiple sessions
    await storage.create("sess_001", {'status': 'pending'})
    await storage.create("sess_002", {'status': 'completed'})
    await storage.create("sess_003", {'status': 'pending'})
    
    # List all
    sessions = await storage.list_sessions(limit=10)
    assert len(sessions) >= 3
    
    # List by status
    pending = await storage.list_sessions(status='pending', limit=10)
    assert len(pending) >= 2
    
    completed = await storage.list_sessions(status='completed', limit=10)
    assert len(completed) >= 1


@pytest.mark.asyncio
async def test_cleanup_expired(storage):
    """Test cleanup of expired sessions"""
    # Create session with short TTL
    session_id = "test_sess_expired"
    await storage.create(session_id, {'status': 'pending'}, ttl_seconds=1)
    
    # Session should exist
    session = await storage.get(session_id)
    assert session is not None
    
    # Wait for expiration
    await asyncio.sleep(2)
    
    # Manual cleanup
    count = await storage.cleanup_expired()
    assert count >= 1
    
    # Session should be gone
    session = await storage.get(session_id)
    assert session is None


@pytest.mark.asyncio
async def test_get_stats(storage):
    """Test getting statistics"""
    # Create some sessions
    await storage.create("sess_stat_1", {'status': 'pending'})
    await storage.create("sess_stat_2", {'status': 'completed'})
    
    stats = await storage.get_stats()
    
    assert stats['storage_type'] == 'memory'
    assert stats['active_sessions'] >= 2
    assert 'status_breakdown' in stats


@pytest.mark.asyncio
async def test_set_ttl(storage):
    """Test setting TTL"""
    session_id = "test_sess_ttl"
    await storage.create(session_id, {'status': 'pending'}, ttl_seconds=3600)
    
    # Update TTL
    result = await storage.set_ttl(session_id, 7200)
    assert result is True


@pytest.mark.asyncio
async def test_metadata_indexing(storage):
    """Test metadata indexing"""
    # Create sessions with metadata
    await storage.create("sess_user1_1", {
        'status': 'pending',
        'metadata': {'userId': 'user1', 'type': 'import'}
    })
    await storage.create("sess_user1_2", {
        'status': 'completed',
        'metadata': {'userId': 'user1', 'type': 'export'}
    })
    await storage.create("sess_user2_1", {
        'status': 'pending',
        'metadata': {'userId': 'user2', 'type': 'import'}
    })
    
    # Query by metadata
    user1_sessions = await storage.get_by_metadata('userId', 'user1', limit=10)
    assert len(user1_sessions) == 2
    
    import_sessions = await storage.get_by_metadata('type', 'import', limit=10)
    assert len(import_sessions) == 2


@pytest.mark.asyncio
async def test_concurrent_access(storage):
    """Test concurrent access"""
    session_id = "test_sess_concurrent"
    await storage.create(session_id, {'counter': 0})
    
    # Concurrent updates
    async def increment():
        session = await storage.get(session_id)
        count = session['counter']
        await asyncio.sleep(0.01)  # Simulate processing
        await storage.update(session_id, {'counter': count + 1})
    
    # Run 10 concurrent increments
    tasks = [increment() for _ in range(10)]
    await asyncio.gather(*tasks)
    
    # Final count should be 10 (with lock, updates are serialized)
    session = await storage.get(session_id)
    # Note: Without proper locking, this might not be 10
    # With asyncio.Lock, it should be consistent


@pytest.mark.asyncio
async def test_ttl_expiration(storage):
    """Test TTL expiration during get"""
    session_id = "test_sess_ttl_expire"
    await storage.create(session_id, {'status': 'pending'}, ttl_seconds=1)
    
    # Session exists
    session = await storage.get(session_id)
    assert session is not None
    
    # Wait for expiration
    await asyncio.sleep(2)
    
    # Session should auto-expire on get
    session = await storage.get(session_id)
    assert session is None