# Quickstart: Testing Model Fallback Chain Fix

**Feature**: 004-fix-model-config
**Date**: 2026-01-26

## Prerequisites

- Google Colab account with GPU runtime access
- HuggingFace account (for gated model access)
- Access to `snuh/hari-q3-8b` model (may require approval)

## Setup

### 1. Open Notebook in Colab

Upload or open `icu_handoff_colab.ipynb` in Google Colab.

### 2. Enable GPU Runtime

Go to: **Runtime > Change runtime type > Hardware accelerator > GPU (T4)**

### 3. Authenticate with HuggingFace

For gated models, set your HuggingFace token:

**Option A**: Colab Secrets (Recommended)
1. Click the key icon in the left sidebar
2. Add secret: Name = `HF_TOKEN`, Value = your token

**Option B**: Environment variable
```python
import os
os.environ['HF_TOKEN'] = 'your_token_here'
```

## Test Scenarios

### Test 1: Verify Config Change (Visual Inspection)

After running Cell 3, verify the model chain:

```python
config = Config()
print(config.model_ids)
# Expected: ['snuh/hari-q3-8b', 'google/medgemma-4b-it', 'ContactDoctor/Bio-Medical-Llama-3-8B']
```

### Test 2: Primary Model Loading (P1)

Run Cell 4 to initialize LLMEngine and load the primary model:

```python
engine = LLMEngine(Config())
engine.load_model()
print(f"Loaded model: {engine.loaded_model_id}")
# Expected: snuh/hari-q3-8b (if accessible)
# Or: google/medgemma-4b-it (if primary fails)
# Or: ContactDoctor/Bio-Medical-Llama-3-8B (if both fail)
```

### Test 3: Fallback Behavior (P2, P3)

To test fallback, temporarily modify the model chain to use an invalid primary:

```python
# Temporarily modify for testing
config = Config()
config.model_ids = ['invalid/model', 'google/medgemma-4b-it', 'ContactDoctor/Bio-Medical-Llama-3-8B']

engine = LLMEngine(config)
engine.load_model()
print(f"Loaded model: {engine.loaded_model_id}")
# Expected: google/medgemma-4b-it (first valid fallback)
```

### Test 4: All Models Fail (Edge Case)

```python
config = Config()
config.model_ids = ['invalid/model1', 'invalid/model2', 'invalid/model3']

engine = LLMEngine(config)
try:
    engine.load_model()
except ModelLoadError as e:
    print(f"Expected error: {e}")
# Expected: ModelLoadError with list of attempted models
```

### Test 5: Full Pipeline (Integration)

Run all cells and execute a handoff generation:

```python
system = ICUHandoffSystem()
print(f"System using model: {system.llm_engine.loaded_model_id}")

# Load EMR and generate handoff
result = system.generate_handoff(emr_data)
print(result)
```

## Expected Results

| Test | Pass Criteria |
|------|---------------|
| Config Change | `model_ids` contains exactly 3 medical models in correct order |
| Primary Load | `loaded_model_id` is `snuh/hari-q3-8b` (when accessible) |
| Fallback | System tries next model when primary fails |
| All Fail | `ModelLoadError` raised with all attempted models listed |
| Full Pipeline | Handoff generated with valid Korean medical text |

## Troubleshooting

### "Model not found" Error

The model ID may be incorrect. Check HuggingFace Hub for exact model ID.

### "Authentication required" Error

1. Verify HF_TOKEN is set correctly
2. Check if you have access to the gated model
3. For `snuh/hari-q3-8b`, request access on HuggingFace Hub

### "Out of memory" Error

This shouldn't occur with NF4 quantization on T4. If it does:
1. Restart runtime to clear GPU memory
2. Verify only one model is loaded at a time

### Model loads but generation fails

Check prompt template compatibility. The system uses Llama-3 template by default.
