<!--
Sync Impact Report:
Version change: 1.0.0 → 1.1.0
Modified principles: None modified
Added sections: VI. Observability Security (new principle)
Removed sections: None
Templates requiring updates: 
  ✅ .specify/memory/constitution.md (updated)
  ⚠ .specify/templates/plan-template.md (needs version reference update)
  ✅ .specify/templates/spec-template.md (no changes needed)
  ✅ .specify/templates/tasks-template.md (no changes needed)
Follow-up TODOs: None
-->

# hals-eye Constitution

## Core Principles

### I. Educational Readability
This educational example MUST optimize for readability over architectural sophistication. Code should be clear, well-commented, and understandable to learners. Complex patterns and abstractions that obscure understanding are forbidden. Every implementation decision should ask: "Will a student understand this?"

### II. Simplicity First
No complex models, services, or abstractions. Prefer simple, direct implementations over sophisticated design patterns. If a solution requires extensive documentation to understand, it violates this principle. Start with the simplest working solution and only add complexity when absolutely necessary.

### III. Essential Dependencies Only
Use ONLY essential dependencies that are strictly necessary for the application's functionality. Every dependency MUST be justified with a clear reason why it cannot be implemented with existing tools. Avoid libraries that duplicate functionality already available in the standard library or existing dependencies.

### IV. Functional Programming Preference
Prefer functional programming style over object-oriented programming when it results in simpler, more readable, and maintainable code. Use pure functions, immutable data structures, and composition patterns where possible. Object-oriented patterns are permitted only when they demonstrably improve code clarity.

### V. Auto-Instrumentation Only
Use OpenTelemetry for instrumentation. All service interactions MUST be traced. Structured logging MUST be used throughout. Metrics MUST be collected for performance monitoring. Use ONLY auto-instrumentation; mixing with manual instrumentation is forbidden to prevent conflicts and maintain consistency.

### VI. Observability Security
No sensitive information should be exposed in telemetry data or logs. This includes passwords, API keys, personal identifiable information (PII), authentication tokens, or any confidential data. All logging and tracing implementations MUST sanitize sensitive data before output. Use structured logging with explicit field filtering to prevent accidental exposure of sensitive information.

## Performance Standards

Basic performance monitoring is required to demonstrate observability concepts:
- Response times should be tracked and logged
- Service availability metrics must be collected
- Error rates should be monitored and alerted on
- Resource utilization (CPU, memory) should be observable

Performance targets should be reasonable for educational examples, not production-optimized.

## Development Workflow

All development must follow these educational practices:
- Write tests that demonstrate the functionality clearly
- Include comprehensive logging to show system behavior
- Document decisions in code comments, not separate documents
- Prefer single-file implementations over multi-file architectures when possible
- Code reviews must verify educational value and simplicity

## Governance

This constitution supersedes all other development practices. Changes require:
1. Clear justification for educational benefit
2. Validation that simplicity principles are maintained
3. Testing of instrumentation functionality
4. Update of dependent documentation

All pull requests must verify compliance with these principles. Complexity additions must be explicitly justified against educational goals. When in doubt, choose the simpler approach.

**Version**: 1.1.0 | **Ratified**: 2025-09-26 | **Last Amended**: 2025-09-26