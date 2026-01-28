# Data Model: UI Collapsible Settings & Model Dropdown

**Feature**: 005-ui-collapsible-settings
**Date**: 2026-01-28

## Overview

This feature is UI-focused with minimal data modeling. The primary data structures are widget configuration mappings and state synchronization with the existing `Config` class.

## Entities

### 1. ModelOption

Represents a model available for selection in the dropdown.

| Field | Type | Description |
|-------|------|-------------|
| display_name | str | Human-readable name shown in dropdown (e.g., "SNUH Hari-Q3 8B (Korean Medical)") |
| model_id | str | HuggingFace model identifier (e.g., "snuh/hari-q3-8b") |

**Source**: Derived from `Config.model_ids` fallback chain (see 004-fix-model-config).

**Validation**:
- `display_name` must be non-empty, max 60 characters
- `model_id` must match a valid HuggingFace model path pattern

### 2. AdvancedSettings (Collapsible)

Settings grouped in the collapsible accordion panel.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| pipeline_timeout_seconds | int | 120 | Maximum time for pipeline execution |
| hierarchical_timeout_seconds | int | 180 | Maximum time for hierarchical generation |
| debug_mode | bool | False | Enable verbose debug output |

**Source**: Existing fields in `Config` class.

**Validation**:
- Timeout values must be positive integers, max 600
- Debug mode is boolean toggle

### 3. UIState

Represents the current state of UI widgets (in-memory only).

| Field | Type | Description |
|-------|------|-------------|
| selected_model_id | str | Currently selected model from dropdown |
| prompt_text | str | User-entered prompt text |
| settings_expanded | bool | Whether accordion is expanded |

**Lifecycle**:
- Created when UI cell is run
- Updated via widget callbacks
- Lost when kernel restarts (no persistence)

## Relationships

```
ModelOption (static list)
    └── selected by → UIState.selected_model_id
                           └── syncs to → Config.selected_model_id

AdvancedSettings
    └── displayed in → Accordion widget
    └── syncs to → Config (existing fields)

UIState
    └── drives → Widget display values
    └── syncs to → Config (for processing)
```

## State Transitions

### Model Selection Flow

```
[Dropdown Change]
    │
    ▼
on_model_change(change)
    │
    ├── Update UIState.selected_model_id
    │
    └── Sync to Config.selected_model_id
           │
           └── [Next processing uses new model]
```

### Settings Collapse/Expand Flow

```
[Accordion Click]
    │
    ▼
selected_index changes
    │
    ├── None → Collapsed (hidden)
    │
    └── 0 → Expanded (visible)
           │
           └── No data change (display only)
```

## Mapping: Display Names to Model IDs

| Display Name | Model ID |
|--------------|----------|
| SNUH Hari-Q3 8B (Korean Medical) | snuh/hari-q3-8b |
| MedGemma 4B | google/medgemma-4b-it |
| Bio-Medical Llama 3 8B | ContactDoctor/Bio-Medical-Llama-3-8B |

**Note**: This mapping is static and derived from the model fallback chain in feature 004.
