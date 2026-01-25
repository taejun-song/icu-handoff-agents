# Node Interfaces Contract

**Version**: 1.0.0
**Date**: 2026-01-25

## Overview

Defines the function signatures and behavior contracts for all LangGraph nodes.

## Node Function Signatures

### load_data

```python
def load_data_node(state: PipelineState) -> dict:
    """Load EMR data from transformed CSV files.

    Args:
        state: Current pipeline state with data_dir and patient_id set.

    Returns:
        dict with:
            - emr_data: EMRDataSet if successful, None otherwise
            - current_stage: "data_loaded" or "error"
            - timing: Updated with "load_ms"
            - errors: List with error message if failed
            - should_continue: False if critical failure

    Raises:
        Never raises; all errors captured in return dict.
    """
```

**Behavior Contract**:
- MUST call `DataIngestionLayer.load_from_transformed()`
- MUST validate data using `DataIngestionLayer.validate_emr_data()`
- MUST handle `FileNotFoundError` gracefully
- MUST update timing with load duration
- MUST set `should_continue=False` if data directory missing

### run_professor

```python
def run_professor_node(state: PipelineState) -> dict:
    """Execute Professor agent analysis.

    Args:
        state: Current state with emr_data loaded.

    Returns:
        dict with:
            - professor_output: AgentOutput if successful
            - current_stage: "professor_done" or "professor_error"
            - timing: Updated with "professor_ms"
            - errors: Warning if analysis failed

    Preconditions:
        - state["emr_data"] MUST NOT be None
    """
```

**Behavior Contract**:
- MUST route clinical diagnosis data to agent
- MUST call `SpecializedAgents.run_agent(AgentRole.PROFESSOR, context)`
- MUST continue pipeline even if agent fails (set error, leave output None)
- MUST NOT set `should_continue=False` (partial results acceptable)

### run_resident

```python
def run_resident_node(state: PipelineState) -> dict:
    """Execute Resident agent analysis.

    Args:
        state: Current state with emr_data loaded.

    Returns:
        dict with:
            - resident_output: AgentOutput if successful
            - current_stage: "resident_done" or "resident_error"
            - timing: Updated with "resident_ms"
            - errors: Warning if analysis failed

    Preconditions:
        - state["emr_data"] MUST NOT be None
    """
```

**Behavior Contract**:
- MUST route lab results and medication data to agent
- MUST call `SpecializedAgents.run_agent(AgentRole.RESIDENT, context)`
- MUST continue pipeline even if agent fails

### run_nurse

```python
def run_nurse_node(state: PipelineState) -> dict:
    """Execute Nurse agent analysis.

    Args:
        state: Current state with emr_data loaded.

    Returns:
        dict with:
            - nurse_output: AgentOutput if successful
            - current_stage: "nurse_done" or "nurse_error"
            - timing: Updated with "nurse_ms"
            - errors: Warning if analysis failed

    Preconditions:
        - state["emr_data"] MUST NOT be None
    """
```

**Behavior Contract**:
- MUST route nursing notes and vital signs to agent
- MUST call `SpecializedAgents.run_agent(AgentRole.NURSE, context)`
- MUST continue pipeline even if agent fails

### synthesize

```python
def synthesize_node(state: PipelineState) -> dict:
    """Synthesize agent outputs into final report(s).

    Args:
        state: Current state with at least one agent output.

    Returns:
        dict with:
            - sbar_report: SBARReport if format includes SBAR
            - hierarchical_report: HierarchicalReport if format includes hierarchical
            - current_stage: "complete"
            - timing: Updated with "synthesize_ms"

    Preconditions:
        - At least one of professor_output, resident_output, nurse_output MUST NOT be None
    """
```

