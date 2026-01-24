# EMR-based Multi-Agent Handover System

A LangGraph-based multi-agent system for generating standardized patient handover summaries from EMR data.

## Features

- **Multi-Agent Architecture**: Doctor, Nurse, Pharmacist agents
- **LangGraph Pipeline**: 9-node workflow with parallel agent execution
- **Korean LLM Output**: All prompts and responses in Korean
- **Evidence-Based**: Every statement backed by EMR evidence
- **Confidence Scoring**: Nurse validator assigns confidence scores
- **Gradio UI**: Web interface with graph visualization

## Installation

```bash
# Using uv
uv sync

# For LLM support (llama-cpp-python)
uv sync --extra llm
```

## Usage

### Command Line

```bash
uv run emr-handover
```

### Python

```python
from llm_backend import MockLLMBackend
from graph import create_handover_graph

# Create backend
llm = MockLLMBackend()

# Create graph
graph = create_handover_graph(llm)

# Run pipeline
result = graph.run(
    emr_file_path="emr_data.xlsx",
    template_file_path="template.xlsx",
    window_days=5
)

print(result["final_handover"])
```

## Input Files

### EMR Excel (sheet: `events`)
- `record_type`: Record type (진단, 간호기록, 약물처방, etc.)
- `record_datetime`: Record timestamp
- `author_dept`: Author department
- `consult_dept`: Consultation department (optional)
- `section`: Record section
- `content`: Record content

### Template Excel
- Sheet `Agent Input`: record_type → agent mapping
- Sheet `Output (Template)`: Level 1/2/3 output structure

## Architecture

```
load_inputs → build_5day_window → orchestrate_routing
    → [doctor_agent, nurse_agent, pharmacist_agent]
    → synthesize_results → nurse_validate → render_final_handover
```

## Language Policy

- LLM prompts/outputs: Korean
- Code/comments/UI: English
- JSON keys: English
- JSON values from LLM: Korean
