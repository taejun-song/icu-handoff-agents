# Implementation Plan: UI Collapsible Settings & Model Dropdown

**Branch**: `005-ui-collapsible-settings` | **Date**: 2026-01-28 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-ui-collapsible-settings/spec.md`

## Summary

Add interactive UI widgets to the ICU Handoff Colab notebook: a dropdown for model selection (always visible) and a collapsible accordion for advanced settings. Uses ipywidgets library for Colab-compatible interactive controls. Layout order: Model dropdown → Prompt input → File upload → Collapsible settings.

## Technical Context

**Language/Version**: Python 3.10+ (Google Colab default)
**Primary Dependencies**: ipywidgets (for interactive controls), existing: transformers, bitsandbytes, torch, accelerate, pandas, langgraph
**Storage**: N/A (in-memory widget state, no persistence)
**Testing**: Manual testing in Colab environment (widget interactions)
**Target Platform**: Google Colab with GPU runtime (T4)
**Project Type**: Single Jupyter notebook (`icu_handoff_colab.ipynb`)
**Performance Goals**: Widget interactions <100ms, collapse/expand <1s
**Constraints**: Must work within Colab's ipywidgets support, no custom JavaScript
**Scale/Scope**: Single-user notebook interface

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Pre-Research Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Code Quality Standards | ✅ PASS | Type hints for widget functions, docstrings for public APIs |
| II. Testing Standards | ⚠️ PARTIAL | Widget UI testing is manual in Colab; unit tests for model mapping logic |
| III. User Experience Consistency | ✅ PASS | English UI labels, Korean LLM output unaffected, <100ms feedback |
| IV. Performance Requirements | ✅ PASS | Widget interactions well under performance thresholds |

**Gate Result**: PASS - No violations requiring justification. Testing limitation is inherent to Colab widget environment.

### Post-Design Re-Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Code Quality Standards | ✅ PASS | Widget code uses type hints, MODEL_OPTIONS constant documented |
| II. Testing Standards | ⚠️ PARTIAL | Model mapping testable; UI interactions require manual Colab testing |
| III. User Experience Consistency | ✅ PASS | English labels ("Model:", "Advanced Settings"), responsive feedback via widget callbacks |
| IV. Performance Requirements | ✅ PASS | ipywidgets are native, no performance concerns |

**Final Gate Result**: PASS - Design complete, ready for task generation.

## Project Structure

### Documentation (this feature)

```text
specs/005-ui-collapsible-settings/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # N/A for UI-only feature
└── tasks.md             # Phase 2 output (via /speckit.tasks)
```

### Source Code (repository root)

```text
icu_handoff_colab.ipynb   # Main notebook - UI widgets added here
```

**Structure Decision**: Single notebook modification. No new source files needed - widgets are added as new cells in the existing notebook.

## Complexity Tracking

> No violations requiring justification.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |
