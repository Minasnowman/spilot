"""
Tests for Prometheus metrics collection.
"""

import pytest
import time
from agent.utils.metrics import (
    MetricsCollector,
    Counter,
    Gauge,
    Histogram,
    Summary,
    measure_time,
    get_metrics_collector,
)


class TestCounter:
    """Test Counter metric."""
    
    def test_counter_increment(self):
        """Test counter increment."""
        counter = Counter("test_counter", "Test counter", [])
        counter.inc()
        
        export = counter.export()
        assert any("test_counter 1" in line for line in export)
    
    def test_counter_increment_by_amount(self):
        """Test counter increment by amount."""
        counter = Counter("test_counter", "Test counter", [])
        counter.inc(5.0)
        
        export = counter.export()
        assert any("test_counter 5" in line for line in export)
    
    def test_counter_with_labels(self):
        """Test counter with labels."""
        counter = Counter("test_counter", "Test counter", ["method", "status"])
        counter.inc(1, {"method": "GET", "status": "200"})
        counter.inc(2, {"method": "POST", "status": "201"})
        
        export = counter.export()
        export_str = "\n".join(export)
        assert 'method="GET"' in export_str
        assert 'status="200"' in export_str
    
    def test_counter_multiple_increments(self):
        """Test multiple counter increments."""
        counter = Counter("test_counter", "Test counter", [])
        counter.inc(1)
        counter.inc(2)
        counter.inc(3)
        
        export = counter.export()
        assert any("test_counter 6" in line for line in export)
    
    def test_counter_export_format(self):
        """Test counter export format."""
        counter = Counter("requests_total", "Total requests", [])
        counter.inc()
        
        export = counter.export()
        assert "# HELP requests_total Total requests" in export
        assert "# TYPE requests_total counter" in export
        # Accept both integer and float format (1 or 1.0)
        assert any("requests_total 1" in line for line in export)


class TestGauge:
    """Test Gauge metric."""
    
    def test_gauge_set(self):
        """Test gauge set."""
        gauge = Gauge("test_gauge", "Test gauge", [])
        gauge.set(42.0)
        
        export = gauge.export()
        assert any("test_gauge 42" in line for line in export)
    
    def test_gauge_increment(self):
        """Test gauge increment."""
        gauge = Gauge("test_gauge", "Test gauge", [])
        gauge.set(10.0)
        gauge.inc(5.0)
        
        export = gauge.export()
        assert any("test_gauge 15" in line for line in export)
    
    def test_gauge_decrement(self):
        """Test gauge decrement."""
        gauge = Gauge("test_gauge", "Test gauge", [])
        gauge.set(10.0)
        gauge.dec(3.0)
        
        export = gauge.export()
        assert any("test_gauge 7" in line for line in export)
    
    def test_gauge_with_labels(self):
        """Test gauge with labels."""
        gauge = Gauge("test_gauge", "Test gauge", ["queue"])
        gauge.set(10, {"queue": "high"})
        gauge.set(5, {"queue": "low"})
        
        export = gauge.export()
        export_str = "\n".join(export)
        assert 'queue="high"' in export_str
        assert 'queue="low"' in export_str
    
    def test_gauge_export_format(self):
        """Test gauge export format."""
        gauge = Gauge("cpu_usage", "CPU usage", [])
        gauge.set(0.75)
        
        export = gauge.export()
        assert "# HELP cpu_usage CPU usage" in export
        assert "# TYPE cpu_usage gauge" in export
        assert "cpu_usage 0.75" in export


