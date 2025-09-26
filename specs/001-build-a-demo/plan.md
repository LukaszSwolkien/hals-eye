
# Implementation Plan: hals-eye Demo Application

**Branch**: `001-build-a-demo` | **Date**: 2025-09-26 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-build-a-demo/spec.md`

## Execution Flow (/plan command scope)
```
1. Load feature spec from Input path
   → If not found: ERROR "No feature spec at {path}"
2. Fill Technical Context (scan for NEEDS CLARIFICATION)
   → Detect Project Type from file system structure or context (web=frontend+backend, mobile=app+api)
   → Set Structure Decision based on project type
3. Fill the Constitution Check section based on the content of the constitution document.
4. Evaluate Constitution Check section below
   → If violations exist: Document in Complexity Tracking
   → If no justification possible: ERROR "Simplify approach first"
   → Update Progress Tracking: Initial Constitution Check
5. Execute Phase 0 → research.md
   → If NEEDS CLARIFICATION remain: ERROR "Resolve unknowns"
6. Execute Phase 1 → contracts, data-model.md, quickstart.md, agent-specific template file (e.g., `CLAUDE.md` for Claude Code, `.github/copilot-instructions.md` for GitHub Copilot, `GEMINI.md` for Gemini CLI, `QWEN.md` for Qwen Code or `AGENTS.md` for opencode).
7. Re-evaluate Constitution Check section
   → If new violations: Refactor design, return to Phase 1
   → Update Progress Tracking: Post-Design Constitution Check
