# Tasks: ICU Nursing Handoff Multi-Agent System

**Input**: Design documents from `/specs/001-icu-handoff-agents/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Not explicitly requested in spec. Tasks focus on implementation.

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Project Type**: Single Jupyter notebook (`icu_handoff_colab.ipynb`)
- All code in notebook cells with modular class structure
- Supporting Python modules may be extracted for testing

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and notebook structure

- [x] T001 Create notebook file `icu_handoff_colab.ipynb` with cell structure from plan.md
- [x] T002 Add Cell 1: Imports and configuration (torch, transformers, pandas, bitsandbytes, accelerate)
- [x] T003 [P] Add HuggingFace authentication helper in Cell 1
- [x] T004 [P] Add configuration dataclass with model IDs and fallback chain in Cell 1

**Checkpoint**: ✅ Notebook scaffold ready with all imports and configuration

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Data Models & Enums

- [x] T005 [P] Define RecordType enum (DIAGNOSIS, NURSING_NOTE, MEDICATION, LAB_RESULT, VITAL_SIGNS, IO_RECORD) in Cell 2
- [x] T006 [P] Define AgentRole enum (PROFESSOR, RESIDENT, NURSE) in Cell 2
- [x] T007 [P] Define SafetyFlag enum (FEVER, AGITATION, PAIN, FALL_RISK, VITAL_INSTABILITY, BLEEDING_RISK) in Cell 2
- [x] T008 Define EMRDataSet dataclass with patient_id, admission_df, vitals_df, labs_df, notes_df fields in Cell 2
- [x] T009 Define AgentContext dataclass with agent_role, patient_summary, primary_data, context_data, timestamp in Cell 2
- [x] T010 Define AgentOutput dataclass with agent_role, reasoning, key_findings, safety_flags, recommendations, generation_time_ms in Cell 2
- [x] T011 Define SBARReport dataclass with report_id, patient_id, situation, background, assessment, recommendation, safety_priority, agent_contributions in Cell 2
- [x] T012 Define ValidationResult dataclass with is_valid, missing_columns, warnings in Cell 2

### LLM Engine (Required by all agents)

- [x] T013 Implement LLMEngine class skeleton in Cell 4
- [x] T014 Implement LLMEngine.load_model() with NF4 quantization config (BitsAndBytesConfig) in Cell 4
- [x] T015 Implement model fallback chain logic (snuh/hari-q3-8b → Bio-Medical-Llama-3 → Llama-3-8B-Instruct) in Cell 4
- [x] T016 Implement LLMEngine.generate() with Llama-3 chat template formatting in Cell 4
- [x] T017 Add timeout handling (30s default) and error handling to LLMEngine.generate() in Cell 4
- [x] T018 Implement MockLLMBackend class for testing without GPU in Cell 4

**Checkpoint**: ✅ Foundation ready - LLMEngine functional, all dataclasses defined

---

## Phase 3: User Story 1 - Generate Complete SBAR Handoff Report (Priority: P1) 🎯 MVP

**Goal**: Generate a complete Korean SBAR handoff report from EMR data using three specialized agents

**Independent Test**: Upload mock EMR data → receive complete SBAR report with all four sections in Korean within 60 seconds

### Implementation for User Story 1

#### Data Ingestion Layer (Cell 2)

- [x] T019 [US1] Implement DataIngestionLayer class skeleton in Cell 2
- [x] T020 [US1] Implement generate_mock_data() returning EMRDataSet with ICH patient scenario in Cell 2
- [x] T021 [US1] Generate mock admission_df with "Rt BG ICH (30cc)", "No history of HTN/DM" in Cell 2
- [x] T022 [US1] Generate mock vitals_df with SBP spikes (140-160), fever (38.1°C) time series in Cell 2
- [x] T023 [US1] Generate mock labs_df with WBC 11.12, CRP 1.43, Urine Bacteria 1+ in Cell 2
- [x] T024 [US1] Generate mock notes_df with agitation, restraints, Precedex, Lt Arm Pain entries in Cell 2
- [x] T025 [US1] Implement validate_emr_data() returning ValidationResult in Cell 2

#### Orchestrator (Cell 3)

- [x] T026 [US1] Implement Orchestrator class skeleton in Cell 3
- [x] T027 [US1] Implement build_agent_context() formatting data to Korean-labeled sections in Cell 3
- [x] T028 [US1] Implement route_to_agents() with routing matrix (Professor←admission, Resident←labs, Nurse←vitals/notes) in Cell 3

#### Specialized Agents (Cell 5)

- [x] T029 [P] [US1] Implement professor_agent() with Korean system prompt for macro-level assessment in Cell 5
- [x] T030 [P] [US1] Implement resident_agent() with Korean system prompt for lab/medication analysis in Cell 5
- [x] T031 [P] [US1] Implement nurse_agent() with Korean system prompt for vitals/safety reporting in Cell 5
- [x] T032 [US1] Add AgentOutput parsing from LLM responses with key_findings and safety_flags extraction in Cell 5

#### Synthesizer (Cell 6)

- [x] T033 [US1] Implement Synthesizer class skeleton in Cell 6
- [x] T034 [US1] Implement collect_outputs() aggregating all three AgentOutputs in Cell 6
- [x] T035 [US1] Implement prioritize_safety() with safety-first logic (Nurse flags not in Resident → HIGH priority) in Cell 6
- [x] T036 [US1] Implement generate_sbar() producing SBARReport with all four Korean sections in Cell 6
- [x] T037 [US1] Add conflict resolution logic (safety > clinical > administrative) in Cell 6
- [x] T038 [US1] Add agent_contributions attribution mapping in generate_sbar() in Cell 6

#### Main Execution (Cell 7)

- [x] T039 [US1] Implement ICUHandoffSystem class wrapping full pipeline in Cell 7
- [x] T040 [US1] Implement ICUHandoffSystem.run() orchestrating data→agents→synthesis flow in Cell 7
- [x] T041 [US1] Add SBAR report rendering (Markdown format with Korean headers) in Cell 7
- [x] T042 [US1] Add performance timing (total pipeline < 60s validation) in Cell 7

**Checkpoint**: ✅ User Story 1 complete - can generate full SBAR report from mock data

---

## Phase 4: User Story 2 - View Individual Agent Reasoning (Priority: P2)

**Goal**: Display each agent's individual output before the synthesized report for transparency and debugging

**Independent Test**: Run pipeline → see Professor, Resident, Nurse outputs displayed separately with role labels before final SBAR

### Implementation for User Story 2

- [x] T043 [US2] Add agent_outputs dict to ICUHandoffSystem.run() return value in Cell 7
- [x] T044 [US2] Implement display_agent_outputs() printing each agent's reasoning with Korean role labels in Cell 7
- [x] T045 [US2] Add domain alignment validation (Nurse focuses on V/S, Resident on labs, Professor on prognosis) in Cell 5
- [x] T046 [US2] Format individual outputs with clear visual separation (=== 교수 에이전트 ===) in Cell 7
- [x] T047 [US2] Ensure agent outputs display BEFORE synthesized SBAR in run() output in Cell 7

**Checkpoint**: ✅ User Story 2 complete - individual agent outputs visible with role identification

---

## Phase 5: User Story 3 - Load and Route EMR Data to Appropriate Agents (Priority: P3)

**Goal**: Verify data routing correctly separates context for each agent role

**Independent Test**: Verify Orchestrator outputs show Nurse context has vitals/notes but NOT labs, Resident has labs/meds but NOT nursing notes

### Implementation for User Story 3

- [x] T048 [US3] Add routing validation logs showing which data types each agent receives in Cell 3
- [x] T049 [US3] Implement context_summary() returning data type breakdown per agent in Cell 3
- [x] T050 [US3] Add data isolation verification (confirm labs NOT in Nurse context, vitals NOT in Professor context) in Cell 3
- [x] T051 [US3] Add debug mode flag to print full agent contexts before LLM calls in Cell 7
- [x] T052 [US3] Validate token counts per context (max 4000 tokens per agent) in Cell 3

**Checkpoint**: ✅ User Story 3 complete - data routing verified and debuggable

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

### Error Handling

- [x] T053 [P] Add graceful error handling for missing EMR columns with clear error messages in Cell 2
- [x] T054 [P] Add null/empty value handling (proceed with available data, note gaps) in Cell 2
- [x] T055 Add LLM unavailability fallback to MockLLMBackend with warning message in Cell 4
- [x] T056 Add LLM response format validation and retry logic in Cell 5

### Performance & Validation

- [x] T057 Add GPU memory monitoring (ensure <16GB on T4) in Cell 1
- [x] T058 Add pipeline timing breakdown (load time, agent times, synthesis time) in Cell 7
- [x] T059 Validate SBAR output schema (all four sections non-empty, Korean content) in Cell 6

### Documentation & Usability

- [x] T060 [P] Add inline documentation comments for each class in all cells
- [x] T061 [P] Add usage examples at notebook end (Cell 7) matching quickstart.md
- [x] T062 Run full pipeline with mock data and validate against quickstart.md expected output

**Checkpoint**: ✅ All polish tasks complete

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: ✅ Complete
- **Foundational (Phase 2)**: ✅ Complete
- **User Story 1 (Phase 3)**: ✅ Complete (MVP)
- **User Story 2 (Phase 4)**: ✅ Complete
- **User Story 3 (Phase 5)**: ✅ Complete
- **Polish (Phase 6)**: ✅ Complete

### User Story Dependencies

- **User Story 1 (P1)**: ✅ Implemented - MVP complete
- **User Story 2 (P2)**: ✅ Implemented - Agent transparency added
- **User Story 3 (P3)**: ✅ Implemented - Data routing verified

### Within Each Phase

- Enums before dataclasses (T005-T007 before T008-T012) ✅
- LLMEngine before agents (T013-T018 before T029-T031) ✅
- DataIngestion/Orchestrator before Agents (T019-T028 before T029-T032) ✅
- Agents before Synthesizer (T029-T032 before T033-T038) ✅
- Components before ICUHandoffSystem (T033-T038 before T039-T042) ✅

### Parallel Opportunities

Within Phase 2 (Foundational):
- T005, T006, T007 can run in parallel (independent enums) ✅

Within User Story 1:
- T029, T030, T031 can run in parallel (independent agent implementations) ✅

Within Polish:
- T053, T054 can run in parallel (independent error handling) ✅
- T060, T061 can run in parallel (independent documentation) ✅

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. ✅ Complete Phase 1: Setup (T001-T004)
2. ✅ Complete Phase 2: Foundational (T005-T018)
3. ✅ Complete Phase 3: User Story 1 (T019-T042)
4. ✅ **VALIDATED**: Mock data generates complete SBAR output
5. ✅ Demo-ready MVP with core functionality

### Incremental Delivery

1. ✅ Setup + Foundational → Notebook scaffold with LLMEngine ready
2. ✅ Add User Story 1 → Full SBAR generation working (MVP!)
3. ✅ Add User Story 2 → Agent transparency added
4. ✅ Add User Story 3 → Data routing verified
5. ✅ Polish → Production-quality with error handling

### Single Developer Strategy

1. ✅ Execute tasks sequentially by phase
2. ✅ Run notebook after each major component
3. ✅ Validate mock data flow at each checkpoint
4. ✅ Final end-to-end test with quickstart.md scenarios

---

## Implementation Complete

**Total Tasks**: 62
**Completed**: 62 (100%)

**Notebook**: `icu_handoff_colab.ipynb` ready for Google Colab deployment

---

## Notes

- All code in single Jupyter notebook for Colab compatibility
- [P] tasks = different cells or independent classes, no shared state
- [Story] label maps task to specific user story for traceability
- Verify LLM output is Korean at each agent implementation
- Test with MockLLMBackend first before real GPU inference
- Commit notebook after each phase completion
