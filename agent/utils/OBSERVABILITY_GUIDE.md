# Observability Stack Usage Guide

This guide explains how to use the production-ready observability stack for structured logging, metrics collection, and distributed tracing.

## Table of Contents

1. [Structured Logging](#structured-logging)
2. [Prometheus Metrics](#prometheus-metrics)
3. [Distributed Tracing](#distributed-tracing)
4. [Integration Examples](#integration-examples)

---

## Structured Logging

### Basic Usage

```python
from agent.utils.logger import get_logger

# Create a logger for your module
logger = get_logger(__name__)

# Log messages with different levels
logger.debug("Debug information", detail="value")
logger.info("Request received", endpoint="/v1/plan")
logger.warning("High memory usage", usage_mb=1024)
logger.error("Request failed", error_code="ERR001")
logger.critical("System failure", component="database")

# Log exceptions with traceback
try:
    risky_operation()
except Exception as e:
    logger.exception("Operation failed", exc_info=e, user_id="user-123")
```

### Context Propagation

```python
from agent.utils.logger import LogContext, set_request_context, get_logger

logger = get_logger(__name__)

# Method 1: Using context manager
with LogContext(request_id="req-123", session_id="sess-456"):
    logger.info("Processing request")
    # All logs within this block will include request_id and session_id
    
    process_data()  # Logs here also inherit context
    
# Method 2: Direct context setting
set_request_context(
    request_id="req-123",
    session_id="sess-456",
    user_id="user-789",
    trace_id="trace-abc"
)

logger.info("Request completed")  # Will include all context
```

### File Output

```python
from agent.utils.logger import get_logger

# Log to both console and file
logger = get_logger(
    __name__,
    level="DEBUG",
    output_file="/var/log/app/api.log",
    enable_console=True
)

logger.info("Application started")
```

### JSON Output Format

All logs are automatically formatted as JSON:

```json
{
  "level": "INFO",
  "logger": "agent.api.routes",
  "message": "Request received",
  "timestamp": "2024-01-15T10:30:45.123456Z",
  "request_id": "req-123",
  "session_id": "sess-456",
  "user_id": "user-789",
  "trace_id": "trace-abc",
  "thread_id": 12345,
  "endpoint": "/v1/plan"
}
```

---

## Prometheus Metrics

### Counter Metrics

Counters only increase (never decrease):

```python
from agent.utils.metrics import get_metrics_collector

metrics = get_metrics_collector()

# Create counter
requests_total = metrics.counter(
    "http_requests_total",
    "Total HTTP requests",
    labels=["method", "endpoint", "status"]
)

# Increment counter
requests_total.inc(1, {"method": "POST", "endpoint": "/v1/plan", "status": "200"})
requests_total.inc(1, {"method": "GET", "endpoint": "/v1/sessions", "status": "200"})

# Increment by specific amount
bytes_sent = metrics.counter("http_bytes_sent_total", "Total bytes sent")
bytes_sent.inc(1024)
```

### Gauge Metrics

Gauges can go up or down:

```python
from agent.utils.metrics import get_metrics_collector

metrics = get_metrics_collector()

# Create gauge
active_connections = metrics.gauge(
    "active_connections",
    "Number of active connections",
    labels=["type"]
)

# Set value
active_connections.set(42, {"type": "websocket"})

# Increment/decrement
active_connections.inc(1, {"type": "http"})
active_connections.dec(1, {"type": "http"})

# Track queue size
queue_size = metrics.gauge("queue_size", "Items in queue")
queue_size.set(len(task_queue))
```

### Histogram Metrics

Histograms track distribution of values:

```python
from agent.utils.metrics import get_metrics_collector, measure_time

metrics = get_metrics_collector()

# Create histogram with custom buckets
request_duration = metrics.histogram(
    "http_request_duration_seconds",
    "HTTP request duration",
    labels=["method", "endpoint"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]
)

# Method 1: Manual observation
start = time.time()
process_request()
duration = time.time() - start
request_duration.observe(duration, {"method": "POST", "endpoint": "/v1/plan"})

# Method 2: Using context manager (recommended)
with measure_time(request_duration, {"method": "POST", "endpoint": "/v1/plan"}):
    process_request()  # Duration automatically tracked
```

### Summary Metrics

Summaries track count and sum:

```python
from agent.utils.metrics import get_metrics_collector

metrics = get_metrics_collector()

# Create summary
response_size = metrics.summary(
    "http_response_size_bytes",
    "HTTP response size",
    labels=["endpoint"]
)

# Observe values
response_size.observe(1024, {"endpoint": "/v1/plan"})
response_size.observe(2048, {"endpoint": "/v1/sessions"})
```

### Exporting Metrics

```python
from agent.utils.metrics import get_metrics_collector

metrics = get_metrics_collector()

# Export in Prometheus format
prometheus_output = metrics.export_prometheus()
print(prometheus_output)

# Example output:
# # HELP http_requests_total Total HTTP requests
# # TYPE http_requests_total counter
# http_requests_total{method="POST",endpoint="/v1/plan",status="200"} 42.0
```

### FastAPI Integration

```python
from fastapi import FastAPI, Response
from agent.utils.metrics import get_metrics_collector

app = FastAPI()
metrics = get_metrics_collector()

@app.get("/metrics")
async def get_metrics():
    """Prometheus metrics endpoint."""
    output = metrics.export_prometheus()
    return Response(content=output, media_type="text/plain")
```

---

## Distributed Tracing

### Basic Tracing

```python
from agent.utils.tracer import get_tracer, SpanKind, SpanStatus

tracer = get_tracer("my_service")

# Create and end span manually
span = tracer.start_span("process_request", kind=SpanKind.SERVER)
span.set_attribute("user_id", "user-123")
span.set_attribute("http.method", "POST")

try:
    result = process_request()
    span.set_status(SpanStatus.OK)
except Exception as e:
    span.set_status(SpanStatus.ERROR, str(e))
finally:
    tracer.end_span(span)
```

### Context Manager (Recommended)

```python
from agent.utils.tracer import get_tracer, SpanKind

tracer = get_tracer("my_service")

# Automatic span lifecycle management
with tracer.span("database_query", kind=SpanKind.CLIENT) as span:
    span.set_attribute("query", "SELECT * FROM users")
    span.set_attribute("database", "postgres")
    
    result = execute_query()
    
    span.set_attribute("result_count", len(result))
    # Span automatically ends and status set to OK
```

### Nested Spans

```python
from agent.utils.tracer import get_tracer

tracer = get_tracer("my_service")

with tracer.span("process_order") as parent_span:
    parent_span.set_attribute("order_id", "order-123")
    
    with tracer.span("validate_order", parent_context=parent_span.context) as child_span:
        validate_order()
    
    with tracer.span("charge_payment", parent_context=parent_span.context) as child_span:
        charge_payment()
    
    with tracer.span("send_confirmation", parent_context=parent_span.context) as child_span:
        send_email()
```

### Span Events

```python
from agent.utils.tracer import get_tracer

tracer = get_tracer("my_service")

with tracer.span("process_batch") as span:
    span.add_event("batch_started", {"batch_size": 100})
    
    for i in range(100):
        process_item(i)
        if i % 10 == 0:
            span.add_event("progress_update", {"processed": i})
    
    span.add_event("batch_completed", {"total": 100})
```

### W3C Trace Context

```python
from agent.utils.tracer import parse_trace_context, inject_trace_context, get_tracer

tracer = get_tracer("my_service")

# Parse incoming traceparent header
traceparent = request.headers.get("traceparent")
parent_context = parse_trace_context(traceparent)

# Create child span
with tracer.span("handle_request", parent_context=parent_context) as span:
    process_request()
    
    # Inject trace context for outgoing requests
    outgoing_traceparent = inject_trace_context(span.context)
    headers = {"traceparent": outgoing_traceparent}
    
    response = requests.post(url, headers=headers)
```

### Export Spans

```python
from agent.utils.tracer import get_tracer

tracer = get_tracer("my_service")

# Process requests with tracing
with tracer.span("request1"):
    pass

with tracer.span("request2"):
    pass

# Export all completed spans
spans = tracer.export_spans()

# Send to OpenTelemetry collector or logging system
for span in spans:
    print(span)
    # {
    #   "name": "request1",
    #   "trace_id": "abc123",
    #   "span_id": "def456",
    #   "duration_ms": 123.45,
    #   "attributes": {...},
    #   ...
    # }
```

---

## Integration Examples

### FastAPI Middleware

```python
from fastapi import FastAPI, Request
from agent.utils.logger import get_logger, LogContext
from agent.utils.metrics import get_metrics_collector, measure_time
from agent.utils.tracer import get_tracer, SpanKind, parse_trace_context, inject_trace_context
import uuid
import time

app = FastAPI()
logger = get_logger(__name__)
metrics = get_metrics_collector()
tracer = get_tracer("api_service")

# Metrics
requests_total = metrics.counter("http_requests_total", "Total requests", ["method", "endpoint", "status"])
request_duration = metrics.histogram("http_request_duration_seconds", "Request duration", ["method", "endpoint"])
active_requests = metrics.gauge("http_active_requests", "Active requests")

@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    # Generate request ID
    request_id = str(uuid.uuid4())
    
    # Parse trace context from headers
    traceparent = request.headers.get("traceparent")
    parent_context = parse_trace_context(traceparent) if traceparent else None
    
    # Start span
    with tracer.span(
        f"{request.method} {request.url.path}",
        kind=SpanKind.SERVER,
        parent_context=parent_context,
        attributes={
            "http.method": request.method,
            "http.url": str(request.url),
            "http.client_ip": request.client.host,
        }
    ) as span:
        # Set logging context
        with LogContext(
            request_id=request_id,
            trace_id=span.context.trace_id
        ):
            # Increment active requests
            active_requests.inc()
            
            # Log request
            logger.info(
                "Request received",
                method=request.method,
                path=request.url.path
            )
            
            # Measure duration
            start_time = time.time()
            
            try:
                # Process request
                response = await call_next(request)
                
                # Record metrics
                duration = time.time() - start_time
                request_duration.observe(
                    duration,
                    {"method": request.method, "endpoint": request.url.path}
                )
                requests_total.inc(
                    1,
                    {"method": request.method, "endpoint": request.url.path, "status": str(response.status_code)}
                )
                
                # Add span attributes
                span.set_attribute("http.status_code", response.status_code)
                
                # Log response
                logger.info(
                    "Request completed",
                    status_code=response.status_code,
                    duration_ms=duration * 1000
                )
                
                # Add tracing headers to response
                response.headers["X-Request-Id"] = request_id
                response.headers["traceparent"] = inject_trace_context(span.context)
                
                return response
                
            except Exception as e:
                # Log error
                logger.exception("Request failed", exc_info=e)
                
                # Record error metric
                requests_total.inc(
                    1,
                    {"method": request.method, "endpoint": request.url.path, "status": "500"}
                )
                
                raise
                
            finally:
                # Decrement active requests
                active_requests.dec()

@app.get("/metrics")
async def get_metrics():
    """Prometheus metrics endpoint."""
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(metrics.export_prometheus())

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### Background Task Monitoring

```python
from agent.utils.logger import get_logger, LogContext
from agent.utils.metrics import get_metrics_collector
from agent.utils.tracer import get_tracer
import asyncio

logger = get_logger(__name__)
metrics = get_metrics_collector()
tracer = get_tracer("background_worker")

# Metrics
tasks_total = metrics.counter("tasks_completed_total", "Tasks completed", ["status"])
task_duration = metrics.histogram("task_duration_seconds", "Task duration")
queue_size = metrics.gauge("task_queue_size", "Queue size")

async def process_task(task_id: str, task_data: dict):
    """Process background task with full observability."""
    
    with LogContext(request_id=task_id):
        with tracer.span("process_task", attributes={"task_id": task_id}) as span:
            logger.info("Task started", task_type=task_data.get("type"))
            
            start_time = time.time()
            
            try:
                # Simulate task processing
                result = await do_work(task_data)
                
                # Record success
                duration = time.time() - start_time
                task_duration.observe(duration)
                tasks_total.inc(1, {"status": "success"})
                
                logger.info("Task completed", duration_ms=duration * 1000)
                span.set_attribute("result", result)
                
                return result
                
            except Exception as e:
                # Record failure
                tasks_total.inc(1, {"status": "failure"})
                logger.exception("Task failed", exc_info=e)
                raise

async def background_worker():
    """Background worker with queue monitoring."""
    while True:
        # Update queue size metric
        queue_size.set(len(task_queue))
        
        if task_queue:
            task_id, task_data = task_queue.pop(0)
            await process_task(task_id, task_data)
        else:
            await asyncio.sleep(1)
```

---

## Best Practices

### Logging

1. **Use appropriate log levels:**
   - DEBUG: Detailed diagnostic info (development only)
   - INFO: General informational messages
   - WARNING: Warning messages (recoverable issues)
   - ERROR: Error messages (handled failures)
   - CRITICAL: Critical failures requiring immediate attention

2. **Include context:**
   - Always set request_id and session_id for API requests
   - Include user_id (hashed) for user-specific operations
   - Use trace_id to correlate logs with traces

3. **Avoid logging sensitive data:**
   - Never log passwords, API keys, or tokens
   - Hash or mask PII (email, phone numbers)
   - Sanitize error messages containing user input

### Metrics

1. **Use descriptive names:**
   - Follow Prometheus naming conventions: `<namespace>_<name>_<unit>`
   - Example: `http_request_duration_seconds`, `database_connections_total`

2. **Choose the right metric type:**
   - Counter: Things that only increase (requests, errors)
   - Gauge: Current values (connections, queue size)
   - Histogram: Distributions (duration, size)
   - Summary: Aggregated statistics

3. **Use labels wisely:**
   - Keep cardinality low (avoid unique IDs as labels)
   - Use consistent label names across metrics
   - Example: `["method", "endpoint", "status"]`

### Tracing

1. **Span naming:**
   - Use operation names: `database_query`, `http_request`, `process_payment`
   - Include method for HTTP: `POST /v1/plan`

2. **Span attributes:**
   - Add relevant context: `user_id`, `order_id`, `query_type`
   - Include HTTP details: `http.method`, `http.url`, `http.status_code`

3. **Use span kinds appropriately:**
   - SERVER: Handling incoming requests
   - CLIENT: Making outgoing calls
   - INTERNAL: Internal operations

---

## Testing

All observability modules are fully tested:

```bash
# Run all observability tests
pytest tests/test_logger.py tests/test_metrics.py tests/test_tracer.py -v

# Test results:
# - test_logger.py: 26/26 passing ✅
# - test_metrics.py: 32/32 passing ✅
# - test_tracer.py: 46/46 passing ✅
# - Total: 104/104 tests passing (100%) ✅
```

---

## Production Deployment

### Configuration

```yaml
# config/observability.yaml
logging:
  level: INFO
  output_file: /var/log/app/api.log
  enable_console: true

metrics:
  enabled: true
  port: 9090
  path: /metrics

tracing:
  enabled: true
  sample_rate: 0.1  # Sample 10% of requests
  exporter: otlp  # OpenTelemetry Protocol
  endpoint: http://otel-collector:4317
```

### Docker Integration

```dockerfile
# Dockerfile
FROM python:3.12-slim

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY agent/ /app/agent/

# Create log directory
RUN mkdir -p /var/log/app

# Expose metrics port
EXPOSE 9090

# Run application
CMD ["uvicorn", "agent.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Monitoring Stack

For production, integrate with:

- **Prometheus**: Scrape metrics from `/metrics` endpoint
- **Grafana**: Visualize metrics with dashboards
- **Loki**: Aggregate JSON logs for querying
- **Jaeger/Tempo**: Store and visualize distributed traces

---

## Support

For issues or questions about the observability stack, see:
- Test files: `tests/test_logger.py`, `tests/test_metrics.py`, `tests/test_tracer.py`
- Source code: `agent/utils/logger.py`, `agent/utils/metrics.py`, `agent/utils/tracer.py`