**Behavior Contract**:
- MUST check `state["output_format"]` to determine which reports to generate
- MUST call `Synthesizer.collect_outputs()` with available agent outputs
- MUST call `Synthesizer.generate_sbar()` if format is "sbar" or "both"
- MUST call `Synthesizer.generate_hierarchical()` if format is "hier" or "both"
- MUST handle partial data gracefully (missing agent outputs)
- MUST set `current_stage="complete"` on success

### handle_error

```python
def handle_error_node(state: PipelineState) -> dict:
    """Terminal node for critical errors.

    Args:
        state: Current state with errors populated.

    Returns:
        dict with:
            - current_stage: "failed"
            - should_continue: False
    """
```

**Behavior Contract**:
- MUST be a terminal node (no outgoing edges)
- MUST log all errors in state
- MUST NOT attempt recovery

## Graph Construction

```python
from langgraph.graph import StateGraph, END

def build_pipeline() -> StateGraph:
    """Construct the ICU handoff pipeline graph.

    Returns:
        Compiled StateGraph ready for execution.
    """
    graph = StateGraph(PipelineState)

    # Add nodes
    graph.add_node("load_data", load_data_node)
    graph.add_node("professor", run_professor_node)
    graph.add_node("resident", run_resident_node)
    graph.add_node("nurse", run_nurse_node)
    graph.add_node("synthesize", synthesize_node)
    graph.add_node("error", handle_error_node)

    # Set entry point
    graph.set_entry_point("load_data")

    # Add edges with conditions
    graph.add_conditional_edges(
        "load_data",
        should_continue_after_load,
        {"continue": "professor", "error": "error"}
    )

    # Sequential agent execution (can be parallelized in future)
    graph.add_edge("professor", "resident")
    graph.add_edge("resident", "nurse")

    # Synthesize with check for any output
    graph.add_conditional_edges(
        "nurse",
        lambda s: "synthesize" if has_any_agent_output(s) else "error",
        {"synthesize": "synthesize", "error": "error"}
    )

    # Terminal edges
    graph.add_edge("synthesize", END)
    graph.add_edge("error", END)

    return graph.compile()
```

## Execution Interface

```python
def run_pipeline(
    patient_id: str,
    data_dir: str = "transformed",
    output_format: str = "hier"
) -> PipelineState:
    """Execute the full pipeline.

    Args:
        patient_id: Patient identifier.
        data_dir: Path to transformed CSV files.
        output_format: One of "sbar", "hier", "both".

    Returns:
        Final PipelineState with all results.
    """
    pipeline = build_pipeline()

    initial_state: PipelineState = {
        "patient_id": patient_id,
        "data_dir": data_dir,
        "output_format": output_format,
        "emr_data": None,
        "professor_output": None,
        "resident_output": None,
        "nurse_output": None,
        "sbar_report": None,
        "hierarchical_report": None,
        "errors": [],
        "current_stage": "init",
        "timing": {},
        "should_continue": True
    }

    final_state = pipeline.invoke(initial_state)
    return final_state
```

## Error Handling Matrix

| Node | Error Type | Action | Continue? |
|------|------------|--------|-----------|
| load_data | FileNotFoundError | Log, set error state | No |
| load_data | Validation warning | Log, continue | Yes |
| professor | LLM timeout | Log, skip agent | Yes |
| professor | Generation error | Log, skip agent | Yes |
| resident | LLM timeout | Log, skip agent | Yes |
| resident | Generation error | Log, skip agent | Yes |
| nurse | LLM timeout | Log, skip agent | Yes |
| nurse | Generation error | Log, skip agent | Yes |
| synthesize | No agent outputs | Route to error | No |
| synthesize | Partial outputs | Generate with available | Yes |

## Performance Contracts

| Node | Max Duration | Notes |
|------|--------------|-------|
| load_data | 5s | File I/O and parsing |
| professor | 30s | LLM generation |
| resident | 30s | LLM generation |
| nurse | 30s | LLM generation |
| synthesize | 5s | Report construction |
| **Total** | 90s | Full pipeline |
