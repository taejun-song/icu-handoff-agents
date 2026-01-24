# Tasks: Hierarchical ICU Handoff Output Format

**Input**: Design documents from `/specs/002-hierarchical-output-format/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Not explicitly requested in spec. Tasks focus on implementation.

**Organization**: Tasks grouped by user story for independent implementation and testing. This feature extends the existing `icu_handoff_colab.ipynb` notebook.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files/cells, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- Include exact file paths/cell locations in descriptions

## Path Conventions

- **Project Type**: Single Jupyter notebook extension (`icu_handoff_colab.ipynb`)
- All code additions are in notebook cells
- Cell 1: Configuration (OutputFormat enum)
- Cell 6b: New HierarchicalFormatter class
- Cell 7: Extended main execution

---

## Phase 1: Setup (Shared Infrastructure) ✅ COMPLETE

**Purpose**: Extend notebook configuration for format selection

- [x] T001 Add OutputFormat enum (SBAR, HIERARCHICAL, BOTH) to Cell 1 in `icu_handoff_colab.ipynb`
- [x] T002 Add imports for typing extensions (Union, Tuple) to Cell 1 in `icu_handoff_colab.ipynb`
- [x] T003 [P] Add HIERARCHICAL_VERSION constant ("1.0.0") to Cell 1 in `icu_handoff_colab.ipynb`

**Checkpoint**: ✅ Notebook ready for hierarchical format additions

---

## Phase 2: Foundational (Blocking Prerequisites) ✅ COMPLETE

**Purpose**: Define data model classes that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Data Model Dataclasses (Cell 6b)

- [x] T004 [P] Define Level3Item dataclass with label_ko, content_ko, data_source, timestamp, is_abnormal, severity in Cell 6b of `icu_handoff_colab.ipynb`
- [x] T005 [P] Define Level2Content dataclass with title_ko, title_en, items, has_data, source_agent in Cell 6b of `icu_handoff_colab.ipynb`
- [x] T006 [P] Define DataWindow dataclass with events_start, events_end, assessments_start, lines_start in Cell 6b of `icu_handoff_colab.ipynb`
- [x] T007 [P] Define ReportMetadata dataclass with format_version, source_agents, generation_time_ms, warnings in Cell 6b of `icu_handoff_colab.ipynb`

### Level 1 Section Dataclasses (Cell 6b)

- [ ] T008 [P] Define EventSection dataclass with major_events, status_changes (Level2Content) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T009 [P] Define AssessmentsSection dataclass with neurological, cardiovascular, respiratory, gastrointestinal, other_systems in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T010 [P] Define NextStepsSection dataclass with immediate_plans, long_term_plans in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T011 [P] Define InvestigationSection dataclass with labs, images in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T012 [P] Define TreatmentsSection dataclass with medications, interventions, lines_tubes_drains in Cell 6b of `icu_handoff_colab.ipynb`

### HierarchicalReport Dataclass (Cell 6b)

- [ ] T013 Define HierarchicalReport dataclass with report_id, patient_id, generated_at, data_window, event, assessments, next_steps, investigation, treatments, metadata in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T014 Add to_dict() method to HierarchicalReport for JSON serialization in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T015 Add to_json() method to HierarchicalReport with indent parameter in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T016 Add to_markdown() method to HierarchicalReport for Markdown rendering in Cell 6b of `icu_handoff_colab.ipynb`

### Utility Functions (Cell 6b)

- [ ] T017 Implement generate_report_id() returning HIER-YYYYMMDD-XXXXXX format in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T018 Implement calculate_data_windows() returning DataWindow based on current time in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T019 Implement create_placeholder_item() for missing data with Korean text in Cell 6b of `icu_handoff_colab.ipynb`

**Checkpoint**: ✅ Foundation ready - all data models defined, ready for extraction logic

---

## Phase 3: User Story 1 - Generate Structured Hierarchical Handoff Report (Priority: P1) 🎯 MVP

**Goal**: Generate complete hierarchical report with all 5 Level 1 categories from agent outputs

**Independent Test**: Process mock EMR data → verify output contains all Level 1 categories (Event, Assessments by Systems, Next steps, Investigation, Treatments) with Level 2/3 content in Korean

### HierarchicalFormatter Core (Cell 6b)

- [ ] T020 [US1] Create HierarchicalFormatter class skeleton in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T021 [US1] Implement build_report() static method signature per contracts/format-selector.md in Cell 6b of `icu_handoff_colab.ipynb`

### Event Section Extraction (Cell 6b)

- [ ] T022 [US1] Implement extract_major_events() parsing critical events from agent outputs (5-day window) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T023 [US1] Implement extract_status_changes() parsing patient trajectory from Professor agent output in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T024 [US1] Implement build_event_section() combining major_events and status_changes into EventSection in Cell 6b of `icu_handoff_colab.ipynb`

### Assessments Section Extraction (Cell 6b)

- [ ] T025 [P] [US1] Implement extract_neurological() from Professor/Nurse outputs (sedation, delirium) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T026 [P] [US1] Implement extract_cardiovascular() from Resident output (vasopressors, EKG) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T027 [P] [US1] Implement extract_respiratory() from Resident output (ventilator, sputum, P/F ratio) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T028 [P] [US1] Implement extract_gastrointestinal() from Nurse output (nutrition status) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T029 [P] [US1] Implement extract_other_systems() from Nurse output (skin, MDRO, misc) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T030 [US1] Implement build_assessments_section() combining all 5 system assessments into AssessmentsSection in Cell 6b of `icu_handoff_colab.ipynb`

### Next Steps Section Extraction (Cell 6b)

- [ ] T031 [US1] Implement extract_immediate_plans() from all agent outputs (imaging, PT, consults) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T032 [US1] Implement extract_long_term_plans() from Professor output (transfer, disposition) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T033 [US1] Implement build_next_steps_section() combining immediate and long-term plans in Cell 6b of `icu_handoff_colab.ipynb`

### Investigation Section Extraction (Cell 6b)

- [ ] T034 [P] [US1] Implement extract_labs() from Resident output + direct labs_df query for abnormals in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T035 [P] [US1] Implement extract_images() from Professor output (radiology interpretations) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T036 [US1] Implement build_investigation_section() combining labs and images in Cell 6b of `icu_handoff_colab.ipynb`

### Treatments Section Extraction (Cell 6b)

- [ ] T037 [P] [US1] Implement extract_medications() from Resident output (antibiotic changes, 7-day window) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T038 [P] [US1] Implement extract_interventions() from Resident output (CRRT/ECMO status) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T039 [P] [US1] Implement extract_lines_tubes_drains() from Nurse output + notes_df (7-day history) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T040 [US1] Implement build_treatments_section() combining medications, interventions, lines in Cell 6b of `icu_handoff_colab.ipynb`

### Report Assembly (Cell 6b)

- [ ] T041 [US1] Implement build_report() assembling all sections into HierarchicalReport with metadata in Cell 6b of `icu_handoff_colab.ipynb`

### Synthesizer Extension (Cell 6)

- [ ] T042 [US1] Add generate_hierarchical() method to Synthesizer class calling HierarchicalFormatter.build_report() in Cell 6 of `icu_handoff_colab.ipynb`

### ICUHandoffSystem Extension (Cell 7)

- [ ] T043 [US1] Extend run() method signature to accept format: OutputFormat parameter with SBAR default in Cell 7 of `icu_handoff_colab.ipynb`
- [ ] T044 [US1] Add format routing logic in run(): SBAR → generate_sbar(), HIERARCHICAL → generate_hierarchical() in Cell 7 of `icu_handoff_colab.ipynb`
- [ ] T045 [US1] Add BOTH format handling returning tuple of (SBARReport, HierarchicalReport) in Cell 7 of `icu_handoff_colab.ipynb`
- [ ] T046 [US1] Add hierarchical report display (Markdown output) in Cell 7 of `icu_handoff_colab.ipynb`

**Checkpoint**: ✅ User Story 1 complete - can generate full hierarchical report with all 5 Level 1 categories

---

## Phase 4: User Story 2 - View System-by-System Clinical Assessment (Priority: P2)

**Goal**: Ensure each system assessment (Neuro, CV, Resp, GI, Other) contains its defined Level 3 items correctly

**Independent Test**: Verify each system section contains domain-specific Level 3 items matching EMR data sources

### Neurological Assessment Enhancement (Cell 6b)

- [ ] T047 [US2] Add Level3Item for "진정제 중단 시도 여부" (sedation weaning attempts) in extract_neurological() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T048 [US2] Add Level3Item for "섬망 발생 여부/억제대 적용 여부" (delirium/restraint) in extract_neurological() in Cell 6b of `icu_handoff_colab.ipynb`

### Cardiovascular Assessment Enhancement (Cell 6b)

- [ ] T049 [US2] Add Level3Item for "승압제 사용/중단 여부" (vasopressor use) in extract_cardiovascular() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T050 [US2] Add Level3Item for "EKG rhythm" in extract_cardiovascular() in Cell 6b of `icu_handoff_colab.ipynb`

### Respiratory Assessment Enhancement (Cell 6b)

- [ ] T051 [US2] Add Level3Item for "인공호흡기 모드 변경 여부" (ventilator mode/weaning) in extract_respiratory() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T052 [US2] Add Level3Item for "가래 양상 변화" (sputum character changes) in extract_respiratory() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T053 [US2] Add Level3Item for "산소 요구량 추세 및 P/F ratio" (oxygen trends) in extract_respiratory() in Cell 6b of `icu_handoff_colab.ipynb`

### Gastrointestinal Assessment Enhancement (Cell 6b)

- [ ] T054 [US2] Add Level3Item for "영양 상태 (TPN/NPO/Feeding)" in extract_gastrointestinal() in Cell 6b of `icu_handoff_colab.ipynb`

### Other Systems Assessment Enhancement (Cell 6b)

- [ ] T055 [US2] Add Level3Item for "피부/감염 (욕창 단계 등)" in extract_other_systems() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T056 [US2] Add Level3Item for "다제내성균 격리 여부" (MDRO isolation) in extract_other_systems() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T057 [US2] Add Level3Item for "기타" (miscellaneous findings) in extract_other_systems() in Cell 6b of `icu_handoff_colab.ipynb`

**Checkpoint**: ✅ User Story 2 complete - each system assessment has all required Level 3 items

---

## Phase 5: User Story 3 - Review Action Plans and Pending Items (Priority: P3)

**Goal**: Next Steps section clearly separates immediate vs. long-term action plans

**Independent Test**: Verify Next steps section has both Immediate and Long-term action plans with correct content

### Immediate Action Plans Enhancement (Cell 6b)

- [ ] T058 [US3] Add Level3Item for "예정 검사(CT/MRI)" (scheduled imaging) in extract_immediate_plans() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T059 [US3] Add Level3Item for "재활(PT) 여부" (rehabilitation status) in extract_immediate_plans() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T060 [US3] Add Level3Item for "협진 회신 확인" (consultation response) in extract_immediate_plans() in Cell 6b of `icu_handoff_colab.ipynb`

### Long-term Action Plans Enhancement (Cell 6b)

- [ ] T061 [US3] Add Level3Item for "전동 여부" (transfer status) in extract_long_term_plans() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T062 [US3] Add Level3Item for "타병원 전원 시 필요한 조치" (pre-transfer requirements) in extract_long_term_plans() in Cell 6b of `icu_handoff_colab.ipynb`

**Checkpoint**: ✅ User Story 3 complete - Next Steps section fully populated

---

## Phase 6: User Story 4 - Track Investigation Results and Treatment Changes (Priority: P4)

**Goal**: Investigation and Treatments sections show abnormal labs, imaging, medication changes, interventions, lines

**Independent Test**: Verify Investigation shows abnormal labs/images, Treatments shows medications/interventions/lines with 7-day history

### Labs Enhancement (Cell 6b)

- [ ] T063 [US4] Add is_abnormal flag detection from labs_df reference ranges in extract_labs() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T064 [US4] Add severity assignment (LOW/MEDIUM/HIGH) based on deviation from normal in extract_labs() in Cell 6b of `icu_handoff_colab.ipynb`

### Images Enhancement (Cell 6b)

- [ ] T065 [US4] Add Level3Item for imaging interpretation (판독 결과) in extract_images() in Cell 6b of `icu_handoff_colab.ipynb`

### Medications Enhancement (Cell 6b)

- [ ] T066 [US4] Add Level3Item for "항생제 용량 변경 이력" (antibiotic dose changes) in extract_medications() in Cell 6b of `icu_handoff_colab.ipynb`

### Interventions Enhancement (Cell 6b)

- [ ] T067 [US4] Add Level3Item for "CRRT/ECMO 변경/유지 여부" in extract_interventions() in Cell 6b of `icu_handoff_colab.ipynb`

### Lines/Tubes/Drains Enhancement (Cell 6b)

- [ ] T068 [US4] Add Level3Item for "7일간 삽입 및 제거 이력" (7-day insertion/removal history) in extract_lines_tubes_drains() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T069 [US4] Add Level3Item for "위치 확인" (position verification) in extract_lines_tubes_drains() in Cell 6b of `icu_handoff_colab.ipynb`

**Checkpoint**: ✅ User Story 4 complete - Investigation and Treatments sections fully populated

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Error handling, edge cases, performance, validation

### Missing Data Handling (Cell 6b)

- [ ] T070 [P] Add graceful handling for missing agent outputs with Korean placeholder text in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T071 [P] Add has_data flag logic setting False when only placeholders exist in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T072 Add time window indicator in placeholder text (e.g., "최근 5일간 데이터 없음") in Cell 6b of `icu_handoff_colab.ipynb`

### Error Handling (Cell 6b, Cell 7)

- [ ] T073 Add try/except around section extraction with per-section fallback to placeholders in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T074 Add SBAR fallback on complete hierarchical generation failure in Cell 7 of `icu_handoff_colab.ipynb`
- [ ] T075 Add warning collection in ReportMetadata for partial data scenarios in Cell 6b of `icu_handoff_colab.ipynb`

### Validation (Cell 6b)

- [ ] T076 Add report_id pattern validation (HIER-YYYYMMDD-XXXXXX) in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T077 Add Level3Item validation (is_abnormal=True requires severity) in Cell 6b of `icu_handoff_colab.ipynb`

### Performance & Timing (Cell 7)

- [ ] T078 Add generation_time_ms tracking to HierarchicalFormatter.build_report() in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T079 Add 90-second timeout warning if hierarchical generation exceeds target in Cell 7 of `icu_handoff_colab.ipynb`

### Documentation (Cell 6b, Cell 7)

- [ ] T080 [P] Add docstrings to HierarchicalFormatter class and methods in Cell 6b of `icu_handoff_colab.ipynb`
- [ ] T081 [P] Add usage examples matching quickstart.md at notebook end in Cell 7 of `icu_handoff_colab.ipynb`

### Final Validation

- [ ] T082 Run full pipeline with mock data in HIERARCHICAL format and verify output matches quickstart.md expected format

**Checkpoint**: ✅ All polish tasks complete

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup (T001-T003) - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational (T004-T019) - MVP
- **User Story 2 (Phase 4)**: Can start after US1 extraction functions exist (T025-T029)
- **User Story 3 (Phase 5)**: Can start after US1 extraction functions exist (T031-T032)
- **User Story 4 (Phase 6)**: Can start after US1 extraction functions exist (T034-T039)
- **Polish (Phase 7)**: Depends on all user stories complete

### User Story Dependencies

- **User Story 1 (P1)**: Foundation only - creates all extraction scaffolding
- **User Story 2 (P2)**: Enhances US1 extraction functions - no blocking dependency
- **User Story 3 (P3)**: Enhances US1 extraction functions - no blocking dependency
- **User Story 4 (P4)**: Enhances US1 extraction functions - no blocking dependency

### Within Each Phase

- Dataclasses before methods that use them (T004-T012 before T013-T019)
- Extraction functions before section builders (T022-T023 before T024)
- Section builders before report assembly (T024, T030, T033, T036, T040 before T041)
- HierarchicalFormatter before Synthesizer/ICUHandoffSystem extensions (T041 before T042-T046)

### Parallel Opportunities

Within Phase 2 (Foundational):
- T004, T005, T006, T007 can run in parallel (independent dataclasses)
- T008, T009, T010, T011, T012 can run in parallel (independent section dataclasses)

Within User Story 1:
- T025, T026, T027, T028, T029 can run in parallel (independent system extraction functions)
- T034, T035 can run in parallel (independent investigation extraction)
- T037, T038, T039 can run in parallel (independent treatment extraction)

Within Polish:
- T070, T071 can run in parallel (independent error handling)
- T080, T081 can run in parallel (independent documentation)

---

## Parallel Example: User Story 1 Extraction Functions

```bash
# Launch all system assessment extractors together:
Task: "Implement extract_neurological() in Cell 6b"
Task: "Implement extract_cardiovascular() in Cell 6b"
Task: "Implement extract_respiratory() in Cell 6b"
Task: "Implement extract_gastrointestinal() in Cell 6b"
Task: "Implement extract_other_systems() in Cell 6b"

