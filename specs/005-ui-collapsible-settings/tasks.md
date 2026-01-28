# Tasks: UI Collapsible Settings & Model Dropdown

**Input**: Design documents from `/specs/005-ui-collapsible-settings/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, quickstart.md

**Tests**: Manual testing in Colab environment (no automated tests requested)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single notebook**: `icu_handoff_colab.ipynb` at repository root
- All widget code is added as new cells in the existing notebook

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add ipywidgets imports and MODEL_OPTIONS constant

- [x] T001 Add ipywidgets import cell at top of icu_handoff_colab.ipynb (after existing imports)
- [x] T002 Define MODEL_OPTIONS constant with display name to model ID mapping in icu_handoff_colab.ipynb

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Update Config class to support selected model from dropdown

**⚠️ CRITICAL**: No UI widgets can function until Config supports selected_model_id

- [x] T003 Add `selected_model_id: Optional[str]` field to Config dataclass in icu_handoff_colab.ipynb
- [x] T004 Update ICUHandoffSystem.__init__ to use `config.selected_model_id` when calling load_model() in icu_handoff_colab.ipynb

**Checkpoint**: Config now supports dynamic model selection - UI widgets can be implemented

---

## Phase 3: User Story 1 - Model Selection via Dropdown (Priority: P1) 🎯 MVP

**Goal**: Users can select which language model to use from a dropdown menu instead of editing code

**Independent Test**: Display dropdown, select different models, verify selected model is stored in Config

### Implementation for User Story 1

- [x] T005 [US1] Create model_dropdown widget with MODEL_OPTIONS in icu_handoff_colab.ipynb
- [x] T006 [US1] Implement on_model_change callback to sync dropdown value to Config.selected_model_id in icu_handoff_colab.ipynb
- [x] T007 [US1] Add observe() binding to model_dropdown for value changes in icu_handoff_colab.ipynb
- [x] T008 [US1] Add error handling for model load failures with user-friendly message in icu_handoff_colab.ipynb

**Checkpoint**: Model dropdown is functional - users can select models without editing code

---

## Phase 4: User Story 3 - Visible Primary Controls (Priority: P1)

**Goal**: Model dropdown, prompt input, and file upload remain always visible

**Independent Test**: Verify all three controls are visible and functional

### Implementation for User Story 3

- [x] T009 [P] [US3] Create prompt_textarea widget using widgets.Textarea in icu_handoff_colab.ipynb
- [x] T010 [P] [US3] Create upload_button widget using widgets.Button with on_click callback in icu_handoff_colab.ipynb
- [x] T011 [US3] Implement on_upload_click callback to trigger google.colab.files.upload() in icu_handoff_colab.ipynb

**Checkpoint**: All primary controls (dropdown, prompt, upload) are implemented and visible

---

## Phase 5: User Story 2 - Collapsible Settings Panel (Priority: P2)

**Goal**: Advanced settings are grouped into a collapsible section, collapsed by default

**Independent Test**: Verify settings accordion starts collapsed, can expand/collapse, and retains widget values

### Implementation for User Story 2

- [x] T012 [P] [US2] Create timeout_slider widget for pipeline timeout setting in icu_handoff_colab.ipynb
- [x] T013 [P] [US2] Create debug_checkbox widget for debug mode toggle in icu_handoff_colab.ipynb
- [x] T014 [US2] Create settings_vbox containing all advanced settings widgets in icu_handoff_colab.ipynb
- [x] T015 [US2] Create settings_accordion with selected_index=None (collapsed by default) in icu_handoff_colab.ipynb
- [x] T016 [US2] Implement callbacks to sync advanced settings widgets to Config fields in icu_handoff_colab.ipynb

**Checkpoint**: Collapsible settings panel is functional - advanced options hidden by default

---

## Phase 6: Layout Assembly & Integration

**Purpose**: Assemble all widgets into final VBox layout in correct order

- [x] T017 Create ui_layout VBox with components in order: model_dropdown, prompt_textarea, upload_button, settings_accordion in icu_handoff_colab.ipynb
- [x] T018 Add display(ui_layout) call to render the complete UI in icu_handoff_colab.ipynb
- [x] T019 Verify widget state persistence across cell re-runs in icu_handoff_colab.ipynb

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, cleanup, and validation

- [x] T020 [P] Add docstrings to all widget creation functions and callbacks in icu_handoff_colab.ipynb
- [x] T021 [P] Add type hints to callback functions (change: dict) in icu_handoff_colab.ipynb
- [ ] T022 Run manual testing checklist from quickstart.md in Colab environment
- [x] T023 Update notebook markdown cells to explain new UI controls

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational
- **User Story 3 (Phase 4)**: Depends on Foundational (can run parallel with US1)
- **User Story 2 (Phase 5)**: Depends on Foundational (can run parallel with US1/US3)
- **Layout Assembly (Phase 6)**: Depends on ALL user stories complete
- **Polish (Phase 7)**: Depends on Layout Assembly

### User Story Dependencies

- **User Story 1 (P1)**: Model dropdown - No dependencies on other stories
- **User Story 3 (P1)**: Visible controls - No dependencies on other stories (parallel with US1)
- **User Story 2 (P2)**: Collapsible settings - No dependencies on other stories (parallel with US1/US3)

### Within Each User Story

- Widget creation before callbacks
- Callbacks before observe() bindings
- All widgets complete before layout assembly

### Parallel Opportunities

- T009 and T010 (US3 widgets) can run in parallel
- T012 and T013 (US2 widgets) can run in parallel
- T020 and T021 (polish) can run in parallel
- User Stories 1, 2, and 3 can all run in parallel after Foundational phase

---

## Parallel Example: User Stories in Parallel

```bash
# After Foundational phase (T003, T004) is complete, launch all user stories:

# User Story 1 (Model Dropdown):
Task: "Create model_dropdown widget with MODEL_OPTIONS in icu_handoff_colab.ipynb"

# User Story 3 (Visible Controls) - parallel widgets:
Task: "Create prompt_textarea widget using widgets.Textarea in icu_handoff_colab.ipynb"
Task: "Create upload_button widget using widgets.Button in icu_handoff_colab.ipynb"

# User Story 2 (Collapsible Settings) - parallel widgets:
Task: "Create timeout_slider widget for pipeline timeout setting in icu_handoff_colab.ipynb"
Task: "Create debug_checkbox widget for debug mode toggle in icu_handoff_colab.ipynb"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational (T003-T004)
3. Complete Phase 3: User Story 1 - Model Dropdown (T005-T008)
4. **STOP and VALIDATE**: Test model selection works in Colab
5. Users can now select models without editing code

### Incremental Delivery

1. Setup + Foundational → Config supports dynamic model selection
2. Add User Story 1 → Model dropdown works → MVP!
3. Add User Story 3 → Prompt input and upload button visible
4. Add User Story 2 → Advanced settings collapsible
5. Layout Assembly → Full UI integrated
6. Polish → Documentation and type hints

### Single Developer Strategy

Complete phases sequentially:
1. Setup → Foundational → US1 → US3 → US2 → Layout → Polish

---

## Notes

- All tasks modify single file: `icu_handoff_colab.ipynb`
- [P] tasks = different widgets, no dependencies between them
- [Story] label maps task to specific user story for traceability
- Each user story is independently testable in Colab
- No automated tests - manual testing per quickstart.md checklist
- Commit after each phase for easy rollback
