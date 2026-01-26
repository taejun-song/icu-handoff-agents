# Implementation Plan: Fix Model Fallback Chain Configuration

**Branch**: `004-fix-model-config` | **Date**: 2026-01-26 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-fix-model-config/spec.md`

## Summary

Update the model fallback chain in `icu_handoff_colab.ipynb` Cell 3 (Config class) to use the correct medical-domain models:
1. `snuh/hari-q3-8b` (primary - Korean medical LLM)
2. `google/medgemma-4b-it` (fallback 1 - Google's medical model)
3. `ContactDoctor/Bio-Medical-Llama-3-8B` (fallback 2 - bio-medical Llama)

This replaces the current incorrect configuration that includes non-medical models (Qwen) and wrong model variants (hari-q3 14B instead of 8B).

## Technical Context

**Language/Version**: Python 3.10+ (Google Colab default)
**Primary Dependencies**: transformers, bitsandbytes, torch, accelerate, pandas, langgraph
**Storage**: In-memory DataFrames, Colab filesystem (no persistent storage)
**Testing**: Manual testing in Colab (no pytest for notebook)
**Target Platform**: Google Colab with T4 GPU (16GB VRAM)
**Project Type**: Single Jupyter notebook (`icu_handoff_colab.ipynb`)
**Performance Goals**: Model load within 60 seconds, generation within 30 seconds
**Constraints**: T4 GPU 16GB VRAM limit, 4-bit NF4 quantization required
**Scale/Scope**: Single user, single patient handoff at a time

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Code Quality Standards | ✅ PASS | Config change only, type hints preserved, existing docstrings maintained |
| II. Testing Standards | ✅ PASS | Manual Colab testing sufficient for config change; no new logic added |
| III. User Experience Consistency | ✅ PASS | No UI changes; LLM outputs remain Korean |
| IV. Performance Requirements | ✅ PASS | All models fit within T4 GPU memory with NF4 quantization |

**Quality Gates**: This is a configuration-only change. No new code logic requires CI pipeline validation beyond manual Colab testing.

## Project Structure

### Documentation (this feature)

```text
specs/004-fix-model-config/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Model verification research
├── data-model.md        # Config entity documentation
├── quickstart.md        # Testing instructions
├── contracts/           # N/A (no API changes)
└── tasks.md             # Implementation tasks
```

### Source Code (repository root)

```text
icu_handoff_colab.ipynb          # Main notebook - Cell 3 Config class modification
├── Cell 0: Dependencies
├── Cell 0b: Verification
├── Cell 1: Imports and Configuration  ← MODIFY: Config.model_ids
├── Cell 1b: Upload EMR Files
├── Cell 2: Data Models
├── Cell 3: Orchestrator
├── Cell 4: LLMEngine               ← VERIFY: load_model() unchanged
├── Cell 5: Specialized Agents
├── Cell 6b: Hierarchical Data Models
├── Cell 6: Synthesizer
├── Cell 7: ICUHandoffSystem
├── Cell 8: Example Usage
└── Cell 9: Debug Mode
```

**Structure Decision**: Single notebook modification. Only Cell 3 (Config class) requires update. No new files or structural changes needed.

## Complexity Tracking

No constitution violations. This is a minimal configuration change.

## Phase Outputs

### Phase 0: Research ✅ Complete

See [research.md](./research.md) for model verification:
- snuh/hari-q3-8b availability and access requirements
- google/medgemma-4b-it exact model ID verification
- ContactDoctor/Bio-Medical-Llama-3-8B compatibility confirmation

### Phase 1: Design ✅ Complete

| Artifact | Status |
|----------|--------|
| [research.md](./research.md) | ✅ Complete |
| [data-model.md](./data-model.md) | ✅ Complete |
| [quickstart.md](./quickstart.md) | ✅ Complete |
| contracts/ | N/A (no API changes) |

**Constitution Check Post-Design**: All principles ✅ PASS (no changes from initial check)

### Phase 2: Tasks (Pending)

Run `/speckit.tasks` to generate implementation tasks.
