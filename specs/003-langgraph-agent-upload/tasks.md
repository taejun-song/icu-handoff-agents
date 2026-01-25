# Tasks: Graph-Based Agent Orchestration with Colab File Upload

**Input**: Design documents from `/specs/003-langgraph-agent-upload/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Target file**: `icu_handoff_colab.ipynb` (single Jupyter notebook)
- **Specs**: `specs/003-langgraph-agent-upload/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add LangGraph dependencies and imports to the notebook

- [x] T001 Add langgraph to pyproject.toml dependencies
- [x] T002 Update Cell 1 (Imports) in icu_handoff_colab.ipynb to add langgraph imports: `from langgraph.graph import StateGraph, END`
- [x] T003 [P] Add typing imports for PipelineState: `TypedDict, Annotated, Literal` from typing, `add` from operator

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core state and infrastructure that MUST be complete before ANY user story

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Create PipelineState TypedDict in Cell 9 (LangGraph Pipeline) per contracts/graph-state.md
- [x] T005 [P] Create UploadResult dataclass in Cell 2 per data-model.md
- [x] T006 [P] Create NodeResult dataclass in Cell 9 per data-model.md
- [x] T007 Implement `state_to_json()` serialization helper in Cell 9 per contracts/graph-state.md
- [x] T008 Implement conditional edge functions in Cell 9: `should_continue_after_load()`, `has_any_agent_output()` per contracts/graph-state.md

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Upload EMR Files in Colab (Priority: P1) MVP

**Goal**: Enable clinicians to upload emr_input.xlsx and Flow.xlsx via Colab interface

**Independent Test**: Upload sample Excel files and verify transformation to CSV in transformed/ directory

### Implementation for User Story 1

- [x] T009 [US1] Import google.colab.files module in Cell 2 with try/except for non-Colab environments
- [x] T010 [US1] Implement `validate_emr_excel(filepath: str) -> tuple[bool, list[str]]` in Cell 2 to check required sheets: 입원경과, 검체검사, 처방, 간호일지, 간호활동수행기록, 욕창위험도평가
- [x] T011 [US1] Implement `validate_flow_excel(filepath: str) -> tuple[bool, list[str]]` in Cell 2 to check Flow.xlsx structure
- [x] T012 [US1] Implement `upload_file(prompt: str) -> Optional[str]` in Cell 2 using google.colab.files.upload()
- [x] T013 [US1] Implement `transform_emr_to_csv(emr_path: str, output_dir: str) -> dict[str, int]` in Cell 2 to convert Excel sheets to CSVs
- [x] T014 [US1] Implement `transform_flow_to_csv(flow_path: str, output_dir: str) -> dict[str, int]` in Cell 2
- [x] T015 [US1] Implement main `upload_and_transform() -> UploadResult` function in Cell 2 that:
  - Prompts for emr_input.xlsx upload
  - Validates emr_input.xlsx
  - Prompts for Flow.xlsx upload
  - Validates Flow.xlsx
  - Transforms both files
  - Displays summary with row counts
  - Returns UploadResult with success/error status
- [x] T016 [US1] Add clear error messages for: invalid file type, missing sheets, empty data, interrupted upload
- [x] T017 [US1] Add progress display during transformation using print statements

**Checkpoint**: User Story 1 complete - users can upload and transform EMR files

---

## Phase 4: User Story 2 - Run Multi-Agent Analysis Pipeline (Priority: P1)

**Goal**: Coordinate Professor, Resident, Nurse agents via LangGraph for EMR analysis

**Independent Test**: Run pipeline with pre-transformed data and verify all three agents produce findings

### Implementation for User Story 2

- [x] T018 [US2] Implement `load_data_node(state: PipelineState) -> dict` in Cell 9 per contracts/node-interfaces.md
- [x] T019 [US2] Implement `run_professor_node(state: PipelineState) -> dict` in Cell 9 that:
  - Extracts clinical diagnosis data from emr_data
  - Calls SpecializedAgents.run_agent(AgentRole.PROFESSOR, context)
  - Records timing in state
  - Handles errors gracefully (continues pipeline)
- [x] T020 [US2] Implement `run_resident_node(state: PipelineState) -> dict` in Cell 9 that:
  - Extracts lab results and medication data from emr_data
  - Calls SpecializedAgents.run_agent(AgentRole.RESIDENT, context)
  - Records timing in state
  - Handles errors gracefully
- [x] T021 [US2] Implement `run_nurse_node(state: PipelineState) -> dict` in Cell 9 that:
  - Extracts nursing notes and vital signs from emr_data
  - Calls SpecializedAgents.run_agent(AgentRole.NURSE, context)
  - Records timing in state
  - Handles errors gracefully
- [x] T022 [US2] Implement `synthesize_node(state: PipelineState) -> dict` in Cell 9 that:
  - Checks output_format ("sbar", "hier", "both")
  - Calls Synthesizer.collect_outputs() with available agent outputs
  - Generates appropriate report(s)
  - Handles partial data (missing agent outputs)
