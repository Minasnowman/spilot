"""
Tests for SessionManager
"""

import pytest
import pytest_asyncio
import asyncio
from datetime import datetime

from agent.api.session_manager import SessionManager, create_session_manager
from agent.api.storage.memory_storage import InMemoryStorage
from agent.api.schemas import SessionStatus


@pytest_asyncio.fixture
async def manager():
    """Create session manager"""
    manager = create_session_manager('memory', default_ttl_seconds=3600)
    await manager._storage.start_cleanup(interval_seconds=60)
    yield manager
    await manager._storage.stop_cleanup()


@pytest.mark.asyncio
async def test_create_session_manager():
    """Test creating session manager with factory"""
    # Memory storage
    manager = create_session_manager('memory')
    assert manager is not None
    assert isinstance(manager._storage, InMemoryStorage)
    
    # File storage
    manager_file = create_session_manager('file', storage_path='./test_data/sessions')
    assert manager_file is not None


@pytest.mark.asyncio
async def test_create_session(manager):
    """Test creating session"""
    data = {
        'instruction': 'Test instruction',
        'spreadsheetId': 'sheet123'
    }
    
    session_id = await manager.create_session(data)
    
    assert session_id is not None
    assert session_id.startswith('sess_')
    
    # Verify session
    session = await manager.get_session(session_id)
    assert session is not None
    assert session['instruction'] == 'Test instruction'
    assert session['status'] == SessionStatus.PENDING.value


@pytest.mark.asyncio
async def test_idempotency(manager):
    """Test idempotency key support"""
    data = {'instruction': 'Test', 'spreadsheetId': 'sheet123'}
    idempotency_key = 'unique_key_123'
    
    # Create session
    session_id1 = await manager.create_session(data, idempotency_key=idempotency_key)
    
    # Try to create again with same key
    session_id2 = await manager.create_session(data, idempotency_key=idempotency_key)
    
    # Should return same session ID
    assert session_id1 == session_id2


@pytest.mark.asyncio
async def test_get_session(manager):
    """Test getting session"""
    data = {'instruction': 'Test'}
    session_id = await manager.create_session(data)
    
    session = await manager.get_session(session_id)
    
    assert session is not None
    assert session['sessionId'] == session_id
    assert 'createdAt' in session
    assert 'updatedAt' in session


@pytest.mark.asyncio
async def test_get_nonexistent_session(manager):
    """Test getting non-existent session"""
    session = await manager.get_session('nonexistent_session')
    assert session is None


@pytest.mark.asyncio
async def test_update_session(manager):
    """Test updating session"""
    data = {'instruction': 'Test'}
    session_id = await manager.create_session(data)
    
    # Update session
    result = await manager.update_session(
        session_id,
        {'status': SessionStatus.PROCESSING.value, 'progress': 50}
    )
    
    assert result is True
    
    # Verify update
    session = await manager.get_session(session_id)
    assert session['status'] == SessionStatus.PROCESSING.value
    assert session['progress'] == 50


@pytest.mark.asyncio
async def test_status_transition_validation(manager):
    """Test status transition validation"""
    data = {'instruction': 'Test'}
    session_id = await manager.create_session(data)
    
    # Valid transition: pending -> processing
    result = await manager.update_session(
        session_id,
        {'status': SessionStatus.PROCESSING.value}
    )
    assert result is True
    
    # Valid transition: processing -> completed
    result = await manager.update_session(
        session_id,
        {'status': SessionStatus.COMPLETED.value}
    )
    assert result is True
    
    # Invalid transition: completed -> processing (logged as warning, not error)
    result = await manager.update_session(
        session_id,
        {'status': SessionStatus.PROCESSING.value}
    )
    # Still returns True, but logged as invalid transition


@pytest.mark.asyncio
async def test_delete_session(manager):
    """Test deleting session"""
    data = {'instruction': 'Test'}
    session_id = await manager.create_session(data)
    
    # Delete session
    result = await manager.delete_session(session_id)
    assert result is True
    
    # Verify deletion
    session = await manager.get_session(session_id)
    assert session is None


@pytest.mark.asyncio
async def test_session_exists(manager):
    """Test checking session existence"""
    data = {'instruction': 'Test'}
    session_id = await manager.create_session(data)
    
    exists = await manager.session_exists(session_id)
    assert exists is True
    
    exists = await manager.session_exists('nonexistent')
    assert exists is False


@pytest.mark.asyncio
async def test_list_sessions(manager):
    """Test listing sessions"""
    # Create multiple sessions
    await manager.create_session({'instruction': 'Test 1'})
    await manager.create_session({'instruction': 'Test 2'})
    
    sessions = await manager.list_sessions(limit=10)
    assert len(sessions) >= 2


@pytest.mark.asyncio
async def test_list_sessions_by_status(manager):
    """Test listing sessions by status"""
    # Create sessions with different statuses
    id1 = await manager.create_session({'instruction': 'Test 1'})
    id2 = await manager.create_session({'instruction': 'Test 2'})
    
    await manager.update_session(id1, {'status': SessionStatus.PROCESSING.value})
    await manager.update_session(id2, {'status': SessionStatus.COMPLETED.value})
    
    # List by status
    processing = await manager.list_sessions(status=SessionStatus.PROCESSING.value, limit=10)
    assert len(processing) >= 1
    
    completed = await manager.list_sessions(status=SessionStatus.COMPLETED.value, limit=10)
    assert len(completed) >= 1


