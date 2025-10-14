"""
Distributed tracing with OpenTelemetry integration.

This module provides distributed tracing capabilities for tracking
requests across services and components.
"""

import time
import uuid
from contextlib import contextmanager
from typing import Dict, Optional, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from threading import Lock


class SpanKind(Enum):
    """Span kind enumeration."""
    INTERNAL = "internal"
    SERVER = "server"
    CLIENT = "client"
    PRODUCER = "producer"
    CONSUMER = "consumer"


class SpanStatus(Enum):
    """Span status enumeration."""
    UNSET = "unset"
    OK = "ok"
    ERROR = "error"


@dataclass
class SpanContext:
    """
    Span context for distributed tracing.
    
    Attributes:
        trace_id: Unique trace identifier
        span_id: Unique span identifier
        parent_span_id: Parent span identifier
        trace_flags: Trace flags (sampling decision)
    """
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    trace_flags: int = 1  # 1 = sampled
    
    def is_valid(self) -> bool:
        """Check if context is valid."""
        return bool(self.trace_id and self.span_id)
    
    def is_sampled(self) -> bool:
        """Check if trace is sampled."""
        return bool(self.trace_flags & 1)


@dataclass
class Span:
    """
    Span represents a single operation in a trace.
    
    Attributes:
        name: Span name
        context: Span context
        kind: Span kind
        start_time: Start timestamp
        end_time: End timestamp
        attributes: Span attributes
        events: Span events
        status: Span status
        status_message: Status message for errors
    """
    name: str
    context: SpanContext
    kind: SpanKind = SpanKind.INTERNAL
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)
    status: SpanStatus = SpanStatus.UNSET
    status_message: Optional[str] = None
    
    def set_attribute(self, key: str, value: Any):
        """Set span attribute."""
        self.attributes[key] = value
    
    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Add event to span."""
        event = {
            "name": name,
            "timestamp": time.time(),
            "attributes": attributes or {}
        }
        self.events.append(event)
    
    def set_status(self, status: SpanStatus, message: Optional[str] = None):
        """Set span status."""
        self.status = status
        self.status_message = message
    
    def end(self):
        """End span."""
        if not self.end_time:
            self.end_time = time.time()
    
    def duration(self) -> float:
        """Get span duration in seconds."""
        if self.end_time:
            return self.end_time - self.start_time
        return time.time() - self.start_time
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert span to dictionary."""
        return {
            "name": self.name,
            "trace_id": self.context.trace_id,
            "span_id": self.context.span_id,
            "parent_span_id": self.context.parent_span_id,
            "kind": self.kind.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_ms": self.duration() * 1000 if self.end_time else None,
            "attributes": self.attributes,
            "events": self.events,
            "status": self.status.value,
            "status_message": self.status_message,
        }


