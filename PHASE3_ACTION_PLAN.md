# Phase 3: Apps Script UI & Production Integration

## 🎯 Objective

Integrate the production-ready backend (Phases 1 & 2) with Apps Script UI and deploy the complete system to production with full observability.

**Timeline:** 3-4 weeks (Sprint 5-6)  
**Estimated Effort:** ~120 hours  
**Prerequisites:** ✅ Phase 1 & 2 Complete (355 tests passing)

---

## 📋 Phase 3 Breakdown

### Sub-Phase 3.1: Observability Integration (16 hours) 🔥 HIGH PRIORITY

**Goal:** Instrument existing FastAPI application with logging, metrics, and tracing

#### Tasks

**1. FastAPI Middleware Integration (4 hours)**
- [ ] Create `agent/api/observability_middleware.py`
- [ ] Implement request ID generation
- [ ] Implement trace context extraction/injection
- [ ] Implement automatic span creation for requests
- [ ] Add LogContext setup for each request
- [ ] Test middleware with existing endpoints

**Files to Create:**
```python
# agent/api/observability_middleware.py (~150 LOC)
from agent.utils import get_logger, get_tracer, get_metrics_collector, LogContext

class ObservabilityMiddleware:
    async def __call__(self, request: Request, call_next):
        # Generate request_id
        # Extract traceparent if present
        # Start server span
        # Set LogContext
        # Call next middleware
        # Record metrics
        # Set span status
        # Return response
```

**2. Route Handler Instrumentation (6 hours)**
- [ ] Update `/v1/plan` endpoint with logging + metrics
- [ ] Update `/v1/sessions/{id}` endpoint with logging + metrics
- [ ] Update `/v1/respond` endpoint with logging + metrics
- [ ] Add error logging with context
- [ ] Add success metrics
- [ ] Test all endpoints with instrumentation

**3. LLM Call Instrumentation (4 hours)**
- [ ] Update `gemini_client.py` with span creation
- [ ] Update `openai_client.py` with span creation
- [ ] Update `llm_orchestrator.py` with metrics
- [ ] Add fallback metrics (Gemini → OpenAI)
- [ ] Test instrumentation with mock LLM calls

**4. Add /metrics Endpoint (2 hours)**
- [ ] Create `/metrics` endpoint for Prometheus
- [ ] Return Prometheus text format
- [ ] Test scraping with curl
- [ ] Document metrics available

**Deliverable:** ✅ Fully instrumented FastAPI application with /metrics endpoint

---

### Sub-Phase 3.2: Production Deployment (20 hours)

**Goal:** Deploy backend to production with monitoring stack

#### Tasks

**1. Dockerization (4 hours)**
- [ ] Create `Dockerfile` for FastAPI backend
- [ ] Create `docker-compose.yml` with backend + Redis
- [ ] Build and test locally
- [ ] Optimize image size (multi-stage build)
- [ ] Test with production environment variables

