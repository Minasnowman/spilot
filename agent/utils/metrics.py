"""
Prometheus metrics collection for observability.

This module provides Prometheus-compatible metrics for monitoring
application performance, resource usage, and business metrics.
"""

import time
from contextlib import contextmanager
from typing import Dict, List, Optional, Any
from collections import defaultdict
from threading import Lock
from datetime import datetime


class MetricsCollector:
    """
    Thread-safe Prometheus metrics collector.
    
    Supports:
    - Counters: Monotonically increasing values
    - Gauges: Values that can go up or down
    - Histograms: Distribution of values with buckets
    - Summaries: Statistical distribution (count, sum, quantiles)
    """
    
    def __init__(self):
        """Initialize metrics collector."""
        self._counters: Dict[str, Counter] = {}
        self._gauges: Dict[str, Gauge] = {}
        self._histograms: Dict[str, Histogram] = {}
        self._summaries: Dict[str, Summary] = {}
        self._lock = Lock()
    
    def counter(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None
    ) -> "Counter":
        """
        Get or create a counter metric.
        
        Args:
            name: Metric name
            description: Metric description
            labels: Label names
            
        Returns:
            Counter instance
        """
        with self._lock:
            if name not in self._counters:
                self._counters[name] = Counter(name, description, labels or [])
            return self._counters[name]
    
    def gauge(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None
    ) -> "Gauge":
        """
        Get or create a gauge metric.
        
        Args:
            name: Metric name
            description: Metric description
            labels: Label names
            
        Returns:
            Gauge instance
        """
        with self._lock:
            if name not in self._gauges:
                self._gauges[name] = Gauge(name, description, labels or [])
            return self._gauges[name]
    
    def histogram(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
        buckets: Optional[List[float]] = None
    ) -> "Histogram":
        """
        Get or create a histogram metric.
        
        Args:
            name: Metric name
            description: Metric description
            labels: Label names
            buckets: Histogram buckets (default: [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10])
            
        Returns:
            Histogram instance
        """
        with self._lock:
            if name not in self._histograms:
                self._histograms[name] = Histogram(name, description, labels or [], buckets)
            return self._histograms[name]
    
    def summary(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None
    ) -> "Summary":
        """
        Get or create a summary metric.
        
        Args:
            name: Metric name
            description: Metric description
            labels: Label names
            
        Returns:
            Summary instance
        """
        with self._lock:
            if name not in self._summaries:
                self._summaries[name] = Summary(name, description, labels or [])
            return self._summaries[name]
    
    def export_prometheus(self) -> str:
        """
        Export all metrics in Prometheus text format.
        
        Returns:
            Prometheus-formatted metrics string
        """
        lines = []
        
        # Export counters
        for counter in self._counters.values():
            lines.extend(counter.export())
        
        # Export gauges
        for gauge in self._gauges.values():
            lines.extend(gauge.export())
        
        # Export histograms
        for histogram in self._histograms.values():
            lines.extend(histogram.export())
        
        # Export summaries
        for summary in self._summaries.values():
            lines.extend(summary.export())
        
        return "\n".join(lines) + "\n"
    
    def reset(self):
        """Reset all metrics (for testing)."""
        with self._lock:
            self._counters.clear()
            self._gauges.clear()
            self._histograms.clear()
            self._summaries.clear()


