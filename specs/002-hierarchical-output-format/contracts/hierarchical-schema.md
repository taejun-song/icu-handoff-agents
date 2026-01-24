# Hierarchical Report Schema

**Version**: 1.0.0
**Date**: 2026-01-24

## Overview

Defines the JSON schema for the hierarchical ICU handoff report output format.

## JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "HierarchicalReport",
  "type": "object",
  "required": ["report_id", "patient_id", "generated_at", "data_window", "event", "assessments", "next_steps", "investigation", "treatments", "metadata"],
  "properties": {
    "report_id": {
      "type": "string",
      "description": "Unique report identifier",
      "pattern": "^HIER-[0-9]{8}-[A-Z0-9]{6}$"
    },
    "patient_id": {
      "type": "string",
      "description": "Patient identifier"
    },
    "generated_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp of report generation"
    },
    "data_window": {
      "type": "object",
      "required": ["events_start", "events_end", "assessments_start", "lines_start"],
      "properties": {
        "events_start": { "type": "string", "format": "date-time" },
        "events_end": { "type": "string", "format": "date-time" },
        "assessments_start": { "type": "string", "format": "date-time" },
        "lines_start": { "type": "string", "format": "date-time" }
      }
    },
    "event": { "$ref": "#/definitions/EventSection" },
    "assessments": { "$ref": "#/definitions/AssessmentsSection" },
    "next_steps": { "$ref": "#/definitions/NextStepsSection" },
    "investigation": { "$ref": "#/definitions/InvestigationSection" },
    "treatments": { "$ref": "#/definitions/TreatmentsSection" },
    "metadata": { "$ref": "#/definitions/ReportMetadata" }
  },
  "definitions": {
    "Level3Item": {
      "type": "object",
      "required": ["label_ko", "content_ko"],
      "properties": {
        "label_ko": { "type": "string", "description": "Korean label" },
        "content_ko": { "type": "string", "description": "Korean content" },
        "data_source": { "type": "string", "enum": ["agent", "emr"] },
        "timestamp": { "type": "string", "format": "date-time" },
        "is_abnormal": { "type": "boolean", "default": false },
        "severity": { "type": "string", "enum": ["LOW", "MEDIUM", "HIGH"] }
      }
    },
    "Level2Content": {
      "type": "object",
      "required": ["title_ko", "title_en", "items", "has_data"],
      "properties": {
        "title_ko": { "type": "string" },
        "title_en": { "type": "string" },
        "items": {
          "type": "array",
          "items": { "$ref": "#/definitions/Level3Item" },
          "maxItems": 20
        },
        "has_data": { "type": "boolean" },
        "source_agent": { "type": "string", "enum": ["PROFESSOR", "RESIDENT", "NURSE"] }
      }
    },
    "EventSection": {
      "type": "object",
      "required": ["major_events", "status_changes"],
      "properties": {
        "major_events": { "$ref": "#/definitions/Level2Content" },
        "status_changes": { "$ref": "#/definitions/Level2Content" }
      }
    },
    "AssessmentsSection": {
      "type": "object",
      "required": ["neurological", "cardiovascular", "respiratory", "gastrointestinal", "other_systems"],
      "properties": {
        "neurological": { "$ref": "#/definitions/Level2Content" },
        "cardiovascular": { "$ref": "#/definitions/Level2Content" },
        "respiratory": { "$ref": "#/definitions/Level2Content" },
        "gastrointestinal": { "$ref": "#/definitions/Level2Content" },
        "other_systems": { "$ref": "#/definitions/Level2Content" }
      }
    },
    "NextStepsSection": {
      "type": "object",
      "required": ["immediate_plans", "long_term_plans"],
      "properties": {
        "immediate_plans": { "$ref": "#/definitions/Level2Content" },
        "long_term_plans": { "$ref": "#/definitions/Level2Content" }
      }
    },
    "InvestigationSection": {
      "type": "object",
      "required": ["labs", "images"],
      "properties": {
        "labs": { "$ref": "#/definitions/Level2Content" },
        "images": { "$ref": "#/definitions/Level2Content" }
      }
    },
    "TreatmentsSection": {
      "type": "object",
      "required": ["medications", "interventions", "lines_tubes_drains"],
      "properties": {
        "medications": { "$ref": "#/definitions/Level2Content" },
        "interventions": { "$ref": "#/definitions/Level2Content" },
        "lines_tubes_drains": { "$ref": "#/definitions/Level2Content" }
      }
    },
    "ReportMetadata": {
      "type": "object",
      "required": ["format_version", "source_agents", "generation_time_ms"],
      "properties": {
        "format_version": { "type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$" },
        "source_agents": {
          "type": "array",
          "items": { "type": "string", "enum": ["PROFESSOR", "RESIDENT", "NURSE"] }
        },
        "generation_time_ms": { "type": "integer", "minimum": 0 },
        "warnings": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10
        }
      }
    }
  }
}
```

## Markdown Template

```markdown
# ICU 인계 보고서 (계층형)

