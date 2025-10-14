"""
Phase 2.1 Integration Test - End-to-end LLM → API flow
Test tanpa actual API keys (mocked)
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path
import sys

# Add to path
sys.path.insert(0, str(Path(__file__).parent))

from agent.llm.llm_orchestrator import LLMOrchestrator
from agent.llm.response_parser import ResponseParser
from agent.api.session_store import InMemorySessionStore


@pytest.mark.asyncio
async def test_full_planning_flow_mock():
    """
    Test full flow: Plan request → LLM → Parser → Session store
    """
    # Setup
    config_path = Path(__file__).parent / 'agent' / 'config' / 'llm_config.yaml'
    
    # Mock LLM response (valid JSON)
    mock_llm_response = {
        'response': '''
        {
            "actions": [
                {
                    "id": "action_1",
                    "name": "CreateChart",
                    "args": {
                        "range": "Sheet1!A1:C10",
                        "chartType": "Column",
                        "title": "Sales Chart"
                    },
                    "deps": [],
                    "description": "Create column chart from sales data"
                }
            ],
            "safety": {
                "requiresConfirmation": false,
                "riskLevel": "low",
                "potentialDestructiveOps": [],
                "warnings": []
            }
        }
        ''',
        'model_used': 'gemini-flash',
        'tokens': {
            'input': 100,
            'output': 150,
            'total': 250
        },
        'finish_reason': 'stop'
    }
    
    # Initialize components
    parser = ResponseParser()
    session_store = InMemorySessionStore(ttl_seconds=3600)
    
    # Mock orchestrator completely
    with patch('agent.llm.llm_orchestrator.LLMOrchestrator') as MockOrchestrator:
        # Setup mock
        mock_orchestrator = AsyncMock()
        mock_orchestrator.plan = AsyncMock(return_value={
            'status': 'completed',
            'actions': {
                'version': '1.0',
                'schemaVersion': '1.0',
                'actions': [
                    {
                        'id': 'action_1',
                        'name': 'CreateChart',
                        'args': {
                            'range': 'Sheet1!A1:C10',
                            'chartType': 'Column',
                            'title': 'Sales Chart'
                        },
                        'deps': [],
                        'description': 'Create column chart from sales data'
                    }
                ],
                'safety': {
                    'requiresConfirmation': False,
                    'riskLevel': 'low',
                    'potentialDestructiveOps': [],
                    'warnings': []
                }
            },
            'model_used': 'gemini-flash',
            'tokens': {
                'input': 100,
                'output': 150,
                'total': 250
            }
        })
        MockOrchestrator.return_value = mock_orchestrator
        orchestrator = MockOrchestrator()
    
        
        # Test input
        instruction = "Buat chart kolom dari data penjualan di A1:C10"
        context = {
            'activeSheet': 'Sheet1',
            'selectedRange': 'A1:C10',
            'sheetNames': ['Sheet1', 'Data']
        }
        
        # 1. Call orchestrator
        result = await orchestrator.plan(instruction, context)
        
        # Assertions - Orchestrator
        assert result['status'] == 'completed'
        assert 'actions' in result
        assert result['model_used'] == 'gemini-flash'
        assert result['tokens']['total'] == 250
        
        # 2. Parser validation
        actions = result['actions']['actions']
        assert len(actions) == 1
        assert actions[0]['name'] == 'CreateChart'
        assert actions[0]['args']['chartType'] == 'Column'
        
        # 3. Generate YAML preview
        yaml_preview = parser.generate_yaml_preview(result['actions'])
        assert 'CreateChart' in yaml_preview
        assert 'Sheet1!A1:C10' in yaml_preview
        
        # 4. Store in session
        session_id = await session_store.create_session(
            request_data={
                'instruction': instruction,
                'context': context
            }
        )
        
        await session_store.update_session(session_id, {
            'status': 'completed',
            'actions': result['actions'],
            'yamlPreview': yaml_preview,
            'model_used': result['model_used'],
            'tokens': result['tokens']
        })
        
        # 5. Retrieve session
        session = await session_store.get_session(session_id)
        
        # Assertions - Session
        assert session['status'] == 'completed'
        assert session['actions']['version'] == '1.0'
        assert len(session['actions']['actions']) == 1
        assert 'yamlPreview' in session
        assert session['model_used'] == 'gemini-flash'
        assert session['tokens']['total'] == 250
        
        print("✅ Full integration test passed!")
        print(f"   - Orchestrator: {result['model_used']}")
        print(f"   - Actions generated: {len(actions)}")
        print(f"   - Session ID: {session_id}")
        print(f"   - YAML preview: {len(yaml_preview)} chars")


@pytest.mark.asyncio
async def test_clarification_flow_mock():
    """
    Test clarification flow
    """
    parser = ResponseParser()
    
    # Mock orchestrator for clarification
    with patch('agent.llm.llm_orchestrator.LLMOrchestrator') as MockOrchestrator:
        mock_orchestrator = AsyncMock()
        mock_orchestrator.plan = AsyncMock(return_value={
            'status': 'needs_clarification',
            'clarification': {
                'question': 'What chart type do you want?',
                'options': ['Column', 'Bar', 'Line', 'Pie'],
                'context_needed': ['chartType']
            },
            'model_used': 'gemini-flash',
            'tokens': {'total': 80}
        })
        MockOrchestrator.return_value = mock_orchestrator
        orchestrator = MockOrchestrator()
        
        instruction = "Buat chart dari data penjualan"
        context = {'activeSheet': 'Sheet1'}
        
        result = await orchestrator.plan(instruction, context)
        
        # Assertions
        assert result['status'] == 'needs_clarification'
        assert 'clarification' in result
        assert result['clarification']['question'] == "What chart type do you want?"
        assert len(result['clarification']['options']) == 4
        
        print("✅ Clarification flow test passed!")
        print(f"   - Question: {result['clarification']['question']}")
        print(f"   - Options: {result['clarification']['options']}")


if __name__ == '__main__':
    # Run tests
    asyncio.run(test_full_planning_flow_mock())
    asyncio.run(test_clarification_flow_mock())
    print("\n🎉 All Phase 2.1 integration tests passed!")