class Counter:
    """Counter metric that only increases."""
    
    def __init__(self, name: str, description: str, labels: List[str]):
        """Initialize counter."""
        self.name = name
        self.description = description
        self.labels = labels
        self._values: Dict[tuple, float] = defaultdict(float)
        self._lock = Lock()
    
    def inc(self, amount: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """
        Increment counter.
        
        Args:
            amount: Amount to increment
            labels: Label values
        """
        label_key = self._make_label_key(labels)
        with self._lock:
            self._values[label_key] += amount
    
    def _make_label_key(self, labels: Optional[Dict[str, str]]) -> tuple:
        """Create hashable label key."""
        if not labels:
            return ()
        return tuple(sorted(labels.items()))
    
    def export(self) -> List[str]:
        """Export in Prometheus format."""
        lines = []
        if self.description:
            lines.append(f"# HELP {self.name} {self.description}")
        lines.append(f"# TYPE {self.name} counter")
        
        with self._lock:
            for label_key, value in self._values.items():
                if label_key:
                    label_str = ",".join(f'{k}="{v}"' for k, v in label_key)
                    lines.append(f"{self.name}{{{label_str}}} {value}")
                else:
                    lines.append(f"{self.name} {value}")
        
        return lines


class Gauge:
    """Gauge metric that can increase or decrease."""
    
    def __init__(self, name: str, description: str, labels: List[str]):
        """Initialize gauge."""
        self.name = name
        self.description = description
        self.labels = labels
        self._values: Dict[tuple, float] = defaultdict(float)
        self._lock = Lock()
    
    def set(self, value: float, labels: Optional[Dict[str, str]] = None):
        """Set gauge value."""
        label_key = self._make_label_key(labels)
        with self._lock:
            self._values[label_key] = value
    
    def inc(self, amount: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment gauge."""
        label_key = self._make_label_key(labels)
        with self._lock:
            self._values[label_key] += amount
    
    def dec(self, amount: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Decrement gauge."""
        label_key = self._make_label_key(labels)
        with self._lock:
            self._values[label_key] -= amount
    
    def _make_label_key(self, labels: Optional[Dict[str, str]]) -> tuple:
        """Create hashable label key."""
        if not labels:
            return ()
        return tuple(sorted(labels.items()))
    
    def export(self) -> List[str]:
        """Export in Prometheus format."""
        lines = []
        if self.description:
            lines.append(f"# HELP {self.name} {self.description}")
        lines.append(f"# TYPE {self.name} gauge")
        
        with self._lock:
            for label_key, value in self._values.items():
                if label_key:
                    label_str = ",".join(f'{k}="{v}"' for k, v in label_key)
                    lines.append(f"{self.name}{{{label_str}}} {value}")
                else:
                    lines.append(f"{self.name} {value}")
        
        return lines


class Histogram:
    """Histogram metric with configurable buckets."""
    
    DEFAULT_BUCKETS = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]
    
    def __init__(
        self,
        name: str,
        description: str,
        labels: List[str],
        buckets: Optional[List[float]] = None
    ):
        """Initialize histogram."""
        self.name = name
        self.description = description
        self.labels = labels
        self.buckets = sorted(buckets or self.DEFAULT_BUCKETS)
        self._buckets: Dict[tuple, List[int]] = {}
        self._sum: Dict[tuple, float] = defaultdict(float)
        self._count: Dict[tuple, int] = defaultdict(int)
        self._lock = Lock()
    
    def observe(self, value: float, labels: Optional[Dict[str, str]] = None):
        """
        Observe a value.
        
        Args:
            value: Value to observe
            labels: Label values
        """
        label_key = self._make_label_key(labels)
        with self._lock:
            # Initialize buckets for this label combination
            if label_key not in self._buckets:
                self._buckets[label_key] = [0] * len(self.buckets)
            
            # Update buckets
            for i, bucket in enumerate(self.buckets):
                if value <= bucket:
                    self._buckets[label_key][i] += 1
            
            # Update sum and count
            self._sum[label_key] += value
            self._count[label_key] += 1
    
    def _make_label_key(self, labels: Optional[Dict[str, str]]) -> tuple:
        """Create hashable label key."""
        if not labels:
            return ()
        return tuple(sorted(labels.items()))
    
    def export(self) -> List[str]:
        """Export in Prometheus format."""
        lines = []
        if self.description:
            lines.append(f"# HELP {self.name} {self.description}")
        lines.append(f"# TYPE {self.name} histogram")
        
        with self._lock:
            for label_key in self._buckets.keys():
                label_str = ""
                if label_key:
                    label_str = ",".join(f'{k}="{v}"' for k, v in label_key)
                
                # Export buckets
                cumulative = 0
                for i, bucket in enumerate(self.buckets):
                    cumulative += self._buckets[label_key][i]
                    if label_str:
                        lines.append(f'{self.name}_bucket{{{label_str},le="{bucket}"}} {cumulative}')
                    else:
                        lines.append(f'{self.name}_bucket{{le="{bucket}"}} {cumulative}')
                
                # +Inf bucket
                if label_str:
                    lines.append(f'{self.name}_bucket{{{label_str},le="+Inf"}} {self._count[label_key]}')
                    lines.append(f'{self.name}_sum{{{label_str}}} {self._sum[label_key]}')
                    lines.append(f'{self.name}_count{{{label_str}}} {self._count[label_key]}')
                else:
                    lines.append(f'{self.name}_bucket{{le="+Inf"}} {self._count[label_key]}')
                    lines.append(f'{self.name}_sum {self._sum[label_key]}')
                    lines.append(f'{self.name}_count {self._count[label_key]}')
        
        return lines


class Summary:
    """Summary metric with count and sum."""
    
    def __init__(self, name: str, description: str, labels: List[str]):
        """Initialize summary."""
        self.name = name
        self.description = description
        self.labels = labels
        self._sum: Dict[tuple, float] = defaultdict(float)
        self._count: Dict[tuple, int] = defaultdict(int)
        self._lock = Lock()
    
    def observe(self, value: float, labels: Optional[Dict[str, str]] = None):
        """Observe a value."""
        label_key = self._make_label_key(labels)
        with self._lock:
            self._sum[label_key] += value
            self._count[label_key] += 1
    
    def _make_label_key(self, labels: Optional[Dict[str, str]]) -> tuple:
        """Create hashable label key."""
        if not labels:
            return ()
        return tuple(sorted(labels.items()))
    
    def export(self) -> List[str]:
        """Export in Prometheus format."""
        lines = []
        if self.description:
            lines.append(f"# HELP {self.name} {self.description}")
        lines.append(f"# TYPE {self.name} summary")
        
        with self._lock:
            for label_key in self._sum.keys():
                if label_key:
                    label_str = ",".join(f'{k}="{v}"' for k, v in label_key)
                    lines.append(f'{self.name}_sum{{{label_str}}} {self._sum[label_key]}')
                    lines.append(f'{self.name}_count{{{label_str}}} {self._count[label_key]}')
                else:
                    lines.append(f'{self.name}_sum {self._sum[label_key]}')
                    lines.append(f'{self.name}_count {self._count[label_key]}')
        
        return lines


@contextmanager
def measure_time(histogram: Histogram, labels: Optional[Dict[str, str]] = None):
    """
    Context manager to measure execution time.
    
    Usage:
        with measure_time(request_duration_histogram, {"endpoint": "/v1/plan"}):
            process_request()
    
    Args:
        histogram: Histogram to record duration
        labels: Labels for the measurement
    """
    start = time.time()
    try:
        yield
    finally:
        duration = time.time() - start
        histogram.observe(duration, labels)


# Global metrics collector instance
_metrics = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector instance."""
    return _metrics