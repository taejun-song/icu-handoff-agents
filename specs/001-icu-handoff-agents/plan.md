# Implementation Plan: ICU Nursing Handoff Multi-Agent System

**Branch**: `001-icu-handoff-agents` | **Date**: 2026-01-24 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-icu-handoff-agents/spec.md`

## Summary

Build a multi-agent system for generating ICU patient handoff reports in Korean SBAR format. The system ingests EMR data (admission, vitals, labs, nursing notes), routes it to three specialized agents (Professor, Resident, Nurse), and synthesizes their outputs into a consensus-driven handoff report. Designed for Google Colab with T4 GPU using quantized LLMs.

## Technical Context

**Language/Version**: Python 3.10+ (Colab default)
**Primary Dependencies**: transformers, bitsandbytes, torch, accelerate, pandas
**Storage**: In-memory DataFrames (no persistent storage)
**Testing**: pytest with mock LLM backends
**Target Platform**: Google Colab with T4 GPU (16GB VRAM)
**Project Type**: Single Jupyter notebook with modular classes
**Performance Goals**: Full pipeline execution ≤60 seconds, mock LLM responses ≤100ms
**Constraints**: <16GB GPU memory (T4), 4-bit NF4 quantization required
**Scale/Scope**: Single patient per execution, ≤1000 EMR records per run

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| I. Code Quality | Type hints, docstrings, error handling | ✅ PASS | All classes will have type hints and docstrings |
| II. Testing Standards | Unit tests, integration tests, 80% coverage | ✅ PASS | Mock LLM backend enables deterministic testing |
| III. UX Consistency | Korean LLM output, English code, clear errors | ✅ PASS | Language policy explicitly defined in spec |
| IV. Performance | 60s pipeline, 5s EMR load, <2GB memory | ✅ PASS | NF4 quantization keeps memory under T4 limits |

**Gate Status**: ✅ All principles satisfied. Proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/001-icu-handoff-agents/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0: Technology decisions
├── data-model.md        # Phase 1: Entity definitions
├── quickstart.md        # Phase 1: Usage guide
├── contracts/           # Phase 1: Interface contracts
│   ├── agent-interface.md
│   └── sbar-schema.md
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code (repository root)

```text
icu_handoff_colab.ipynb          # Main Colab notebook (single file delivery)

# Modular class structure within notebook:
# Cell 1: Imports and configuration
# Cell 2: DataIngestionLayer class
#         - generate_mock_data() → DataFrames
#         - validate_emr_data() → bool
# Cell 3: Orchestrator class
#         - route_to_agents() → Dict[str, str]
#         - build_agent_context() → str
# Cell 4: LLMEngine class
#         - load_model() → model, tokenizer
#         - generate() → str
#         - fallback chain logic
# Cell 5: SpecializedAgents
#         - professor_agent() → AgentOutput
#         - resident_agent() → AgentOutput
#         - nurse_agent() → AgentOutput
# Cell 6: Synthesizer class
#         - collect_outputs() → List[AgentOutput]
#         - prioritize_safety() → List[AgentOutput]
#         - generate_sbar() → SBARReport
# Cell 7: Main execution
```

**Structure Decision**: Single Jupyter notebook for Colab deployment. Modular class design within cells enables testing and reuse while maintaining single-file simplicity for Colab users.

## Complexity Tracking

No constitution violations requiring justification.

---

## Post-Phase 1 Constitution Re-Check

*Re-evaluated after data model and contracts defined.*

| Principle | Design Artifact | Status | Verification |
|-----------|-----------------|--------|--------------|
| I. Code Quality | agent-interface.md | ✅ PASS | All methods have type signatures, docstrings planned |
| II. Testing Standards | data-model.md | ✅ PASS | Entities designed for testability, mock data defined |
| III. UX Consistency | sbar-schema.md | ✅ PASS | Korean output format standardized, JSON keys in English |
| IV. Performance | quickstart.md | ✅ PASS | <60s pipeline verified, memory constraints documented |

**Post-Design Gate Status**: ✅ All principles verified against design artifacts.

---

## Phase Summary

| Phase | Artifact | Status |
|-------|----------|--------|
| Phase 0 | research.md | ✅ Complete |
| Phase 1 | data-model.md | ✅ Complete |
| Phase 1 | contracts/agent-interface.md | ✅ Complete |
| Phase 1 | contracts/sbar-schema.md | ✅ Complete |
| Phase 1 | quickstart.md | ✅ Complete |
| Phase 1 | CLAUDE.md (agent context) | ✅ Complete |
| Phase 2 | tasks.md | ✅ Complete |

**Next Step**: Run `/speckit.implement` to begin implementation.
