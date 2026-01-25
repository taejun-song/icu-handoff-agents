# Quickstart: LangGraph ICU Handoff Pipeline

**Feature**: 003-langgraph-agent-upload
**Date**: 2026-01-25

## Overview

This guide shows how to use the LangGraph-based ICU handoff system in Google Colab, including file upload, transformation, and report generation.

## Prerequisites

- Google Colab with GPU runtime enabled
- Hugging Face account with model access
- EMR data files: `emr_input.xlsx` and `Flow.xlsx`

## Quick Start

### 1. Open Notebook in Colab

```
https://colab.research.google.com/github/taejun-song/icu-handoff-agents/blob/main/icu_handoff_colab.ipynb
```

### 2. Enable GPU Runtime

1. Go to **Runtime** > **Change runtime type**
2. Select **GPU** (T4 recommended)
3. Click **Save**

### 3. Run Setup Cells

Run cells 1-2 to initialize imports and enable file upload:

```python
# Cell 1: Imports (includes langgraph)
# Cell 2: File upload and transformation
```

### 4. Upload Your EMR Data

```python
# Run this to upload and transform your files
upload_and_transform()
```

This will:
1. Prompt you to upload `emr_input.xlsx`
2. Prompt you to upload `Flow.xlsx`
3. Validate both files
4. Transform to CSV format
5. Display summary of transformed data

### 5. Run the Pipeline

```python
# Create system and run with LangGraph orchestration
system = ICUHandoffSystem()

# Option A: Use LangGraph pipeline (recommended)
result = system.run_with_langgraph(
    data_dir="transformed",
    patient_id="ICH-2024-001",
    format=OutputFormat.HIERARCHICAL
)

# Option B: Use sequential execution (fallback)
result = system.run(
    data_dir="transformed",
    patient_id="ICH-2024-001",
    format=OutputFormat.HIERARCHICAL
)
```

### 6. View Results

```python
# Markdown display (human-readable)
print(result["hierarchical_report"].to_markdown())

# JSON export (machine-readable)
print(result["hierarchical_report"].to_json())

# Check execution timing
print(result["timing"])
```

## Output Formats

### Hierarchical Format (default)

```python
result = system.run(format=OutputFormat.HIERARCHICAL)
# Returns: {"hierarchical_report": HierarchicalReport, "timing": {...}, ...}
```

### SBAR Format

```python
result = system.run(format=OutputFormat.SBAR)
# Returns: {"sbar_report": SBARReport, "timing": {...}, ...}
```

### Both Formats

```python
result = system.run(format=OutputFormat.BOTH)
# Returns: {"sbar_report": ..., "hierarchical_report": ..., "timing": {...}, ...}
```

## Pipeline Progress

The system displays progress as it executes:

```
Loading EMR data from transformed/...
  admission.csv: 15 rows
  labs.csv: 87 rows
  ...

Running 교수 에이전트...
[Stage: professor] ████████████ 100% | 12.3s

Running 전공의 에이전트...
[Stage: resident] ████████████ 100% | 15.1s

Running 담당 간호사 에이전트...
[Stage: nurse] ████████████ 100% | 11.8s

Synthesizing report...
[Stage: synthesize] ████████████ 100% | 1.2s

✓ Pipeline completed in 42.5s
  - Load: 1.2s
  - Professor: 12.3s
  - Resident: 15.1s
  - Nurse: 11.8s
  - Synthesize: 1.2s
```

## Error Handling

### Missing Data Directory

```python
# Error: transformed/ directory not found
# Solution: Run upload_and_transform() first
```

### Agent Failure

```python
# Warning: Professor agent failed, continuing with available data
# The system will generate a report using outputs from working agents
```

### GPU Not Available

```python
# Error: No GPU available. Please enable GPU runtime.
# Solution: Runtime > Change runtime type > GPU
```

## Accessing Pipeline State

For debugging, you can access the full pipeline state:

```python
# Get final state with all intermediate results
state = result["state"]

# Check errors
if state["errors"]:
    print("Warnings/Errors:", state["errors"])

# Access individual agent outputs
if state["professor_output"]:
    print("Professor findings:", state["professor_output"].key_findings)
```

## Example Output

### Hierarchical Report (Markdown)

```markdown
# ICU 인계 보고서 (계층형)

**보고서 ID**: HIER-20260125-ABC123
**환자 ID**: ICH-2024-001
**생성 시각**: 2026-01-25 14:30:00

---

## Event (이벤트)

### Major events (주요 이벤트)
- **최근 5일간 critical event**: 특이 이벤트 없음

### Status changes & Trends (상태 변화 및 추세)
- **전반적 상태**: 호전 중 - 혈압 안정화

---

## Assessments by Systems (시스템별 평가)

### Neurological (신경계)
- **진정제 중단 시도 여부**: Precedex 감량 시도 중
...
```

## Performance

| Operation | Expected Time |
|-----------|---------------|
| File upload | <5s |
| Data transform | <5s |
| Agent analysis (x3) | 30-60s |
| Report synthesis | <5s |
| **Total** | <90s |

## Troubleshooting

### Upload Fails

1. Check file format is `.xlsx`
2. Verify required sheets exist in `emr_input.xlsx`:
   - 입원경과, 검체검사, 처방, 간호일지, 간호활동수행기록, 욕창위험도평가

### Slow Performance

1. Verify GPU is enabled: `!nvidia-smi`
2. Check GPU memory: Should have ~16GB for T4
3. Reduce data window if processing too many records

### Missing Sections in Report

- Some sections may show "데이터 없음" if EMR lacks that data
- This is expected behavior - report structure is preserved

## API Reference

See [contracts/node-interfaces.md](./contracts/node-interfaces.md) for detailed function signatures.

See [contracts/graph-state.md](./contracts/graph-state.md) for state schema.
