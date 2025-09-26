# Tasks: hals-eye Demo Application

**Input**: Design documents from `/specs/001-build-a-demo/`
**Prerequisites**: plan.md (required), research.md, data-model.md, contracts/

## Format: `[ID] [P?] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- Include exact file paths in descriptions

## Path Conventions
- **Single project**: `src/`, `tests/` at repository root
- Project structure from plan.md: src/hal9000/, src/dave/, src/shared/

## Phase 3.1: Setup
- [x] T001 Create project structure per implementation plan
- [x] T002 Initialize Python project with uv dependencies (FastAPI, httpx, OpenTelemetry, pytest)
- [x] T003 [P] Configure linting and formatting tools (ruff, black)

## Phase 3.2: Tests First (TDD) ⚠️ MUST COMPLETE BEFORE 3.3
**CRITICAL: These tests MUST be written and MUST FAIL before ANY implementation**
- [x] T004 [P] Contract test GET /health in tests/contract/test_health.py
- [x] T005 [P] Contract test POST /operations/fibonacci in tests/contract/test_fibonacci.py
- [x] T006 [P] Contract test POST /operations/primes in tests/contract/test_primes.py
- [x] T007 [P] Contract test POST /operations/matrix-multiply in tests/contract/test_matrix.py
- [x] T008 [P] Integration test basic service communication in tests/integration/test_service_communication.py
- [x] T009 [P] Integration test math operations with telemetry in tests/integration/test_math_telemetry.py
- [x] T010 [P] Integration test workload intensity scaling in tests/integration/test_workload_scaling.py
- [x] T011 [P] Integration test observability backend export in tests/integration/test_observability_export.py
- [x] T012 [P] Integration test error handling and resilience in tests/integration/test_error_handling.py
- [x] T013 [P] Integration test service map visibility in tests/integration/test_service_map.py

## Phase 3.3: Core Implementation (ONLY after tests are failing)
- [x] T014 [P] Configuration loader in src/shared/config.py
- [x] T015 [P] OpenTelemetry setup in src/shared/telemetry.py
- [x] T016 [P] Structured logging configuration in src/shared/logging_config.py
- [x] T017 [P] Math operations: Fibonacci function in src/hal9000/operations.py
- [x] T018 [P] Math operations: Prime generation function in src/hal9000/operations.py
- [x] T019 [P] Math operations: Matrix multiplication function in src/hal9000/operations.py
- [x] T020 FastAPI application setup in src/hal9000/main.py
- [x] T021 Health check endpoint implementation in src/hal9000/main.py
- [x] T022 Fibonacci endpoint implementation in src/hal9000/main.py
- [x] T023 Primes endpoint implementation in src/hal9000/main.py
- [x] T024 Matrix multiply endpoint implementation in src/hal9000/main.py
- [x] T025 [P] HTTP client setup in src/dave/client.py
- [x] T026 Dave main application logic in src/dave/main.py
- [x] T027 Request scheduling and continuous operation in src/dave/main.py

## Phase 3.4: Integration
- [x] T028 OpenTelemetry instrumentation integration for hal9000 service
- [x] T029 OpenTelemetry instrumentation integration for Dave client
- [x] T030 YAML configuration file creation (config.yaml)
- [x] T031 Splunk Observability export configuration
- [x] T032 Error handling and logging integration
- [x] T033 Workload intensity parameter implementation
- [x] T034 Metrics collection setup (operation counts, durations, type distribution)

## Phase 3.5: Polish
- [x] T035 [P] Unit tests for Fibonacci function in tests/unit/test_fibonacci.py
- [x] T036 [P] Unit tests for Prime generation in tests/unit/test_primes.py
- [x] T037 [P] Unit tests for Matrix multiplication in tests/unit/test_matrix.py
- [x] T038 [P] Unit tests for Configuration loader in tests/unit/test_config.py
- [x] T039 [P] Performance validation tests (execution time variance)
- [x] T040 [P] Observability validation (metrics, traces, logs verification)
- [x] T041 [P] Security validation (no sensitive data in telemetry)
- [x] T042 [P] Update project README with quickstart instructions
- [x] T043 Code quality review and refactoring
- [x] T044 Final integration testing using quickstart.md scenarios

