# Feature Specification: Hierarchical ICU Handoff Output Format

**Feature Branch**: `002-hierarchical-output-format`
**Created**: 2026-01-24
**Status**: Draft
**Input**: User description: "refer output format.xlsx for the desirable output format"

## Clarifications

### Session 2026-01-24

- Q: Integration strategy with existing 001-icu-handoff-agents system? → A: Extend existing system - add hierarchical format as additional output option alongside SBAR
- Q: Output rendering format for hierarchical reports? → A: Both JSON and Markdown - dual output for machine processing and human reading
- Q: Performance target for hierarchical format generation? → A: Extended (90 seconds) - allows additional processing time for hierarchical extraction

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate Structured Hierarchical Handoff Report (Priority: P1)

An ICU physician or charge nurse needs to receive a comprehensive patient handoff report organized by clinical domains (Event, Systems Assessment, Next Steps, Investigation, Treatments). The report follows a 3-level hierarchy: Level 1 categories, Level 2 subcategories, and Level 3 specific items in Korean.

**Why this priority**: This is the core deliverable - a structured report that aligns with clinical workflow and enables quick scanning of patient status across all domains during shift handoff.

**Independent Test**: Can be fully tested by processing EMR data and verifying the output contains all Level 1 categories (Event, Assessments by Systems, Next steps, Investigation, Treatments) with appropriate Level 2 and Level 3 content in Korean.

**Acceptance Scenarios**:

1. **Given** valid EMR data for an ICU patient, **When** the user generates a handoff report, **Then** the report contains all 5 Level 1 categories with their subcategories populated
2. **Given** EMR data spanning the last 5 days, **When** the Event section is generated, **Then** it includes Major events (critical events summary) and Status changes & Trends (improvement/deterioration/end-of-life care status)
3. **Given** a patient with neurological findings, **When** the Assessments section is generated, **Then** the Neurological subsection includes sedation weaning attempts and delirium/restraint status

---

### User Story 2 - View System-by-System Clinical Assessment (Priority: P2)

A specialist physician wants to quickly review the patient status for their specific domain (Neurological, Cardiovascular, Respiratory, Gastrointestinal, Other systems) without reading the entire report. Each system section contains the relevant clinical parameters in Level 3 detail.

**Why this priority**: Enables efficient multidisciplinary rounds where each specialist can quickly locate and review their domain-specific information.

**Independent Test**: Can be tested by verifying that each system assessment (Neuro, CV, Resp, GI, Other) contains its defined Level 3 items and that the content matches the data source for that domain.

**Acceptance Scenarios**:

1. **Given** vital signs and medication data, **When** the Cardiovascular assessment is generated, **Then** it includes vasopressor use/discontinuation status and EKG rhythm
2. **Given** ventilator data and lab results, **When** the Respiratory assessment is generated, **Then** it includes ventilator mode changes (weaning attempts), sputum character changes, and oxygen requirement trends with lung function indicators (pO2/FiO2 ratio)
3. **Given** nursing notes and skin assessment data, **When** the Other systems assessment is generated, **Then** it includes skin/infection status (pressure ulcer staging), multi-drug resistant organism isolation status, and miscellaneous findings

---

### User Story 3 - Review Action Plans and Pending Items (Priority: P3)

A charge nurse needs to track pending investigations, scheduled procedures, and transfer planning for continuity of care. The Next Steps section organizes immediate vs. long-term action items clearly.

**Why this priority**: Ensures critical pending actions are not missed during handoff, improving patient safety and care coordination.

**Independent Test**: Can be tested by verifying the Next steps section contains both Immediate and Long-term action plans with appropriate content from orders and care plans.

**Acceptance Scenarios**:

1. **Given** pending imaging orders, **When** the Immediate action plans are generated, **Then** they include scheduled imaging (CT/MRI), rehabilitation (PT) status, and consultation response tracking
2. **Given** discharge planning notes, **When** the Long-term action plans are generated, **Then** they include transfer status and pre-transfer requirements (required tests before transfer)

---

### User Story 4 - Track Investigation Results and Treatment Changes (Priority: P4)

A physician needs to quickly review recent abnormal lab values, imaging results, and treatment modifications including medication changes and interventions.

**Why this priority**: Provides essential clinical context for decision-making by highlighting abnormal findings and recent treatment adjustments.

**Independent Test**: Can be tested by verifying Investigation section shows abnormal lab results and imaging interpretations, and Treatments section shows medication changes and intervention status.

**Acceptance Scenarios**:

1. **Given** lab results with abnormal values, **When** the Investigation Labs section is generated, **Then** it highlights abnormal lab values from recent results
2. **Given** radiology reports, **When** the Investigation Images section is generated, **Then** it includes imaging interpretation results
3. **Given** medication orders with dose changes, **When** the Treatments Medications section is generated, **Then** it includes antibiotic dose change history
4. **Given** CRRT or ECMO orders, **When** the Treatments Interventions section is generated, **Then** it includes CRRT/ECMO change/maintenance status
5. **Given** line/tube/drain documentation, **When** the Lines/Tubes/Drains section is generated, **Then** it includes 7-day insertion/removal history and position verification

---

### Edge Cases

- What happens when a Level 2 category has no relevant data? System MUST display the category with "No data available" or equivalent Korean text rather than omitting it.
- How does the system handle patients with less than 5 days of data for the Event section? System MUST use available data and indicate the actual time window covered.
- What happens when critical events occurred but are not in predefined categories? System MUST include an "Other critical events" item to capture unlisted events.
- How does the system handle conflicting information across data sources for the same Level 3 item? System MUST use the most recent data and note when conflicts exist.