class TestHistogram:
    """Test Histogram metric."""
    
    def test_histogram_observe(self):
        """Test histogram observe."""
        histogram = Histogram("test_hist", "Test histogram", [])
        histogram.observe(0.5)
        
        export = histogram.export()
        export_str = "\n".join(export)
        assert "_count" in export_str
        assert "_sum" in export_str
        assert "_bucket" in export_str
    
    def test_histogram_multiple_observations(self):
        """Test multiple histogram observations."""
        histogram = Histogram("test_hist", "Test histogram", [])
        histogram.observe(0.1)
        histogram.observe(0.5)
        histogram.observe(1.0)
        
        export = histogram.export()
        export_str = "\n".join(export)
        assert "test_hist_count" in export_str
        assert "test_hist_sum" in export_str
    
    def test_histogram_buckets(self):
        """Test histogram buckets."""
        histogram = Histogram(
            "test_hist", 
            "Test histogram", 
            [],
            buckets=[0.1, 0.5, 1.0]
        )
        histogram.observe(0.3)
        
        export = histogram.export()
        export_str = "\n".join(export)
        assert 'le="0.1"' in export_str
        assert 'le="0.5"' in export_str
        assert 'le="1.0"' in export_str
        assert 'le="+Inf"' in export_str
    
    def test_histogram_with_labels(self):
        """Test histogram with labels."""
        histogram = Histogram("test_hist", "Test histogram", ["endpoint"])
        histogram.observe(0.5, {"endpoint": "/api/v1"})
        
        export = histogram.export()
        export_str = "\n".join(export)
        assert 'endpoint="/api/v1"' in export_str
    
    def test_histogram_default_buckets(self):
        """Test histogram with default buckets."""
        histogram = Histogram("test_hist", "Test histogram", [])
        assert len(histogram.buckets) > 0
        assert histogram.buckets == sorted(histogram.buckets)
    
    def test_histogram_export_format(self):
        """Test histogram export format."""
        histogram = Histogram("request_duration", "Request duration", [])
        histogram.observe(0.5)
        
        export = histogram.export()
        assert "# HELP request_duration Request duration" in export
        assert "# TYPE request_duration histogram" in export


class TestSummary:
    """Test Summary metric."""
    
    def test_summary_observe(self):
        """Test summary observe."""
        summary = Summary("test_summary", "Test summary", [])
        summary.observe(5.0)
        
        export = summary.export()
        export_str = "\n".join(export)
        assert "test_summary_count" in export_str
        assert "test_summary_sum" in export_str
    
    def test_summary_multiple_observations(self):
        """Test multiple summary observations."""
        summary = Summary("test_summary", "Test summary", [])
        summary.observe(1.0)
        summary.observe(2.0)
        summary.observe(3.0)
        
        export = summary.export()
        export_str = "\n".join(export)
        assert "test_summary_count" in export_str
        assert "test_summary_sum 6" in export_str
    
    def test_summary_with_labels(self):
        """Test summary with labels."""
        summary = Summary("test_summary", "Test summary", ["handler"])
        summary.observe(1.0, {"handler": "process"})
        
        export = summary.export()
        export_str = "\n".join(export)
        assert 'handler="process"' in export_str
    
    def test_summary_export_format(self):
        """Test summary export format."""
        summary = Summary("response_size", "Response size", [])
        summary.observe(1024)
        
        export = summary.export()
        assert "# HELP response_size Response size" in export
        assert "# TYPE response_size summary" in export


class TestMetricsCollector:
    """Test MetricsCollector."""
    
    def test_create_counter(self):
        """Test creating counter."""
        collector = MetricsCollector()
        counter = collector.counter("test_counter", "Test counter")
        assert isinstance(counter, Counter)
    
    def test_create_gauge(self):
        """Test creating gauge."""
        collector = MetricsCollector()
        gauge = collector.gauge("test_gauge", "Test gauge")
        assert isinstance(gauge, Gauge)
    
    def test_create_histogram(self):
        """Test creating histogram."""
        collector = MetricsCollector()
        histogram = collector.histogram("test_hist", "Test histogram")
        assert isinstance(histogram, Histogram)
    
    def test_create_summary(self):
        """Test creating summary."""
        collector = MetricsCollector()
        summary = collector.summary("test_summary", "Test summary")
        assert isinstance(summary, Summary)
    
    def test_get_same_metric(self):
        """Test getting same metric returns same instance."""
        collector = MetricsCollector()
        counter1 = collector.counter("test", "Test")
        counter2 = collector.counter("test", "Test")
        assert counter1 is counter2
    
    def test_export_prometheus(self):
        """Test exporting all metrics."""
        collector = MetricsCollector()
        
        counter = collector.counter("requests_total", "Total requests")
        counter.inc()
        
        gauge = collector.gauge("active_connections", "Active connections")
        gauge.set(42)
        
        export = collector.export_prometheus()
        assert "requests_total" in export
        assert "active_connections" in export
        assert "# HELP" in export
        assert "# TYPE" in export
    
    def test_reset(self):
        """Test resetting collector."""
        collector = MetricsCollector()
        collector.counter("test", "Test").inc()
        
        collector.reset()
        
        export = collector.export_prometheus()
        assert export == "\n"


