# Feature Specification: hals-eye Demo Application

**Feature Branch**: `001-build-a-demo`  
**Created**: 2025-09-26  
**Status**: Draft  
**Input**: User description: "Build a demo app consisting of two services: 1. hal9000 (Service): The main backend service, capable of performing 3 different math operations and simulating variable workloads, including CPU-intensive tasks. The math operations should be to: calculate nth fibonacci number, find prime number up to given limit, multiply two random matrices. All math operations are for demo purposes to simulate workload. 2. Dave (Client): The client process that sends requests to hal9000 to perform math operations. The configuration should include: Telemetry section with: exporter type (otlp or console), ingest endpoint to Observability backend, headers required by the ingest endpoint, including Token and Content-Type, trace sampling rate (0.0 = no traces, 1.0 = all traces), log level (INFO as default) Services section with: configuration for hal9000 service and Dave service. Hal9000 service should include host and port settings, workload intensity which controls complexity of mathematical operations (0.1 = light, 1.0 = heavy). Dave client service should include endpoint setting to connect to match service (hal9000), target service name (hal9000) for OpenTelemetry attribution. This target service name is what will appear in the service map, and request interval parameter to set time to wait between requests (seconds). Both hal9000 and Dave must be instrumented to provide deep insights using metrics, traces, and logs. The hal9000 service must emit at least three distinct metrics relevant to the simulated workloads. Dave client service must collect metrics (such as number of calls and call duration) and traces for the requests it sends to hal9000. Metrics and traces between Dave and hal9000 should be correlated. Application logs from both services must provide contextual information about simulated activity and support observability. All telemetry data (metrics, traces, logs) must be exported to an Observability tool compatible with OpenTelemetry. Both services should provide clear feedback about their current activities in the console."

---

## ⚡ Quick Guidelines
- ✅ Focus on WHAT users need and WHY
- ❌ Avoid HOW to implement (no tech stack, APIs, code structure)
- 👥 Written for business stakeholders, not developers

### Section Requirements
- **Mandatory sections**: Must be completed for every feature
- **Optional sections**: Include only when relevant to the feature
- When a section doesn't apply, remove it entirely (don't leave as "N/A")

---

## Clarifications

### Session 2025-09-26
- Q: What are the target performance characteristics for this demo application? → A: Educational only: No specific performance targets, any reasonable response time acceptable
- Q: How should Dave handle hal9000 service failures or unavailability? → A: Continue with errors: Keep running, log failures, continue attempting requests
- Q: What specific metrics should hal9000 emit for the simulated workloads? → A: Operation metrics: Request count, execution duration, operation type distribution
- Q: What format and location should be used for the application configuration files? → A: Single YAML file: One config.yaml file containing all telemetry and service settings
- Q: What matrix dimensions should be used for the random matrix multiplication operation? → A: Variable size: Matrix dimensions based on workload intensity (light=small, heavy=large)

## User Scenarios & Testing *(mandatory)*

### Primary User Story
As an observability engineer, I need a comprehensive demo application that showcases distributed tracing, metrics, and logging between two microservices to demonstrate OpenTelemetry capabilities to stakeholders and evaluate observability tooling.

### Acceptance Scenarios
1. **Given** both services are running, **When** I start the Dave client, **Then** it should continuously send math operation requests to hal9000 and display activity in the console
2. **Given** hal9000 receives a math operation request, **When** it processes the operation, **Then** it should generate telemetry data (metrics, traces, logs) and return the result to Dave
3. **Given** telemetry configuration is set to OTLP export, **When** operations are performed, **Then** all telemetry data should be exported to the configured observability backend
4. **Given** workload intensity is set to different levels, **When** math operations are performed, **Then** the computational complexity and execution time should vary accordingly
5. **Given** both services are instrumented, **When** viewing the service map, **Then** the relationship between Dave and hal9000 should be clearly visible with proper service naming

