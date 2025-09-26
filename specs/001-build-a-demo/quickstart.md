# Quickstart Guide: hals-eye Demo Application

**Created**: 2025-09-26  
**Purpose**: Validate implementation through user story scenarios

## Prerequisites

- Python 3.11+ installed
- uv package manager installed (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Splunk Observability Cloud access token (optional, can use console export)

## Setup

1. **Install dependencies**:
   ```bash
   uv sync
   ```

2. **Configure observability** (edit `config.yaml`):
   ```yaml
   telemetry:
     exporter_type: "otlp"  # or "console" for local testing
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
       workload_intensity: 0.5
     
     dave:
       endpoint: "http://localhost:8000"
       target_service_name: "hal9000"
       request_interval: 3.0
   ```

3. **Set environment variable** (if using Splunk):
   ```bash
   export SPLUNK_ACCESS_TOKEN="your_token_here"
   ```

## User Story Validation

### Story 1: Basic Service Communication
**Scenario**: Both services running, Dave continuously sends requests

**Steps**:
1. Start hal9000 service:
   ```bash
   uv run python src/hal9000/main.py
   ```
   **Expected**: Console shows "hal9000 service starting on localhost:8000"

2. In separate terminal, start Dave client:
   ```bash
   uv run python src/dave/main.py
   ```
   **Expected**: Console shows Dave connecting and sending requests every 3 seconds

3. **Validate**: Both consoles show request/response activity with timestamps

### Story 2: Math Operations with Telemetry
**Scenario**: hal9000 processes operations and generates telemetry

**Steps**:
1. With both services running, observe console output for 1 minute
2. **Expected behaviors**:
   - Dave sends requests for all three operation types (fibonacci, primes, matrix)
   - hal9000 processes each request and returns results
   - Execution times vary based on operation complexity
   - Console shows structured log messages with trace IDs

### Story 3: Workload Intensity Scaling
**Scenario**: Math operations show computational complexity variation

**Steps**:
1. Stop services and modify `config.yaml`:
   ```yaml
   hal9000:
     workload_intensity: 0.1  # Light workload
   ```

2. Restart services and observe execution times for 30 seconds
3. Stop services and change to:
   ```yaml
   hal9000:
     workload_intensity: 1.0  # Heavy workload
   ```

4. Restart and observe execution times again
5. **Expected**: Heavy workload shows significantly longer execution times, especially for matrix operations

### Story 4: Observability Backend Export
**Scenario**: Telemetry data exported to Splunk Observability

**Steps**:
1. Ensure `config.yaml` has `exporter_type: "otlp"` and valid Splunk token
2. Run both services for 2 minutes
3. **In Splunk Observability**:
   - Navigate to APM → Service Map
   - **Expected**: See "dave" → "hal9000" service relationship
   - Click on traces to see distributed tracing data
   - Navigate to Infrastructure → Metrics
   - **Expected**: See custom metrics for operation counts and durations

### Story 5: Error Handling and Resilience
**Scenario**: Dave handles hal9000 unavailability gracefully

**Steps**:
1. Start only Dave service (hal9000 stopped):
   ```bash
   uv run python src/dave/main.py
   ```
   **Expected**: Dave continues running, logs connection failures, keeps attempting requests

2. After 1 minute, start hal9000:
   ```bash
   uv run python src/hal9000/main.py
   ```
   **Expected**: Dave automatically reconnects and resumes successful operations

### Story 6: Service Map Visibility
**Scenario**: Services properly named in observability tools

**Steps**:
1. Run both services with OTLP export for 3 minutes
2. In Splunk Observability APM:
   - **Expected**: Service map shows:
     - Service named "dave" (client)
     - Service named "hal9000" (backend)
     - HTTP connection between them
     - Operation names visible in traces

## API Contract Validation

### Test Individual Endpoints

1. **Health Check**:
   ```bash
   curl http://localhost:8000/health
   ```
   **Expected**: JSON response with status "healthy"

2. **Fibonacci Operation**:
   ```bash
   curl -X POST http://localhost:8000/operations/fibonacci \
     -H "Content-Type: application/json" \
     -d '{"n": 10, "workload_intensity": 0.5}'
   ```
   **Expected**: JSON response with result: 55

3. **Prime Numbers**:
   ```bash
   curl -X POST http://localhost:8000/operations/primes \
     -H "Content-Type: application/json" \
     -d '{"limit": 20, "workload_intensity": 0.3}'
   ```
   **Expected**: JSON response with primes: [2, 3, 5, 7, 11, 13, 17, 19]

4. **Matrix Multiplication**:
   ```bash
   curl -X POST http://localhost:8000/operations/matrix-multiply \
     -H "Content-Type: application/json" \
     -d '{"workload_intensity": 0.2}'
   ```
   **Expected**: JSON response with matrix dimensions and result summary

## Observability Validation

### Console Mode Testing
1. Set `exporter_type: "console"` in config.yaml
2. Run both services
3. **Expected console output**:
   - Structured JSON logs with timestamp, level, service, operation details
   - Trace spans showing request flow from Dave → hal9000
   - Metrics data showing operation counts and durations

### Production Mode Testing
1. Set `exporter_type: "otlp"` with valid Splunk credentials
2. Run services for 5 minutes with various workload intensities
3. **Expected in Splunk**:
   - Distributed traces showing complete request lifecycle
   - Custom metrics: `operation_requests_total`, `operation_duration_seconds`
   - Service map showing dave → hal9000 relationship
   - No sensitive data in traces or logs

## Success Criteria

✅ **Services start and communicate successfully**  
✅ **All three math operations work with variable workload intensity**  
✅ **Telemetry data generated and exported properly**  
✅ **Dave resilient to hal9000 failures**  
✅ **Service map shows correct service relationships**  
✅ **No sensitive data exposed in observability data**  
✅ **Educational: Code is readable and well-commented**  

## Troubleshooting

- **Connection refused**: Check hal9000 is running on correct port
- **Missing telemetry**: Verify OpenTelemetry auto-instrumentation packages installed
- **Splunk export fails**: Check access token and network connectivity
- **High CPU usage**: Reduce workload_intensity in config.yaml