class TestMeasureTime:
    """Test measure_time context manager."""
    
    def test_measure_time_basic(self):
        """Test basic time measurement."""
        collector = MetricsCollector()
        histogram = collector.histogram("duration", "Duration")
        
        with measure_time(histogram):
            time.sleep(0.01)
        
        export = histogram.export()
        export_str = "\n".join(export)
        assert "duration_count" in export_str
        assert "duration_sum" in export_str
    
    def test_measure_time_with_labels(self):
        """Test time measurement with labels."""
        collector = MetricsCollector()
        histogram = collector.histogram("duration", "Duration", ["operation"])
        
        with measure_time(histogram, {"operation": "test"}):
            time.sleep(0.01)
        
        export = histogram.export()
        export_str = "\n".join(export)
        assert 'operation="test"' in export_str
    
    def test_measure_time_with_exception(self):
        """Test time measurement with exception."""
        collector = MetricsCollector()
        histogram = collector.histogram("duration", "Duration")
        
        try:
            with measure_time(histogram):
                raise ValueError("Test error")
        except ValueError:
            pass
        
        # Should still record duration
        export = histogram.export()
        export_str = "\n".join(export)
        assert "duration_count" in export_str


class TestGlobalCollector:
    """Test global metrics collector."""
    
    def test_get_global_collector(self):
        """Test getting global collector."""
        collector = get_metrics_collector()
        assert isinstance(collector, MetricsCollector)
    
    def test_global_collector_singleton(self):
        """Test global collector is singleton."""
        collector1 = get_metrics_collector()
        collector2 = get_metrics_collector()
        assert collector1 is collector2


class TestThreadSafety:
    """Test thread safety of metrics."""
    
    def test_counter_thread_safety(self):
        """Test counter thread safety."""
        import threading
        
        counter = Counter("test_counter", "Test counter", [])
        
        def increment():
            for _ in range(100):
                counter.inc()
        
        threads = [threading.Thread(target=increment) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        export = counter.export()
        assert any("test_counter 1000" in line for line in export)
    
    def test_collector_thread_safety(self):
        """Test collector thread safety."""
        import threading
        
        collector = MetricsCollector()
        
        def create_metrics():
            for i in range(10):
                collector.counter(f"counter_{i}", "Test")
        
        threads = [threading.Thread(target=create_metrics) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # Should not raise any exceptions


class TestPrometheusFormat:
    """Test Prometheus format compliance."""
    
    def test_metric_name_format(self):
        """Test metric name format."""
        collector = MetricsCollector()
        counter = collector.counter("http_requests_total", "Total HTTP requests")
        counter.inc()
        
        export = collector.export_prometheus()
        assert "http_requests_total" in export
    
    def test_help_text_format(self):
        """Test HELP text format."""
        collector = MetricsCollector()
        counter = collector.counter("test_metric", "This is a test metric")
        counter.inc()
        
        export = collector.export_prometheus()
        assert "# HELP test_metric This is a test metric" in export
    
    def test_type_annotation_format(self):
        """Test TYPE annotation format."""
        collector = MetricsCollector()
        counter = collector.counter("test_metric", "Test")
        counter.inc()
        
        export = collector.export_prometheus()
        assert "# TYPE test_metric counter" in export
    
    def test_label_format(self):
        """Test label format."""
        counter = Counter("test_metric", "Test", ["method", "status"])
        counter.inc(1, {"method": "GET", "status": "200"})
        
        export = counter.export()
        export_str = "\n".join(export)
        # Should have format: metric{label="value",...}
        assert 'method="GET"' in export_str
        assert 'status="200"' in export_str