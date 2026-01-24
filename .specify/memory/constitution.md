<!--
================================================================================
SYNC IMPACT REPORT
================================================================================
Version Change: 0.0.0 → 1.0.0 (MAJOR: Initial constitution establishment)

Modified Principles: N/A (initial creation)

Added Sections:
  - Core Principles (4 principles)
    - I. Code Quality Standards
    - II. Testing Standards
    - III. User Experience Consistency
    - IV. Performance Requirements
  - Quality Gates
  - Development Workflow
  - Governance

Removed Sections: N/A (initial creation)

Templates Requiring Updates:
  - .specify/templates/plan-template.md ✅ (Constitution Check section compatible)
  - .specify/templates/spec-template.md ✅ (Success Criteria section aligns with principles)
  - .specify/templates/tasks-template.md ✅ (Test phases and quality tasks align)

Follow-up TODOs: None
================================================================================
-->

# EMR Handover System Constitution

## Core Principles

### I. Code Quality Standards

All code contributions MUST adhere to the following non-negotiable standards:

- **Type Safety**: All Python code MUST use type hints for function signatures and class attributes. Type checking via mypy or equivalent MUST pass without errors.
- **Linting Compliance**: Code MUST pass configured linting rules (ruff, pylint, or equivalent) with zero violations before merge.
- **Documentation**: Public APIs, modules, and complex logic MUST include docstrings following Google or NumPy style conventions.
- **Single Responsibility**: Each module, class, and function MUST have a single, well-defined purpose. Functions exceeding 50 lines SHOULD be refactored.
- **Dependency Management**: New dependencies MUST be justified in PR descriptions. Prefer standard library solutions when functionally equivalent.
- **Error Handling**: All external I/O operations (file, network, database) MUST have explicit error handling with meaningful error messages.

**Rationale**: Consistent code quality reduces maintenance burden, accelerates onboarding, and prevents defect accumulation in a healthcare-critical system.

### II. Testing Standards

Testing is mandatory for all production code changes:

- **Test Coverage**: New code MUST maintain or improve test coverage. Minimum threshold: 80% line coverage for core modules (`graph.py`, `llm_backend.py`, `emr_loader.py`).
- **Test Types Required**:
  - **Unit Tests**: MUST exist for all business logic functions and data transformations.
  - **Integration Tests**: MUST exist for LangGraph node interactions and agent pipelines.
  - **Contract Tests**: MUST exist for all external interfaces (LLM backends, file parsers).
- **Test Independence**: Each test MUST be independently runnable. Tests MUST NOT depend on execution order or shared mutable state.
- **Deterministic Results**: Tests MUST produce consistent results. Mock external services (LLMs, file systems) in unit tests.
- **Test Naming**: Test functions MUST follow pattern `test_<unit>_<scenario>_<expected_outcome>`.

**Rationale**: Healthcare systems require high reliability. Comprehensive testing prevents regressions that could affect patient safety outcomes.

### III. User Experience Consistency

All user-facing interfaces MUST maintain consistency:

- **Language Policy**:
  - LLM prompts and outputs: Korean
  - Code, comments, and UI labels: English
  - JSON keys: English (snake_case)
  - JSON values from LLM: Korean
- **Error Messages**: User-facing errors MUST be clear, actionable, and non-technical. Include recovery suggestions where applicable.
- **Loading States**: All async operations MUST display progress indicators. Operations exceeding 2 seconds MUST show estimated progress.
- **Output Format Stability**: Handover output structure MUST remain backward-compatible. Breaking changes require MAJOR version bump and migration documentation.
- **Accessibility**: Gradio UI components MUST maintain keyboard navigability and screen reader compatibility.
- **Responsive Feedback**: User actions MUST receive visual acknowledgment within 100ms.

**Rationale**: Healthcare professionals require predictable, reliable interfaces. Inconsistent UX increases cognitive load and error potential in time-critical scenarios.

### IV. Performance Requirements

System performance MUST meet the following thresholds:

- **EMR Loading**: Files up to 10,000 records MUST load within 5 seconds.
- **Pipeline Execution**: Full handover generation (load → validate → render) MUST complete within 60 seconds for standard EMR datasets (≤5 days, ≤1000 records).
- **Memory Efficiency**: Peak memory usage MUST NOT exceed 2GB for standard workloads. Large file processing MUST use streaming/chunking.
- **Concurrent Users**: System MUST support at least 10 concurrent handover generations without degradation.
- **LLM Latency**: Mock backend responses MUST return within 100ms. Real LLM backends MUST implement timeout handling (30s default).
- **Startup Time**: Application MUST be interactive within 3 seconds of launch.

**Rationale**: Clinical workflows demand responsive tooling. Performance degradation directly impacts clinician productivity and patient care timeliness.

## Quality Gates

All pull requests MUST pass the following gates before merge:

| Gate | Requirement | Enforcement |
|------|-------------|-------------|
| Lint | Zero violations | CI pipeline |
| Type Check | mypy strict mode pass | CI pipeline |
| Unit Tests | 100% pass rate | CI pipeline |
| Integration Tests | 100% pass rate | CI pipeline |
| Coverage | ≥80% on changed files | CI pipeline |
| Performance | No regression >10% | Manual review |
| Documentation | Public APIs documented | Code review |

## Development Workflow

### Code Review Requirements

- All changes MUST be reviewed by at least one team member before merge.
- Reviews MUST verify compliance with all four core principles.
- Reviewers MUST run the code locally for UI/UX changes.

### Branch Strategy

- Feature branches MUST branch from and merge to `main`.
- Branch naming: `<type>/<issue-number>-<brief-description>` (e.g., `feat/42-add-validation`).
- Commits MUST follow conventional commit format: `<type>(<scope>): <description>`.

### Release Process

- Releases follow semantic versioning (MAJOR.MINOR.PATCH).
- MAJOR: Breaking changes to output format, API, or principle violations requiring migration.
- MINOR: New features, non-breaking enhancements.
- PATCH: Bug fixes, documentation updates, performance improvements.

## Governance

### Amendment Procedure

1. Proposed amendments MUST be documented in a PR modifying this file.
2. Amendments MUST include rationale and impact assessment.
3. Breaking amendments (principle removal/redefinition) require team consensus.
4. All dependent templates MUST be updated in the same PR.

### Compliance Review

- Code reviews MUST include constitution compliance verification.
- Quarterly audits SHOULD assess codebase alignment with principles.
- Non-compliance discovered post-merge MUST be addressed within one sprint.

### Versioning Policy

- Constitution follows semantic versioning.
- Version increments:
  - MAJOR: Principle removal, redefinition, or backward-incompatible governance changes.
  - MINOR: New principle added, section expansion, material guidance additions.
  - PATCH: Clarifications, typo fixes, non-semantic refinements.

**Version**: 1.0.0 | **Ratified**: 2026-01-24 | **Last Amended**: 2026-01-24
