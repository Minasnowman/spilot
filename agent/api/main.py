"""
FastAPI Main App - Google Sheets Add-on Backend
Production-ready dengan auth, rate limiting, monitoring
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pathlib import Path
import sys

# Add parent dir to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agent.api.routes import router, init_router_dependencies
from agent.api.middleware import (
    APIKeyAuth, HMACAuth, RateLimiter,
    RequestLoggingMiddleware, get_cors_config
)
from agent.api.session_manager import create_session_manager
from agent.llm.llm_orchestrator import LLMOrchestrator
from agent.llm.response_parser import ResponseParser

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ========== GLOBAL INSTANCES ==========

# Will be initialized in lifespan
session_store = None
llm_orchestrator = None
api_key_auth = None
hmac_auth = None
rate_limiter = None


# ========== LIFESPAN MANAGEMENT ==========

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager
    Initialize resources on startup, cleanup on shutdown
    """
    global session_store, llm_orchestrator, api_key_auth, hmac_auth, rate_limiter
    
    logger.info("🚀 SheetCopilot Backend starting...")
    
    try:
        # Initialize session manager
        logger.info("Initializing session manager...")
        session_store = create_session_manager(
            storage_type='memory',  # Change to 'redis' for production
            default_ttl_seconds=86400  # 24 hours
        )
        
        # Start cleanup task for memory/file storage
        if hasattr(session_store._storage, 'start_cleanup'):
            await session_store._storage.start_cleanup()
        
        # Initialize LLM orchestrator
        logger.info("Initializing LLM orchestrator...")
        config_path = Path(__file__).parent.parent / 'config' / 'llm_config.yaml'
        llm_orchestrator = LLMOrchestrator(str(config_path))
        
        # Initialize response parser
        logger.info("Initializing response parser...")
        response_parser = ResponseParser()
        
        # Initialize auth
        logger.info("Initializing authentication...")
        api_key_auth = APIKeyAuth()
        hmac_auth = HMACAuth()
        
        # Initialize rate limiter
        logger.info("Initializing rate limiter...")
        rate_limiter = RateLimiter(
            requests_per_minute=60,
            requests_per_hour=1000
        )
        
        # Inject dependencies ke routes
        init_router_dependencies(session_store, llm_orchestrator, response_parser)
        
        logger.info("✅ SheetCopilot Backend ready!")
        logger.info(f"   - Session store: {session_store.__class__.__name__}")
        logger.info(f"   - LLM primary: Gemini {llm_orchestrator.gemini_client.enabled if llm_orchestrator.gemini_client else False}")
        logger.info(f"   - LLM fallback: OpenAI {llm_orchestrator.openai_client.enabled if llm_orchestrator.openai_client else False}")
        logger.info(f"   - API key auth: {api_key_auth.enabled}")
        logger.info(f"   - Rate limiting: {rate_limiter.rpm_limit}/min, {rate_limiter.rph_limit}/hour")
        
        yield  # Server running
        
    except Exception as e:
        logger.error(f"❌ Failed to start backend: {e}")
        raise
    
    finally:
        # Cleanup
        logger.info("🛑 SheetCopilot Backend shutting down...")
        
        # Cleanup resources if needed
        if llm_orchestrator:
            stats = llm_orchestrator.get_stats()
            logger.info(f"Final stats: {stats}")
        
        # Stop cleanup task
        if session_store and hasattr(session_store._storage, 'stop_cleanup'):
            await session_store._storage.stop_cleanup()
        
        # Close Redis connection if applicable
        if session_store and hasattr(session_store._storage, 'close'):
            await session_store._storage.close()


# ========== CREATE APP ==========

app = FastAPI(
    title="SheetCopilot API",
    description="AI-powered Google Sheets automation backend",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)


# ========== MIDDLEWARE ==========

# CORS
cors_config = get_cors_config()
app.add_middleware(
    CORSMiddleware,
    **cors_config
)

# Request logging
app.add_middleware(RequestLoggingMiddleware)


# ========== AUTH & RATE LIMITING (via dependency injection) ==========

@app.middleware("http")
async def auth_and_rate_limit_middleware(request: Request, call_next):
    """
    Middleware untuk auth dan rate limiting
    """
    # Skip for health check dan docs
    if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json"]:
        return await call_next(request)
    
    try:
        # API key auth
        if api_key_auth and api_key_auth.enabled:
            await api_key_auth.verify(request)
        
        # Rate limiting
        if rate_limiter:
            await rate_limiter.check(request)
        
        # HMAC auth (optional, for production)
        # if hmac_auth and hmac_auth.enabled:
        #     body = await request.body()
        #     await hmac_auth.verify(request, body)
        
        return await call_next(request)
        
    except Exception as e:
        # Auth/rate limit errors already raised as HTTPException
        raise


# ========== ERROR HANDLERS ==========

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    logger.warning(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request data",
                "details": exc.errors()
            }
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "retryable": True
            }
        }
    )


# ========== ROUTES ==========

# Include API router
app.include_router(router)


# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint"""
    return {
        "service": "SheetCopilot API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


# ========== STARTUP MESSAGE ==========

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting SheetCopilot API server...")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Dev mode
        log_level="info"
    )