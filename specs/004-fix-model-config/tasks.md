# Tasks: Fix Model Fallback Chain Configuration

**Input**: Design documents from `/specs/004-fix-model-config/`
**Prerequisites**: plan.md, spec.md, data-model.md, research.md, quickstart.md

**Tests**: Manual Colab testing only (no automated tests - this is a configuration change in a notebook)

**Organization**: Tasks are minimal for this configuration-only change. All user stories are addressed by a single Config modification.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Project Type**: Single Jupyter notebook
- **Target File**: `icu_handoff_colab.ipynb` Cell 3 (Config class)

---

## Phase 1: Setup

**Purpose**: Verify current state before modification

- [x] T001 Read current Config.model_ids in icu_handoff_colab.ipynb Cell 3 to confirm incorrect values

**Checkpoint**: ✅ Current incorrect configuration confirmed

---

## Phase 2: Implementation (All User Stories)

**Purpose**: Update Config.model_ids to correct medical-domain models

**Note**: This single modification addresses all three user stories (US1, US2, US3) since they all depend on the same Config.model_ids list.

### Core Change

- [x] T002 [US1][US2][US3] Update Config.model_ids in icu_handoff_colab.ipynb Cell 3 to: `["snuh/hari-q3-8b", "google/medgemma-4b-it", "ContactDoctor/Bio-Medical-Llama-3-8B"]`

### Verification

- [x] T003 [US1] Verify primary model is first in list (`snuh/hari-q3-8b`)
- [x] T004 [US2] Verify MedGemma is second in list (`google/medgemma-4b-it`)
- [x] T005 [US3] Verify Bio-Medical-Llama is third in list (`ContactDoctor/Bio-Medical-Llama-3-8B`)
- [x] T006 Verify list contains exactly 3 models (no extra non-medical models)

**Checkpoint**: ✅ Configuration updated, ready for testing

---

## Phase 3: Manual Testing (Colab)

**Purpose**: Validate the change works in Google Colab per quickstart.md

⚠️ **User Action Required**: These tasks require manual testing in Google Colab with GPU runtime.

- [ ] T007 Open icu_handoff_colab.ipynb in Google Colab with GPU runtime
- [ ] T008 [US1] Run Cells 0-4 and verify model loading attempts `snuh/hari-q3-8b` first
- [ ] T009 [US1] Check `llm_engine.loaded_model_id` returns expected model
- [ ] T010 [US2][US3] Test fallback by using invalid primary model temporarily
- [ ] T011 Run full pipeline (Cell 8) to verify handoff generation works

**Checkpoint**: All acceptance scenarios from spec.md verified

---

## Phase 4: Polish

**Purpose**: Documentation and final cleanup

- [x] T012 Update comments in Cell 3 to reflect new model chain
- [ ] T013 Run quickstart.md validation checklist

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies - read-only verification
- **Phase 2 (Implementation)**: Depends on Phase 1 confirmation
- **Phase 3 (Testing)**: Depends on Phase 2 completion
- **Phase 4 (Polish)**: Depends on Phase 3 success

### User Story Coverage

All three user stories (US1, US2, US3) are addressed by task T002:

| User Story | Coverage | Verification Task |
|------------|----------|-------------------|
| US1 - Primary Model Loading | Config.model_ids[0] = `snuh/hari-q3-8b` | T003, T008, T009 |
| US2 - Fallback to MedGemma | Config.model_ids[1] = `google/medgemma-4b-it` | T004, T010 |
| US3 - Fallback to Bio-Medical-Llama | Config.model_ids[2] = `ContactDoctor/Bio-Medical-Llama-3-8B` | T005, T010 |

### Parallel Opportunities

- T003, T004, T005, T006 can run in parallel (verification checks)
- T008, T009 are sequential (same Colab session)

---

## Implementation Strategy

### MVP (All Stories in One Change)

This is a minimal configuration change where all user stories are implemented simultaneously:

1. Complete Phase 1: Confirm current state
2. Complete Phase 2: Single edit to Config.model_ids
3. Complete Phase 3: Manual Colab testing
4. Complete Phase 4: Documentation cleanup

### Estimated Effort

- **Total Tasks**: 13
- **Core Implementation**: 1 task (T002)
- **Verification**: 4 tasks (T003-T006)
- **Testing**: 5 tasks (T007-T011)
- **Polish**: 2 tasks (T012-T013)

---

## Notes

- This is a configuration-only change - no logic modifications
- All testing is manual in Google Colab (no pytest)
- Single edit addresses all three user stories
- Commit after T002 with message: "fix: Update model fallback chain to use correct medical models"
