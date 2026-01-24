# Feature Specification: ICU Nursing Handoff Multi-Agent System

**Feature Branch**: `001-icu-handoff-agents`
**Created**: 2026-01-24
**Status**: Draft
**Input**: User description: "ICU Nursing Handoff Multi-Agent System for Google Colab with role-based agents (Professor, Resident, Nurse) generating Korean SBAR reports"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate Complete SBAR Handoff Report (Priority: P1)

A charge nurse needs to generate a comprehensive patient handoff report at shift change. They upload EMR data files and receive a structured SBAR report synthesized from multiple specialist perspectives (Professor, Resident, Bedside Nurse) in Korean medical terminology.

**Why this priority**: This is the core value proposition - generating actionable handoff reports that reduce communication errors during shift changes, directly impacting patient safety.

**Independent Test**: Can be fully tested by uploading mock EMR data and verifying that a complete Korean SBAR report is generated with all four sections (Situation, Background, Assessment, Recommendation) containing synthesized insights from all three agent perspectives.

**Acceptance Scenarios**:

1. **Given** valid EMR data files (admission, vitals, labs, nursing notes), **When** the user initiates handoff generation, **Then** the system produces a structured SBAR report in Korean within 60 seconds
2. **Given** conflicting information across data sources, **When** the Nurse Agent reports a safety concern (fever/agitation) that the Resident missed, **Then** the Synthesizer prioritizes the safety risk in the final report
3. **Given** completed agent analyses, **When** the final report is generated, **Then** it includes clear attribution of which agent contributed each insight

---

### User Story 2 - View Individual Agent Reasoning (Priority: P2)

A medical professional wants to understand the reasoning behind each specialist's assessment before reviewing the synthesized report. They can view the individual outputs from the Professor, Resident, and Nurse agents separately for debugging and educational purposes.

**Why this priority**: Transparency in AI-generated medical content is essential for trust and validation. Clinicians need to verify reasoning before acting on recommendations.

**Independent Test**: Can be tested by running the pipeline and confirming that each agent's individual output is displayed separately before the synthesized SBAR report.

**Acceptance Scenarios**:

1. **Given** EMR data is processed, **When** agents complete their analysis, **Then** each agent's reasoning is displayed with clear role identification (Professor/Resident/Nurse)
2. **Given** an agent produces its analysis, **When** viewing the output, **Then** the reasoning aligns with the agent's specific domain (e.g., Nurse focuses on vitals/safety, Resident on medications/labs)

---

### User Story 3 - Load and Route EMR Data to Appropriate Agents (Priority: P3)

An ICU data coordinator needs to ensure that each specialist agent receives only the relevant subset of patient data. The system automatically routes admission data to Professor, labs/medications to Resident, and vitals/nursing notes to the Nurse agent.

**Why this priority**: Proper data routing ensures agents receive focused context, improving response quality and reducing noise in their assessments.

**Independent Test**: Can be tested by verifying the Orchestrator produces separate context strings for each agent containing only their designated data types.

**Acceptance Scenarios**:

1. **Given** raw EMR DataFrames (admission, vitals, labs, notes), **When** the Orchestrator processes them, **Then** each agent receives only its designated data subset
2. **Given** vitals data with SBP spikes and fever, **When** routed to the Nurse agent, **Then** that agent's context includes the vital signs but excludes lab results

---

### Edge Cases

- What happens when EMR data files are missing required columns? System MUST display a clear error message identifying the missing fields.
- How does the system handle empty or null values in critical fields (e.g., missing vital signs)? System MUST proceed with available data and note gaps in the report.
- What happens when the LLM backend is unavailable? System MUST gracefully fallback to alternative models or display an informative error.
- How does the system handle conflicting timestamps across data sources? System MUST use the most recent timestamp when conflicts occur.
- What happens when LLM responses exceed expected format? System MUST validate and truncate or retry as needed.

## Requirements *(mandatory)*

### Functional Requirements

