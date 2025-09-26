# hals-eye
This educational project is inspired by HAL9000's watchful gaze from "2001: A Space Odyssey." 
It demonstrates robust observability for distributed services, using [🌱 Spec Kit](https://github.com/github/spec-kit) to establish and enforce key instrumentation and observability standards.

## Quick Start

### Prerequisites
- Python 3.11 or higher
- [uv](https://docs.astral.sh/uv/) for dependency management

### Installation and Setup
```bash
# Clone the repository
git clone <repository-url>
cd hals-eye

# Install dependencies
uv sync

# (Optional) Install development dependencies for linting
uv sync --extra dev
```

### Running the Demo

#### 1. Start hal9000 Service
In one terminal:
```bash
# Start the hal9000 backend service
uv run python src/hal9000/main.py
```

The service will start on `http://localhost:8000` and provide:
- **Health endpoint**: `GET /health`
- **Fibonacci calculation**: `POST /operations/fibonacci`
- **Prime generation**: `POST /operations/primes`  
- **Matrix multiplication**: `POST /operations/matrix-multiply`

#### 2. Start Dave Client
In another terminal:
```bash
# Start the Dave client (sends continuous requests to hal9000)
uv run python src/dave/main.py
```

Dave will:
- Continuously send requests to hal9000 every 2 seconds
- Display real-time activity in the console
- Generate telemetry data (metrics, traces, logs)

#### 3. Manual API Testing
You can also test the API manually:
```bash
# Health check
curl http://localhost:8000/health

# Fibonacci calculation
curl -X POST http://localhost:8000/operations/fibonacci \
  -H "Content-Type: application/json" \
  -d '{"n": 10, "workload_intensity": 0.5}'

# Prime generation
curl -X POST http://localhost:8000/operations/primes \
  -H "Content-Type: application/json" \
  -d '{"limit": 50, "workload_intensity": 0.3}'

# Matrix multiplication
curl -X POST http://localhost:8000/operations/matrix-multiply \
  -H "Content-Type: application/json" \
  -d '{"workload_intensity": 0.7}'
```

### Configuration

The application is configured via `config.yaml` in the project root:

- **Telemetry settings**: Export type (console/OTLP), sampling rates, log levels
- **Service settings**: Host/port, workload intensity, request intervals
- **Observability integration**: Endpoint and authentication headers

### Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest tests/unit/          # Unit tests
uv run pytest tests/contract/      # API contract tests  
uv run pytest tests/integration/   # Integration tests

# Run tests with coverage
uv run pytest --cov=src
```

### Development Workflow

#### Setup Spec-Driven Development
```bash
# Initialize spec-kit (creates AI agent files for your preferred tool)
uvx --from git+https://github.com/github/spec-kit.git specify init .
```

#### Read the Constitution
```bash
cat .specify/memory/constitution.md
```

#### Code Quality
```bash
# Format code
uv run black src/ tests/

# Lint code  
uv run ruff check src/ tests/

# Fix linting issues
uv run ruff check src/ tests/ --fix
```

## Architecture

### System Overview

The hals-eye demo application consists of two main services that showcase distributed observability patterns:

```
┌─────────────────┐    HTTP Requests    ┌─────────────────┐
│                 │ ──────────────────► │                 │
│   Dave Client   │                     │  hal9000 API    │
│                 │ ◄────────────────── │                 │
└─────────────────┘    JSON Responses   └─────────────────┘
        │                                        │
        │              OpenTelemetry             │
        │          ┌─────────────────────┐       │
        └──────────┤   Observability     ├───────┘
                   │     Backend         │
                   │ (Splunk/Console)    │
                   └─────────────────────┘
```

### 🎯 **hal9000 Service** (Backend)
- **Framework**: FastAPI REST API
- **Purpose**: Performs mathematical operations with variable computational complexity
- **Operations**:
  - **Fibonacci calculation**: nth Fibonacci number with algorithm selection
  - **Prime generation**: Find all primes up to a limit using different sieves
  - **Matrix multiplication**: Variable-size random matrix operations
- **Features**:
  - Workload intensity scaling (0.1 = light, 1.0 = heavy)
  - Algorithm selection based on intensity
  - Request/response validation with Pydantic
  - Health check endpoint

### 🤖 **Dave Client** (Frontend)
- **Framework**: asyncio HTTP client using httpx
- **Purpose**: Continuously sends requests to hal9000 at configurable intervals
- **Features**:
  - Random operation selection (fibonacci, primes, matrix)
  - Configurable request intervals
  - Error resilience (continues when hal9000 unavailable)
  - Real-time console feedback
  - Connection retry logic