## Dependencies
**Setup Dependencies:**
- T001 → T002 → T003
- T002 blocks all other tasks (project must exist)

**TDD Dependencies:**
- Tests (T004-T013) MUST complete before implementation (T014-T027)
- T014-T016 (shared utilities) before T017-T027 (services)
- T020 blocks T021-T024 (FastAPI app before endpoints)
- T025 blocks T026-T027 (HTTP client before Dave app)

**Integration Dependencies:**
- T028-T029 require T015 (telemetry setup)
- T030-T031 require T014 (config loader)
- T034 requires T028-T029 (instrumentation setup)

**Polish Dependencies:**
- Unit tests (T035-T038) require corresponding implementation
- T039-T041 require T028-T034 (integration complete)
- T044 requires all previous tasks complete

## Parallel Execution Examples

### Phase 3.2 - Contract Tests (can run simultaneously):
```bash
# All contract tests are independent
Task: "Contract test GET /health in tests/contract/test_health.py"
Task: "Contract test POST /operations/fibonacci in tests/contract/test_fibonacci.py"
Task: "Contract test POST /operations/primes in tests/contract/test_primes.py"
Task: "Contract test POST /operations/matrix-multiply in tests/contract/test_matrix.py"
```

### Phase 3.2 - Integration Tests (can run simultaneously):
```bash
Task: "Integration test basic service communication in tests/integration/test_service_communication.py"
Task: "Integration test math operations with telemetry in tests/integration/test_math_telemetry.py"
Task: "Integration test workload intensity scaling in tests/integration/test_workload_scaling.py"
Task: "Integration test observability backend export in tests/integration/test_observability_export.py"
Task: "Integration test error handling and resilience in tests/integration/test_error_handling.py"
Task: "Integration test service map visibility in tests/integration/test_service_map.py"
```

### Phase 3.3 - Shared Utilities (can run simultaneously):
```bash
Task: "Configuration loader in src/shared/config.py"
Task: "OpenTelemetry setup in src/shared/telemetry.py"
Task: "Structured logging configuration in src/shared/logging_config.py"
```

### Phase 3.3 - Math Operations (can run simultaneously):
```bash
Task: "Math operations: Fibonacci function in src/hal9000/operations.py"
Task: "Math operations: Prime generation function in src/hal9000/operations.py"  
Task: "Math operations: Matrix multiplication function in src/hal9000/operations.py"
```

### Phase 3.5 - Unit Tests (can run simultaneously):
```bash
Task: "Unit tests for Fibonacci function in tests/unit/test_fibonacci.py"
Task: "Unit tests for Prime generation in tests/unit/test_primes.py"
Task: "Unit tests for Matrix multiplication in tests/unit/test_matrix.py"
Task: "Unit tests for Configuration loader in tests/unit/test_config.py"
```

## Task Generation Rules Applied

1. **From Contracts**: 4 contract test tasks [P] (health, fibonacci, primes, matrix)
2. **From Data Model**: 3 model/utility tasks [P] (config, telemetry, logging)
3. **From User Stories**: 6 integration test tasks [P] covering quickstart scenarios
4. **Implementation**: Follows TDD - tests first, then code
5. **File Independence**: Tasks modifying different files marked [P]
6. **Dependencies**: Models → Services → Endpoints → Integration → Polish

## Validation Checklist

- [x] All contracts have corresponding tests (T004-T007)
- [x] All entities have model/utility tasks (T014-T016)
- [x] All tests come before implementation (T004-T013 before T014+)
- [x] Parallel tasks truly independent (different files)
- [x] Each task specifies exact file path
- [x] No task modifies same file as another [P] task
- [x] TDD order maintained throughout
- [x] Educational focus preserved (simple, readable implementations)

## Notes
- [P] tasks = different files, no dependencies
- Verify tests fail before implementing
- Commit after each task completion
- Follow constitutional principles: educational readability, simplicity first
- Use auto-instrumentation only for OpenTelemetry
- Ensure no sensitive data in telemetry outputs
