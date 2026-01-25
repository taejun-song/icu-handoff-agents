# Data Model: Graph-Based Agent Orchestration

**Feature**: 003-langgraph-agent-upload
**Date**: 2026-01-25

## Overview

This document defines the data structures for the LangGraph-based pipeline, including the graph state, node inputs/outputs, and their relationships to existing entities.

## Core Entities

### PipelineState (NEW)

The central state object passed through all graph nodes.

```python
from typing import TypedDict, Optional, List, Annotated
from operator import add

class PipelineState(TypedDict):
    """State maintained throughout graph execution."""

    # Input data
    patient_id: str
    data_dir: str
    output_format: str  # "sbar", "hier", "both"

    # Loaded data
    emr_data: Optional[EMRDataSet]

    # Agent outputs (populated as agents complete)
    professor_output: Optional[AgentOutput]
    resident_output: Optional[AgentOutput]
    nurse_output: Optional[AgentOutput]

    # Synthesized results
    sbar_report: Optional[SBARReport]
    hierarchical_report: Optional[HierarchicalReport]

    # Execution tracking
    errors: Annotated[List[str], add]  # Accumulates errors across nodes
    current_stage: str
    timing: dict  # Stage timing data

    # Control flags
    should_continue: bool  # False if critical error occurs
```

**Field Descriptions**:

| Field | Type | Description | Set By Node |
|-------|------|-------------|-------------|
| `patient_id` | str | Patient identifier | Initial config |
| `data_dir` | str | Path to transformed CSVs | Initial config |
| `output_format` | str | Requested output format | Initial config |
| `emr_data` | EMRDataSet | Loaded patient records | `load_data` |
| `professor_output` | AgentOutput | Professor analysis | `professor` |
| `resident_output` | AgentOutput | Resident analysis | `resident` |
| `nurse_output` | AgentOutput | Nurse analysis | `nurse` |
| `sbar_report` | SBARReport | SBAR format output | `synthesize` |
| `hierarchical_report` | HierarchicalReport | Hierarchical format output | `synthesize` |
| `errors` | List[str] | Accumulated error messages | Any node |
| `current_stage` | str | Current execution stage | Each node |
| `timing` | dict | Execution timing per stage | Each node |
| `should_continue` | bool | Continue/abort flag | Error handler |

### UploadResult (NEW)

Result of file upload and transformation.

```python
@dataclass
class UploadResult:
    """Result of EMR file upload and transformation."""

    success: bool
    data_dir: str  # Path to transformed files
    files_uploaded: List[str]
    rows_transformed: Dict[str, int]  # {csv_name: row_count}
    errors: List[str]
    warnings: List[str]
```

### NodeResult (NEW)

Standard return type for graph nodes.

```python
@dataclass
class NodeResult:
    """Standard result from a graph node."""

    success: bool
    output: Optional[Any]  # Node-specific output
    error_message: Optional[str]
    execution_time_ms: int
```

## Existing Entities (Unchanged)

These entities from the existing system are reused without modification:

### EMRDataSet

```python
@dataclass
class EMRDataSet:
    patient_id: str
    admission_df: pd.DataFrame
    vitals_df: pd.DataFrame
    labs_df: pd.DataFrame
    notes_df: pd.DataFrame
    orders_df: Optional[pd.DataFrame]
    flow_summary: Optional[str]
    window_start: datetime
    window_end: datetime
```

### AgentOutput

```python
@dataclass
class AgentOutput:
    agent_role: AgentRole
    reasoning: str
    key_findings: List[str]
    safety_flags: List[SafetyFlag]
    recommendations: List[str]
    confidence: float
    generation_time_ms: int
```

### AgentRole (Enum)

```python
class AgentRole(Enum):
    PROFESSOR = "교수 에이전트"
    RESIDENT = "전공의 에이전트"
    NURSE = "담당 간호사 에이전트"
```

### SBARReport & HierarchicalReport

(See 002-hierarchical-output-format data-model.md for full definitions)

## State Transitions

```
┌─────────────────────────────────────────────────────────────┐
│                      Pipeline States                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────┐    ┌───────────┐    ┌──────────┐    ┌────────┐│
│  │ INIT    │───►│ LOADING   │───►│ RUNNING  │───►│ DONE   ││
│  └─────────┘    └───────────┘    └──────────┘    └────────┘│
│       │              │                │              ▲      │
│       │              │                │              │      │
│       │              ▼                ▼              │      │
│       │         ┌────────┐      ┌─────────┐         │      │
│       └────────►│ ERROR  │◄─────│ PARTIAL │─────────┘      │
│                 └────────┘      └─────────┘                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘

INIT: Initial state with config values
LOADING: Data loading in progress
RUNNING: Agent execution (substates: professor, resident, nurse)
PARTIAL: Some agents failed, continuing with available data
DONE: Synthesis complete
ERROR: Critical failure, cannot continue
```

## Validation Rules

### PipelineState Invariants

1. `emr_data` MUST be non-null before any agent node executes
2. At least one agent output MUST be non-null before `synthesize` executes
3. `errors` list is append-only (never cleared within execution)
4. `current_stage` MUST be updated at node entry
5. `timing` MUST include entry for each executed node

### UploadResult Invariants

1. If `success` is True, `data_dir` MUST point to existing directory
2. If `success` is True, `rows_transformed` MUST have entries for: admission, labs, orders, nursing_notes, vitals
3. `errors` and `warnings` are mutually exclusive (errors → success=False)

## Relationships

```
┌─────────────────┐         ┌─────────────────┐
│  PipelineState  │────────►│    EMRDataSet   │
└─────────────────┘         └─────────────────┘
        │
        │ contains
        ▼
┌─────────────────┐         ┌─────────────────┐
│  AgentOutput    │◄────────│   AgentRole     │
│  (x3)           │         │   (enum)        │
└─────────────────┘         └─────────────────┘
        │
        │ feeds into
        ▼
┌─────────────────┐         ┌─────────────────┐
│   SBARReport    │         │HierarchicalReport│
└─────────────────┘         └─────────────────┘
```

## Migration Notes

- No database schema changes (in-memory only)
- Existing dataclasses remain unchanged
- New classes are additive, no breaking changes
- Backward compatibility: Old `ICUHandoffSystem.run()` signature preserved
