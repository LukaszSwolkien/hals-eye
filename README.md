# hals-eye
This educational project is inspired by HAL9000's watchful gaze from "2001: A Space Odyssey." 
It demonstrates robust observability for distributed services, using [🌱 Spec Kit](https://github.com/github/spec-kit) to establish and enforce key instrumentation and observability standards.

## Quick Start

### Setup Spec-Driven Development
```bash
# Clone the repository
git clone <repository-url>
cd hals-eye

# Initialize spec-kit (creates AI agent files for your preferred tool)
uvx --from git+https://github.com/github/spec-kit.git specify init .
```

This will set up the spec-driven development workflow and create AI agent configuration files based on your environment.

### Read the Constitution
```bash
cat .specify/memory/constitution.md
```

## Architecture
hal9000 (Service): The main backend service, capable of performing math operations and simulating variable workloads, including CPU-intensive tasks.

Dave (Client): The client process that sends requests to hal9000 to perform math operations.

Both processes are fully instrumented with OpenTelemetry to produce correlated telemetry data (metrics, traces, logs), and exported to backend Observability solution (configurable)