**Data Ingestion**
- **FR-001**: System MUST accept EMR data as structured tables containing admission, vitals, labs, and nursing notes
- **FR-002**: System MUST generate mock data for demonstration purposes with realistic ICU scenarios (ICH patient with hypertension, fever, agitation)
- **FR-003**: System MUST validate incoming data for required fields before processing

**Data Orchestration**
- **FR-004**: System MUST route admission and diagnostic data to the Professor agent
- **FR-005**: System MUST route lab results and medication data to the Resident agent
- **FR-006**: System MUST route vital signs, I/O, and nursing notes to the Nurse agent
- **FR-007**: System MUST convert tabular data into formatted context strings for each agent

**Agent Processing**
- **FR-008**: Professor agent MUST provide macro-level assessment including severity, prognosis, surgical recommendations, and treatment direction
- **FR-009**: Resident agent MUST analyze lab results, medication changes, and propose medication adjustments (blood pressure control, infection management)
- **FR-010**: Nurse agent MUST report on vital signs, intake/output, pain levels, and patient safety concerns (fall risk, delirium)
- **FR-011**: All agents MUST produce output in Korean using medical Konglish terminology
- **FR-012**: Each agent MUST use its designated system prompt to maintain role consistency

**Synthesis**
- **FR-013**: Synthesizer MUST collect and integrate outputs from all three agents
- **FR-014**: Synthesizer MUST implement consensus-driven logic that prioritizes patient safety risks
- **FR-015**: Synthesizer MUST produce final output in structured SBAR format (Situation, Background, Assessment, Recommendation)
- **FR-016**: Synthesizer MUST resolve conflicts by prioritizing safety-related observations (fever, agitation, pain)

**LLM Backend**
- **FR-017**: System MUST support loading quantized language models for resource-constrained environments
- **FR-018**: System MUST implement model fallback chain (primary model → medical fallback → general fallback)
- **FR-019**: System MUST handle model loading errors gracefully with informative messages
- **FR-020**: System MUST support standard prompt formatting for the target model family

**Output**
- **FR-021**: System MUST display individual agent outputs for debugging before the final report
- **FR-022**: System MUST generate the final SBAR report in Korean with clear section headers
- **FR-023**: System MUST complete full pipeline execution within performance constraints

### Key Entities

- **EMR Record**: Patient medical data including record type (diagnosis, nursing note, medication order), timestamp, author department, and content
- **Agent Context**: Filtered subset of EMR data formatted as text for a specific agent role
- **Agent Output**: Structured analysis result from a specialist agent including role identifier, reasoning, and key findings
- **SBAR Report**: Final synthesized handoff document with four sections (Situation, Background, Assessment, Recommendation) in Korean
- **Mock Patient**: Demonstration patient with right basal ganglia ICH (30cc), no HTN/DM history, SBP spikes, fever, elevated WBC, suspected UTI, agitation requiring restraints and Precedex

## Assumptions

- The target execution environment is Google Colab with T4 GPU availability
- 4-bit quantization (NF4) is sufficient for acceptable model performance
- Korean medical terminology (Konglish) is preferred for clinical usability
- Users have Hugging Face credentials for gated model access
- Mock data is sufficient for demonstration; real EMR integration is out of scope
- Single patient processing per execution (no batch processing required)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: System generates a complete SBAR report from mock data within 60 seconds on a T4 GPU
- **SC-002**: All three agent outputs are displayed before the synthesized report in 100% of successful runs
- **SC-003**: Final SBAR report contains all four sections (Situation, Background, Assessment, Recommendation) with non-empty content
- **SC-004**: When the Nurse agent identifies a safety concern (fever/agitation), it appears in the Synthesizer's prioritized output in 100% of applicable cases
- **SC-005**: System successfully falls back to alternative models when primary model is unavailable
- **SC-006**: All LLM outputs are in Korean with appropriate medical terminology
- **SC-007**: Data routing correctly separates agent contexts (Nurse receives vitals/notes, Resident receives labs/meds, Professor receives admission/diagnosis)
- **SC-008**: System handles missing or malformed EMR data without crashing, displaying appropriate error messages
