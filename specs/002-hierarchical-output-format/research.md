# Research: Hierarchical ICU Handoff Output Format

**Phase**: 0 - Research & Technology Decisions
**Date**: 2026-01-24
**Status**: Complete

## Hierarchical Structure Design

### Decision: 3-level hierarchy matching output format.xlsx

### Structure
```text
Level 1 (Categories)
├── Event
├── Assessments by Systems
├── Next steps
├── Investigation
└── Treatments

Level 2 (Subcategories)
├── Event
│   ├── Major events
│   └── Status changes & Trends
├── Assessments by Systems
│   ├── Neurological
│   ├── Cardiovascular
│   ├── Respiratory
│   ├── Gastrointestinal
│   └── Other systems
├── Next steps
│   ├── Immediate action plans
│   └── Long-term action plans
├── Investigation
│   ├── Labs
│   └── Images
└── Treatments
    ├── Medications
    ├── Interventions
    └── Lines/Tubes/Drains

Level 3 (Specific items - Korean content)
```

### Rationale
- Matches clinical workflow for ICU rounds
- Enables quick navigation to specific clinical domains
- Aligns with standard ICU documentation practices
- 3-level depth sufficient for all required content without over-nesting

## Agent Output Mapping Strategy

### Decision: Map existing agent outputs to hierarchical sections

### Mapping Matrix

| Hierarchical Section | Primary Agent | Secondary Agent | Data Source |
|---------------------|---------------|-----------------|-------------|
| Event > Major events | Synthesizer | All agents | Critical event flags, nursing notes |
| Event > Status changes | Professor | Synthesizer | Prognosis, trend analysis |
| Assessments > Neurological | Professor, Nurse | - | Sedation, delirium notes |
| Assessments > Cardiovascular | Resident | Nurse | Vasopressors, vitals |
| Assessments > Respiratory | Resident | Nurse | Ventilator data, labs (ABG) |
| Assessments > Gastrointestinal | Nurse | Resident | Nutrition orders, I/O |
| Assessments > Other systems | Nurse | - | Skin, infection, misc |
| Next steps > Immediate | All agents | - | Pending orders, consults |
| Next steps > Long-term | Professor | - | Transfer plans, disposition |
| Investigation > Labs | Resident | - | labs_df with reference ranges |
| Investigation > Images | Professor | - | Radiology reports |
| Treatments > Medications | Resident | - | Medication changes, antibiotics |
| Treatments > Interventions | Resident | - | CRRT, ECMO status |
| Treatments > Lines/Tubes/Drains | Nurse | - | Line tracking, positions |

### Rationale
- Reuses existing agent expertise without additional LLM calls
- Each section maps to at least one agent's domain
- Synthesizer aggregates cross-cutting concerns (events, trends)
- Maintains consistency with existing agent routing from 001

## Data Extraction Approach

### Decision: Extract from agent outputs + direct EMR data access

### Two-Phase Extraction
1. **Agent-derived content**: Parse existing AgentOutput structures for reasoning, findings, recommendations
2. **EMR-direct content**: Query DataFrames directly for structured data (abnormal labs, line dates, vitals trends)

### Rationale
- Agent outputs provide clinical interpretation (Korean, contextual)
- Direct EMR access ensures accuracy for factual items (lab values, timestamps)
- Reduces hallucination risk for objective measurements
- Faster than additional LLM calls for structured data

## Time Window Strategy

### Decision: Section-specific data windows

| Section | Time Window | Rationale |
|---------|-------------|-----------|
| Major events | 5 days | Captures recent critical events |
| Status changes | 5 days | Trend requires multi-day view |
| All Assessments | Current + 24h | Focus on recent status |
| Immediate action plans | Next 24-48h | Actionable timeframe |
| Long-term plans | Open-ended | Disposition not time-bound |
| Labs | Most recent + 48h trends | Key for comparison |
| Images | Most recent | Interpretation of latest |
| Medications | 7 days | Capture dose changes |
| Lines/Tubes/Drains | 7 days | Full insertion/removal history |

### Rationale
- Aligns with spec requirements (FR-005: 5 days, FR-018: 7 days)
- Matches clinical handoff needs (shift-relevant vs. historical)
- Prevents information overload in time-sensitive sections

## Output Rendering Strategy