### Edge Cases
- When hal9000 service is unavailable, Dave MUST continue running, log connection failures, and keep attempting requests
- How does the system handle invalid workload intensity values (outside 0.1-1.0 range)?
- What occurs when telemetry export fails or the observability backend is unreachable?
- How does the system behave with trace sampling set to 0.0 vs 1.0?

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide two distinct services: hal9000 (backend) and Dave (client)
- **FR-002**: hal9000 MUST implement three math operations: nth Fibonacci calculation, prime number generation up to limit, and variable-size random matrix multiplication
- **FR-003**: Dave MUST continuously send requests to hal9000 at configurable intervals
- **FR-004**: Both services MUST be fully instrumented with OpenTelemetry for metrics, traces, and logs
- **FR-005**: System MUST support configurable telemetry export (OTLP or console)
- **FR-006**: hal9000 MUST accept workload intensity configuration (0.1 = light, 1.0 = heavy)
- **FR-015**: System performance targets are educational-focused with no specific response time requirements
- **FR-007**: Dave MUST track request metrics including call count and duration
- **FR-008**: System MUST correlate metrics and traces between services
- **FR-009**: Application logs MUST provide contextual information about operations
- **FR-010**: Both services MUST display current activity feedback in console
- **FR-011**: hal9000 MUST emit three operation metrics: request count, execution duration, and operation type distribution
- **FR-012**: System MUST support configurable trace sampling rate (0.0 to 1.0)
- **FR-013**: Telemetry configuration MUST include headers for authentication and content type
- **FR-014**: Dave MUST use proper service name attribution for OpenTelemetry service maps
- **FR-016**: Dave MUST continue running when hal9000 is unavailable, logging failures and continuing request attempts
- **FR-017**: System MUST use a single config.yaml file containing all telemetry and service configuration settings
- **FR-018**: Matrix multiplication operation MUST use variable dimensions based on workload intensity (light = smaller matrices, heavy = larger matrices)

### Key Entities
- **hal9000 Service**: Backend service that processes mathematical operations and generates workload-specific telemetry
- **Dave Client**: Client service that sends requests and collects client-side telemetry  
- **Math Operations**: Fibonacci calculation, prime generation, and variable-size matrix multiplication (dimensions scale with workload intensity)
- **Configuration File**: Single config.yaml file containing telemetry settings (export type, endpoints, headers, sampling rates, log levels) and service configurations
- **Service Configuration**: Host/port settings, workload intensity, request intervals, and service naming
- **Metrics**: Performance and operational metrics from both services
- **Traces**: Distributed tracing data showing request flow between services
- **Logs**: Structured application logs with contextual information

---

## Review & Acceptance Checklist
*GATE: Automated checks run during main() execution*

### Content Quality
- [x] No implementation details (languages, frameworks, APIs)
- [x] Focused on user value and business needs
- [x] Written for non-technical stakeholders
- [x] All mandatory sections completed

### Requirement Completeness
- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous  
- [x] Success criteria are measurable
- [x] Scope is clearly bounded
- [x] Dependencies and assumptions identified

---

## Key Design Learnings

### Auto-Instrumentation Principle
**Learning**: Pure auto-instrumentation is significantly more reliable and maintainable than mixing manual and automatic approaches.

### Educational vs. Production Tradeoffs
**Learning**: Some observability patterns that work well in production (like manual instrumentation for application lifecycle events) can obscure the educational value of auto-instrumentation.

### Configuration Philosophy
**Learning**: Centralized configuration enables easy experimentation with observability settings without code changes.

**Implementation**: Single `config.yaml` file allows users to easily switch between console and OTLP exporters, adjust workload intensities, and modify telemetry settings for learning purposes.

### Workload Simulation Design
**Learning**: Variable algorithmic complexity provides realistic performance patterns for observability demonstration.

**Value**: Different algorithms (iterative vs recursive, optimized vs naive) create authentic performance variations that showcase observability tools' ability to identify performance characteristics.

---

## Execution Status
*Updated by main() during processing*

- [x] User description parsed
- [x] Key concepts extracted
- [x] Ambiguities marked
- [x] User scenarios defined
- [x] Requirements generated
- [x] Entities identified
- [x] Review checklist passed

---