## Requirements *(mandatory)*

### Functional Requirements

**Report Structure**

- **FR-001**: System MUST generate reports following a 3-level hierarchy: Level 1 (main categories), Level 2 (subcategories), Level 3 (specific items)
- **FR-002**: System MUST include all 5 Level 1 categories: Event, Assessments by Systems, Next steps, Investigation, Treatments
- **FR-003**: System MUST generate all content in Korean (Konglish acceptable for medical terms)
- **FR-004**: System MUST preserve the hierarchical structure in the output format

**Event Section (Level 1)**

- **FR-005**: System MUST generate "Major events" (Level 2) summarizing critical events from the past 5 days (cardiac arrest, re-intubation, re-operation, bleeding, septic shock, etc.)
- **FR-006**: System MUST generate "Status changes & Trends" (Level 2) indicating patient trajectory (improvement/deterioration/end-of-life care)

**Assessments by Systems Section (Level 1)**

- **FR-007**: System MUST generate Neurological assessment with: sedation weaning attempts, delirium occurrence/restraint application status
- **FR-008**: System MUST generate Cardiovascular assessment with: vasopressor use/discontinuation, EKG rhythm
- **FR-009**: System MUST generate Respiratory assessment with: ventilator mode changes (weaning attempts), sputum character changes, oxygen requirement trends and lung function indicators (pO2/FiO2 ratio)
- **FR-010**: System MUST generate Gastrointestinal assessment with: nutrition status (TPN/NPO/Feeding)
- **FR-011**: System MUST generate Other systems assessment with: skin/infection (pressure ulcer staging), multi-drug resistant organism isolation status, miscellaneous findings

**Next Steps Section (Level 1)**

- **FR-012**: System MUST generate Immediate action plans with: scheduled imaging (CT/MRI), rehabilitation (PT) status, consultation response tracking
- **FR-013**: System MUST generate Long-term action plans with: transfer status, pre-transfer requirements (required tests before transfer)

**Investigation Section (Level 1)**

- **FR-014**: System MUST generate Labs subsection highlighting abnormal values from recent lab results
- **FR-015**: System MUST generate Images subsection with imaging interpretation results

**Treatments Section (Level 1)**

- **FR-016**: System MUST generate Medications subsection with antibiotic dose change history
- **FR-017**: System MUST generate Interventions subsection with CRRT/ECMO change/maintenance status
- **FR-018**: System MUST generate Lines/Tubes/Drains subsection with 7-day insertion/removal history and position verification

**Output Format Selection**

- **FR-019**: System MUST support both SBAR and hierarchical output formats
- **FR-020**: System MUST allow users to select the desired output format before generation

**Output Rendering**

- **FR-021**: System MUST render hierarchical reports in both JSON (machine-readable) and Markdown (human-readable) formats
- **FR-022**: JSON output MUST preserve full hierarchical structure with Level 1/2/3 nesting
- **FR-023**: Markdown output MUST use heading levels to represent hierarchy (H2 for Level 1, H3 for Level 2, bullets for Level 3)

**Data Processing**

- **FR-024**: System MUST extract relevant data for each Level 3 item from appropriate EMR data sources
- **FR-025**: System MUST handle missing data gracefully by indicating unavailability rather than omitting sections
- **FR-026**: System MUST use data from the most recent 5-7 days depending on the section requirements

### Key Entities

- **Handoff Report**: Complete hierarchical document with Level 1/2/3 structure containing all clinical domains in Korean, rendered as both JSON and Markdown
- **Level 1 Category**: Top-level grouping (Event, Assessments by Systems, Next steps, Investigation, Treatments)
- **Level 2 Subcategory**: Domain-specific grouping within Level 1 (e.g., Neurological, Cardiovascular under Assessments)
- **Level 3 Item**: Specific clinical parameter or finding with Korean content (e.g., sedation weaning status, EKG rhythm)
- **Data Window**: Time range for data extraction (5 days for events, 7 days for lines/tubes)

## Assumptions

- EMR data is available in structured format (admission records, vitals, labs, nursing notes, orders)
- This feature extends the existing ICU handoff multi-agent system (001-icu-handoff-agents) by adding hierarchical format as an additional output option alongside the existing SBAR format
- Korean medical terminology follows standard ICU conventions (Konglish acceptable)
- Report consumers are clinicians familiar with ICU terminology and workflow
- Single patient per report generation (no batch processing required)
- Critical events are identifiable from structured data or nursing documentation

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Generated reports contain all 5 Level 1 categories in 100% of successful runs
- **SC-002**: Each Level 2 subcategory is populated with content or explicit "no data" indicator in 100% of reports
- **SC-003**: All Level 3 items contain Korean text appropriate to the clinical domain
- **SC-004**: Reports cover the specified time windows (5 days for events, 7 days for lines/tubes) when data is available
- **SC-005**: Clinicians can locate any specific Level 2 subcategory within 10 seconds of receiving the report
- **SC-006**: Hierarchical report generation completes within 90 seconds on T4 GPU
- **SC-007**: Abnormal lab values in Investigation section match source data with 100% accuracy
- **SC-008**: System handles partial data (missing subsections) without failing, producing complete structure with availability indicators
