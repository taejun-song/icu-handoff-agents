# Feature Specification: Fix Model Fallback Chain Configuration

**Feature Branch**: `004-fix-model-config`
**Created**: 2026-01-26
**Status**: Draft
**Input**: User description: "Fix model fallback chain to use correct models: snuh/hari-q3-8b, MedGemma-4B-it, Bio-Medical-Llama-3-8B"

## Problem Statement

The current model fallback chain in `icu_handoff_colab.ipynb` does not match the intended configuration. The system should use Korean medical LLMs optimized for ICU handoff documentation, but the current implementation:

1. Uses `Qwen/Qwen2.5-7B-Instruct` as primary (not a medical model)
2. Uses `snuh/hari-q3` (14B) instead of `snuh/hari-q3-8b` (8B)
3. Missing `MedGemma-4B-it` entirely
4. Includes `meta-llama/Meta-Llama-3-8B-Instruct` (general-purpose, not medical-focused)

## Target Configuration

The corrected model fallback chain should be:

| Priority | Model ID | Description |
|----------|----------|-------------|
| 1 (Primary) | `snuh/hari-q3-8b` | SNUH Korean Medical LLM (8B), optimized for Korean medical terminology |
| 2 (Fallback 1) | `google/medgemma-4b-it` | Google's MedGemma instruction-tuned medical model (4B) |
| 3 (Fallback 2) | `ContactDoctor/Bio-Medical-Llama-3-8B` | Bio-medical fine-tuned Llama-3 (8B) |

## User Scenarios & Testing

### User Story 1 - Primary Model Loading (Priority: P1)

When a user initializes the ICU Handoff System, it should attempt to load the primary Korean medical model (`snuh/hari-q3-8b`) first for optimal Korean medical text generation.

**Why this priority**: The primary model is specifically trained for Korean medical contexts and provides the best quality output for ICU handoff documentation.

**Independent Test**: Initialize ICUHandoffSystem with HuggingFace token and verify `snuh/hari-q3-8b` loads successfully.

**Acceptance Scenarios**:

1. **Given** a GPU runtime with valid HuggingFace token, **When** user initializes ICUHandoffSystem without specifying a model, **Then** system attempts to load `snuh/hari-q3-8b` first
2. **Given** successful model load, **When** user checks `llm_engine.loaded_model_id`, **Then** it returns `snuh/hari-q3-8b`

---

### User Story 2 - Fallback to MedGemma (Priority: P2)

When the primary model fails to load (authentication issues, unavailable), the system should automatically try MedGemma-4B-it as the first fallback.

**Why this priority**: MedGemma provides medical domain knowledge and is smaller (4B), making it a good fallback when the primary fails.

**Independent Test**: Block access to primary model and verify MedGemma loads as fallback.

**Acceptance Scenarios**:

1. **Given** primary model (`snuh/hari-q3-8b`) fails to load, **When** system processes fallback chain, **Then** it attempts `google/medgemma-4b-it` next
2. **Given** MedGemma loads successfully as fallback, **When** user generates handoff report, **Then** system produces valid medical output

---

### User Story 3 - Fallback to Bio-Medical-Llama (Priority: P3)

When both primary and first fallback fail, the system should try Bio-Medical-Llama-3-8B as the final fallback option.

**Why this priority**: Ensures system can still function with a medical-domain model even when preferred options are unavailable.

**Independent Test**: Block access to first two models and verify Bio-Medical-Llama loads.

**Acceptance Scenarios**:

1. **Given** both `snuh/hari-q3-8b` and `google/medgemma-4b-it` fail to load, **When** system processes fallback chain, **Then** it attempts `ContactDoctor/Bio-Medical-Llama-3-8B`
2. **Given** all models in chain fail, **When** system exhausts fallback options, **Then** it raises `ModelLoadError` with list of attempted models

---

### Edge Cases

- What happens when HuggingFace token is missing? System informs user which models require authentication and continues to try non-gated models.
- What happens when GPU memory is insufficient for 8B model? System tries smaller MedGemma (4B) in fallback.
- How does system handle network timeout during model download? System retries with next model in chain after logging the error.

## Requirements

### Functional Requirements

- **FR-001**: System MUST define model fallback chain as: `snuh/hari-q3-8b` → `google/medgemma-4b-it` → `ContactDoctor/Bio-Medical-Llama-3-8B`
- **FR-002**: System MUST attempt models in priority order, stopping at first successful load
- **FR-003**: System MUST NOT include non-medical models (Qwen, base Llama) in the fallback chain
- **FR-004**: System MUST report which model was successfully loaded via `loaded_model_id` attribute
- **FR-005**: System MUST raise `ModelLoadError` with attempted models list when all fallbacks fail
- **FR-006**: System MUST use 4-bit NF4 quantization for all models to fit within T4 GPU memory (16GB)
- **FR-007**: System MUST support `trust_remote_code=True` for models that require it

### Key Entities

- **Config.model_ids**: List of model identifiers in fallback priority order
- **LLMEngine.loaded_model_id**: Currently loaded model identifier (None if no model loaded)
- **ModelLoadError**: Exception containing list of attempted models and their failure reasons

## Success Criteria

### Measurable Outcomes

- **SC-001**: Primary model (`snuh/hari-q3-8b`) loads successfully when HuggingFace token is valid and model is accessible
- **SC-002**: Fallback chain completes within 3 model attempts (no infinite loops or extra models)
- **SC-003**: All models in fallback chain are medical-domain models
- **SC-004**: System generates valid Korean medical handoff text using any model in the chain
- **SC-005**: Memory usage stays within T4 GPU limits (16GB) for all models in chain

## Assumptions

- Users have HuggingFace account with access to gated models (`snuh/hari-q3-8b` may require approval)
- Google Colab T4 GPU runtime provides 16GB VRAM
- `google/medgemma-4b-it` is the correct HuggingFace model ID for MedGemma instruction-tuned variant (to be verified)
- All three models support compatible prompt template formats

## Out of Scope

- Adding new models beyond the three specified
- Changing quantization strategy (remains NF4 4-bit)
- Modifying prompt templates for model-specific optimizations
- Performance benchmarking between models
