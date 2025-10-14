"""
Tests for distributed tracing module.
"""

import pytest
import time
from agent.utils.tracer import (
    SpanContext,
    Span,
    SpanKind,
    SpanStatus,
    Tracer,
    TracerProvider,
    get_tracer,
    parse_trace_context,
    inject_trace_context,
)


class TestSpanContext:
    """Test SpanContext functionality."""
    
    def test_span_context_creation(self):
        """Test creating span context."""
        context = SpanContext(
            trace_id="trace123",
            span_id="span456",
            parent_span_id="parent789"
        )
        
        assert context.trace_id == "trace123"
        assert context.span_id == "span456"
        assert context.parent_span_id == "parent789"
        assert context.trace_flags == 1
    
    def test_span_context_is_valid(self):
        """Test span context validation."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        assert context.is_valid()
        
        invalid_context = SpanContext(trace_id="", span_id="")
        assert not invalid_context.is_valid()
    
    def test_span_context_is_sampled(self):
        """Test sampling check."""
        sampled = SpanContext(trace_id="trace123", span_id="span456", trace_flags=1)
        assert sampled.is_sampled()
        
        not_sampled = SpanContext(trace_id="trace123", span_id="span456", trace_flags=0)
        assert not not_sampled.is_sampled()


class TestSpan:
    """Test Span functionality."""
    
    def test_span_creation(self):
        """Test creating span."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        
        assert span.name == "test_span"
        assert span.context == context
        assert span.kind == SpanKind.INTERNAL
        assert span.start_time > 0
        assert span.end_time is None
    
    def test_set_attribute(self):
        """Test setting span attribute."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        
        span.set_attribute("key", "value")
        assert span.attributes["key"] == "value"
    
    def test_add_event(self):
        """Test adding event to span."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        
        span.add_event("event1", {"detail": "info"})
        
        assert len(span.events) == 1
        assert span.events[0]["name"] == "event1"
        assert span.events[0]["attributes"]["detail"] == "info"
    
    def test_set_status(self):
        """Test setting span status."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        
        span.set_status(SpanStatus.OK)
        assert span.status == SpanStatus.OK
        
        span.set_status(SpanStatus.ERROR, "Test error")
        assert span.status == SpanStatus.ERROR
        assert span.status_message == "Test error"
    
    def test_end_span(self):
        """Test ending span."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        
        time.sleep(0.01)
        span.end()
        
        assert span.end_time is not None
        assert span.end_time > span.start_time
    
    def test_duration(self):
        """Test span duration calculation."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        
        time.sleep(0.01)
        span.end()
        
        duration = span.duration()
        assert duration >= 0.01
    
    def test_to_dict(self):
        """Test converting span to dict."""
        context = SpanContext(trace_id="trace123", span_id="span456")
        span = Span(name="test_span", context=context)
        span.set_attribute("key", "value")
        span.add_event("event1")
        span.end()
        
        span_dict = span.to_dict()
        
        assert span_dict["name"] == "test_span"
        assert span_dict["trace_id"] == "trace123"
        assert span_dict["span_id"] == "span456"
        assert span_dict["attributes"]["key"] == "value"
        assert len(span_dict["events"]) == 1
        assert span_dict["duration_ms"] is not None


class TestTracer:
    """Test Tracer functionality."""
    
    def test_tracer_creation(self):
        """Test creating tracer."""
        tracer = Tracer("test_service")
        assert tracer.name == "test_service"
        assert tracer.enabled
    
    def test_start_span(self):
        """Test starting span."""
        tracer = Tracer("test_service")
        span = tracer.start_span("test_span")
        
        assert span.name == "test_span"
        assert span.context.is_valid()
        assert span.attributes["service.name"] == "test_service"
    
    def test_start_span_with_parent(self):
        """Test starting span with parent context."""
        tracer = Tracer("test_service")
        parent = tracer.start_span("parent_span")
        child = tracer.start_span("child_span", parent_context=parent.context)
        
        assert child.context.trace_id == parent.context.trace_id
        assert child.context.parent_span_id == parent.context.span_id
    
    def test_end_span(self):
        """Test ending span."""
        tracer = Tracer("test_service")
        span = tracer.start_span("test_span")
        
        tracer.end_span(span)
        
        assert span.end_time is not None
        assert len(tracer.get_completed_spans()) == 1
    
    def test_span_context_manager(self):
        """Test span context manager."""
        tracer = Tracer("test_service")
        
        with tracer.span("test_span") as span:
            span.set_attribute("key", "value")
        
        assert span.end_time is not None
        assert span.status == SpanStatus.OK
    
    def test_span_context_manager_with_exception(self):
        """Test span context manager with exception."""
        tracer = Tracer("test_service")
        
        try:
            with tracer.span("test_span") as span:
                raise ValueError("Test error")
        except ValueError:
            pass
        
        assert span.status == SpanStatus.ERROR
        assert span.status_message == "Test error"
        assert span.attributes["exception.type"] == "ValueError"
    
    def test_nested_spans(self):
        """Test nested spans."""
        tracer = Tracer("test_service")
        
        with tracer.span("parent") as parent:
            with tracer.span("child", parent_context=parent.context) as child:
                assert child.context.parent_span_id == parent.context.span_id
    
    def test_get_active_spans(self):
        """Test getting active spans."""
        tracer = Tracer("test_service")
        span1 = tracer.start_span("span1")
        span2 = tracer.start_span("span2")
        
        active = tracer.get_active_spans()
        assert len(active) == 2
    
    def test_get_completed_spans(self):
        """Test getting completed spans."""
        tracer = Tracer("test_service")
        span = tracer.start_span("test_span")
        tracer.end_span(span)
        
        completed = tracer.get_completed_spans()
        assert len(completed) == 1
        assert completed[0] == span
    
    def test_clear_spans(self):
        """Test clearing spans."""
        tracer = Tracer("test_service")
        span = tracer.start_span("test_span")
        tracer.end_span(span)
        
        tracer.clear()
        
        assert len(tracer.get_active_spans()) == 0
        assert len(tracer.get_completed_spans()) == 0
    
    def test_export_spans(self):
        """Test exporting spans."""
        tracer = Tracer("test_service")
        span = tracer.start_span("test_span")
        tracer.end_span(span)
        
        exported = tracer.export_spans()
        
        assert len(exported) == 1
        assert exported[0]["name"] == "test_span"
    
    def test_tracer_disabled(self):
        """Test tracer when disabled."""
        tracer = Tracer("test_service", enabled=False)
        span = tracer.start_span("test_span")
        
        # Should return no-op span
        assert not span.context.is_valid()


class TestTracerProvider:
    """Test TracerProvider functionality."""
    
    def test_provider_creation(self):
        """Test creating provider."""
        provider = TracerProvider()
        assert provider is not None
    
    def test_get_tracer(self):
        """Test getting tracer from provider."""
        provider = TracerProvider()
        tracer = provider.get_tracer("service1")
        
        assert isinstance(tracer, Tracer)
        assert tracer.name == "service1"
    
    def test_get_same_tracer(self):
        """Test getting same tracer returns same instance."""
        provider = TracerProvider()
        tracer1 = provider.get_tracer("service1")
        tracer2 = provider.get_tracer("service1")
        
        assert tracer1 is tracer2
    
    def test_get_multiple_tracers(self):
        """Test getting multiple tracers."""
        provider = TracerProvider()
        tracer1 = provider.get_tracer("service1")
        tracer2 = provider.get_tracer("service2")
        
        assert tracer1 is not tracer2
        assert tracer1.name == "service1"
        assert tracer2.name == "service2"
    
    def test_get_all_tracers(self):
        """Test getting all tracers."""
        provider = TracerProvider()
        provider.get_tracer("service1")
        provider.get_tracer("service2")
        
        all_tracers = provider.get_all_tracers()
        assert len(all_tracers) == 2
    
    def test_export_all_spans(self):
        """Test exporting spans from all tracers."""
        provider = TracerProvider()
        
        tracer1 = provider.get_tracer("service1")
        span1 = tracer1.start_span("span1")
        tracer1.end_span(span1)
        
        tracer2 = provider.get_tracer("service2")
        span2 = tracer2.start_span("span2")
        tracer2.end_span(span2)
        
        exported = provider.export_all_spans()
        
        assert "service1" in exported
        assert "service2" in exported
        assert len(exported["service1"]) == 1
        assert len(exported["service2"]) == 1


class TestGlobalTracer:
    """Test global tracer function."""
    
    def test_get_global_tracer(self):
        """Test getting global tracer."""
        tracer = get_tracer("test_service")
        assert isinstance(tracer, Tracer)
    
    def test_global_tracer_singleton(self):
        """Test global tracer returns same instance."""
        tracer1 = get_tracer("test_service")
        tracer2 = get_tracer("test_service")
        assert tracer1 is tracer2


class TestTraceContext:
    """Test W3C Trace Context support."""
    
    def test_parse_trace_context_valid(self):
        """Test parsing valid traceparent."""
        traceparent = "00-0af7651916cd43dd8448eb211c80319c-00f067aa0ba902b7-01"
        context = parse_trace_context(traceparent)
        
        assert context is not None
        assert context.trace_id == "0af7651916cd43dd8448eb211c80319c"
        assert context.span_id == "00f067aa0ba902b7"
        assert context.trace_flags == 1
    
    def test_parse_trace_context_invalid(self):
        """Test parsing invalid traceparent."""
        invalid = "invalid-trace-parent"
        context = parse_trace_context(invalid)
        
        assert context is None
    
    def test_inject_trace_context(self):
        """Test injecting trace context."""
        context = SpanContext(
            trace_id="0af7651916cd43dd8448eb211c80319c",
            span_id="00f067aa0ba902b7",
            trace_flags=1
        )
        
        traceparent = inject_trace_context(context)
        
        assert traceparent.startswith("00-")
        assert "0af7651916cd43dd8448eb211c80319c" in traceparent
        assert "00f067aa0ba902b7" in traceparent
    
    def test_roundtrip_trace_context(self):
        """Test roundtrip parse and inject."""
        original = "00-0af7651916cd43dd8448eb211c80319c-00f067aa0ba902b7-01"
        context = parse_trace_context(original)
        injected = inject_trace_context(context)
        
        assert original == injected


class TestSpanKinds:
    """Test different span kinds."""
    
    def test_internal_span(self):
        """Test internal span kind."""
        tracer = Tracer("test")
        span = tracer.start_span("test", kind=SpanKind.INTERNAL)
        assert span.kind == SpanKind.INTERNAL
    
    def test_server_span(self):
        """Test server span kind."""
        tracer = Tracer("test")
        span = tracer.start_span("test", kind=SpanKind.SERVER)
        assert span.kind == SpanKind.SERVER
    
    def test_client_span(self):
        """Test client span kind."""
        tracer = Tracer("test")
        span = tracer.start_span("test", kind=SpanKind.CLIENT)
        assert span.kind == SpanKind.CLIENT


class TestSpanAttributes:
    """Test span attributes."""
    
    def test_custom_attributes(self):
        """Test custom attributes."""
        tracer = Tracer("test")
        span = tracer.start_span(
            "test",
            attributes={"http.method": "GET", "http.url": "/api/v1"}
        )
        
        assert span.attributes["http.method"] == "GET"
        assert span.attributes["http.url"] == "/api/v1"
    
    def test_attribute_types(self):
        """Test different attribute types."""
        tracer = Tracer("test")
        span = tracer.start_span("test")
        
        span.set_attribute("string_attr", "value")
        span.set_attribute("int_attr", 42)
        span.set_attribute("float_attr", 3.14)
        span.set_attribute("bool_attr", True)
        
        assert span.attributes["string_attr"] == "value"
        assert span.attributes["int_attr"] == 42
        assert span.attributes["float_attr"] == 3.14
        assert span.attributes["bool_attr"] is True


class TestThreadSafety:
    """Test thread safety of tracer."""
    
    def test_concurrent_span_creation(self):
        """Test concurrent span creation."""
        import threading
        
        tracer = Tracer("test")
        results = []
        
        def create_spans():
            for i in range(10):
                with tracer.span(f"span_{i}"):
                    results.append(i)
        
        threads = [threading.Thread(target=create_spans) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 50
        completed = tracer.get_completed_spans()
        assert len(completed) == 50