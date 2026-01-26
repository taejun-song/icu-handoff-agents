# Data Model: Fix Model Fallback Chain Configuration

**Phase**: 1 - Design
**Date**: 2026-01-26

## Entities

### Config (Modified)

The `Config` dataclass in Cell 3 of `icu_handoff_colab.ipynb` defines system configuration including the model fallback chain.

#### Current Implementation (Incorrect)

```python
@dataclass
class Config:
    model_ids: List[str] = field(default_factory=lambda: [
        "Qwen/Qwen2.5-7B-Instruct",           # ❌ Non-medical model
        "snuh/hari-q3",                       # ❌ Wrong variant (14B)
        "ContactDoctor/Bio-Medical-Llama-3-8B",
        "meta-llama/Meta-Llama-3-8B-Instruct", # ❌ Non-medical model
    ])
```

#### Target Implementation (Correct)

```python
@dataclass
class Config:
    model_ids: List[str] = field(default_factory=lambda: [
        "snuh/hari-q3-8b",                    # ✅ Korean medical LLM (8B)
        "google/medgemma-4b-it",              # ✅ Google medical model (4B)
        "ContactDoctor/Bio-Medical-Llama-3-8B", # ✅ Bio-medical Llama (8B)
    ])
```

#### Field Specifications

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `model_ids` | `List[str]` | Ordered list of HuggingFace model IDs | Non-empty, valid HF model ID format |

### LLMEngine (Unchanged)

The `LLMEngine` class uses `Config.model_ids` for the fallback chain. No changes required to this class.

#### Relevant Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `loaded_model_id` | `Optional[str]` | Currently loaded model ID (None if not loaded) |
| `config` | `Config` | Reference to configuration with model_ids |

#### Relevant Methods

| Method | Signature | Behavior |
|--------|-----------|----------|
| `load_model()` | `(model_id: Optional[str], hf_token: Optional[str]) -> bool` | Iterates through `config.model_ids` until one loads successfully |

### ModelLoadError (Unchanged)

Exception raised when all models in fallback chain fail to load.

| Attribute | Type | Description |
|-----------|------|-------------|
| `attempted_models` | `List[str]` | Models that were attempted |
| `errors` | `Dict[str, str]` | Error message per model |

## State Transitions

### Model Loading State Machine

```
[No Model] --(load_model())--> [Attempting snuh/hari-q3-8b]
                                       |
                    success ←----------+----------→ failure
                       ↓                              ↓
               [Model Loaded]           [Attempting google/medgemma-4b-it]
                                               |
                            success ←----------+----------→ failure
                               ↓                              ↓
                       [Model Loaded]    [Attempting Bio-Medical-Llama-3-8B]
                                                  |
                               success ←----------+----------→ failure
                                  ↓                              ↓
                          [Model Loaded]              [Raise ModelLoadError]
```

## Relationships

```
Config ──────────────────┐
  │                      │
  │ model_ids            │ (composition)
  ▼                      ▼
LLMEngine ────────→ ModelLoadError
  │                 (on all failures)
  │ loaded_model_id
  ▼
[Active Model Instance]
```

## Validation Rules

1. **Config.model_ids MUST NOT be empty** - At least one model must be specified
2. **Config.model_ids MUST contain only medical models** - No general-purpose models
3. **Config.model_ids MUST be ordered by priority** - First model is primary, subsequent are fallbacks
4. **All model IDs MUST be valid HuggingFace identifiers** - Format: `owner/model-name`