### Decision: Dual rendering (JSON + Markdown) from single data model

### Architecture
```text
AgentOutputs + EMRDataSet
        │
        ▼
┌───────────────────────┐
│  HierarchicalReport   │  (Internal data model)
│  - level1_categories  │
│  - patient_info       │
│  - metadata           │
└───────────────────────┘
        │
        ├────────────────┐
        ▼                ▼
┌──────────────┐  ┌──────────────┐
│ JSON Renderer │  │ MD Renderer  │
│ (structured)  │  │ (readable)   │
└──────────────┘  └──────────────┘
        │                │
        ▼                ▼
    .json output     .md output
```

### JSON Schema Design
- English keys (snake_case) per constitution
- Korean values for all clinical content
- Nested structure preserving Level 1/2/3 hierarchy
- Metadata section with report_id, patient_id, generated_at

### Markdown Design
- H2 (`##`) for Level 1 categories
- H3 (`###`) for Level 2 subcategories
- Bullet lists for Level 3 items
- Korean section headers with English annotations
- Visual separators between major sections

### Rationale
- Single source of truth (HierarchicalReport model)
- JSON enables machine processing, downstream integration
- Markdown enables human reading in Colab output cells
- Consistent with existing SBAR dual-output pattern

## Format Selection Interface

### Decision: Enum-based selection at execution time

### Interface
```python
class OutputFormat(Enum):
    SBAR = "sbar"
    HIERARCHICAL = "hierarchical"
    BOTH = "both"

def run(format: OutputFormat = OutputFormat.SBAR) -> Union[SBARReport, HierarchicalReport, Tuple]:
    ...
```

### Rationale
- Backward compatible (SBAR is default)
- Clear enum prevents string typos
- "BOTH" option enables comparison during transition
- Minimal API change to existing system

## Performance Optimization

### Decision: Parallel processing for independent sections

### Approach
- Sections without cross-dependencies can be built concurrently
- Use existing agent outputs (no additional LLM calls for hierarchical format)
- JSON/Markdown rendering is CPU-bound, fast (<1s)

### Expected Timeline (90s budget)
| Phase | Duration | Notes |
|-------|----------|-------|
| Data loading | 5s | Existing EMR load |
| Agent processing | 60s | Existing pipeline (unchanged) |
| Hierarchical extraction | 15s | Parse agent outputs + EMR queries |
| Dual rendering | 5s | JSON + Markdown generation |
| Format selection overhead | <1s | Enum check |
| **Total** | **86s** | Within 90s target |

### Rationale
- No additional LLM calls keeps performance predictable
- Hierarchical extraction is deterministic string/DataFrame operations
- 30s buffer from SBAR's 60s target provides headroom

## Missing Data Handling

### Decision: Explicit "데이터 없음" (No data) indicators

### Strategy
- Never omit sections; always show complete hierarchy
- Use Korean placeholder: "해당 기간 데이터 없음" (No data for this period)
- Include reason when known: "Lab 검사 미시행" (Lab test not performed)
- Timestamp the data window: "최근 5일간 주요 이벤트 없음" (No major events in past 5 days)

### Rationale
- Clinicians need to know what's missing vs. what was searched
- Distinguishes "no events" from "data not available"
- Aligns with spec edge case handling requirements

## Error Handling Extensions

### Decision: Graceful degradation per section

### Strategy
| Error Type | Response |
|------------|----------|
| Section extraction fails | Log error, show placeholder, continue to next section |
| Agent output malformed | Fall back to EMR-direct data for that section |
| Time window query fails | Use available data, note in metadata |
| Rendering fails | Return JSON-only or MD-only with warning |
| Complete failure | Fall back to SBAR format with error message |

### Rationale
- Partial reports better than no reports in clinical context
- Each section independent; one failure shouldn't cascade
- SBAR fallback ensures some output always available

## No New Dependencies

### Decision: Use existing libraries only

### Justification
- pandas: Already used for DataFrames (adequate for hierarchical queries)
- dataclasses: Python stdlib (adequate for HierarchicalReport model)
- json: Python stdlib (adequate for JSON rendering)
- No template engine needed (simple f-string Markdown generation)

### Rationale
- Minimizes Colab installation complexity
- Reduces dependency conflicts
- Constitution principle: "Prefer standard library solutions"
