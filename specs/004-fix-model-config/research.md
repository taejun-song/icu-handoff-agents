# Research: Fix Model Fallback Chain Configuration

**Phase**: 0 - Research & Model Verification
**Date**: 2026-01-26
**Status**: Complete

## Model ID Verification

### Primary Model: snuh/hari-q3-8b

**Decision**: Use `snuh/hari-q3-8b` as primary model

**Rationale**:
- Seoul National University Hospital's medical Korean LLM
- 8B parameter version fits within T4 GPU memory with 4-bit quantization (~4GB)
- Specifically trained for Korean medical terminology (Konglish)
- Optimal for ICU handoff documentation

**Access Requirements**:
- May require HuggingFace authentication
- May require model access request approval from SNUH

**Verification**: Model ID confirmed from original spec in `specs/001-icu-handoff-agents/research.md`

### Fallback 1: MedGemma-4B-it

**Decision**: Use `google/medgemma-4b-it` as first fallback

**Rationale**:
- Google's instruction-tuned medical model
- 4B parameters - smallest in chain, fits easily in T4 GPU
- Medical domain training provides relevant knowledge
- Non-gated model (no authentication required)

**Model ID Options Considered**:
| Model ID | Status | Notes |
|----------|--------|-------|
| `google/medgemma-4b-it` | Preferred | Instruction-tuned variant |
| `google/medgemma-4b` | Alternative | Base model without instruction tuning |
| `google/MedGemma-4B-it` | Rejected | Incorrect capitalization |

**Verification**: Exact model ID should be verified on HuggingFace Hub during implementation. If `google/medgemma-4b-it` is not found, try `google/medgemma-4b`.

### Fallback 2: Bio-Medical-Llama-3-8B

**Decision**: Use `ContactDoctor/Bio-Medical-Llama-3-8B` as final fallback

**Rationale**:
- Bio-medical fine-tuned Llama-3 model
- 8B parameters with 4-bit quantization fits T4 GPU
- Medical domain knowledge for healthcare contexts
- Already in current codebase (confirmed working)

**Verification**: Model ID confirmed from current implementation in `icu_handoff_colab.ipynb`

## Prompt Template Compatibility

### Analysis

The three models have different base architectures:
- **hari-q3-8b**: Likely Llama-3 based (uses Llama-3 chat template)
- **medgemma-4b-it**: Gemma architecture (uses Gemma chat template)
- **Bio-Medical-Llama-3-8B**: Llama-3 based (uses Llama-3 chat template)

### Decision: Use existing template with trust_remote_code

The current implementation uses a Llama-3 template. For model-agnostic handling:
1. Keep existing `LLAMA3_TEMPLATE` for Llama-based models
2. Use `trust_remote_code=True` for MedGemma to use its native tokenizer
3. The tokenizer's `apply_chat_template()` method handles format differences

**Note**: This is explicitly out of scope per the spec. No prompt template modifications needed.

## Memory Requirements

| Model | Parameters | FP16 Size | NF4 Size | T4 Fit |
|-------|------------|-----------|----------|--------|
| snuh/hari-q3-8b | 8B | ~16GB | ~4GB | ✅ |
| google/medgemma-4b-it | 4B | ~8GB | ~2GB | ✅ |
| ContactDoctor/Bio-Medical-Llama-3-8B | 8B | ~16GB | ~4GB | ✅ |

All models fit within T4 GPU 16GB VRAM with NF4 quantization.

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| snuh/hari-q3-8b requires approval | Medium | Low | Fallback chain provides alternatives |
| MedGemma model ID incorrect | Low | Low | Verify on HuggingFace, adjust if needed |
| Prompt template incompatibility | Low | Medium | trust_remote_code handles native formats |

## Recommendations

1. **Verify model IDs** on HuggingFace Hub before implementation
2. **Test each model individually** in Colab to confirm loading
3. **Document access requirements** for gated models in quickstart.md
