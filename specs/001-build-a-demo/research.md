# Research: hals-eye Demo Application

**Created**: 2025-09-26  
**Phase**: 0 - Technology Research and Best Practices

## Technology Stack Research

### Python 3.11+ Selection
**Decision**: Use Python 3.11 or later for both services  
**Rationale**: 
- Excellent OpenTelemetry auto-instrumentation support
- FastAPI has mature ecosystem
- Built-in structured logging capabilities 
- Educational readability (constitution requirement)
- Wide availability on development machines

**Alternatives considered**: 
- Go: More complex for educational purposes, requires manual instrumentation setup
- Node.js: Less mature OpenTelemetry auto-instrumentation for educational demos
- Java: Heavier runtime, more complex configuration

### uv for Dependency Management
**Decision**: Use uv instead of pip/pipenv/poetry  
**Rationale**:
- Fast, modern Python package installer
- Simple pyproject.toml configuration
- Better dependency resolution than pip
- Growing adoption in Python community
- Simpler than poetry for demo purposes

**Alternatives considered**:
- poetry: More complex configuration, slower resolution
- pipenv: Deprecated in favor of uv
- pip + venv: Manual dependency management, no lock files

### FastAPI for hal9000 Service
**Decision**: Use FastAPI for the backend REST API  
**Rationale**:
- Excellent OpenTelemetry auto-instrumentation integration
- Automatic API documentation generation
- Simple, readable code structure (educational goal)
- Built-in async support for better observability
- Minimal boilerplate

**Alternatives considered**:
- Flask: Requires more manual setup for OpenTelemetry
- Django: Too heavy for simple demo application
- Raw HTTP server: Too much manual work, less educational value

### httpx for Dave Client
**Decision**: Use httpx for HTTP client in Dave service  
**Rationale**:
- Async support for better trace correlation
- Modern, requests-like API that's educational
- Good OpenTelemetry integration
- Supports HTTP/2 if needed for future demos

**Alternatives considered**:
- requests: Synchronous only, less optimal for tracing
- aiohttp: More complex setup, less requests-like API
- urllib3: Too low-level for educational purposes

### OpenTelemetry Auto-Instrumentation
**Decision**: Use OpenTelemetry auto-instrumentation packages  
**Rationale**:
- Constitution requirement (V. Auto-Instrumentation Only)
- Reduces manual setup complexity
- Provides consistent instrumentation across services
- Educational focus on observability concepts, not implementation

**Key packages**:
- `opentelemetry-distro[otlp]`: Core auto-instrumentation
- `opentelemetry-instrumentation-fastapi`: FastAPI automatic tracing
- `opentelemetry-instrumentation-httpx`: httpx client tracing
- `opentelemetry-exporter-otlp`: OTLP protocol support

### Splunk Observability Integration
**Decision**: Configure OTLP export to Splunk Observability Cloud  
**Rationale**:
- Industry-standard OTLP protocol
- Demonstrates real observability platform integration
- Token-based authentication for security
- Educational value of commercial observability solution

**Configuration approach**:
- OTLP/HTTP endpoint for metrics and traces
- Splunk Access Token for authentication
- Standard OpenTelemetry environment variables
- YAML configuration for demo flexibility

### Mathematical Operations Selection
**Decision**: Implement three specific operations as per requirements  
**Rationale**: Each provides different computational characteristics for observability demonstration

1. **Fibonacci Sequence**: 
   - CPU-intensive recursive computation
   - Clear execution time variance based on input
   - Educational algorithm familiarity

2. **Prime Number Generation**:
   - Memory and CPU intensive operation
   - Variable execution time based on limit
   - Multiple algorithmic approaches possible

3. **Matrix Multiplication**:
   - Memory-intensive operation
   - Variable computational load based on matrix size
   - Clear relationship between workload intensity and resource usage

### Configuration Management
**Decision**: Single YAML configuration file approach  
**Rationale**:
- Clarified requirement from /clarify session
- Simple for educational purposes
- Easy to modify for different demo scenarios
- Supports both telemetry and service configuration

**Structure**:
```yaml
telemetry:
  exporter_type: "otlp"  # or "console"
  endpoint: "https://ingest.us1.signalfx.com/v2/trace/otlp"
  headers:
    "X-SF-Token": "${SPLUNK_ACCESS_TOKEN}"
    "Content-Type": "application/x-protobuf"
  trace_sampling_rate: 1.0
  log_level: "INFO"

services:
  hal9000:
    host: "localhost"
    port: 8000
    workload_intensity: 0.5  # 0.1 (light) to 1.0 (heavy)
  
  dave:
    endpoint: "http://localhost:8000"
    target_service_name: "hal9000"
    request_interval: 2.0  # seconds between requests
```

## Implementation Best Practices

### Observability Security
**Decision**: Implement secure telemetry practices per Constitution VI  
**Best practices**:
- Environment variable for Splunk token (not in code)
- Structured logging with explicit field filtering
- No sensitive data in trace attributes
- Clear separation of demo data vs credentials

### Educational Code Structure
**Decision**: Optimize for readability and learning  
**Best practices**:
- Single-file services where possible
- Clear function separation for each math operation
- Extensive comments explaining observability concepts
- Simple error handling with clear logging

### Testing Strategy
**Decision**: Focus on demonstrating observability in tests  
**Best practices**:
- Contract tests that verify OpenAPI schemas
- Integration tests that validate trace correlation
- Unit tests for mathematical operations
- Tests that demonstrate telemetry generation

## Phase 0 Complete
All technology choices researched and justified. No remaining unknowns for Phase 1 design.