**Files to Create:**
```dockerfile
# Dockerfile (~30 lines)
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent/ agent/
CMD ["uvicorn", "agent.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**2. Cloud Deployment (8 hours)**
- [ ] Choose platform: Cloud Run / Railway / Render
- [ ] Set up project and configure
- [ ] Add environment variables (secrets)
- [ ] Deploy backend
- [ ] Configure domain/URL
- [ ] Test deployment with curl
- [ ] Document deployment process

**3. Monitoring Stack Setup (8 hours)**
- [ ] Deploy Prometheus (Docker or managed service)
- [ ] Configure scrape config for backend
- [ ] Deploy Grafana
- [ ] Create dashboard for key metrics
- [ ] Set up Loki or ELK for log aggregation
- [ ] Configure Promtail or Filebeat
- [ ] Test end-to-end monitoring

**Deliverable:** ✅ Backend running in production with monitoring

---

### Sub-Phase 3.3: Apps Script Integration (24 hours)

**Goal:** Deploy Apps Script code and integrate with production backend

#### Tasks

**1. Environment Configuration (4 hours)**
- [ ] Update Apps Script `BACKEND_URL` to production URL
- [ ] Add API key configuration
- [ ] Test connection from Apps Script to backend
- [ ] Handle CORS properly
- [ ] Add error handling for network failures

**2. Action Executor Testing (8 hours)**
- [ ] Test all 44 executor methods in Google Sheets
- [ ] Test dependency resolution (topological sort)
- [ ] Test error handling and rollback
- [ ] Test confirmation dialog
- [ ] Fix any executor bugs
- [ ] Document supported operations

**3. UI/UX Refinement (8 hours)**
- [ ] Improve sidebar CSS (Material Design)
- [ ] Add loading indicators
- [ ] Add error messages with retry
- [ ] Add action preview formatting
- [ ] Test responsive design
- [ ] User testing with real instructions

**4. Apps Script Deployment (4 hours)**
- [ ] Set up `clasp` for deployment
- [ ] Deploy to test spreadsheet
- [ ] Test full flow: instruction → plan → execute
- [ ] Test clarification loop
- [ ] Deploy to production (Google Workspace Marketplace prep)

**Deliverable:** ✅ Working Google Sheets Add-on integrated with backend

---

### Sub-Phase 3.4: End-to-End Testing (16 hours)

**Goal:** Comprehensive testing of complete system

#### Tasks

**1. Functional Testing (6 hours)**

Test scenarios:
- [ ] Simple instruction: "Write 'Hello' to A1"
- [ ] Complex instruction: "Create line chart from data in A1:B10"
- [ ] Multi-step: "Sort data by column A, then filter values > 100"
- [ ] Indonesian instruction: "Buat chart dari data A1:B10"
- [ ] Clarification flow: Ambiguous instruction
- [ ] Error handling: Invalid range, unsupported operation
- [ ] Multiple sessions: Concurrent users

**2. Performance Testing (4 hours)**

Benchmarks:
- [ ] Measure end-to-end latency (user input → action executed)
- [ ] Test with large datasets (1000+ rows)
- [ ] Test with complex actions (10+ operations)
- [ ] Measure LLM response time
- [ ] Measure Apps Script execution time
- [ ] Identify bottlenecks

**3. Load Testing (4 hours)**
- [ ] Use Locust or k6 for load testing
- [ ] Test 10 concurrent users
- [ ] Test 50 concurrent users
- [ ] Test 100 concurrent users
- [ ] Monitor metrics during load test
- [ ] Identify scaling limits

**4. Security Testing (2 hours)**
- [ ] Test API key authentication
- [ ] Test HMAC signature validation
- [ ] Test rate limiting
- [ ] Test input validation (malicious payloads)
- [ ] Test CORS configuration
- [ ] Security audit checklist

**Deliverable:** ✅ Test report with performance benchmarks and security audit

---

### Sub-Phase 3.5: Documentation & Launch Prep (12 hours)

**Goal:** Complete documentation for users and developers

#### Tasks

**1. User Documentation (4 hours)**
- [ ] Write user guide for Google Sheets Add-on
- [ ] Add screenshots and examples
- [ ] Document supported operations
- [ ] Add FAQ section
- [ ] Add troubleshooting guide
- [ ] Create video tutorial (optional)

**2. API Documentation (4 hours)**
- [ ] Generate OpenAPI/Swagger docs
- [ ] Add FastAPI /docs endpoint
- [ ] Document authentication
- [ ] Document rate limits
- [ ] Add example requests/responses
- [ ] Document error codes

**3. Developer Documentation (4 hours)**
- [ ] Architecture overview (already done ✅)
- [ ] Deployment guide
- [ ] Monitoring guide
- [ ] Contributing guide
- [ ] Code style guide
- [ ] Release process

**Deliverable:** ✅ Complete documentation package

---

### Sub-Phase 3.6: Production Monitoring & Optimization (12 hours)

**Goal:** Monitor production system and optimize based on real usage

#### Tasks

**1. Dashboard Creation (4 hours)**
- [ ] Create Grafana dashboard for API metrics
- [ ] Create dashboard for LLM metrics
- [ ] Create dashboard for session metrics
- [ ] Set up alerts for errors
- [ ] Set up alerts for high latency
- [ ] Set up alerts for rate limit breaches

**2. Log Analysis (4 hours)**
- [ ] Set up Loki queries for common patterns
- [ ] Analyze error logs
- [ ] Identify most common instructions
- [ ] Identify edge cases
- [ ] Create log-based alerts

**3. Optimization (4 hours)**
- [ ] Optimize slow endpoints
- [ ] Optimize LLM prompts
- [ ] Optimize database queries
- [ ] Add caching where appropriate
- [ ] Reduce memory usage
- [ ] Improve error messages

**Deliverable:** ✅ Optimized production system with comprehensive monitoring

---

### Sub-Phase 3.7: Google Workspace Marketplace Prep (20 hours)

**Goal:** Prepare for Google Workspace Marketplace listing

#### Tasks

**1. OAuth Configuration (8 hours)**
- [ ] Set up OAuth consent screen
- [ ] Configure scopes (minimal required)
- [ ] Write scope justifications
- [ ] Test OAuth flow
- [ ] Submit for verification
- [ ] Handle verification feedback

**2. Marketplace Listing (8 hours)**
- [ ] Create app listing
- [ ] Write app description
- [ ] Add screenshots
- [ ] Add demo video
- [ ] Set pricing (free/paid)
- [ ] Submit for review

**3. Privacy & Terms (4 hours)**
- [ ] Write privacy policy
- [ ] Write terms of service
- [ ] Add privacy policy URL to app
- [ ] Add terms of service URL to app
- [ ] Legal review (if required)

**Deliverable:** ✅ Apps Script add-on listed on Google Workspace Marketplace

---

## 📊 Phase 3 Timeline

| Week | Sub-Phase | Deliverable | Status |
|------|-----------|-------------|--------|
| **Week 1** | 3.1 + 3.2 | Instrumented backend + Deployment | 📝 |
| **Week 2** | 3.3 | Apps Script integration | 📝 |
| **Week 3** | 3.4 + 3.5 | Testing + Documentation | 📝 |
| **Week 4** | 3.6 + 3.7 | Monitoring + Marketplace | 📝 |

---

## 🎯 Success Criteria

### Technical Metrics
- ✅ All 355+ tests passing (including new integration tests)
- ✅ API P95 latency < 1 second
- ✅ LLM P95 latency < 2 seconds
- ✅ Error rate < 1%
- ✅ Uptime > 99.5%
- ✅ Test coverage > 85%

### User Metrics
- ✅ Successfully execute 95%+ of instructions
- ✅ Clarification rate < 10%
- ✅ User satisfaction > 4.5/5
- ✅ Average completion time < 30 seconds

### Observability Metrics
- ✅ All requests logged with context
- ✅ All metrics exported to Prometheus
- ✅ All traces exported to Jaeger/Tempo
- ✅ Grafana dashboards created
- ✅ Alerts configured and tested

---

## 🔥 Quick Start Guide for Phase 3.1 (First Task)

### Step 1: Create Observability Middleware

```bash
cd /workspaces/spilot
touch agent/api/observability_middleware.py
```

**agent/api/observability_middleware.py:**
```python
import uuid
from datetime import datetime, timezone
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from agent.utils import (
    get_logger,
    get_tracer,
    get_metrics_collector,
    LogContext,
    SpanKind,
    SpanStatus,
)