- [x] T023 [US2] Implement `handle_error_node(state: PipelineState) -> dict` in Cell 9 as terminal error handler
- [x] T024 [US2] Implement `build_pipeline() -> StateGraph` in Cell 9 per contracts/node-interfaces.md that:
  - Creates StateGraph(PipelineState)
  - Adds all nodes (load_data, professor, resident, nurse, synthesize, error)
  - Sets entry point to load_data
  - Adds conditional edges for error handling
  - Adds sequential edges: professor -> resident -> nurse
  - Adds conditional edge from nurse to synthesize or error
  - Returns compiled graph
- [x] T025 [US2] Implement `run_pipeline(patient_id: str, data_dir: str, output_format: str) -> PipelineState` in Cell 9 per contracts/node-interfaces.md
- [x] T026 [US2] Refactor ICUHandoffSystem.run() in Cell 10 to use run_pipeline() instead of sequential agent calls
- [x] T027 [US2] Add error recovery: if one agent fails, continue with remaining agents and indicate incomplete analysis in output

**Checkpoint**: User Story 2 complete - multi-agent pipeline executes via LangGraph

---

## Phase 5: User Story 3 - View and Export Hierarchical Report (Priority: P2)

**Goal**: Display and export reports in hierarchical format with 5 sections

**Independent Test**: Generate report and verify Markdown/JSON exports contain all sections

### Implementation for User Story 3

- [x] T028 [US3] Update ICUHandoffSystem.run() return value to include hierarchical_report when format is "hier" or "both"
- [x] T029 [US3] Implement `HierarchicalReport.to_markdown() -> str` in Cell 7 if not already present
- [x] T030 [US3] Implement `HierarchicalReport.to_json() -> str` in Cell 7 if not already present
- [x] T031 [US3] Add `download_report_json(report: HierarchicalReport, filename: str)` in Cell 11 using google.colab.files.download()
- [x] T032 [US3] Add `download_report_markdown(report: HierarchicalReport, filename: str)` in Cell 11
- [x] T033 [US3] Update Cell 11 (Example Usage) to demonstrate hierarchical report display and export options

**Checkpoint**: User Story 3 complete - reports can be viewed and exported

---

## Phase 6: User Story 4 - Monitor Pipeline Progress and Performance (Priority: P3)

**Goal**: Display execution progress and timing for each pipeline stage

**Independent Test**: Run pipeline and verify timing information displayed for each stage

### Implementation for User Story 4

- [x] T034 [US4] Add print-based progress indicator in each node function: "Running 교수 에이전트..."
- [x] T035 [US4] Add timing display after each node completes: "[Stage: professor] 12.3s"
- [x] T036 [US4] Implement `display_timing_summary(state: PipelineState)` in Cell 9 to show:
  - Total execution time
  - Breakdown by stage (load, professor, resident, nurse, synthesize)
  - Warnings if any stage exceeded expected duration
- [x] T037 [US4] Add timeout warning if pipeline approaches 90s threshold
- [x] T038 [US4] Update run_pipeline() to call display_timing_summary() on completion

**Checkpoint**: User Story 4 complete - users see progress and timing

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T039 [P] Add docstrings to all new functions per constitution code quality requirements
- [x] T040 [P] Add type hints to all new functions per constitution requirements
- [ ] T041 Validate quickstart.md instructions work end-to-end (requires Colab GPU)
- [x] T042 Update Cell 12 (Debug Mode) to use state_to_json() for debugging
- [ ] T043 Test error scenarios: missing files, invalid format, agent timeout (requires Colab GPU)
- [ ] T044 Verify GPU memory usage stays under 16GB during pipeline execution (requires Colab GPU)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - US1 and US2 are both P1 priority and can proceed in parallel after Foundational
  - US3 depends on US2 (needs pipeline to generate reports)
  - US4 depends on US2 (needs pipeline for timing)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 3 (P2)**: Depends on US2 (needs synthesize_node and reports)
- **User Story 4 (P3)**: Depends on US2 (needs pipeline nodes for timing)

### Parallel Opportunities

- T002 and T003 can run in parallel (different imports)
- T005 and T006 can run in parallel (different dataclasses)
- T009-T017 (US1) can run in parallel with T018-T027 (US2) since they target different cells
- All Phase 7 tasks marked [P] can run in parallel

---

## Implementation Strategy

### MVP First (User Stories 1 + 2)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1 (Upload)
4. Complete Phase 4: User Story 2 (Pipeline)
5. **STOP and VALIDATE**: Test upload → transform → run pipeline → get report
6. Demo/review before proceeding to US3/US4

### Incremental Delivery

1. Setup + Foundational → Infrastructure ready
2. Add US1 + US2 → Core MVP functional → Demo
3. Add US3 → Export capabilities → Demo
4. Add US4 → Monitoring polish → Demo
5. Phase 7 → Production ready

---

## Notes

- All code goes into a single notebook: `icu_handoff_colab.ipynb`
- Cell numbers refer to plan.md project structure
- Existing code in cells 3-8 should NOT be modified unless specified
- Korean agent names preserved: 교수, 전공의, 담당 간호사
- Timing budget: total pipeline ≤90s, upload/transform ≤30s