8. Plan Phase 2 → Describe task generation approach (DO NOT create tasks.md)
9. STOP - Ready for /tasks command
```

**IMPORTANT**: The /plan command STOPS at step 7. Phases 2-4 are executed by other commands:
- Phase 2: /tasks command creates tasks.md
- Phase 3-4: Implementation execution (manual or via tools)

## Summary
Build a comprehensive observability demo application with two Python services (hal9000 backend, Dave client) that perform mathematical operations while generating full OpenTelemetry telemetry (metrics, traces, logs) exported to Splunk Observability for educational and demonstration purposes.

## Technical Context
**Language/Version**: Python 3.11+  
**Primary Dependencies**: OpenTelemetry auto-instrumentation, uv (dependency management), FastAPI (hal9000 REST API), httpx (Dave HTTP client)  
**Storage**: Configuration via single YAML file, no persistent data storage required  
**Testing**: pytest for unit and integration testing  
**Target Platform**: Local machine (development/demo environment)  
**Project Type**: single - two standalone Python services  
**Performance Goals**: Educational-focused with no specific response time requirements (per clarifications)  
**Constraints**: Auto-instrumentation only (no manual OpenTelemetry), secure telemetry (no sensitive data exposure), simple/readable code for learning  
**Scale/Scope**: Demo application for 1-10 concurrent operations, variable workload simulation based on intensity settings

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Educational Readability**: ✅ PASS - Python with clear service separation, simple math operations for demonstration
**II. Simplicity First**: ✅ PASS - Two services, direct REST API, no complex abstractions or design patterns  
**III. Essential Dependencies Only**: ✅ PASS - FastAPI (REST), httpx (HTTP client), OpenTelemetry (core requirement), uv (standard Python tool), pytest (testing)
**IV. Functional Programming Preference**: ✅ PASS - Math operations as pure functions, configuration as immutable data structures
**V. Auto-Instrumentation Only**: ✅ PASS - OpenTelemetry auto-instrumentation specified, no manual instrumentation mixing
**VI. Observability Security**: ✅ PASS - Splunk token in config file (not code), structured logging with explicit field filtering

**Constitution Compliance**: All principles satisfied. No violations requiring justification.

**Post-Design Re-evaluation**:
- ✅ **Educational Readability**: API contracts clearly documented, simple service structure maintained
- ✅ **Simplicity First**: FastAPI + httpx minimal stack, single YAML config, no complex patterns
- ✅ **Essential Dependencies Only**: All dependencies justified (FastAPI for REST, httpx for client, OpenTelemetry for observability)
- ✅ **Functional Programming**: Math operations as pure functions, immutable configuration, no complex state management
- ✅ **Auto-Instrumentation Only**: Design uses only OpenTelemetry auto-instrumentation packages
- ✅ **Observability Security**: Splunk token via environment variable, structured logging without sensitive data

**Final Constitution Status**: ✅ PASS - All principles maintained through design phase

## Project Structure

### Documentation (this feature)
```
specs/[###-feature]/
├── plan.md              # This file (/plan command output)
├── research.md          # Phase 0 output (/plan command)
├── data-model.md        # Phase 1 output (/plan command)
├── quickstart.md        # Phase 1 output (/plan command)
├── contracts/           # Phase 1 output (/plan command)
└── tasks.md             # Phase 2 output (/tasks command - NOT created by /plan)
```

### Source Code (repository root)
```
config.yaml                  # Single configuration file (telemetry + services)
pyproject.toml              # uv dependency management
src/
├── hal9000/                # Backend service
│   ├── __init__.py
│   ├── main.py            # FastAPI application entry point
│   ├── operations.py      # Math operations (fibonacci, primes, matrix)
│   └── config.py          # Configuration loading
├── dave/                   # Client service  
│   ├── __init__.py
│   ├── main.py            # Client application entry point
│   ├── client.py          # HTTP client for hal9000 requests
│   └── config.py          # Configuration loading
└── shared/                 # Shared utilities
    ├── __init__.py
    ├── telemetry.py       # OpenTelemetry setup
    └── logging_config.py  # Structured logging setup

tests/
├── contract/              # API contract tests
├── integration/           # End-to-end service tests
└── unit/                  # Unit tests for math operations
```

**Structure Decision**: Single project structure with separated services (hal9000, dave) and shared telemetry setup. This supports the educational goal of clear service boundaries while maintaining simplicity through shared configuration and utilities.

## Phase 0: Outline & Research
1. **Extract unknowns from Technical Context** above:
   - For each NEEDS CLARIFICATION → research task
   - For each dependency → best practices task
   - For each integration → patterns task

2. **Generate and dispatch research agents**:
   ```
   For each unknown in Technical Context:
     Task: "Research {unknown} for {feature context}"
   For each technology choice:
     Task: "Find best practices for {tech} in {domain}"
   ```

3. **Consolidate findings** in `research.md` using format:
   - Decision: [what was chosen]
   - Rationale: [why chosen]
   - Alternatives considered: [what else evaluated]

**Output**: research.md with all NEEDS CLARIFICATION resolved

## Phase 1: Design & Contracts
*Prerequisites: research.md complete*

1. **Extract entities from feature spec** → `data-model.md`:
   - Entity name, fields, relationships
   - Validation rules from requirements
   - State transitions if applicable

2. **Generate API contracts** from functional requirements:
   - For each user action → endpoint
   - Use standard REST/GraphQL patterns
   - Output OpenAPI/GraphQL schema to `/contracts/`

3. **Generate contract tests** from contracts:
   - One test file per endpoint
   - Assert request/response schemas
   - Tests must fail (no implementation yet)

4. **Extract test scenarios** from user stories:
   - Each story → integration test scenario
   - Quickstart test = story validation steps

5. **Update agent file incrementally** (O(1) operation):
   - Run `.specify/scripts/bash/update-agent-context.sh cursor`
     **IMPORTANT**: Execute it exactly as specified above. Do not add or remove any arguments.
   - If exists: Add only NEW tech from current plan
   - Preserve manual additions between markers
   - Update recent changes (keep last 3)
   - Keep under 150 lines for token efficiency
   - Output to repository root

**Output**: data-model.md, /contracts/*, failing tests, quickstart.md, agent-specific file

## Phase 2: Task Planning Approach
*This section describes what the /tasks command will do - DO NOT execute during /plan*

**Task Generation Strategy**:
- Load `.specify/templates/tasks-template.md` as base
- Generate tasks from Phase 1 design docs (contracts, data model, quickstart)
- From hal9000-api.openapi.yml contract → 4 contract test tasks [P] (health, fibonacci, primes, matrix)
- From data-model.md entities → 6 model creation tasks [P] (config, operations, telemetry setup)
- From quickstart scenarios → 6 integration test tasks covering user stories
- Implementation tasks following TDD: tests first, then code to make tests pass

**Specific Task Categories**:
1. **Setup Tasks** (3 tasks): Project structure, dependencies, configuration
2. **Contract Test Tasks** (4 tasks [P]): API endpoint contract validation 
3. **Model Tasks** (6 tasks [P]): Configuration loader, operation models, telemetry setup
4. **Service Implementation** (8 tasks): hal9000 FastAPI service, Dave client service
5. **Integration Tests** (6 tasks): End-to-end scenarios from quickstart.md
6. **Observability Validation** (3 tasks): Telemetry export, metrics validation, trace correlation

**Ordering Strategy**:
- TDD order: Contract tests → Models → Integration tests → Implementation
- Dependency order: Shared utilities → hal9000 service → Dave client
- Mark [P] for parallel execution (independent files/endpoints)
- Configuration and telemetry setup before service implementation

**Estimated Output**: 30 numbered, ordered tasks in tasks.md

**File-Level Parallelization**:
- Contract tests can run in parallel (different test files)
- Model creation tasks are independent (different modules)
- Service implementation requires dependency order (shared → hal9000 → dave)

**IMPORTANT**: This phase is executed by the /tasks command, NOT by /plan

## Phase 3+: Future Implementation
*These phases are beyond the scope of the /plan command*

**Phase 3**: Task execution (/tasks command creates tasks.md)  
**Phase 4**: Implementation (execute tasks.md following constitutional principles)  
**Phase 5**: Validation (run tests, execute quickstart.md, performance validation)

## Complexity Tracking
*Fill ONLY if Constitution Check has violations that must be justified*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |


## Progress Tracking
*This checklist is updated during execution flow*

**Phase Status**:
- [x] Phase 0: Research complete (/plan command)
- [x] Phase 1: Design complete (/plan command)
- [x] Phase 2: Task planning complete (/plan command - describe approach only)
- [x] Phase 3: Tasks generated (/tasks command)
- [x] Phase 4: Implementation complete
- [x] Phase 5: Validation passed

**Gate Status**:
- [x] Initial Constitution Check: PASS
- [x] Post-Design Constitution Check: PASS
- [x] All NEEDS CLARIFICATION resolved
- [x] Complexity deviations documented

## Implementation Lessons Learned

### Technical Decisions and Outcomes

#### 1. OpenTelemetry Auto-Instrumentation Strategy
**Challenge**: Initial attempts used FastAPI with mixed manual/auto instrumentation for application lifecycle tracking.

**Resolution**: Migrated to pure Flask auto-instrumentation after discovering FastAPI's instrumentation had reliability issues with distributed tracing.

**Technical Details**:
- FastAPI auto-instrumentation did not consistently propagate W3C trace context
- Flask's `FlaskInstrumentor().instrument_app(app)` requires app instance, not global instrumentation
- Manual span creation for application lifecycle violated constitutional principles

#### 2. Distributed Tracing Implementation
**Challenge**: Initial implementation showed Dave and hal9000 as separate services in Splunk without correlated traces.

**Root Cause**: 
- Incorrect Flask instrumentation timing (instrumenting before app creation)
- Missing W3C trace context propagator configuration

**Solution**:
```python
# Correct approach:
def create_app():
    app = Flask(__name__)
    if telemetry_manager:
        telemetry_manager.instrument_flask_app(app)  # After creation
    return app

# In telemetry setup:
propagate.set_global_textmap(TraceContextTextMapPropagator())
```

#### 3. OTLP Exporter Configuration for Splunk
**Challenge**: Initial gRPC OTLP exporters returned `StatusCode.UNIMPLEMENTED` errors.

**Resolution**: Switched to HTTP OTLP exporters with proper headers:
```yaml
endpoints:
  traces: "https://ingest.signalfx.com/v2/trace/otlp"
  metrics: "https://ingest.signalfx.com/v2/datapoint/otlp"
headers:
  X-SF-Token: "your-token"
  Content-Type: "application/x-protobuf"
```

#### 4. Python Import Resolution for Direct Script Execution
**Challenge**: Running services directly with `python src/hal9000/main.py` failed with import errors.

**Solution**: Dynamic sys.path modification:
```python
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
```

#### 5. Build System Configuration
**Challenge**: `uv run` failed with "Unable to determine which files to ship inside the wheel".

**Resolution**: Added explicit package configuration:
```toml
[tool.hatch.build.targets.wheel]
packages = ["src"]
```

### Performance and Observability Insights

#### Workload Intensity Algorithm Selection
- **0.1-0.3**: Optimized algorithms (iterative Fibonacci, Sieve of Eratosthenes)
- **0.4-0.7**: Balanced approaches (segmented sieves, moderate matrix sizes)
- **0.8-1.0**: Computationally intensive (recursive Fibonacci, trial division)

#### Trace Context Behavior
- Application startup logs have empty trace_ids (normal behavior)
- HTTP request contexts automatically populate trace_ids via auto-instrumentation
- Distributed traces show proper parent-child relationships across services

### Constitutional Compliance Verification
✅ **Readability**: Pure auto-instrumentation eliminates complex manual instrumentation code
✅ **Simplicity**: Single configuration file, minimal dependencies
✅ **Essential Dependencies**: Only OpenTelemetry libraries required for functionality
✅ **Functional Style**: Service functions with clear inputs/outputs
✅ **Security**: No sensitive data in telemetry through filtering mechanisms

---
*Based on Constitution v1.1.0 - See `/memory/constitution.md`*
