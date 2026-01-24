# Implementation Plan: Hierarchical ICU Handoff Output Format

**Branch**: `002-hierarchical-output-format` | **Date**: 2026-01-24 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-hierarchical-output-format/spec.md`

## Summary

Extend the existing ICU handoff multi-agent system (001-icu-handoff-agents) to support a hierarchical output format as an alternative to SBAR. The new format organizes patient data into a 3-level hierarchy (Event, Assessments by Systems, Next Steps, Investigation, Treatments) with Korean content. Outputs are rendered in both JSON and Markdown formats. Performance target is 90 seconds on T4 GPU.

## Technical Context

**Language/Version**: Python 3.10+ (Colab default) - inherited from 001-icu-handoff-agents
**Primary Dependencies**: transformers, bitsandbytes, torch, accelerate, pandas (existing) + no new dependencies
**Storage**: In-memory DataFrames (no persistent storage) - inherited
**Testing**: pytest with mock LLM backends - inherited
**Target Platform**: Google Colab with T4 GPU (16GB VRAM) - inherited
**Project Type**: Single Jupyter notebook extension (icu_handoff_colab.ipynb)
**Performance Goals**: Full hierarchical pipeline ≤90 seconds, format selection adds <1s overhead
**Constraints**: <16GB GPU memory (T4), reuse existing LLM infrastructure, backward-compatible SBAR support
**Scale/Scope**: Single patient per execution, ≤1000 EMR records per run, 5-7 day data windows

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| I. Code Quality | Type hints, docstrings, error handling | ✅ PASS | Extends existing typed classes; new HierarchicalReport class follows same patterns |
| II. Testing Standards | Unit tests, integration tests, 80% coverage | ✅ PASS | Mock LLM backend enables testing; add tests for hierarchical renderer |
| III. UX Consistency | Korean LLM output, English code, JSON keys English | ✅ PASS | Hierarchical format follows same language policy as SBAR |
| IV. Performance | 90s pipeline (extended from 60s), 5s EMR load | ✅ PASS | Additional 30s budget for hierarchical extraction and dual rendering |

**Gate Status**: ✅ All principles satisfied. Proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/002-hierarchical-output-format/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: Hierarchical format design decisions
├── data-model.md        # Phase 1: HierarchicalReport entities
├── quickstart.md        # Phase 1: Usage guide for format selection
├── contracts/           # Phase 1: Interface contracts
│   ├── hierarchical-schema.md    # JSON schema for hierarchical output
│   └── format-selector.md        # Output format selection interface
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code (repository root)

```text
icu_handoff_colab.ipynb          # Extended notebook (adds to existing)

# Extended cell structure within notebook:
# Cell 1: Imports and configuration (add OutputFormat enum)
# Cell 2: DataIngestionLayer class (unchanged)
# Cell 3: Orchestrator class (unchanged)
# Cell 4: LLMEngine class (unchanged)
# Cell 5: SpecializedAgents (unchanged)
# Cell 6: Synthesizer class (extended)
#         - generate_sbar() → SBARReport (existing)
#         - generate_hierarchical() → HierarchicalReport (NEW)
# Cell 6b: HierarchicalFormatter class (NEW)
#         - build_level1_categories() → Dict
#         - render_json() → str
#         - render_markdown() → str
# Cell 7: Main execution (add format selection)
```

**Structure Decision**: Extend the existing single Jupyter notebook. Add new cells for hierarchical formatting while preserving all existing SBAR functionality. Format selection happens at execution time.

## Complexity Tracking

No constitution violations requiring justification.

---

## Post-Phase 1 Constitution Re-Check

*Re-evaluated after data model and contracts defined.*

| Principle | Design Artifact | Status | Verification |
|-----------|-----------------|--------|--------------|
| I. Code Quality | data-model.md | ✅ PASS | All entities have type definitions, validation rules documented |
| II. Testing Standards | contracts/format-selector.md | ✅ PASS | Mock-friendly interfaces, performance contracts defined |
| III. UX Consistency | hierarchical-schema.md | ✅ PASS | Korean content with English keys, consistent with SBAR schema patterns |
| IV. Performance | quickstart.md | ✅ PASS | 90s target documented, backward compatibility preserved |

**Post-Design Gate Status**: ✅ All principles verified against design artifacts.

---

## Phase Summary

| Phase | Artifact | Status |
|-------|----------|--------|
| Phase 0 | research.md | ✅ Complete |
| Phase 1 | data-model.md | ✅ Complete |
| Phase 1 | contracts/hierarchical-schema.md | ✅ Complete |
| Phase 1 | contracts/format-selector.md | ✅ Complete |
| Phase 1 | quickstart.md | ✅ Complete |
| Phase 1 | CLAUDE.md (agent context) | ✅ Complete |
| Phase 2 | tasks.md | ✅ Complete |

**Next Step**: Run `/speckit.implement` to begin implementation.
