# Research: UI Collapsible Settings & Model Dropdown

**Feature**: 005-ui-collapsible-settings
**Date**: 2026-01-28

## Research Topics

### 1. ipywidgets in Google Colab

**Decision**: Use ipywidgets 8.x with `widgets.Dropdown`, `widgets.Accordion`, `widgets.Textarea`, and `widgets.VBox` for layout.

**Rationale**:
- ipywidgets is pre-installed in Google Colab
- Full support for Dropdown, Accordion, and layout widgets
- No additional dependencies required
- Works with standard `display()` function

**Alternatives Considered**:
- Gradio: Already used in `emr_handover_system/`, but adds complexity for simple widget needs
- ipyvuetify: More features but not pre-installed in Colab
- Pure HTML/JavaScript: Requires custom rendering, not recommended

### 2. Dropdown Widget for Model Selection

**Decision**: Use `widgets.Dropdown` with a dictionary mapping display names to model IDs.

**Rationale**:
- Native support for label-value pairs
- Integrates with `observe()` for change callbacks
- Simple API: `Dropdown(options=[('Label', 'value'), ...], value='default')`

**Implementation Pattern**:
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

### 3. Collapsible Settings with Accordion

**Decision**: Use `widgets.Accordion` with `selected_index=None` to start collapsed.

**Rationale**:
- Native collapsible behavior
- `selected_index=None` starts with all panels closed
- Can contain any widget as child
- Supports multiple panels if needed

**Implementation Pattern**:
```python
settings_content = widgets.VBox([
    timeout_slider,
    quantization_dropdown,
    debug_checkbox,
])

settings_accordion = widgets.Accordion(children=[settings_content])
settings_accordion.set_title(0, "Advanced Settings")
settings_accordion.selected_index = None  # Start collapsed
```

### 4. Layout and Ordering

**Decision**: Use `widgets.VBox` to arrange components vertically in specified order.

**Rationale**:
- Simple vertical stacking
- Respects insertion order
- Can nest HBox for horizontal groupings if needed

**Implementation Pattern**:
```python
ui_layout = widgets.VBox([
    model_dropdown,      # 1. Always visible
    prompt_textarea,     # 2. Always visible
    upload_button,       # 3. Always visible
    settings_accordion,  # 4. Collapsible at bottom
])
display(ui_layout)
```

### 5. Widget State Persistence Across Cell Re-runs

**Decision**: Store widget references at module level; use `observe()` to sync state with Config object.

**Rationale**:
- Widget objects persist in notebook kernel memory
- Re-running display cell doesn't reset values if widget object unchanged
- Callback functions update Config when widgets change

**Implementation Pattern**:
```python
def on_model_change(change):
    config.selected_model_id = change['new']

model_dropdown.observe(on_model_change, names='value')
```

### 6. File Upload Integration

**Decision**: Keep existing `google.colab.files.upload()` mechanism; display as button in VBox layout.

**Rationale**:
- Colab's file upload is already implemented and working
- Wrapping in `widgets.Button` with callback maintains consistency
- No need to change existing upload logic

**Implementation Pattern**:
```python
upload_button = widgets.Button(
    description="Upload Patient Data",
    button_style='primary',
    icon='upload'
)

def on_upload_click(b):
    from google.colab import files
    uploaded = files.upload()
    # Process uploaded files...

upload_button.on_click(on_upload_click)
```

### 7. Prompt Input Widget

**Decision**: Use `widgets.Textarea` for multi-line prompt input.

**Rationale**:
- Supports multi-line text entry
- Configurable height
- Value accessible via `.value` property

**Implementation Pattern**:
```python
prompt_textarea = widgets.Textarea(
    value='',
    placeholder='Enter custom prompt or leave empty for default...',
    description='Prompt:',
    layout=widgets.Layout(width='100%', height='100px')
)
```

## Summary

All technical unknowns resolved. ipywidgets provides all necessary components:
- `Dropdown` for model selection with display name → model ID mapping
- `Accordion` with `selected_index=None` for collapsed-by-default settings
- `VBox` for vertical layout ordering
- `Textarea` for prompt input
- `Button` for file upload trigger

No custom JavaScript or additional dependencies required.