class Tracer:
    """
    Tracer for creating and managing spans.
    
    Features:
    - Hierarchical span management
    - Context propagation
    - Automatic span lifecycle
    - Integration with logging
    """
    
    def __init__(self, name: str, enabled: bool = True):
        """
        Initialize tracer.
        
        Args:
            name: Tracer name (usually service name)
            enabled: Whether tracing is enabled
        """
        self.name = name
        self.enabled = enabled
        self._active_spans: Dict[str, Span] = {}
        self._completed_spans: List[Span] = []
        self._lock = Lock()
    
    def start_span(
        self,
        name: str,
        kind: SpanKind = SpanKind.INTERNAL,
        parent_context: Optional[SpanContext] = None,
        attributes: Optional[Dict[str, Any]] = None
    ) -> Span:
        """
        Start a new span.
        
        Args:
            name: Span name
            kind: Span kind
            parent_context: Parent span context
            attributes: Initial attributes
            
        Returns:
            New span instance
        """
        if not self.enabled:
            # Return a no-op span
            return self._create_noop_span(name)
        
        # Generate IDs
        trace_id = parent_context.trace_id if parent_context else self._generate_trace_id()
        span_id = self._generate_span_id()
        parent_span_id = parent_context.span_id if parent_context else None
        
        # Create span context
        context = SpanContext(
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id
        )
        
        # Create span
        span = Span(
            name=name,
            context=context,
            kind=kind,
            attributes=attributes or {}
        )
        
        # Add tracer info
        span.set_attribute("service.name", self.name)
        
        # Register span
        with self._lock:
            self._active_spans[span_id] = span
        
        return span
    
    def end_span(self, span: Span):
        """
        End a span.
        
        Args:
            span: Span to end
        """
        if not self.enabled:
            return
        
        span.end()
        
        with self._lock:
            if span.context.span_id in self._active_spans:
                del self._active_spans[span.context.span_id]
            self._completed_spans.append(span)
    
    def _generate_trace_id(self) -> str:
        """Generate unique trace ID."""
        return uuid.uuid4().hex
    
    def _generate_span_id(self) -> str:
        """Generate unique span ID."""
        return uuid.uuid4().hex[:16]
    
    def _create_noop_span(self, name: str) -> Span:
        """Create no-op span when tracing is disabled."""
        context = SpanContext(trace_id="", span_id="")
        return Span(name=name, context=context)
    
    @contextmanager
    def span(
        self,
        name: str,
        kind: SpanKind = SpanKind.INTERNAL,
        parent_context: Optional[SpanContext] = None,
        attributes: Optional[Dict[str, Any]] = None
    ):
        """
        Context manager for span lifecycle.
        
        Usage:
            with tracer.span("database_query", attributes={"query": "SELECT ..."}) as span:
                result = execute_query()
                span.set_attribute("result_count", len(result))
        
        Args:
            name: Span name
            kind: Span kind
            parent_context: Parent context
            attributes: Initial attributes
        """
        span = self.start_span(name, kind, parent_context, attributes)
        try:
            yield span
            if self.enabled:
                span.set_status(SpanStatus.OK)
        except Exception as e:
            if self.enabled:
                span.set_status(SpanStatus.ERROR, str(e))
                span.set_attribute("exception.type", type(e).__name__)
                span.set_attribute("exception.message", str(e))
            raise
        finally:
            if self.enabled:
                self.end_span(span)
    
    def get_completed_spans(self) -> List[Span]:
        """Get all completed spans."""
        with self._lock:
            return self._completed_spans.copy()
    
    def get_active_spans(self) -> List[Span]:
        """Get all active spans."""
        with self._lock:
            return list(self._active_spans.values())
    
    def clear(self):
        """Clear all spans (for testing)."""
        with self._lock:
            self._active_spans.clear()
            self._completed_spans.clear()
    
    def export_spans(self) -> List[Dict[str, Any]]:
        """
        Export completed spans as dictionaries.
        
        Returns:
            List of span dictionaries
        """
        with self._lock:
            return [span.to_dict() for span in self._completed_spans]


class TracerProvider:
    """
    Provider for managing multiple tracers.
    
    This allows different services/components to have their own tracers.
    """
    
    def __init__(self):
        """Initialize tracer provider."""
        self._tracers: Dict[str, Tracer] = {}
        self._lock = Lock()
    
    def get_tracer(self, name: str, enabled: bool = True) -> Tracer:
        """
        Get or create a tracer.
        
        Args:
            name: Tracer name
            enabled: Whether tracing is enabled
            
        Returns:
            Tracer instance
        """
        with self._lock:
            if name not in self._tracers:
                self._tracers[name] = Tracer(name, enabled)
            return self._tracers[name]
    
    def get_all_tracers(self) -> List[Tracer]:
        """Get all tracers."""
        with self._lock:
            return list(self._tracers.values())
    
    def export_all_spans(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Export spans from all tracers.
        
        Returns:
            Dictionary mapping tracer name to spans
        """
        with self._lock:
            return {
                name: tracer.export_spans()
                for name, tracer in self._tracers.items()
            }


# Global tracer provider
_tracer_provider = TracerProvider()


def get_tracer(name: str, enabled: bool = True) -> Tracer:
    """
    Get a tracer instance.
    
    Args:
        name: Tracer name (usually service name)
        enabled: Whether tracing is enabled
        
    Returns:
        Tracer instance
    """
    return _tracer_provider.get_tracer(name, enabled)


def parse_trace_context(traceparent: str) -> Optional[SpanContext]:
    """
    Parse W3C Trace Context traceparent header.
    
    Format: 00-{trace_id}-{span_id}-{flags}
    
    Args:
        traceparent: Traceparent header value
        
    Returns:
        SpanContext if valid, None otherwise
    """
    try:
        parts = traceparent.split("-")
        if len(parts) != 4 or parts[0] != "00":
            return None
        
        return SpanContext(
            trace_id=parts[1],
            span_id=parts[2],
            trace_flags=int(parts[3], 16)
        )
    except Exception:
        return None


def inject_trace_context(context: SpanContext) -> str:
    """
    Create W3C Trace Context traceparent header.
    
    Args:
        context: Span context
        
    Returns:
        Traceparent header value
    """
    return f"00-{context.trace_id}-{context.span_id}-{context.trace_flags:02x}"