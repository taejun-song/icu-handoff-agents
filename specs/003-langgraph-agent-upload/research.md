# Research: Agent Orchestration Framework Selection

**Feature**: 003-langgraph-agent-upload
**Date**: 2026-01-25

## Executive Summary

After evaluating LangGraph, CrewAI, and AutoGen for the ICU handoff multi-agent system, **LangGraph** is selected as the optimal framework due to its explicit state management, error recovery capabilities, and seamless integration with existing LLM infrastructure.

## Framework Comparison

### Evaluated Options

| Framework | Architecture | State Management | Error Handling | Best For |
|-----------|-------------|------------------|----------------|----------|
| **LangGraph** | Graph-based (DAG) | Explicit state classes | Conditional edges, retry nodes | Complex iterative workflows |
| **CrewAI** | Role-based | Implicit (task-based) | Structured but limited | Content pipelines, clear roles |
| **AutoGen** | Conversational | Message history | Manual implementation | Dialogue-driven apps |

### Decision: LangGraph

**Rationale**:

1. **State Management**: LangGraph uses TypedDict state classes that explicitly track:
   - EMR data loaded status
   - Each agent's output
   - Error states
   - Pipeline progress

   This aligns with our need to track which agents have completed and handle partial failures.

2. **Error Recovery**: LangGraph's conditional edges enable:
   - Routing around failed agents
   - Retry logic with backoff
   - Graceful degradation (continue with remaining agents)

   Requirement FR-010 mandates graceful failure handling.

3. **Progress Tracking**: LangGraph's callback system provides:
   - Node entry/exit events
   - State snapshots
   - Timing data per node

   This directly supports User Story 4 (pipeline monitoring).

4. **Integration**: LangGraph works with:
   - Any LLM provider (our existing LLMEngine)
   - Existing dataclasses (AgentOutput, EMRDataSet)
   - Standard Python typing

### Alternatives Rejected

**CrewAI**:
- Role-based abstraction is appealing but less flexible
- Debugging issues due to logging limitations
- State management is implicit, harder to inspect
- Would require more refactoring of existing code

**AutoGen**:
- Conversation-based model doesn't match our structured pipeline
- Requires manual error handling implementation
- Message history approach adds token overhead
- Better suited for interactive dialogues

## Technical Details

### LangGraph Core Concepts

```python
# State definition
class PipelineState(TypedDict):
    emr_data: Optional[EMRDataSet]
    professor_output: Optional[AgentOutput]
    resident_output: Optional[AgentOutput]
    nurse_output: Optional[AgentOutput]
    errors: List[str]
    current_stage: str

# Graph construction
graph = StateGraph(PipelineState)
graph.add_node("load_data", load_data_node)
graph.add_node("professor", professor_node)
graph.add_node("resident", resident_node)
graph.add_node("nurse", nurse_node)
graph.add_node("synthesize", synthesize_node)

# Conditional routing for error handling
graph.add_conditional_edges(
    "professor",
    should_continue,
    {"continue": "resident", "error": "synthesize"}
)
```

### Integration with Existing System

| Existing Component | LangGraph Integration |
|-------------------|----------------------|
| `DataIngestionLayer` | Called in `load_data` node |
| `SpecializedAgents.run_agent()` | Wrapped in individual agent nodes |
| `Synthesizer.generate_hierarchical()` | Called in `synthesize` node |
| `LLMEngine` | Passed as graph config |

### Dependencies

```python
# New dependencies to add
langgraph>=0.2.0
langchain-core>=0.3.0

# Existing dependencies (unchanged)
transformers
bitsandbytes
torch
accelerate
pandas
openpyxl
```

### Performance Considerations

- **Overhead**: LangGraph adds ~50-100ms per node transition (negligible vs. LLM calls)
- **Memory**: State object is lightweight (<1KB per execution)
- **Checkpointing**: Not needed for single-execution Colab use case

## File Upload Enhancement Research

### Current Implementation

The existing `upload_and_transform()` function in Cell 2 provides basic upload functionality but lacks:
- File type validation before processing
- Sheet existence validation
- Progress feedback during transformation
- Error recovery (partial upload handling)

### Proposed Enhancements

1. **Pre-validation**: Check file extension and size before upload completes
2. **Sheet validation**: Verify required sheets exist before transformation
3. **Progress display**: Use tqdm or custom progress bar
4. **Atomic operations**: All-or-nothing transformation (rollback on failure)

### Colab File Upload API

```python
from google.colab import files

# Standard upload
uploaded = files.upload()  # Returns dict {filename: bytes}

# Validation approach
for filename, content in uploaded.items():
    if not filename.endswith('.xlsx'):
        raise ValueError(f"Expected .xlsx file, got {filename}")
    # Validate with openpyxl before processing
    wb = openpyxl.load_workbook(io.BytesIO(content))
    required_sheets = ['입원경과', '검체검사', ...]
    missing = [s for s in required_sheets if s not in wb.sheetnames]
    if missing:
        raise ValueError(f"Missing sheets: {missing}")
```

## Conclusion

LangGraph provides the optimal balance of:
- **Control**: Explicit graph definition and state management
- **Flexibility**: Easy to add/modify nodes and edges
- **Reliability**: Built-in error handling patterns
- **Compatibility**: Works with existing code structure

The implementation will add LangGraph as the orchestration layer while preserving all existing components (LLMEngine, Agents, Synthesizer) as callable functions within graph nodes.

## References

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangGraph vs CrewAI vs AutoGen Comparison](https://latenode.com/blog/platform-comparisons-alternatives/automation-platform-comparisons/langgraph-vs-autogen-vs-crewai-complete-ai-agent-framework-comparison-architecture-analysis-2025)
- [AI Agent Framework Comparison](https://www.getmaxim.ai/articles/top-5-ai-agent-frameworks-in-2025-a-practical-guide-for-ai-builders/)
