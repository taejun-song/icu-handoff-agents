# Graph State Contract

**Version**: 1.0.0
**Date**: 2026-01-25

## Overview

Defines the state schema for the LangGraph pipeline execution.

## PipelineState Schema

```python
from typing import TypedDict, Optional, List, Annotated, Literal
from operator import add

class PipelineState(TypedDict):
    """Immutable state passed through graph nodes.

    Each node receives the current state and returns updates.
    State merging is automatic via TypedDict mechanics.
    """

    # === Configuration (set once at start) ===
    patient_id: str
    data_dir: str
    output_format: Literal["sbar", "hier", "both"]

    # === Data Layer ===
    emr_data: Optional[EMRDataSet]

    # === Agent Outputs ===
    professor_output: Optional[AgentOutput]
    resident_output: Optional[AgentOutput]
    nurse_output: Optional[AgentOutput]

    # === Synthesized Reports ===
    sbar_report: Optional[SBARReport]
    hierarchical_report: Optional[HierarchicalReport]

    # === Execution Metadata ===
    errors: Annotated[List[str], add]
    current_stage: str
    timing: dict
    should_continue: bool
```

## State Update Patterns

### Node Return Convention

Each node MUST return a partial dict with only the fields it modifies:

```python
def load_data_node(state: PipelineState) -> dict:
    """Load EMR data from transformed CSVs."""
    start = time.time()
    try:
        data = DataIngestionLayer.load_from_transformed(
            state["data_dir"],
            state["patient_id"]
        )
        return {
            "emr_data": data,
            "current_stage": "data_loaded",
            "timing": {**state.get("timing", {}), "load_ms": int((time.time() - start) * 1000)}
        }
    except Exception as e:
        return {
            "errors": [f"Data load failed: {str(e)}"],
            "should_continue": False,
            "current_stage": "error"
        }
```

### Error Accumulation

The `errors` field uses `Annotated[List[str], add]` for automatic accumulation:

```python
# Node 1 returns:
{"errors": ["Warning: Missing vitals data"]}

# Node 2 returns:
{"errors": ["Warning: Low confidence on assessment"]}

# Final state.errors:
["Warning: Missing vitals data", "Warning: Low confidence on assessment"]
```

## State Lifecycle

```
Initial State (from config)
    │
    ▼
┌─────────────────────────────────────┐
│ patient_id: "ICH-2024-001"          │
│ data_dir: "transformed"             │
│ output_format: "hier"               │
│ emr_data: None                      │
│ professor_output: None              │
│ resident_output: None               │
│ nurse_output: None                  │
│ errors: []                          │
│ current_stage: "init"               │
│ timing: {}                          │
│ should_continue: True               │
└─────────────────────────────────────┘
    │
    │ load_data node
    ▼
┌─────────────────────────────────────┐
│ emr_data: EMRDataSet(...)           │
│ current_stage: "data_loaded"        │
│ timing: {"load_ms": 1234}           │
│ (other fields unchanged)            │
└─────────────────────────────────────┘
    │
    │ professor node
    ▼
┌─────────────────────────────────────┐
│ professor_output: AgentOutput(...)  │
│ current_stage: "professor_done"     │
│ timing: {..., "professor_ms": 5678} │
└─────────────────────────────────────┘
    │
    │ ... (resident, nurse, synthesize)
    ▼
Final State (after synthesize)
```

## Invariants

1. **Immutability**: Nodes MUST NOT mutate input state directly; return new dict
2. **Idempotency**: Running a node twice with same input produces same output
3. **Progress**: `current_stage` MUST change with each node execution
4. **Timing**: Each node MUST add its timing to the `timing` dict
5. **Error Safety**: `should_continue=False` MUST route to early termination

## Conditional Edge Functions

```python
def should_continue_after_load(state: PipelineState) -> Literal["continue", "error"]:
    """Check if data load succeeded."""
    if state.get("emr_data") is None:
        return "error"
    return "continue"

def should_continue_after_agent(state: PipelineState) -> Literal["continue", "skip"]:
    """Check if pipeline should continue after agent failure."""
    if not state.get("should_continue", True):
        return "skip"
    return "continue"

def has_any_agent_output(state: PipelineState) -> bool:
    """Check if at least one agent produced output."""
    return any([
        state.get("professor_output"),
        state.get("resident_output"),
        state.get("nurse_output")
    ])
```

## Serialization

State is JSON-serializable for debugging/logging:

```python
def state_to_json(state: PipelineState) -> str:
    """Serialize state for logging (excludes large DataFrames)."""
    serializable = {
        "patient_id": state["patient_id"],
        "current_stage": state["current_stage"],
        "output_format": state["output_format"],
        "has_emr_data": state.get("emr_data") is not None,
        "has_professor": state.get("professor_output") is not None,
        "has_resident": state.get("resident_output") is not None,
        "has_nurse": state.get("nurse_output") is not None,
        "errors": state.get("errors", []),
        "timing": state.get("timing", {}),
        "should_continue": state.get("should_continue", True)
    }
    return json.dumps(serializable, indent=2)
```
