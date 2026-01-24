# Research: ICU Nursing Handoff Multi-Agent System

**Phase**: 0 - Research & Technology Decisions
**Date**: 2026-01-24
**Status**: Complete

## LLM Model Selection

### Decision: Primary model `snuh/hari-q3-8b` with fallback chain

### Rationale
- **snuh/hari-q3-8b**: Seoul National University Hospital's medical Korean LLM, specifically trained for healthcare contexts. Optimal for Korean medical terminology (Konglish).
- **Fallback 1 - ContactDoctor/Bio-Medical-Llama-3-8B**: Medical domain fine-tuned Llama-3, suitable when SNUH model unavailable.
- **Fallback 2 - meta-llama/Meta-Llama-3-8B-Instruct**: General-purpose instruction-tuned model as last resort.

### Alternatives Considered
| Model | Pros | Cons | Decision |
|-------|------|------|----------|
| OpenAI GPT-4 | High quality | Requires API key, cost, latency | Rejected: offline requirement |
| Gemma-7B | Open, efficient | Less medical domain training | Rejected: medical domain critical |
| Mistral-7B | Fast, capable | No Korean medical fine-tuning | Rejected: Korean output required |

## Quantization Strategy

### Decision: 4-bit NF4 quantization via bitsandbytes

### Rationale
- T4 GPU has 16GB VRAM; 8B parameter model at FP16 requires ~16GB
- 4-bit NF4 reduces to ~4GB, leaving headroom for context and batch processing
- bitsandbytes library is Colab-compatible and well-documented
- Quality degradation acceptable for handoff summaries (not diagnostic decisions)

### Configuration
```python
quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True
)
```

## Prompt Format

### Decision: Llama-3 chat template format

### Rationale
- All models in fallback chain are Llama-3 variants
- Consistent prompt format across fallbacks
- Native support in transformers tokenizer

### Format
```text
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>

{user_message}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
```

## Agent System Prompts (Korean)

### Decision: Role-specific Korean prompts with clear domain boundaries

### Professor Agent (교수 에이전트)
```text
당신은 중환자실 교수(Professor)입니다. 환자의 데이터를 통합하여 중증도, 예후,
수술 필요성(Navi-guided aspiration), 연명치료 여부 등 거시적인 치료 방향을
제시하십시오.
```

### Resident Agent (전공의 에이전트)
```text
당신은 중환자실 전공의(Resident)입니다. 검사 결과(Lab)와 투약(Medication) 변화를
분석하십시오. 특히 뇌내출혈(ICH)에 따른 혈압 조절(Nicardipine)과 감염 징후
(UTI suspected)에 집중하여 약물 조절 계획을 수립하십시오.
```

### Nurse Agent (담당 간호사 에이전트)
```text
당신은 담당 간호사(Bedside Nurse)입니다. 활력 징후(V/S), 섭취/배설(I/O),
통증(Pain), 그리고 환자 안전(낙상/섬망) 위주로 상태를 보고하십시오.
간호 중재(Restraint, Precedex)에 따른 반응을 포함하십시오.
```

## Data Routing Strategy

### Decision: Record-type based routing with overlap for context

### Routing Matrix
| Data Type | Professor | Resident | Nurse |
|-----------|-----------|----------|-------|
| Admission/Diagnosis | ✅ Primary | ✅ Context | ❌ |
| Lab Results | ✅ Context | ✅ Primary | ❌ |
| Medications | ❌ | ✅ Primary | ✅ Context |
| Vital Signs | ❌ | ✅ Context | ✅ Primary |
| I/O Records | ❌ | ❌ | ✅ Primary |
| Nursing Notes | ❌ | ❌ | ✅ Primary |

### Rationale
- Primary data determines agent focus
- Context data provides necessary background without overwhelming
- Clean separation enables independent agent testing

## Synthesis Strategy

### Decision: Consensus-driven with safety prioritization

### Algorithm
1. Collect all agent outputs
2. Extract safety-related flags (fever, agitation, pain, fall risk)
3. If Nurse reports safety concern not in Resident output → escalate priority
4. Merge non-conflicting observations
5. For conflicts: safety > clinical > administrative
6. Generate SBAR sections with attribution

### SBAR Mapping
| Section | Primary Source | Content |
|---------|----------------|---------|
| Situation | All agents | Patient ID, diagnosis, current status |
| Background | Professor + Resident | History, treatment course, medications |
| Assessment | All agents | Current condition, concerns (safety first) |
| Recommendation | Professor + Synthesizer | Next steps, monitoring priorities |

## Mock Data Design

### Decision: ICH patient scenario with multiple clinical events

### Mock Patient Profile
- **Diagnosis**: Right basal ganglia ICH (30cc)
- **History**: No HTN/DM history
- **Current Issues**:
  - SBP spikes (140-160 mmHg) → requires Nicardipine titration
  - Fever (38.1°C) → infection workup
  - Labs: WBC 11.12 (High), CRP 1.43, Urine Bacteria 1+
  - Agitation → Restraints applied, Precedex started
  - Left arm pain → monitoring required

### Rationale
- Complex enough to demonstrate multi-agent value
- Common ICU scenario with clear clinical priorities
- Multiple safety flags for testing synthesis logic

## Error Handling Strategy

### Decision: Graceful degradation with informative messages

### Error Scenarios
| Scenario | Response |
|----------|----------|
| Model load failure | Try next model in fallback chain |
| All models fail | Return MockLLMBackend responses |
| Missing EMR columns | List missing columns, proceed with available |
| Empty DataFrame | Warning message, continue with other data |
| LLM timeout (30s) | Retry once, then use cached/default response |
| Invalid LLM output | Log and regenerate with stricter prompt |

## Dependencies

### Final Dependency List
```text
# Core
torch>=2.0.0
transformers>=4.36.0
accelerate>=0.25.0
bitsandbytes>=0.41.0

# Data
pandas>=2.0.0

# Testing (development only)
pytest>=7.0.0
pytest-cov>=4.0.0
```

### Colab Installation
```python
!pip install -q transformers accelerate bitsandbytes
```
