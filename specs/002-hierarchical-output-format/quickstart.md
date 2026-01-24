# Quickstart: Hierarchical ICU Handoff Output Format

**Feature**: 002-hierarchical-output-format
**Date**: 2026-01-24

## Overview

This guide shows how to generate ICU handoff reports in the new hierarchical format, which organizes patient data into a structured 3-level hierarchy (Event, Assessments, Next Steps, Investigation, Treatments).

## Prerequisites

- Google Colab with T4 GPU runtime
- Hugging Face account with model access
- Existing `icu_handoff_colab.ipynb` notebook (from 001-icu-handoff-agents)

## Basic Usage

### 1. Import and Setup

```python
# Run the existing setup cells (1-5) first
# Then use the extended run() method:

from enum import Enum

class OutputFormat(Enum):
    SBAR = "sbar"
    HIERARCHICAL = "hier"
    BOTH = "both"
```

### 2. Generate Hierarchical Report

```python
# Create system instance (unchanged from SBAR)
system = ICUHandoffSystem()

# Generate hierarchical report
report = system.run(format=OutputFormat.HIERARCHICAL)

# Display Markdown output
print(report.to_markdown())
```

### 3. Output Formats

**Markdown output** (human-readable):
```python
md_output = report.to_markdown()
print(md_output)
```

**JSON output** (machine-readable):
```python
json_output = report.to_json()
print(json_output)
```

**Both formats**:
```python
sbar, hier = system.run(format=OutputFormat.BOTH)
print("=== SBAR ===")
print(sbar.to_markdown())
print("\n=== Hierarchical ===")
print(hier.to_markdown())
```

## Example Output

### Markdown Format

```markdown
# ICU 인계 보고서 (계층형)

**보고서 ID**: HIER-20260124-ABC123
**환자 ID**: MOCK-001
**생성 시각**: 2026-01-24 14:30:00

---

## Event (이벤트)

### Major events (주요 이벤트)
- **최근 5일간 critical event**: 특이 이벤트 없음

### Status changes & Trends (상태 변화 및 추세)
- **전반적 상태**: 호전 중 - 혈압 안정화, 발열 감소 추세

---

## Assessments by Systems (시스템별 평가)

### Neurological (신경계)
- **진정제 중단 시도 여부**: Precedex 감량 시도 중 (0.5 → 0.3 mcg/kg/hr)
- **섬망 발생 여부/억제대 적용 여부**: 간헐적 초조 지속, 억제대 유지 중 ⚠️

### Cardiovascular (심혈관계)
- **승압제 사용/중단 여부**: 승압제 미사용
- **EKG rhythm**: Normal sinus rhythm

### Respiratory (호흡기계)
- **인공호흡기 모드 변경 여부**: 자발 호흡 중 (Room air)
- **가래 양상 변화**: 가래 양 감소, 색깔 맑아짐
- **산소 요구량 추세**: FiO2 21% 유지, P/F ratio 350

### Gastrointestinal (소화기계)
- **영양 상태**: Tube feeding 진행 중 (목표량 도달)

### Other systems (기타 시스템)
- **피부/감염**: Stage II 욕창 (천골부) - 드레싱 매일
- **다제내성균 격리 여부**: MDRO 음성
- **기타**: 좌측 팔 통증 호소 - 원인 평가 중

---

## Next steps (다음 단계)

### Immediate action plans (즉각 조치 계획)
- **예정 검사**: 내일 추적 Brain CT 예정
- **재활**: PT 매일 진행 중
- **협진 회신 확인**: 감염내과 협진 회신 대기 중

### Long-term action plans (장기 조치 계획)
- **전동 여부**: 일반 병동 전동 고려 중 (조건: 초조 조절 후)
- **타병원 전원 시 필요한 조치**: 해당 없음

---

## Investigation (검사)

### Labs (검사실)
- **WBC**: 11.12 (H) ⚠️
- **CRP**: 1.43 (H) ⚠️
- **U/A Bacteria**: 1+ ⚠️
- **기타 이상치**: 특이 소견 없음

### Images (영상)
- **Brain CT**: Rt BG ICH (30cc), 이전 대비 크기 변화 없음

---

## Treatments (치료)

### Medications (약물)
- **항생제 용량 변경 이력**: Ceftriaxone 2g qd 유지 (Day 3)

### Interventions (중재)
- **CRRT/ECMO**: 해당 없음

### Lines/Tubes/Drains (라인/튜브/배액관)
- **7일간 삽입/제거 이력**:
  - PICC (Day 5) - 유지 중
  - Foley (Day 7) - 유지 중
  - EVD 제거 (Day 3)
- **위치 확인**: PICC tip 위치 정상 (CXR 확인)

---

**생성 시간**: 85000ms | **버전**: 1.0.0
```

## Backward Compatibility

The existing SBAR format is still available:

```python
# Default behavior (unchanged)
sbar_report = system.run()  # Returns SBARReport

# Explicit SBAR format
sbar_report = system.run(format=OutputFormat.SBAR)
```

## Performance

| Format | Expected Time | Notes |
|--------|---------------|-------|
| SBAR only | ~60s | Original pipeline |
| Hierarchical only | ~90s | Extended extraction |
| Both formats | ~95s | Shared agent processing |

## Troubleshooting

### "Format not supported" Error
```python
# Use the OutputFormat enum, not strings
report = system.run(format=OutputFormat.HIERARCHICAL)  # Correct
report = system.run(format="hierarchical")  # Wrong
```

### Missing Data Sections
If a section shows "데이터 없음", the EMR data may not contain that information. This is expected behavior - the system always shows the complete structure.

### Performance Issues
If generation exceeds 90 seconds:
1. Check GPU availability: `!nvidia-smi`
2. Reduce EMR data window if possible
3. Use SBAR format for faster generation

## API Reference

See [format-selector.md](./contracts/format-selector.md) for complete API documentation.

## Schema Reference

See [hierarchical-schema.md](./contracts/hierarchical-schema.md) for JSON schema and validation rules.
