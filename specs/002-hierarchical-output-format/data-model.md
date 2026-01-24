# Data Model: Hierarchical ICU Handoff Output Format

**Phase**: 1 - Design
**Date**: 2026-01-24
**Status**: Complete

## Entity Definitions

### OutputFormat (Enum)

Specifies the desired report output format.

| Value | Description |
|-------|-------------|
| `SBAR` | Traditional SBAR format (default, existing) |
| `HIERARCHICAL` | New 3-level hierarchical format |
| `BOTH` | Generate both formats |

### HierarchicalReport

Complete hierarchical handoff document.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| report_id | str | Yes | Unique identifier (format: `HIER-YYYYMMDD-XXXXXX`) |
| patient_id | str | Yes | Patient identifier |
| generated_at | datetime | Yes | Report generation timestamp |
| data_window | DataWindow | Yes | Time ranges used for each section |
| event | EventSection | Yes | Level 1: Event category |
| assessments | AssessmentsSection | Yes | Level 1: Assessments by Systems |
| next_steps | NextStepsSection | Yes | Level 1: Next steps |
| investigation | InvestigationSection | Yes | Level 1: Investigation |
| treatments | TreatmentsSection | Yes | Level 1: Treatments |
| metadata | ReportMetadata | Yes | Generation metadata |

### DataWindow

Time ranges for data extraction per section type.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| events_start | datetime | Yes | Start of event window (typically -5 days) |
| events_end | datetime | Yes | End of event window (now) |
| assessments_start | datetime | Yes | Start of assessment window (-24h) |
| lines_start | datetime | Yes | Start of lines/tubes window (-7 days) |

### ReportMetadata

Generation metadata for traceability.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| format_version | str | Yes | Schema version (e.g., "1.0.0") |
| source_agents | List[AgentRole] | Yes | Agents that contributed |
| generation_time_ms | int | Yes | Total generation time |
| warnings | List[str] | No | Any data quality warnings |

---

## Level 1 Section Entities

### EventSection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| major_events | Level2Content | Yes | Critical events summary |
| status_changes | Level2Content | Yes | Patient trajectory trends |

### AssessmentsSection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| neurological | Level2Content | Yes | Neuro assessment |
| cardiovascular | Level2Content | Yes | CV assessment |
| respiratory | Level2Content | Yes | Resp assessment |
| gastrointestinal | Level2Content | Yes | GI assessment |
| other_systems | Level2Content | Yes | Other systems |

### NextStepsSection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| immediate_plans | Level2Content | Yes | 24-48h action items |
| long_term_plans | Level2Content | Yes | Disposition/transfer plans |

### InvestigationSection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| labs | Level2Content | Yes | Abnormal lab findings |
| images | Level2Content | Yes | Imaging interpretations |

### TreatmentsSection

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| medications | Level2Content | Yes | Medication changes |
| interventions | Level2Content | Yes | CRRT/ECMO status |
| lines_tubes_drains | Level2Content | Yes | Line tracking |

---

## Level 2/3 Content Entities

### Level2Content

Container for Level 2 subcategory with Level 3 items.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| title_ko | str | Yes | Korean title (e.g., "신경계") |
| title_en | str | Yes | English title (e.g., "Neurological") |
| items | List[Level3Item] | Yes | Level 3 content items |
| has_data | bool | Yes | Whether meaningful data exists |
| source_agent | AgentRole | No | Primary contributing agent |

### Level3Item

Individual finding or data point.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| label_ko | str | Yes | Korean label (e.g., "진정제 중단 시도 여부") |
| content_ko | str | Yes | Korean content value |
| data_source | str | No | Origin of data (agent/EMR) |
| timestamp | datetime | No | When this data was recorded |
| is_abnormal | bool | No | Flag for abnormal findings |
| severity | str | No | LOW/MEDIUM/HIGH for flagged items |

---

## Validation Rules

### HierarchicalReport Validation

1. All Level 1 sections MUST be present (never null)
2. All Level 2 subsections MUST be present within each Level 1
3. `has_data=False` sections MUST have at least one Level3Item with placeholder content
4. `report_id` MUST match pattern `^HIER-[0-9]{8}-[A-Z0-9]{6}$`
5. `generated_at` MUST be within 5 minutes of current time (freshness check)

### Level3Item Validation

1. `content_ko` MUST be non-empty string
2. `content_ko` MUST contain Korean characters (except for numeric values)
3. `is_abnormal=True` items MUST have `severity` set
4. `timestamp` MUST not be in the future

---

## State Transitions

### Report Generation State

```text
INIT → AGENTS_COMPLETE → EXTRACTING → RENDERING → COMPLETE
  │          │               │            │
  └──────────┴───────────────┴────────────┴──→ ERROR (at any stage)
```

| State | Entry Condition | Exit Condition |
|-------|-----------------|----------------|
| INIT | Format selected as HIERARCHICAL | Agent outputs available |
| AGENTS_COMPLETE | All 3 agents returned | Extraction started |
| EXTRACTING | Begin section extraction | All sections populated |
| RENDERING | Extraction complete | JSON + MD generated |
| COMPLETE | Both renders successful | Terminal state |
| ERROR | Any exception | Terminal state with fallback |

---

## Relationships

```text
ICUHandoffSystem
       │
       ├─── format: OutputFormat
       │
       └─── run()
             │
             ├─── OutputFormat.SBAR ────→ SBARReport (existing)
             │
             └─── OutputFormat.HIERARCHICAL
                         │
                         ▼
                  HierarchicalReport
                         │
                  ┌──────┴──────┐
                  │             │
                  ▼             ▼
              JSON output   Markdown output
```

---

## Data Volume Constraints

| Entity | Max Count | Size Limit |
|--------|-----------|------------|
| Level3Items per Level2 | 20 | - |
| Total Level3Items per report | 100 | - |
| content_ko per item | - | 500 characters |
| warnings in metadata | 10 | - |
| JSON output size | - | 50KB |
| Markdown output size | - | 30KB |

---

## Example Instantiation

```python
HierarchicalReport(
    report_id="HIER-20260124-ABC123",
    patient_id="MOCK-001",
    generated_at=datetime.now(),
    data_window=DataWindow(
        events_start=datetime.now() - timedelta(days=5),
        events_end=datetime.now(),
        assessments_start=datetime.now() - timedelta(hours=24),
        lines_start=datetime.now() - timedelta(days=7)
    ),
    event=EventSection(
        major_events=Level2Content(
            title_ko="주요 이벤트",
            title_en="Major events",
            items=[
                Level3Item(
                    label_ko="최근 5일간 critical event",
                    content_ko="특이 이벤트 없음",
                    has_data=False
                )
            ],
            has_data=False,
            source_agent=None
        ),
        status_changes=Level2Content(...)
    ),
    assessments=AssessmentsSection(...),
    next_steps=NextStepsSection(...),
    investigation=InvestigationSection(...),
    treatments=TreatmentsSection(...),
    metadata=ReportMetadata(
        format_version="1.0.0",
        source_agents=[AgentRole.PROFESSOR, AgentRole.RESIDENT, AgentRole.NURSE],
        generation_time_ms=85000,
        warnings=[]
    )
)
```
