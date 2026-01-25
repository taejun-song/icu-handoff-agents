# Feature Specification: Graph-Based Agent Orchestration with Colab File Upload

**Feature Branch**: `003-langgraph-agent-upload`
**Created**: 2026-01-25
**Status**: Draft
**Input**: User description: "two things. 1. use langgraph to make this agent model or if there is a better tool. Please use that. 2. Provide upload input files features in the colab"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Upload EMR Files in Colab (Priority: P1)

A clinician opens the ICU handoff notebook in Google Colab and needs to generate a handoff report from their patient's EMR data. They upload two Excel files (emr_input.xlsx and Flow.xlsx) directly through the notebook interface, and the system automatically transforms and processes them.

**Why this priority**: Without file upload, users cannot provide their own patient data, making the entire system unusable in Colab environments where local file paths don't exist.

**Independent Test**: Can be fully tested by uploading sample Excel files and verifying they are transformed into the expected CSV format in the transformed/ directory.

**Acceptance Scenarios**:

1. **Given** user is running the notebook in Colab, **When** they execute the upload cell, **Then** a file picker dialog appears prompting for emr_input.xlsx
2. **Given** user has uploaded emr_input.xlsx, **When** prompted for the second file, **Then** a file picker dialog appears prompting for Flow.xlsx
3. **Given** both files are uploaded, **When** transformation completes, **Then** the system displays a summary of transformed files (row counts per CSV)
4. **Given** uploaded files have invalid format, **When** transformation fails, **Then** the system displays a clear error message indicating which file and what went wrong

---

### User Story 2 - Run Multi-Agent Analysis Pipeline (Priority: P1)

A clinician wants to generate an ICU handoff report. After uploading their data, they run the analysis pipeline which coordinates three specialized agents (Professor, Resident, Nurse) to analyze different aspects of the patient's EMR data and produce a comprehensive report.

**Why this priority**: The multi-agent analysis is the core functionality that delivers clinical value by synthesizing insights from multiple perspectives.

**Independent Test**: Can be tested by running the pipeline with pre-transformed data and verifying each agent produces relevant findings that are combined into the final report.

**Acceptance Scenarios**:

1. **Given** EMR data is loaded, **When** user runs the pipeline, **Then** all three agents execute in the appropriate sequence
2. **Given** agents are running, **When** each agent completes, **Then** user sees progress indication and the agent's analysis summary
3. **Given** all agents complete, **When** synthesis runs, **Then** a unified report is generated combining all agent insights
4. **Given** one agent encounters an error, **When** error occurs, **Then** system continues with remaining agents and indicates which analysis is incomplete

---

### User Story 3 - View and Export Hierarchical Report (Priority: P2)

A clinician has generated a handoff report and wants to view it in a structured hierarchical format (Event, Assessments by Systems, Next Steps, Investigation, Treatments) and export it for documentation or handoff communication.

**Why this priority**: The hierarchical format provides clinical value through organized information presentation, but the system can function with the existing SBAR format as fallback.

**Independent Test**: Can be tested by generating a report and verifying both Markdown display and JSON export contain all required sections.

**Acceptance Scenarios**:

1. **Given** pipeline has completed, **When** user requests hierarchical format, **Then** report displays with 5 main sections (Event, Assessments, Next Steps, Investigation, Treatments)
2. **Given** report is displayed, **When** user requests JSON export, **Then** a downloadable JSON file is generated with the complete report structure
3. **Given** report is displayed, **When** user requests Markdown export, **Then** formatted text is displayed/downloadable for copy-paste into documentation

---

### User Story 4 - Monitor Pipeline Progress and Performance (Priority: P3)

A clinician running the pipeline wants to understand what the system is doing and how long each step takes, especially when processing large EMR datasets.

**Why this priority**: Visibility into pipeline execution improves user confidence and helps identify bottlenecks, but is not essential for core functionality.

**Independent Test**: Can be tested by running the pipeline and verifying timing information is displayed for each stage.

**Acceptance Scenarios**:

