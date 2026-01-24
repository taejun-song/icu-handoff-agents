# Format Selector Interface

**Version**: 1.0.0
**Date**: 2026-01-24

## Overview

Defines the interface for selecting output format in the ICU handoff system. This extends the existing ICUHandoffSystem to support both SBAR and hierarchical formats.

## OutputFormat Enum

```python
from enum import Enum

class OutputFormat(Enum):
    """Available output formats for handoff reports."""
    SBAR = "sbar"           # Traditional SBAR format (default)
    HIERARCHICAL = "hier"   # New 3-level hierarchical format
    BOTH = "both"           # Generate both formats
```

## ICUHandoffSystem Extension

### run() Method Signature

**Existing signature** (backward compatible):
```python
def run(self) -> SBARReport:
    """Generate SBAR handoff report."""
    ...
```

**Extended signature**:
```python
def run(
    self,
    format: OutputFormat = OutputFormat.SBAR
) -> Union[SBARReport, HierarchicalReport, Tuple[SBARReport, HierarchicalReport]]:
    """
    Generate handoff report in specified format.

    Args:
        format: Desired output format (default: SBAR for backward compatibility)

    Returns:
        - SBARReport if format == OutputFormat.SBAR
        - HierarchicalReport if format == OutputFormat.HIERARCHICAL
        - Tuple[SBARReport, HierarchicalReport] if format == OutputFormat.BOTH

    Raises:
        ValueError: If format is not a valid OutputFormat
        RuntimeError: If report generation fails
    """
    ...
```

### Usage Examples

**Default usage (backward compatible)**:
```python
system = ICUHandoffSystem()
report = system.run()  # Returns SBARReport (default)
```

**Hierarchical format**:
```python
system = ICUHandoffSystem()
report = system.run(format=OutputFormat.HIERARCHICAL)
# Returns HierarchicalReport
print(report.to_json())      # JSON output
print(report.to_markdown())  # Markdown output
```

**Both formats**:
```python
system = ICUHandoffSystem()
sbar_report, hier_report = system.run(format=OutputFormat.BOTH)
```

## HierarchicalReport Interface

### Class Definition

```python
@dataclass
class HierarchicalReport:
    """Hierarchical ICU handoff report."""

    report_id: str
    patient_id: str
    generated_at: datetime
    data_window: DataWindow
    event: EventSection
    assessments: AssessmentsSection
    next_steps: NextStepsSection
    investigation: InvestigationSection
    treatments: TreatmentsSection
    metadata: ReportMetadata

    def to_json(self, indent: int = 2) -> str:
        """Render report as JSON string."""
        ...

    def to_markdown(self) -> str:
        """Render report as Markdown string."""
        ...

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        ...
```

### to_json()

Renders the report as a JSON string.

**Signature**:
```python
def to_json(self, indent: int = 2) -> str
```

**Parameters**:
- `indent`: Number of spaces for JSON indentation (default: 2)

**Returns**:
- JSON string conforming to hierarchical-schema.md

**Example**:
```python
report = system.run(format=OutputFormat.HIERARCHICAL)
json_output = report.to_json()
# Save to file or send to API
```

### to_markdown()

Renders the report as a Markdown string.

**Signature**:
```python
def to_markdown(self) -> str
```

**Returns**:
- Markdown string with H2/H3/bullet hierarchy

**Example**:
```python
report = system.run(format=OutputFormat.HIERARCHICAL)
md_output = report.to_markdown()
# Display in Colab cell or save to file
print(md_output)
```

## HierarchicalFormatter Class

Utility class for building hierarchical reports from agent outputs.

### build_report()

**Signature**:
```python
@staticmethod
def build_report(
    agent_outputs: Dict[AgentRole, AgentOutput],
    emr_data: EMRDataSet,
    patient_id: str
) -> HierarchicalReport
```

**Parameters**:
- `agent_outputs`: Dictionary mapping agent roles to their outputs
- `emr_data`: EMR dataset for direct data extraction
- `patient_id`: Patient identifier

**Returns**:
- Complete HierarchicalReport instance

**Behavior**:
1. Creates report ID and timestamp
2. Calculates data windows based on current time
3. Iterates through each Level 1 section
4. For each Level 2 subsection:
   - Extracts relevant content from agent outputs
   - Supplements with direct EMR data where applicable
   - Applies missing data placeholders if needed
5. Collects metadata (timing, warnings)
6. Returns validated report

### extract_section()

**Signature**:
```python
@staticmethod
def extract_section(
    section_type: str,
    agent_outputs: Dict[AgentRole, AgentOutput],
    emr_data: EMRDataSet
) -> Level2Content
```

**Parameters**:
- `section_type`: Section identifier (e.g., "neurological", "labs")
- `agent_outputs`: Agent outputs for extraction
- `emr_data`: EMR data for supplementation

**Returns**:
- Level2Content with populated Level3Items

## Error Handling

### Invalid Format

```python
try:
    report = system.run(format="invalid")
except ValueError as e:
    print(f"Invalid format: {e}")
```

### Generation Failure with Fallback

```python
try:
    report = system.run(format=OutputFormat.HIERARCHICAL)
except RuntimeError as e:
    # Fall back to SBAR
    print(f"Hierarchical generation failed: {e}")
    print("Falling back to SBAR format...")
    report = system.run(format=OutputFormat.SBAR)
```

## Performance Contract

| Operation | Max Duration | Notes |
|-----------|--------------|-------|
| Format selection overhead | <1s | Enum check only |
| Hierarchical extraction | 15s | From agent outputs + EMR |
| JSON rendering | <2s | Serialization |
| Markdown rendering | <2s | String formatting |
| Total hierarchical pipeline | 90s | Including agent processing |

## Backward Compatibility

- `run()` with no arguments returns `SBARReport` (unchanged behavior)
- Existing code calling `run()` continues to work
- `SBARReport` class unchanged
- No changes to existing agent or synthesizer interfaces