# Launch all investigation extractors together:
Task: "Implement extract_labs() in Cell 6b"
Task: "Implement extract_images() in Cell 6b"

# Launch all treatment extractors together:
Task: "Implement extract_medications() in Cell 6b"
Task: "Implement extract_interventions() in Cell 6b"
Task: "Implement extract_lines_tubes_drains() in Cell 6b"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T019)
3. Complete Phase 3: User Story 1 (T020-T046)
4. **STOP and VALIDATE**: Test `system.run(format=OutputFormat.HIERARCHICAL)` with mock data
5. Verify output contains all 5 Level 1 categories

### Incremental Delivery

1. Setup + Foundational → Data models ready
2. Add User Story 1 → Full hierarchical report structure (MVP!)
3. Add User Story 2 → Enhanced system assessments with all Level 3 items
4. Add User Story 3 → Complete Next Steps section
5. Add User Story 4 → Complete Investigation and Treatments sections
6. Polish → Production-ready with error handling

### Single Developer Strategy

1. Execute tasks sequentially by phase
2. Run notebook after each major component (Foundational, US1 complete, etc.)
3. Validate mock data flow at each checkpoint
4. Final end-to-end test with quickstart.md scenarios

---

## Notes

- All code in single Jupyter notebook (`icu_handoff_colab.ipynb`)
- [P] tasks = different extraction functions, no shared state
- [Story] label maps task to specific user story for traceability
- Verify Korean content is generated for all Level3Item content_ko fields
- Ensure backward compatibility: `run()` with no args still returns SBARReport
- Test with MockLLMBackend first before real GPU inference
- Commit notebook after each phase completion
