"""
OpenTelemetry setup for hals-eye demo application
Auto-instrumentation configuration for metrics, traces, and logs
"""
import sys
from typing import Optional
from pathlib import Path

from opentelemetry import trace, metrics, propagate
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.sampling import TraceIdRatioBased
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader, ConsoleMetricExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.shared.config import get_config


class TelemetrySetup:
    """Manages OpenTelemetry configuration and instrumentation"""
    
    def __init__(self, service_name: str):
        """
        Initialize telemetry setup for a service
        
        Args:
            service_name: Name of the service (hal9000 or dave)
        """
        self.service_name = service_name
        self.config = get_config()
        self._tracer_provider: Optional[TracerProvider] = None
        self._meter_provider: Optional[MeterProvider] = None
        self._is_initialized = False
    
    def initialize(self) -> None:
        """Initialize OpenTelemetry providers and instrumentation"""
        if self._is_initialized:
            return
        
        # Setup trace propagation FIRST (before any instrumentation)
        self._setup_propagation()
        
        # Create resource identification
        resource = Resource.create({
            "service.name": self.service_name,
            "service.version": "0.1.0",
            "deployment.environment": "demo"
        })
        
        # Initialize tracing
        self._setup_tracing(resource)
        
        # Initialize metrics
        self._setup_metrics(resource)
        
        # Auto-instrument libraries
        self._setup_auto_instrumentation()
        
        self._is_initialized = True
    
    def _setup_tracing(self, resource: Resource) -> None:
        """Configure trace provider and exporters"""
        # Get sampling rate from configuration
        sampling_rate = self.config.get_trace_sampling_rate()
        sampler = TraceIdRatioBased(sampling_rate)
        
        # Create tracer provider
        self._tracer_provider = TracerProvider(
            resource=resource,
            sampler=sampler
        )
        
        # Configure exporter based on configuration
        exporter_type = self.config.get_exporter_type()
        
        if exporter_type == "otlp":
            # OTLP exporter for Splunk Observability
            exporter = self._create_otlp_trace_exporter()
        else:
            # Console exporter for local testing
            exporter = ConsoleSpanExporter()
        
        # Add span processor
        span_processor = BatchSpanProcessor(exporter)
        self._tracer_provider.add_span_processor(span_processor)
        
        # Set global tracer provider
        trace.set_tracer_provider(self._tracer_provider)
    
    def _setup_metrics(self, resource: Resource) -> None:
        """Configure metrics provider and exporters"""
        exporter_type = self.config.get_exporter_type()
        
        if exporter_type == "otlp":
            # OTLP exporter for Splunk Observability
            metric_exporter = self._create_otlp_metric_exporter()
        else:
            # Console exporter for local testing
            metric_exporter = ConsoleMetricExporter()
        
        # Create metric reader
        metric_reader = PeriodicExportingMetricReader(
            exporter=metric_exporter,
            export_interval_millis=10000  # Export every 10 seconds
        )
        
        # Create meter provider
        self._meter_provider = MeterProvider(
            resource=resource,
            metric_readers=[metric_reader]
        )
        
        # Set global meter provider
        metrics.set_meter_provider(self._meter_provider)
    
    def _setup_propagation(self) -> None:
        """Configure trace propagation for distributed tracing"""
        # Use W3C Trace Context propagator (most widely supported)
        propagator = TraceContextTextMapPropagator()
        propagate.set_global_textmap(propagator)
    
    def _create_otlp_trace_exporter(self) -> OTLPSpanExporter:
        """Create OTLP trace exporter with Splunk configuration"""
        telemetry_config = self.config.get_telemetry_config()
        endpoints = telemetry_config.get('endpoints', {})
        trace_endpoint = endpoints.get('traces', 'http://localhost:4317')
        headers = self.config.get_telemetry_headers()
        
        # For HTTP OTLP exporter, headers should be a dictionary
        return OTLPSpanExporter(
            endpoint=trace_endpoint,
            headers=headers
        )
    
    def _create_otlp_metric_exporter(self) -> OTLPMetricExporter:
        """Create OTLP metric exporter with Splunk configuration"""
        telemetry_config = self.config.get_telemetry_config()
        endpoints = telemetry_config.get('endpoints', {})
        metrics_endpoint = endpoints.get('metrics', 'http://localhost:4317')
        headers = self.config.get_telemetry_headers()
        
        # For HTTP OTLP exporter, headers should be a dictionary  
        return OTLPMetricExporter(
            endpoint=metrics_endpoint,
            headers=headers
        )
    
    def _setup_auto_instrumentation(self) -> None:
        """Configure auto-instrumentation for libraries"""
        # Flask instrumentation happens when the Flask app is created
        # httpx instrumentation happens here for Dave client
        if self.service_name == "dave":
            HTTPXClientInstrumentor().instrument()
    
    def instrument_flask_app(self, app):
        """Instrument a Flask app instance (called after app creation)"""
        if self.service_name == "hal9000":
            FlaskInstrumentor().instrument_app(app)
            return app
        return app
    
    def get_tracer(self, name: str) -> trace.Tracer:
        """Get a tracer instance"""
        if not self._is_initialized:
            self.initialize()
        return trace.get_tracer(name)
    
    def get_meter(self, name: str) -> metrics.Meter:
        """Get a meter instance"""
        if not self._is_initialized:
            self.initialize()
        return metrics.get_meter(name)
    
    def shutdown(self) -> None:
        """Shutdown telemetry providers"""
        if self._tracer_provider:
            self._tracer_provider.shutdown()
        if self._meter_provider:
            self._meter_provider.shutdown()


# Global telemetry instances
_hal9000_telemetry: Optional[TelemetrySetup] = None
_dave_telemetry: Optional[TelemetrySetup] = None


def setup_hal9000_telemetry() -> TelemetrySetup:
    """Setup telemetry for hal9000 service"""
    global _hal9000_telemetry
    if _hal9000_telemetry is None:
        _hal9000_telemetry = TelemetrySetup("hal9000")
        _hal9000_telemetry.initialize()
    return _hal9000_telemetry


def setup_dave_telemetry() -> TelemetrySetup:
    """Setup telemetry for Dave client"""
    global _dave_telemetry
    if _dave_telemetry is None:
        _dave_telemetry = TelemetrySetup("dave")
        _dave_telemetry.initialize()
    return _dave_telemetry


def get_hal9000_tracer() -> trace.Tracer:
    """Get tracer for hal9000 service"""
    telemetry = setup_hal9000_telemetry()
    return telemetry.get_tracer("hal9000.operations")


def get_hal9000_meter() -> metrics.Meter:
    """Get meter for hal9000 service"""
    telemetry = setup_hal9000_telemetry()
    return telemetry.get_meter("hal9000.metrics")


def get_dave_tracer() -> trace.Tracer:
    """Get tracer for Dave client"""
    telemetry = setup_dave_telemetry()
    return telemetry.get_tracer("dave.client")


def get_dave_meter() -> metrics.Meter:
    """Get meter for Dave client"""
    telemetry = setup_dave_telemetry()
    return telemetry.get_meter("dave.metrics")
