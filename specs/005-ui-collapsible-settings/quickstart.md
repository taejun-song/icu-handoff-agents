# Quickstart: UI Collapsible Settings & Model Dropdown

**Feature**: 005-ui-collapsible-settings
**Date**: 2026-01-28

## Prerequisites

- Google Colab environment with GPU runtime (T4)
- HuggingFace token for gated model access
- Existing `icu_handoff_colab.ipynb` notebook

## Implementation Overview

This feature adds interactive UI widgets to the notebook using ipywidgets:

1. **Model Dropdown** - Select from available medical LLMs
2. **Prompt Input** - Text area for custom prompts
3. **File Upload** - Button to upload patient data
4. **Collapsible Settings** - Advanced options hidden by default

## Key Components

### Widget Imports

```python
import ipywidgets as widgets
from IPython.display import display
```

### Model Dropdown

```python
MODEL_OPTIONS = [
    ("SNUH Hari-Q3 8B (Korean Medical)", "snuh/hari-q3-8b"),
    ("MedGemma 4B", "google/medgemma-4b-it"),
    ("Bio-Medical Llama 3 8B", "ContactDoctor/Bio-Medical-Llama-3-8B"),
]

model_dropdown = widgets.Dropdown(
    options=MODEL_OPTIONS,
    value="snuh/hari-q3-8b",
    description="Model:",
    style={'description_width': 'initial'}
)
```

### Collapsible Settings

```python
settings_accordion = widgets.Accordion(children=[settings_vbox])
settings_accordion.set_title(0, "Advanced Settings")
settings_accordion.selected_index = None  # Collapsed by default
```

### Layout Assembly

```python
ui_layout = widgets.VBox([
    model_dropdown,       # 1. Always visible
    prompt_textarea,      # 2. Always visible
    upload_button,        # 3. Always visible
    settings_accordion,   # 4. Collapsible at bottom
])
display(ui_layout)
```

## Testing Checklist

- [ ] Model dropdown displays all three models with readable names
- [ ] Selecting a model updates the system configuration
- [ ] Settings accordion starts collapsed
- [ ] Clicking accordion expands to show settings
- [ ] Clicking again collapses settings
- [ ] Prompt input and upload button visible when settings collapsed
- [ ] Widget values persist across cell re-runs

## Files Modified

| File | Changes |
|------|---------|
| `icu_handoff_colab.ipynb` | Add UI widgets cell, update initialization to use selected model |

## Integration Points

1. **Config Class**: Add `selected_model_id` field synced from dropdown
2. **ICUHandoffSystem**: Use `config.selected_model_id` instead of hardcoded primary
3. **LLMEngine.load_model()**: Accept model ID from dropdown selection
