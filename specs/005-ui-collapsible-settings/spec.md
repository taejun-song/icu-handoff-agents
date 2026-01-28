# Feature Specification: UI Collapsible Settings & Model Dropdown

**Feature Branch**: `005-ui-collapsible-settings`
**Created**: 2026-01-28
**Status**: Draft
**Input**: User description: "I want you to make a dropdown menu for model selection, and I want you to collapse the setting parts other than prompt or input upload parts."

## Problem Statement

The current ICU Handoff Colab notebook presents all configuration options and settings in a linear, non-interactive format. Users must scroll through technical configuration cells (model selection, quantization settings, timeout values) to reach the primary interaction points: prompt input and file upload. This creates friction for end-users who primarily care about submitting patient data and receiving handoff reports.

## Clarifications

### Session 2026-01-28

- Q: Should model dropdown be inside collapsible settings or always visible? → A: Model dropdown always visible (outside collapsible, near prompt/upload)
- Q: What is the vertical layout order of UI components? → A: Model dropdown → Prompt input → File upload → Collapsible settings (below)

## User Scenarios & Testing

### User Story 1 - Model Selection via Dropdown (Priority: P1)

Users can select which language model to use from a dropdown menu instead of editing code. The dropdown displays available models with human-readable names, and selecting a model updates the system configuration accordingly.

**Why this priority**: Model selection is the most frequently changed setting and directly impacts output quality. A dropdown eliminates code-editing errors and makes model switching accessible to non-technical users.

**Independent Test**: Can be fully tested by displaying the dropdown, selecting different models, and verifying the selected model is used when processing.

**Acceptance Scenarios**:

1. **Given** the notebook is initialized, **When** user views the settings panel, **Then** a dropdown menu displays available models with readable names (e.g., "SNUH Hari-Q3 8B (Korean Medical)", "MedGemma 4B", "Bio-Medical Llama 3 8B")
2. **Given** a dropdown with models, **When** user selects a different model, **Then** the system uses that model for subsequent processing
3. **Given** a model is selected, **When** that model fails to load, **Then** the system shows an error message and falls back to the next available model

---

### User Story 2 - Collapsible Settings Panel (Priority: P2)

Technical settings (model configuration, timeout values, quantization options) are grouped into a collapsible section that is collapsed by default. This keeps the interface clean while still allowing advanced users to adjust settings when needed.

**Why this priority**: Most users never need to change advanced settings. Collapsing these reduces visual clutter and helps users focus on the primary workflow: uploading data and generating reports.

**Independent Test**: Can be tested by verifying the settings panel starts collapsed, can be expanded to show all options, and collapses again when toggled.

**Acceptance Scenarios**:

1. **Given** the notebook is loaded, **When** user views the interface, **Then** advanced settings are collapsed/hidden by default
2. **Given** collapsed settings, **When** user clicks/taps to expand, **Then** all advanced settings (timeout values, quantization, debug options) become visible
3. **Given** expanded settings, **When** user clicks/taps to collapse, **Then** settings are hidden again
4. **Given** settings are collapsed, **When** user modifies and runs the notebook, **Then** default or previously-set values are used

---

### User Story 3 - Visible Primary Controls (Priority: P1)

The model dropdown, prompt input area, and file upload controls remain always visible and prominent, not hidden behind collapsible sections. These are the primary interaction points for users.

**Why this priority**: Model selection, prompt input, and file upload are the core user interactions. Hiding them would defeat the purpose of the collapsible design.

**Independent Test**: Can be tested by verifying model dropdown, prompt input, and upload buttons are visible regardless of whether settings are collapsed or expanded.

**Acceptance Scenarios**:

1. **Given** the notebook is loaded, **When** settings are collapsed, **Then** the model dropdown remains visible and functional
2. **Given** the notebook is loaded, **When** settings are collapsed, **Then** the file upload button remains visible and functional
3. **Given** the notebook is loaded, **When** settings are collapsed, **Then** the prompt input area remains visible and editable
4. **Given** visible primary controls, **When** user interacts with these controls, **Then** they function as expected

---

### Edge Cases

- What happens when no models are available? Display an error message explaining models could not be loaded, with troubleshooting steps (check HuggingFace token, GPU availability).
- What happens when user collapses settings mid-edit? Any unsaved changes in collapsed fields retain their last-entered values.
- How does the interface handle small/mobile screens in Colab? The collapsible sections use Colab-compatible widgets that adapt to available width.

## Requirements

### Functional Requirements

- **FR-001**: System MUST display a dropdown widget listing all available models in the fallback chain, positioned outside collapsible sections (always visible)
- **FR-002**: System MUST show human-readable model names in the dropdown (not raw HuggingFace model IDs)
- **FR-003**: System MUST use the user-selected model as the primary model for processing
- **FR-004**: System MUST provide a collapsible container for advanced settings
- **FR-005**: System MUST keep advanced settings collapsed by default on notebook load
- **FR-006**: System MUST display prompt input area outside of any collapsible sections (always visible)
- **FR-007**: System MUST display file upload controls outside of any collapsible sections (always visible)
- **FR-008**: System MUST persist widget states across cell re-runs within the same session
- **FR-009**: System MUST use ipywidgets library for interactive controls (Colab-compatible)
- **FR-010**: System MUST arrange UI components in this vertical order: (1) Model dropdown, (2) Prompt input, (3) File upload, (4) Collapsible advanced settings

### Key Entities

- **Model Dropdown**: Interactive selection widget mapping display names to model IDs (always visible)
- **Settings Accordion**: Collapsible container grouping advanced configuration options
- **Prompt Input**: Text area for user to enter custom prompts (always visible)
- **Upload Button**: File upload control for patient data (always visible)

## Success Criteria

### Measurable Outcomes

- **SC-001**: Users can select a model without editing any code
- **SC-002**: Users can access model dropdown, prompt input, and file upload without expanding any collapsed sections
- **SC-003**: Advanced settings are hidden by default, reducing visible UI elements by at least 50%
- **SC-004**: Users can expand and collapse settings in under 1 second with a single click
- **SC-005**: Selected model persists correctly when user runs processing cells

## Assumptions

- Google Colab environment supports ipywidgets for interactive controls
- The existing model fallback chain (from 004-fix-model-config) provides the list of available models
- Users have basic familiarity with dropdown menus and collapsible sections
- Colab's ipywidgets support includes Accordion or similar collapsible container widget

## Out of Scope

- Saving widget preferences across notebook sessions (persistence beyond current session)
- Custom styling or theming beyond standard ipywidgets appearance
- Adding new models to the selection list (uses existing fallback chain)
- Mobile-specific optimizations beyond standard Colab widget behavior
- Drag-and-drop file upload (uses existing Colab file upload mechanism)
