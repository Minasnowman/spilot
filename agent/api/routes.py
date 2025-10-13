"""
API Routes - FastAPI endpoints
POST /v1/plan, GET /v1/sessions/{id}, POST /v1/respond
"""

import asyncio
from fastapi import APIRouter, HTTPException, Header, Request, status
from typing import Optional
import logging
import uuid

from .schemas import (
    PlanRequest, PlanResponse,
    SessionResponse, RespondRequest,
    HealthResponse, SessionStatus
)
from .session_store import BaseSessionStore
from ..llm.llm_orchestrator import LLMOrchestrator
from ..llm.response_parser import ResponseParser

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/v1", tags=["SheetCopilot API"])

# Global instances (will be injected by main.py)
session_store: Optional[BaseSessionStore] = None
llm_orchestrator: Optional[LLMOrchestrator] = None
response_parser: Optional[ResponseParser] = None


def init_router_dependencies(store, orchestrator, parser):
    """Initialize router dependencies"""
    global session_store, llm_orchestrator, response_parser
    session_store = store
    llm_orchestrator = orchestrator
    response_parser = parser


# ========== POST /v1/plan ==========

@router.post("/plan", response_model=PlanResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_plan(
    request: PlanRequest,
    idempotency_key: Optional[str] = Header(None, alias="X-Idempotency-Key")
):
    """
    Create planning session
    
    - **instruction**: Natural language instruction
    - **spreadsheetId**: Google Sheets ID
    - **sheetContext**: Current spreadsheet context
    - **locale**: User locale (id-ID, en-US)
    - **timezone**: User timezone
    
    Returns session ID untuk polling via GET /v1/sessions/{id}
    """
    try:
        # Check idempotency
        if idempotency_key:
            existing = await session_store.get_session_by_idempotency_key(idempotency_key)
            if existing:
                logger.info(f"Idempotency hit: {existing['sessionId']}")
                return PlanResponse(
                    sessionId=existing['sessionId'],
                    status=SessionStatus(existing['status']),
                    message="Session already exists (idempotent)",
                    estimatedProcessingTime=None
                )
        
        # Create session
        session_id = await session_store.create_session(
            request_data=request.model_dump(),
            idempotency_key=idempotency_key
        )
        
        # Start background planning task
        asyncio.create_task(_process_planning(session_id, request))
        
        logger.info(f"Planning session created: {session_id}")
        
        return PlanResponse(
            sessionId=session_id,
            status=SessionStatus.PROCESSING,
            message="Planning in progress...",
            estimatedProcessingTime=3.0
        )
        
    except Exception as e:
        logger.error(f"Failed to create plan: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create planning session: {str(e)}"
        )


async def _process_planning(session_id: str, request: PlanRequest):
    """
    Background task untuk process planning
    
    Args:
        session_id: Session ID
        request: PlanRequest
    """
    try:
        # Update status ke processing
        await session_store.update_session(session_id, {
            'status': 'processing',
            'message': 'LLM planning in progress...'
        })
        
        # Call LLM orchestrator
        result = await llm_orchestrator.plan(
            instruction=request.instruction,
            context={
                'activeSheet': request.sheetContext.activeSheet,
                'selectedRange': request.sheetContext.selectedRange,
                'sheetNames': request.sheetContext.sheetNames,
                'cellValues': request.sheetContext.cellValues
            },
            conversation_history=None
        )
        
        # Check result status
        if result['status'] == 'completed':
            # Generate YAML preview
            yaml_preview = response_parser.generate_yaml_preview(result['actions'])
            
            # Update session dengan actions
            await session_store.update_session(session_id, {
                'status': 'completed',
                'actions': result['actions'],
                'yamlPreview': yaml_preview,
                'model_used': result.get('model_used'),
                'tokens': result.get('tokens'),
                'completedAt': None  # Will be set by store
            })
            
            logger.info(f"Planning completed: {session_id}")
            
        elif result['status'] == 'needs_clarification':
            # Update session dengan clarification
            await session_store.update_session(session_id, {
                'status': 'needs_clarification',
                'clarification': result['clarification']
            })
            
            logger.info(f"Planning needs clarification: {session_id}")
            
        elif result['status'] == 'failed':
            # Update session dengan error
            await session_store.update_session(session_id, {
                'status': 'failed',
                'error': result['error']
            })
            
            logger.error(f"Planning failed: {session_id} - {result['error']}")
            
    except Exception as e:
        logger.error(f"Planning task error for {session_id}: {e}")
        await session_store.update_session(session_id, {
            'status': 'failed',
            'error': {
                'code': 'PROCESSING_ERROR',
                'message': str(e),
                'retryable': True
            }
        })


# ========== GET /v1/sessions/{id} ==========

@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """
    Get session status and results
    
    Poll this endpoint untuk mendapatkan hasil planning.
    
    - **sessionId**: Session ID dari POST /v1/plan
    
    Returns:
    - **status**: pending, processing, completed, needs_clarification, failed
    - **actions**: ActionPackage (jika completed)
    - **clarification**: Clarification question (jika needs_clarification)
    - **error**: Error info (jika failed)
    """
    try:
        session = await session_store.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session not found: {session_id}"
            )
        
        # Build response
        response = SessionResponse(
            sessionId=session['sessionId'],
            status=SessionStatus(session['status']),
            createdAt=session['createdAt'],
            metadata=session.get('metadata', {})
        )
        
        # Add status-specific fields
        if session['status'] == 'completed':
            response.actions = session.get('actions')
            response.yamlPreview = session.get('yamlPreview')
            response.completedAt = session.get('updatedAt')
            
        elif session['status'] == 'needs_clarification':
            clarification = session.get('clarification', {})
            response.clarificationQuestion = clarification.get('question')
            response.clarificationOptions = clarification.get('options', [])
            
        elif session['status'] == 'failed':
            response.error = session.get('error')
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session {session_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve session: {str(e)}"
        )


# ========== POST /v1/respond ==========

@router.post("/respond", response_model=PlanResponse)
async def respond_clarification(request: RespondRequest):
    """
    Respond to clarification question
    
    Jika session status = needs_clarification, gunakan endpoint ini
    untuk memberikan jawaban dan melanjutkan planning.
    
    - **sessionId**: Session ID yang perlu clarification
    - **answer**: Jawaban user
    
    Returns new session ID untuk hasil planning
    """
    try:
        # Get original session
        session = await session_store.get_session(request.sessionId)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session not found: {request.sessionId}"
            )
        
        if session['status'] != 'needs_clarification':
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Session is not waiting for clarification (status: {session['status']})"
            )
        
        # Create new session dengan conversation history
        original_request = session['request']
        conversation_history = session.get('conversation_history', [])
        conversation_history.append({
            'role': 'assistant',
            'content': session['clarification']['question']
        })
        conversation_history.append({
            'role': 'user',
            'content': request.answer
        })
        
        # Create new session
        new_session_id = await session_store.create_session(
            request_data=original_request
        )
        
        # Update dengan conversation history
        await session_store.update_session(new_session_id, {
            'conversation_history': conversation_history,
            'parent_session_id': request.sessionId
        })
        
        # Start planning dengan history
        asyncio.create_task(_process_planning_with_history(
            new_session_id,
            original_request,
            conversation_history
        ))
        
        logger.info(f"Clarification response processed: {request.sessionId} → {new_session_id}")
        
        return PlanResponse(
            sessionId=new_session_id,
            status=SessionStatus.PROCESSING,
            message="Processing with your clarification...",
            estimatedProcessingTime=3.0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process clarification response: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process response: {str(e)}"
        )


async def _process_planning_with_history(
    session_id: str,
    request_data: dict,
    conversation_history: list
):
    """Process planning dengan conversation history"""
    # TODO: Implement (similar to _process_planning but dengan history)
    pass


# ========== GET /health ==========

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns system health status dan component availability
    """
    try:
        # Check components
        components = {
            'llm_primary': llm_orchestrator is not None and llm_orchestrator.gemini_client and llm_orchestrator.gemini_client.enabled,
            'llm_fallback': llm_orchestrator is not None and llm_orchestrator.openai_client and llm_orchestrator.openai_client.enabled,
            'session_store': session_store is not None
        }
        
        # Determine overall status
        if all(components.values()):
            overall_status = "healthy"
        elif any(components.values()):
            overall_status = "degraded"
        else:
            overall_status = "unhealthy"
        
        return HealthResponse(
            status=overall_status,
            version="1.0.0",
            components=components
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            version="1.0.0",
            components={'error': str(e)}
        )