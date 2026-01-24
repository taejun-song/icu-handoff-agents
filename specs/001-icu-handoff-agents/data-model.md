# Data Model: ICU Nursing Handoff Multi-Agent System

**Phase**: 1 - Design
**Date**: 2026-01-24
**Status**: Complete

## Entity Definitions

### EMRRecord

Represents a single record from the Electronic Medical Record system.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| record_id | str | Yes | Unique identifier for the record |
| record_type | RecordType | Yes | Category of medical record |
| record_datetime | datetime | Yes | When the record was created |
| author_dept | str | Yes | Department of the author |
| consult_dept | str | No | Consultation department (if applicable) |
| section | str | No | Subsection within record type |
| content | str | Yes | The actual medical content |

**RecordType Enum**:
- `DIAGNOSIS` - 진단
- `NURSING_NOTE` - 간호기록
- `MEDICATION` - 약물처방
- `LAB_RESULT` - 검사결과
- `VITAL_SIGNS` - 활력징후
- `IO_RECORD` - 섭취배설

### EMRDataSet

Collection of EMR records organized by type for a single patient.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| patient_id | str | Yes | Patient identifier |
| admission_df | DataFrame | Yes | Admission and diagnosis records |
| vitals_df | DataFrame | Yes | Time-series vital signs |
| labs_df | DataFrame | Yes | Laboratory results |
| notes_df | DataFrame | Yes | Nursing notes and observations |
| window_start | datetime | Yes | Start of data window |
| window_end | datetime | Yes | End of data window |

**Validation Rules**:
- All DataFrames must have `record_datetime` column
- `admission_df` requires `diagnosis`, `history` columns
- `vitals_df` requires `sbp`, `dbp`, `hr`, `temp`, `spo2` columns
- `labs_df` requires `test_name`, `value`, `unit`, `reference_range` columns
- `notes_df` requires `note_type`, `content` columns

### AgentContext

Filtered and formatted data subset for a specific agent.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| agent_role | AgentRole | Yes | Which agent receives this context |
| patient_summary | str | Yes | Brief patient identification |
| primary_data | str | Yes | Main data for agent's focus |
| context_data | str | No | Supporting background data |
| timestamp | datetime | Yes | When context was generated |

**AgentRole Enum**:
- `PROFESSOR` - 교수 에이전트
- `RESIDENT` - 전공의 에이전트
- `NURSE` - 담당 간호사 에이전트

### AgentOutput

Structured response from a specialized agent.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| agent_role | AgentRole | Yes | Which agent produced this |
| reasoning | str | Yes | Full reasoning in Korean |
| key_findings | List[str] | Yes | Bullet-point findings |
| safety_flags | List[SafetyFlag] | No | Identified safety concerns |
| recommendations | List[str] | No | Suggested actions |
| confidence | float | No | Agent's self-assessed confidence (0-1) |
| generation_time_ms | int | Yes | Time to generate response |

**SafetyFlag Enum**:
- `FEVER` - 발열
- `AGITATION` - 초조/섬망
- `PAIN` - 통증
- `FALL_RISK` - 낙상위험
- `VITAL_INSTABILITY` - 활력징후불안정
- `BLEEDING_RISK` - 출혈위험

### SBARReport

Final synthesized handoff document.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| report_id | str | Yes | Unique report identifier |
| patient_id | str | Yes | Patient being reported |
| generated_at | datetime | Yes | Report generation timestamp |
| situation | str | Yes | Current patient situation (Korean) |
| background | str | Yes | Relevant history (Korean) |
| assessment | str | Yes | Clinical assessment (Korean) |
| recommendation | str | Yes | Recommended actions (Korean) |
| safety_priority | List[SafetyFlag] | Yes | Prioritized safety concerns |
| agent_contributions | Dict[AgentRole, List[str]] | Yes | Attribution per agent |
| synthesis_notes | str | No | Conflict resolution notes |

**Validation Rules**:
- All SBAR sections must be non-empty
- safety_priority derived from all agent outputs
- agent_contributions maps each finding to its source

### MockPatient

Demonstration patient data for testing.

| Field | Type | Value | Description |
|-------|------|-------|-------------|
| patient_id | str | "MOCK-001" | Test patient ID |
| diagnosis | str | "Rt BG ICH (30cc)" | Right basal ganglia hemorrhage |
| history | str | "No history of HTN/DM" | Past medical history |
| admission_date | datetime | Today - 3 days | Admission timestamp |

**Mock Clinical Events**:
| Event | Data Location | Values |
|-------|--------------|--------|
| SBP Spikes | vitals_df | 140-160 mmHg |
| Fever | vitals_df | 38.1°C |
| Elevated WBC | labs_df | 11.12 (High) |
| CRP Elevated | labs_df | 1.43 |
| UTI Suspected | labs_df | Urine Bacteria 1+ |
| Agitation | notes_df | "Agitation noted, restraints applied" |
| Sedation | notes_df | "Precedex started" |
| Pain | notes_df | "Lt Arm Pain reported" |

## State Transitions

### Pipeline State

```text
INITIAL → DATA_LOADED → AGENTS_RUNNING → SYNTHESIS → COMPLETE
    │          │              │             │
    └──────────┴──────────────┴─────────────┴──→ ERROR (at any stage)
```

| State | Entry Condition | Exit Condition |
|-------|-----------------|----------------|
| INITIAL | Pipeline instantiated | EMR data loaded successfully |
| DATA_LOADED | All DataFrames validated | All agent contexts built |
| AGENTS_RUNNING | Contexts dispatched | All agents returned outputs |
| SYNTHESIS | All outputs collected | SBAR report generated |
| COMPLETE | Report validated | Terminal state |
| ERROR | Any exception | Terminal state (with error details) |

### Agent Execution State

```text
PENDING → CONTEXT_RECEIVED → GENERATING → COMPLETED
                                 │
                                 └──→ FAILED (retry up to 2x)
```

## Relationships

```text
EMRDataSet (1) ──contains──> (N) EMRRecord
     │
     │ generates
     ▼
AgentContext (3) ──one per role──> AgentRole
     │
     │ produces
     ▼
AgentOutput (3) ──collected by──> Synthesizer
     │
     │ generates
     ▼
SBARReport (1)
```

## Data Volume Constraints

| Entity | Max Count | Size Limit |
|--------|-----------|------------|
| EMRRecord per dataset | 1,000 | - |
| vitals_df rows | 500 | 5 days of hourly readings |
| labs_df rows | 100 | - |
| notes_df rows | 200 | - |
| AgentContext.primary_data | - | 4,000 tokens |
| AgentOutput.reasoning | - | 1,000 tokens |
| SBARReport (total) | - | 2,000 tokens |