@pytest.mark.asyncio
async def test_cleanup_expired(manager):
    """Test cleanup of expired sessions"""
    # Create session with short TTL
    session_id = await manager.create_session(
        {'instruction': 'Test'},
        ttl_seconds=1
    )
    
    # Wait for expiration
    await asyncio.sleep(2)
    
    # Cleanup
    count = await manager.cleanup_expired()
    
    # Session should be gone
    session = await manager.get_session(session_id)
    assert session is None


@pytest.mark.asyncio
async def test_get_stats(manager):
    """Test getting statistics"""
    # Create some sessions
    await manager.create_session({'instruction': 'Test 1'})
    await manager.create_session({'instruction': 'Test 2'})
    
    stats = await manager.get_stats()
    
    assert 'storage_type' in stats
    assert 'total_sessions' in stats or 'active_sessions' in stats


@pytest.mark.asyncio
async def test_extend_session_ttl(manager):
    """Test extending session TTL"""
    session_id = await manager.create_session({'instruction': 'Test'})
    
    # Extend TTL
    result = await manager.extend_session_ttl(session_id, 3600)
    assert result is True


@pytest.mark.asyncio
async def test_set_session_ttl(manager):
    """Test setting session TTL"""
    session_id = await manager.create_session({'instruction': 'Test'})
    
    # Set TTL
    result = await manager.set_session_ttl(session_id, 7200)
    assert result is True


@pytest.mark.asyncio
async def test_get_sessions_by_metadata(manager):
    """Test querying sessions by metadata"""
    # Create sessions with metadata
    await manager.create_session({
        'instruction': 'Test 1',
        'metadata': {'userId': 'user123', 'type': 'import'}
    })
    await manager.create_session({
        'instruction': 'Test 2',
        'metadata': {'userId': 'user123', 'type': 'export'}
    })
    await manager.create_session({
        'instruction': 'Test 3',
        'metadata': {'userId': 'user456', 'type': 'import'}
    })
    
    # Query by userId
    user123_sessions = await manager.get_sessions_by_metadata('userId', 'user123', limit=10)
    assert len(user123_sessions) == 2
    
    # Query by type
    import_sessions = await manager.get_sessions_by_metadata('type', 'import', limit=10)
    assert len(import_sessions) == 2


@pytest.mark.asyncio
async def test_get_sessions_by_user(manager):
    """Test getting sessions by user"""
    user_hash = 'hash123'
    
    await manager.create_session({
        'instruction': 'Test',
        'metadata': {'userIdHash': user_hash}
    })
    
    sessions = await manager.get_sessions_by_user(user_hash, limit=10)
    assert len(sessions) >= 1


@pytest.mark.asyncio
async def test_get_sessions_by_spreadsheet(manager):
    """Test getting sessions by spreadsheet"""
    spreadsheet_id = 'sheet123'
    
    await manager.create_session({
        'instruction': 'Test',
        'metadata': {'spreadsheetId': spreadsheet_id}
    })
    
    sessions = await manager.get_sessions_by_spreadsheet(spreadsheet_id, limit=10)
    assert len(sessions) >= 1


@pytest.mark.asyncio
async def test_session_validation(manager):
    """Test session data validation"""
    # Invalid status should fail
    with pytest.raises(ValueError):
        await manager.create_session({
            'instruction': 'Test',
            'status': 'invalid_status'
        })


@pytest.mark.asyncio
async def test_updatedAt_timestamp(manager):
    """Test that updatedAt is updated on session update"""
    data = {'instruction': 'Test'}
    session_id = await manager.create_session(data)
    
    # Get original updatedAt
    session = await manager.get_session(session_id)
    original_updated_at = session['updatedAt']
    
    # Wait a bit
    await asyncio.sleep(0.1)
    
    # Update session
    await manager.update_session(session_id, {'progress': 50})
    
    # Get new updatedAt
    session = await manager.get_session(session_id)
    new_updated_at = session['updatedAt']
    
    # Should be different
    assert new_updated_at != original_updated_at


@pytest.mark.asyncio
async def test_concurrent_session_creation(manager):
    """Test concurrent session creation"""
    async def create():
        return await manager.create_session({'instruction': 'Test'})
    
    # Create 10 sessions concurrently
    tasks = [create() for _ in range(10)]
    session_ids = await asyncio.gather(*tasks)
    
    # All should be unique
    assert len(set(session_ids)) == 10


@pytest.mark.asyncio
async def test_storage_backend_factory(manager):
    """Test storage backend factory"""
    # Memory storage
    mgr_memory = create_session_manager('memory')
    assert isinstance(mgr_memory._storage, InMemoryStorage)
    
    # File storage
    mgr_file = create_session_manager('file', storage_path='./test_data/sessions')
    from agent.api.storage.file_storage import FileStorage
    assert isinstance(mgr_file._storage, FileStorage)
    
    # Redis storage (with fallback)
    mgr_redis = create_session_manager('redis', redis_url='redis://localhost:6379')
    from agent.api.storage.redis_storage import RedisStorage
    assert isinstance(mgr_redis._storage, RedisStorage)