**보고서 ID**: {report_id}
**환자 ID**: {patient_id}
**생성 시각**: {generated_at}

---

## Event (이벤트)

### Major events (주요 이벤트)
{for item in event.major_events.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Status changes & Trends (상태 변화 및 추세)
{for item in event.status_changes.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

---

## Assessments by Systems (시스템별 평가)

### Neurological (신경계)
{for item in assessments.neurological.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Cardiovascular (심혈관계)
{for item in assessments.cardiovascular.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Respiratory (호흡기계)
{for item in assessments.respiratory.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Gastrointestinal (소화기계)
{for item in assessments.gastrointestinal.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Other systems (기타 시스템)
{for item in assessments.other_systems.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

---

## Next steps (다음 단계)

### Immediate action plans (즉각 조치 계획)
{for item in next_steps.immediate_plans.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Long-term action plans (장기 조치 계획)
{for item in next_steps.long_term_plans.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

---

## Investigation (검사)

### Labs (검사실)
{for item in investigation.labs.items}
- **{item.label_ko}**: {item.content_ko} {if item.is_abnormal}⚠️{endif}
{endfor}

### Images (영상)
{for item in investigation.images.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

---

## Treatments (치료)

### Medications (약물)
{for item in treatments.medications.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Interventions (중재)
{for item in treatments.interventions.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

### Lines/Tubes/Drains (라인/튜브/배액관)
{for item in treatments.lines_tubes_drains.items}
- **{item.label_ko}**: {item.content_ko}
{endfor}

---

**생성 시간**: {metadata.generation_time_ms}ms | **버전**: {metadata.format_version}
```

## Example Output (JSON)

```json
{
  "report_id": "HIER-20260124-ABC123",
  "patient_id": "MOCK-001",
  "generated_at": "2026-01-24T14:30:00Z",
  "data_window": {
    "events_start": "2026-01-19T14:30:00Z",
    "events_end": "2026-01-24T14:30:00Z",
    "assessments_start": "2026-01-23T14:30:00Z",
    "lines_start": "2026-01-17T14:30:00Z"
  },
  "event": {
    "major_events": {
      "title_ko": "주요 이벤트",
      "title_en": "Major events",
      "items": [
        {
          "label_ko": "최근 5일간 critical event",
          "content_ko": "특이 이벤트 없음",
          "data_source": "agent",
          "is_abnormal": false
        }
      ],
      "has_data": false,
      "source_agent": null
    },
    "status_changes": {
      "title_ko": "상태 변화 및 추세",
      "title_en": "Status changes & Trends",
      "items": [
        {
          "label_ko": "전반적 상태",
          "content_ko": "호전 중 - 혈압 안정화, 발열 감소 추세",
          "data_source": "agent",
          "is_abnormal": false
        }
      ],
      "has_data": true,
      "source_agent": "PROFESSOR"
    }
  },
  "assessments": {
    "neurological": {
      "title_ko": "신경계",
      "title_en": "Neurological",
      "items": [
        {
          "label_ko": "진정제 중단 시도 여부",
          "content_ko": "Precedex 감량 시도 중 (0.5 → 0.3 mcg/kg/hr)",
          "data_source": "agent",
          "is_abnormal": false
        },
        {
          "label_ko": "섬망 발생 여부/억제대 적용 여부",
          "content_ko": "간헐적 초조 지속, 억제대 유지 중",
          "data_source": "agent",
          "is_abnormal": true,
          "severity": "MEDIUM"
        }
      ],
      "has_data": true,
      "source_agent": "NURSE"
    },
    "cardiovascular": {
      "title_ko": "심혈관계",
      "title_en": "Cardiovascular",
      "items": [
        {
          "label_ko": "승압제 사용/중단 여부",
          "content_ko": "승압제 미사용",
          "data_source": "emr",
          "is_abnormal": false
        },
        {
          "label_ko": "EKG rhythm",
          "content_ko": "Normal sinus rhythm",
          "data_source": "emr",
          "is_abnormal": false
        }
      ],
      "has_data": true,
      "source_agent": "RESIDENT"
    }
  },
  "metadata": {
    "format_version": "1.0.0",
    "source_agents": ["PROFESSOR", "RESIDENT", "NURSE"],
    "generation_time_ms": 85000,
    "warnings": []
  }
}
```

## Validation Rules

1. **All sections present**: Every Level 1 and Level 2 section MUST exist in output
2. **Korean content**: All `label_ko` and `content_ko` fields MUST contain Korean text (except standard medical terms)
3. **Abnormal flagging**: Items with `is_abnormal: true` MUST have `severity` set
4. **Data window coherence**: `events_end` MUST equal or be close to `generated_at`
5. **Agent attribution**: At least one section MUST have a non-null `source_agent`
