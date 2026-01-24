# Quickstart: ICU Nursing Handoff Multi-Agent System

**Version**: 1.0.0
**Date**: 2026-01-24

## Prerequisites

- Google Colab account with GPU access
- HuggingFace account (for gated model access)
- T4 GPU runtime (free tier sufficient)

## Setup (2 minutes)

### 1. Open Google Colab

Navigate to [colab.research.google.com](https://colab.research.google.com) and create a new notebook.

### 2. Enable GPU Runtime

1. Click **Runtime** → **Change runtime type**
2. Select **T4 GPU** under Hardware accelerator
3. Click **Save**

### 3. Install Dependencies

Run in first cell:

```python
!pip install -q transformers accelerate bitsandbytes torch pandas
```

### 4. Authenticate HuggingFace (Optional)

Required only for gated models like `snuh/hari-q3-8b`:

```python
from huggingface_hub import login
login()  # Enter your HuggingFace token when prompted
```

## Basic Usage

### Generate Handoff Report with Mock Data

```python
# Import and initialize
from icu_handoff import ICUHandoffSystem

system = ICUHandoffSystem()

# Generate report using mock data
result = system.run()

# Display individual agent outputs
print("=== Agent Outputs ===")
for agent, output in result["agent_outputs"].items():
    print(f"\n{agent}:")
    print(output.reasoning)

# Display final SBAR report
print("\n=== SBAR Report ===")
print(result["sbar_report"])
```

### Using Custom EMR Data

```python
import pandas as pd

# Prepare your data
admission_df = pd.DataFrame({
    "diagnosis": ["Your diagnosis"],
    "history": ["Patient history"],
    "record_datetime": [pd.Timestamp.now()]
})

vitals_df = pd.DataFrame({
    "sbp": [120, 130, 140],
    "dbp": [80, 85, 90],
    "hr": [72, 75, 78],
    "temp": [36.5, 37.0, 38.1],
    "spo2": [98, 97, 96],
    "record_datetime": pd.date_range(end=pd.Timestamp.now(), periods=3, freq="4h")
})

# Similar for labs_df and notes_df...

# Run with custom data
result = system.run(
    admission_df=admission_df,
    vitals_df=vitals_df,
    labs_df=labs_df,
    notes_df=notes_df
)
```

## Configuration Options

### Model Selection

```python
# Use specific model
system = ICUHandoffSystem(model_id="ContactDoctor/Bio-Medical-Llama-3-8B")

# Use mock LLM (for testing without GPU)
system = ICUHandoffSystem(use_mock=True)
```

### Output Format

```python
# Get JSON output
result = system.run(output_format="json")

# Get Markdown output (default)
result = system.run(output_format="markdown")
```

### Timeout Configuration

```python
# Adjust LLM timeout (default: 30 seconds)
system = ICUHandoffSystem(llm_timeout=60)
```

## Expected Output

### Agent Outputs Section

Each agent produces structured reasoning in Korean:

```text
=== 교수 에이전트 (Professor) ===
환자는 우측 기저핵 뇌출혈 30cc로 현재 보존적 치료 중입니다.
중증도: 중등도
예후: 주의 관찰 필요
수술적 적응증: 현재 경계선, 추적 CT 필요...

=== 전공의 에이전트 (Resident) ===
검사 결과 분석:
- WBC 11.12 (상승): 감염 의심
- CRP 1.43 (상승): 염증 반응
- 소변검사 세균 1+: UTI 가능성...

=== 간호사 에이전트 (Nurse) ===
활력징후: 혈압 불안정 (140-160/90mmHg)
체온: 38.1°C (발열)
환자 상태: 간헐적 초조, 억제대 적용 중...
```

### SBAR Report Section

Synthesized report with safety prioritization:

```text
═══════════════════════════════════════════════════════════════════
                    ICU 인계 보고서 (SBAR)
═══════════════════════════════════════════════════════════════════

## 상황 (Situation)
환자: MOCK-001
진단: Rt BG ICH (30cc)
현재 상태: 의식 저하, 발열, 초조 증상

## 배경 (Background)
...

## 평가 (Assessment)
### ⚠️ 안전 우선사항
1. 발열 (38.1°C)
2. 초조/섬망
3. 좌측 팔 통증
...

## 권고 (Recommendation)
1. 혈액/소변 배양 검사
2. 경험적 항생제 투여
...
```

## Troubleshooting

### "CUDA out of memory"

The model may be too large for your GPU. Try:

```python
# Use mock mode for testing
system = ICUHandoffSystem(use_mock=True)
```

### "Model requires authentication"

The SNUH model is gated. Either:
1. Run `login()` with HuggingFace token
2. System will automatically fallback to public models

### "Generation timeout"

Increase timeout or use mock mode:

```python
system = ICUHandoffSystem(llm_timeout=120)  # 2 minutes
```

### Empty or malformed output

Check your input data:

```python
# Validate data before running
validation = system.validate_data(
    admission_df=admission_df,
    vitals_df=vitals_df,
    labs_df=labs_df,
    notes_df=notes_df
)
print(validation)  # Shows any missing columns or issues
```

## Performance Expectations

| Metric | Expected Value |
|--------|----------------|
| Model loading | 30-60 seconds (first run) |
| Mock data generation | <1 second |
| Agent processing (3 agents) | 20-40 seconds |
| Synthesis | 5-10 seconds |
| **Total pipeline** | **<60 seconds** |

## Next Steps

- Review [data-model.md](./data-model.md) for entity definitions
- See [contracts/agent-interface.md](./contracts/agent-interface.md) for API details
- Check [contracts/sbar-schema.md](./contracts/sbar-schema.md) for output format
