# Implementation Plan: Graph-Based Agent Orchestration with Colab File Upload

**Branch**: `003-langgraph-agent-upload` | **Date**: 2026-01-25 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-langgraph-agent-upload/spec.md`

## Summary

Refactor the ICU handoff multi-agent system to use LangGraph for agent orchestration, replacing the current sequential execution with a graph-based state machine. Additionally, enhance the Colab file upload functionality with better validation and progress feedback. The system will coordinate three specialized agents (Professor, Resident, Nurse) through a directed graph with explicit state management, error recovery, and conditional execution paths.

## Technical Context

**Language/Version**: Python 3.10+ (Colab default)
**Primary Dependencies**: langgraph, langchain-core, transformers, bitsandbytes, torch, accelerate, pandas, openpyxl
**Storage**: In-memory DataFrames, Colab filesystem (no persistent storage)
**Testing**: pytest with mock LLM backends, integration tests for graph execution
**Target Platform**: Google Colab with T4 GPU (16GB VRAM)
**Project Type**: Single Jupyter notebook (icu_handoff_colab.ipynb)
**Performance Goals**: Full pipeline ≤90 seconds, file upload/transform ≤30 seconds
**Constraints**: <16GB GPU memory, Colab session limits, stateless execution (no persistence between sessions)
**Scale/Scope**: Single patient per execution, ≤1000 EMR records per run, 5-7 day data windows

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| I. Code Quality | Type hints, docstrings, linting | ✅ PASS | LangGraph nodes and state classes will be fully typed |
| II. Testing Standards | Unit tests, integration tests, 80% coverage | ✅ PASS | Graph execution can be tested with mock LLM backend |
| III. UX Consistency | Korean LLM output, English code, progress indicators | ✅ PASS | LangGraph callbacks enable progress tracking; language policy maintained |
| IV. Performance | 90s pipeline, 5s EMR load | ✅ PASS | Graph execution adds minimal overhead (~1s) |

**Gate Status**: ✅ All principles satisfied. Proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/003-langgraph-agent-upload/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: Framework selection rationale
├── data-model.md        # Phase 1: State and entity definitions
├── quickstart.md        # Phase 1: Usage guide
├── contracts/           # Phase 1: Interface contracts
│   ├── graph-state.md   # Graph state schema
│   └── node-interfaces.md # Node function signatures
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code (repository root)

```text
icu_handoff_colab.ipynb          # Extended notebook (single file)

# Cell structure within notebook:
# Cell 0: Markdown header
# Cell 1: Imports and Configuration (add langgraph imports)
# Cell 2: File Upload and EMR Transformation (enhanced)
# Cell 3: Data Models, Enums, DataIngestionLayer (unchanged)
# Cell 4: Orchestrator class (unchanged, may deprecate)
# Cell 5: LLMEngine (unchanged)
# Cell 6: Specialized Agents (refactored for LangGraph nodes)
# Cell 7: HierarchicalFormatter (unchanged)
# Cell 8: Synthesizer (unchanged)
# Cell 9: LangGraph Pipeline (NEW)
#         - GraphState dataclass
#         - Node functions (load_data, run_professor, run_resident, run_nurse, synthesize)
#         - Graph construction and compilation
#         - Error handling nodes
# Cell 10: ICUHandoffSystem (refactored to use graph)
# Cell 11: Example Usage
# Cell 12: Debug Mode
```

**Structure Decision**: Extend the existing single Jupyter notebook. Add new cells for LangGraph pipeline while preserving existing functionality for backward compatibility. The graph-based orchestration replaces the sequential agent execution in ICUHandoffSystem.run().

## Complexity Tracking

No constitution violations requiring justification.

---

## Post-Phase 1 Constitution Re-Check

*Re-evaluated after data model and contracts defined.*

| Principle | Design Artifact | Status | Verification |
|-----------|-----------------|--------|--------------|
| I. Code Quality | data-model.md | ✅ PASS | All state classes have type definitions, node functions have docstrings |
| II. Testing Standards | contracts/node-interfaces.md | ✅ PASS | Mock-friendly interfaces, error handling matrix defined |
| III. UX Consistency | quickstart.md | ✅ PASS | Korean output, progress indicators, clear error messages |
| IV. Performance | contracts/node-interfaces.md | ✅ PASS | 90s total budget, per-node timing contracts |

**Post-Design Gate Status**: ✅ All principles verified against design artifacts.

---

## Phase Summary

| Phase | Artifact | Status |
|-------|----------|--------|
| Phase 0 | research.md | ✅ Complete |
| Phase 1 | data-model.md | ✅ Complete |
| Phase 1 | contracts/graph-state.md | ✅ Complete |
| Phase 1 | contracts/node-interfaces.md | ✅ Complete |
| Phase 1 | quickstart.md | ✅ Complete |
| Phase 1 | CLAUDE.md (agent context) | ✅ Complete |
| Phase 2 | tasks.md | ✅ Complete |
| Phase 3 | Implementation | ✅ Complete |

**Status**: Implementation complete. All MVP tasks (US1-US4) implemented.
