# Agent Interface Contract

**Version**: 1.0.0
**Date**: 2026-01-24

## Overview

Defines the interface contracts for all components in the ICU Handoff Multi-Agent System.

## DataIngestionLayer

### generate_mock_data()

Generates mock EMR data for demonstration.

**Signature**:
```python
def generate_mock_data() -> EMRDataSet
```

**Returns**:
- `EMRDataSet` with populated admission_df, vitals_df, labs_df, notes_df

**Guarantees**:
- All DataFrames contain at least one row
- Timestamps within last 5 days
- Mock patient scenario fully represented

### validate_emr_data()

Validates EMR data structure and content.

**Signature**:
```python
def validate_emr_data(data: EMRDataSet) -> ValidationResult
```

**Parameters**:
- `data`: EMRDataSet to validate

**Returns**:
```python
@dataclass
class ValidationResult:
    is_valid: bool
    missing_columns: Dict[str, List[str]]  # df_name -> missing columns
    warnings: List[str]
```

**Validation Rules**:
- Required columns present in each DataFrame
- No completely empty DataFrames
- Timestamps parseable and within reasonable range

---

## Orchestrator

### route_to_agents()

Routes EMR data to appropriate agents based on record types.

**Signature**:
```python
def route_to_agents(data: EMRDataSet) -> Dict[AgentRole, AgentContext]
```

**Parameters**:
- `data`: Validated EMRDataSet

**Returns**:
- Dictionary mapping each AgentRole to its AgentContext

**Routing Rules**:
| AgentRole | Primary Data | Context Data |
|-----------|--------------|--------------|
| PROFESSOR | admission_df | labs_df (summary) |
| RESIDENT | labs_df, medications | vitals_df (trends) |
| NURSE | vitals_df, notes_df | medications (current) |

### build_agent_context()

Formats data subset into agent-consumable context string.

**Signature**:
```python
def build_agent_context(
    role: AgentRole,
    primary_df: pd.DataFrame,
    context_df: Optional[pd.DataFrame] = None
) -> str
```

**Returns**:
- Formatted string with section headers, max 4000 tokens

**Format**:
```text
=== 환자 정보 ===
[Patient summary]

=== 주요 데이터 ===
[Primary data formatted as readable text]

=== 참고 데이터 ===
[Context data if provided]
```

---

## LLMEngine

### load_model()

Loads quantized LLM with fallback chain.

**Signature**:
```python
def load_model(
    model_id: Optional[str] = None,
    hf_token: Optional[str] = None
) -> Tuple[AutoModelForCausalLM, AutoTokenizer]
```

**Parameters**:
- `model_id`: Specific model to load (default: use fallback chain)
- `hf_token`: HuggingFace token for gated models

**Fallback Chain**:
1. `snuh/hari-q3-8b`
2. `ContactDoctor/Bio-Medical-Llama-3-8B`
3. `meta-llama/Meta-Llama-3-8B-Instruct`

**Raises**:
- `ModelLoadError` if all models fail (includes attempted models list)

### generate()

Generates text from prompt using loaded model.

**Signature**:
```python
def generate(
    prompt: str,
    max_new_tokens: int = 512,
    temperature: float = 0.7,
    timeout_seconds: int = 30
) -> str
```

**Parameters**:
- `prompt`: Formatted prompt string
- `max_new_tokens`: Maximum tokens to generate
- `temperature`: Sampling temperature
- `timeout_seconds`: Generation timeout

**Returns**:
- Generated text (assistant response only)

**Raises**:
- `GenerationTimeout` if timeout exceeded
- `GenerationError` for other failures

---

## SpecializedAgents

### professor_agent()

Professor agent for macro-level assessment.

**Signature**:
```python
def professor_agent(
    context: AgentContext,
    llm_engine: LLMEngine
) -> AgentOutput
```

**System Prompt** (Korean):
```text
당신은 중환자실 교수(Professor)입니다. 환자의 데이터를 통합하여 중증도, 예후,
수술 필요성(Navi-guided aspiration), 연명치료 여부 등 거시적인 치료 방향을
제시하십시오.
```

**Output Focus**:
- Severity assessment
- Prognosis
- Surgical recommendations
- Treatment direction

### resident_agent()

Resident agent for clinical analysis.

**Signature**:
```python
def resident_agent(
    context: AgentContext,
    llm_engine: LLMEngine
) -> AgentOutput
```

**System Prompt** (Korean):
```text
당신은 중환자실 전공의(Resident)입니다. 검사 결과(Lab)와 투약(Medication) 변화를
분석하십시오. 특히 뇌내출혈(ICH)에 따른 혈압 조절(Nicardipine)과 감염 징후
(UTI suspected)에 집중하여 약물 조절 계획을 수립하십시오.
```

**Output Focus**:
- Lab interpretation
- Medication adjustments
- Blood pressure management
- Infection assessment

### nurse_agent()

Nurse agent for bedside assessment.

**Signature**:
```python
def nurse_agent(
    context: AgentContext,
    llm_engine: LLMEngine
) -> AgentOutput
```

**System Prompt** (Korean):
```text
당신은 담당 간호사(Bedside Nurse)입니다. 활력 징후(V/S), 섭취/배설(I/O),
통증(Pain), 그리고 환자 안전(낙상/섬망) 위주로 상태를 보고하십시오.
간호 중재(Restraint, Precedex)에 따른 반응을 포함하십시오.
```

**Output Focus**:
- Vital signs trends
- I/O balance
- Pain assessment
- Safety concerns (fall, delirium)
- Intervention responses

---

## Synthesizer

### collect_outputs()

Collects outputs from all agents.

**Signature**:
```python
def collect_outputs(
    outputs: List[AgentOutput]
) -> CollectedOutputs
```

**Returns**:
```python
@dataclass
class CollectedOutputs:
    professor: AgentOutput
    resident: AgentOutput
    nurse: AgentOutput
    all_safety_flags: List[SafetyFlag]
    conflicts: List[str]  # Identified conflicts between agents
```

### prioritize_safety()

Applies safety-first prioritization to collected outputs.

**Signature**:
```python
def prioritize_safety(
    collected: CollectedOutputs
) -> List[PrioritizedFinding]
```

**Prioritization Rules**:
1. Safety flags from Nurse not in Resident → HIGH priority
2. Safety flags from multiple agents → HIGH priority
3. Clinical findings → MEDIUM priority
4. Administrative/background → LOW priority

**Returns**:
- Ordered list with priority levels

### generate_sbar()

Generates final SBAR report from prioritized findings.

**Signature**:
```python
def generate_sbar(
    prioritized: List[PrioritizedFinding],
    collected: CollectedOutputs,
    llm_engine: LLMEngine
) -> SBARReport
```

**SBAR Section Generation**:

| Section | Source | Content |
|---------|--------|---------|
| Situation | All | "환자 [ID], [진단], 현재 [상태]" |
| Background | Professor, Resident | History, treatment course |
| Assessment | All (prioritized) | Safety first, then clinical |
| Recommendation | Professor + Synthesis | Actions, monitoring needs |

**Returns**:
- Complete SBARReport with all fields populated