1. **Given** pipeline is running, **When** each stage completes, **Then** elapsed time for that stage is displayed
2. **Given** pipeline completes, **When** final report is shown, **Then** total execution time and breakdown by stage is displayed
3. **Given** pipeline exceeds expected duration, **When** timeout threshold approached, **Then** user sees warning about extended processing time

---

### Edge Cases

- What happens when user uploads a file that is not an Excel file?
- How does system handle when required sheets are missing from emr_input.xlsx?
- What happens when Flow.xlsx has a different date format than expected?
- How does system handle when uploaded files are empty or contain no valid data?
- What happens if user interrupts the upload process after the first file?
- How does system handle when Colab session times out during long-running agent execution?
- What happens when network connectivity is lost during file upload?

## Requirements *(mandatory)*

### Functional Requirements

#### File Upload & Transformation

- **FR-001**: System MUST provide an interactive file upload interface when running in Colab environments
- **FR-002**: System MUST accept emr_input.xlsx files containing sheets: 입원경과, 검체검사, 처방, 간호일지, 간호활동수행기록, 욕창위험도평가
- **FR-003**: System MUST accept Flow.xlsx files containing vital signs and clinical observation data
- **FR-004**: System MUST transform uploaded Excel files into standardized CSV format
- **FR-005**: System MUST validate uploaded files before transformation and report specific errors for invalid files
- **FR-006**: System MUST display transformation progress and summary upon completion

#### Agent Orchestration

- **FR-007**: System MUST coordinate three specialized agents (Professor, Resident, Nurse) for EMR analysis
- **FR-008**: System MUST route appropriate data subsets to each agent based on their specialty
- **FR-009**: System MUST execute agents in a defined sequence with proper data flow between stages
- **FR-010**: System MUST handle individual agent failures gracefully without crashing the entire pipeline
- **FR-011**: System MUST collect and synthesize outputs from all agents into a unified report

#### Report Generation

- **FR-012**: System MUST generate reports in hierarchical format with 5 main sections
- **FR-013**: System MUST provide JSON export of the complete report structure
- **FR-014**: System MUST provide Markdown rendering for human-readable display
- **FR-015**: System MUST indicate which sections have incomplete data due to missing EMR information

#### Progress & Monitoring

- **FR-016**: System MUST display progress as each pipeline stage executes
- **FR-017**: System MUST report timing for each stage and total pipeline execution
- **FR-018**: System MUST warn users if execution time exceeds expected thresholds

### Key Entities

- **EMRDataSet**: Collection of patient medical records organized by type (admission, labs, vitals, nursing notes, orders) with time window metadata
- **AgentContext**: Filtered data subset prepared for a specific agent, including patient summary and relevant records
- **AgentOutput**: Structured response from an agent containing findings, safety flags, recommendations, and confidence score
- **HierarchicalReport**: Final synthesized report organized into Event, Assessments, Next Steps, Investigation, and Treatments sections
- **Pipeline State**: Current execution state tracking which agents have run, their outputs, and any errors encountered

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can upload and transform EMR files in under 30 seconds for typical file sizes (up to 50MB combined)
- **SC-002**: Complete pipeline (upload, transform, agent analysis, report generation) completes in under 90 seconds on standard Colab GPU runtime
- **SC-003**: 95% of valid EMR files are successfully transformed without errors
- **SC-004**: Users can identify pipeline progress and current stage at any point during execution
- **SC-005**: Generated reports contain all 5 hierarchical sections with appropriate content from agent analysis
- **SC-006**: System provides clear, actionable error messages for 100% of validation failures
- **SC-007**: Users can export reports in both JSON and Markdown formats within 2 seconds of generation

## Assumptions

- Users have access to Google Colab with GPU runtime enabled
- EMR data follows the expected Korean hospital EMR format structure
- Users have valid emr_input.xlsx and Flow.xlsx files from their hospital system
- Network connectivity is stable enough to complete file uploads
- Colab session has sufficient runtime to complete the pipeline (minimum 15 minutes)

## Dependencies

- Existing ICU handoff multi-agent system (001-icu-handoff-agents)
- Hierarchical output format implementation (002-hierarchical-output-format)
- Google Colab file upload API (google.colab.files)
- GPU runtime for LLM inference