logger = get_logger(__name__)
tracer = get_tracer("sheetcopilot-api")
metrics = get_metrics_collector()


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """
    Middleware that adds observability to all HTTP requests.
    
    Features:
    - Generates unique request_id for each request
    - Extracts W3C Trace Context from headers
    - Creates server span for distributed tracing
    - Sets log context for structured logging
    - Records metrics for monitoring
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate request ID
        request_id = str(uuid.uuid4())
        
        # Extract trace context from headers (W3C Trace Context)
        traceparent = request.headers.get("traceparent")
        parent_context = None
        if traceparent:
            try:
                parent_context = tracer.extract_context(traceparent)
            except Exception as e:
                logger.warning(f"Failed to extract trace context: {e}")
        
        # Start server span
        span_name = f"{request.method} {request.url.path}"
        with tracer.start_span(
            span_name,
            kind=SpanKind.SERVER,
            parent_context=parent_context
        ) as span:
            # Set span attributes
            span.set_attribute("http.method", request.method)
            span.set_attribute("http.url", str(request.url))
            span.set_attribute("http.scheme", request.url.scheme)
            span.set_attribute("http.host", request.url.netloc)
            span.set_attribute("http.target", request.url.path)
            
            # Set log context
            with LogContext(
                request_id=request_id,
                trace_id=span.context.trace_id,
                span_id=span.context.span_id
            ):
                # Log request
                logger.info(
                    f"Incoming request: {request.method} {request.url.path}",
                    extra={
                        "http_method": request.method,
                        "http_path": request.url.path,
                        "client_host": request.client.host if request.client else None,
                    }
                )
                
                # Record request metric
                metrics.increment(
                    "http_requests_total",
                    labels={
                        "method": request.method,
                        "endpoint": request.url.path,
                    }
                )
                
                # Process request
                start_time = datetime.now(timezone.utc)
                try:
                    response = await call_next(request)
                    
                    # Calculate duration
                    duration = (datetime.now(timezone.utc) - start_time).total_seconds()
                    
                    # Record metrics
                    metrics.observe(
                        "http_request_duration_seconds",
                        duration,
                        labels={
                            "method": request.method,
                            "endpoint": request.url.path,
                            "status": str(response.status_code),
                        }
                    )
                    
                    # Set span attributes
                    span.set_attribute("http.status_code", response.status_code)
                    span.set_attribute("http.response_size", 
                                     response.headers.get("content-length", 0))
                    
                    # Set span status
                    if response.status_code >= 500:
                        span.set_status(SpanStatus.ERROR, "Server error")
                    elif response.status_code >= 400:
                        span.set_status(SpanStatus.ERROR, "Client error")
                    else:
                        span.set_status(SpanStatus.OK)
                    
                    # Log response
                    logger.info(
                        f"Request completed: {response.status_code}",
                        extra={
                            "http_status": response.status_code,
                            "duration_ms": duration * 1000,
                        }
                    )
                    
                    # Add trace context to response headers
                    response.headers["X-Request-ID"] = request_id
                    response.headers["X-Trace-ID"] = span.context.trace_id
                    
                    return response
                    
                except Exception as e:
                    # Calculate duration
                    duration = (datetime.now(timezone.utc) - start_time).total_seconds()
                    
                    # Log error
                    logger.error(
                        f"Request failed: {str(e)}",
                        extra={
                            "error_type": type(e).__name__,
                            "duration_ms": duration * 1000,
                        },
                        exc_info=True
                    )
                    
                    # Record error metric
                    metrics.increment(
                        "http_requests_total",
                        labels={
                            "method": request.method,
                            "endpoint": request.url.path,
                            "status": "500",
                        }
                    )
                    
                    # Set span error status
                    span.set_status(SpanStatus.ERROR, str(e))
                    
                    raise
```

### Step 2: Add Middleware to FastAPI App

Update **agent/api/main.py:**
```python
from agent.api.observability_middleware import ObservabilityMiddleware

# Add after creating app
app.add_middleware(ObservabilityMiddleware)
```

### Step 3: Add /metrics Endpoint

Update **agent/api/routes.py:**
```python
from fastapi import Response
from agent.utils import get_metrics_collector

@router.get("/metrics")
async def metrics_endpoint():
    """
    Prometheus metrics endpoint.
    
    Returns metrics in Prometheus text format for scraping.
    """
    metrics = get_metrics_collector()
    return Response(
        content=metrics.export(),
        media_type="text/plain; version=0.0.4"
    )
```

### Step 4: Test Instrumentation

```bash
# Start server
cd /workspaces/spilot
uvicorn agent.api.main:app --reload

# In another terminal, make test request
curl -X POST http://localhost:8000/v1/plan \
  -H "Content-Type: application/json" \
  -d '{"instruction": "Write Hello to A1", "spreadsheet_id": "test123"}'

# Check metrics
curl http://localhost:8000/metrics

# Check logs (should see JSON with request_id, trace_id)
tail -f logs/app.log
```

---

## 📚 Resources

### Documentation
- **W3C Trace Context:** https://www.w3.org/TR/trace-context/
- **Prometheus Exposition Format:** https://prometheus.io/docs/instrumenting/exposition_formats/
- **FastAPI Middleware:** https://fastapi.tiangolo.com/tutorial/middleware/
- **Google Apps Script:** https://developers.google.com/apps-script

### Monitoring Tools
- **Prometheus:** https://prometheus.io/
- **Grafana:** https://grafana.com/
- **Loki:** https://grafana.com/oss/loki/
- **Jaeger:** https://www.jaegertracing.io/

### Deployment Platforms
- **Cloud Run:** https://cloud.google.com/run
- **Railway:** https://railway.app/
- **Render:** https://render.com/

---

## ✅ Phase 3 Checklist

### Week 1: Instrumentation & Deployment
- [ ] Create ObservabilityMiddleware
- [ ] Add /metrics endpoint
- [ ] Instrument all route handlers
- [ ] Instrument LLM clients
- [ ] Create Dockerfile
- [ ] Deploy to Cloud Run/Railway
- [ ] Set up Prometheus
- [ ] Set up Grafana

### Week 2: Apps Script Integration
- [ ] Update BACKEND_URL to production
- [ ] Test all 44 executor methods
- [ ] Refine UI/UX
- [ ] Deploy to test spreadsheet
- [ ] Fix bugs
- [ ] User testing

### Week 3: Testing & Documentation
- [ ] Functional testing (10+ scenarios)
- [ ] Performance testing
- [ ] Load testing
- [ ] Security testing
- [ ] Write user guide
- [ ] Write API docs
- [ ] Create video tutorial

### Week 4: Optimization & Launch
- [ ] Create monitoring dashboards
- [ ] Set up alerts
- [ ] Optimize based on metrics
- [ ] OAuth configuration
- [ ] Marketplace listing
- [ ] Privacy policy & ToS
- [ ] Launch! 🚀

---

*Ready to start? Begin with Sub-Phase 3.1: Observability Integration!*

**Command to start:**
```bash
cd /workspaces/spilot
touch agent/api/observability_middleware.py
code agent/api/observability_middleware.py
```

---

*Last Updated: 2024-01-15*  
*Status: Phase 3 Planning Complete - Ready to Execute*  
*Next Action: Implement ObservabilityMiddleware* 🚀