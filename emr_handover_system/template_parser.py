"""
Template parser for routing and output templates.

This module handles parsing the template Excel file which contains:
- Agent Input sheet: Mapping between record_type and responsible agent
- Output (Template) sheet: Level 1/2/3 structure for handover output
"""

from typing import Optional

import pandas as pd


# Default routing rules when Agent Input sheet is not available or incomplete
DEFAULT_ROUTING_RULES = {
    # Medication-related -> Pharmacist
    "약물처방": "pharmacist",
    "투약기록": "pharmacist",
    "약물조정": "pharmacist",
    "처방": "pharmacist",

    # Nursing-related -> Nurse
    "간호기록": "nurse",
    "간호평가": "nurse",
    "활력징후": "nurse",
    "낙상평가": "nurse",
    "욕창평가": "nurse",
    "섭취배설": "nurse",
    "간호진단": "nurse",
    "간호중재": "nurse",

    # Medical/Diagnostic -> Doctor
    "진단": "doctor",
    "경과기록": "doctor",
    "수술기록": "doctor",
    "시술기록": "doctor",
    "영상검사": "doctor",
    "검사결과": "doctor",
    "협진": "doctor",
    "회진기록": "doctor",
    "입원기록": "doctor",
    "퇴원요약": "doctor",
    "입원초진": "doctor",
    "입원경과": "doctor",
}


class TemplateParser:
    """
    Parser for template Excel files.

    Expected Excel structure:
    - Sheet 'Agent Input': record_type -> agent mapping
    - Sheet 'Output (Template)': Level 1, Level 2, Level 3 columns
    """

    def __init__(self, file_path: str):
        """
        Initialize the template parser.

        Args:
            file_path: Path to the template Excel file
        """
        self.file_path = file_path
        self._routing_rules: dict[str, str] = {}
        self._template: dict = {}
        self._load_data()

    def _load_data(self) -> None:
        """Load data from the template Excel file."""
        try:
            xl = pd.ExcelFile(self.file_path, engine='openpyxl')
            sheet_names = xl.sheet_names

            # Load routing rules
            if 'Agent Input' in sheet_names:
                self._load_routing_rules(xl)
            else:
                print("Warning: 'Agent Input' sheet not found, using default routing rules")
                self._routing_rules = DEFAULT_ROUTING_RULES.copy()

            # Load output template
            if 'Output (Template)' in sheet_names:
                self._load_template(xl)
            else:
                print("Warning: 'Output (Template)' sheet not found")

        except Exception as e:
            print(f"Warning: Could not load template file: {e}")
            self._routing_rules = DEFAULT_ROUTING_RULES.copy()

    def _load_routing_rules(self, xl: pd.ExcelFile) -> None:
        """Load routing rules from Agent Input sheet."""
        df = xl.parse('Agent Input')

        # Expected columns: record_type, agent (or similar)
        # Try to identify columns
        record_type_col = None
        agent_col = None

        for col in df.columns:
            col_lower = str(col).lower()
            if 'record' in col_lower or 'type' in col_lower or '기록' in col_lower:
                record_type_col = col
            elif 'agent' in col_lower or '에이전트' in col_lower or '담당' in col_lower:
                agent_col = col

        if record_type_col is None or agent_col is None:
            # Assume first two columns are record_type and agent
            if len(df.columns) >= 2:
                record_type_col = df.columns[0]
                agent_col = df.columns[1]
            else:
                print("Warning: Could not identify columns in Agent Input sheet")
                self._routing_rules = DEFAULT_ROUTING_RULES.copy()
                return

        # Build routing rules
        for _, row in df.iterrows():
            record_type = str(row[record_type_col]).strip()
            agent = str(row[agent_col]).strip().lower()

            # Skip invalid entries
            if not record_type or record_type.lower() == 'nan':
                continue
            if not agent or agent == 'nan':
                continue

            # Normalize agent names
            if 'doctor' in agent or '의사' in agent or '의료' in agent:
                agent = 'doctor'
            elif 'nurse' in agent or '간호' in agent:
                agent = 'nurse'
            elif 'pharmacist' in agent or '약사' in agent or '약' in agent:
                agent = 'pharmacist'
            else:
                # Skip unknown agent types
                continue

            self._routing_rules[record_type] = agent

        # Add default rules for any missing types
        for record_type, agent in DEFAULT_ROUTING_RULES.items():
            if record_type not in self._routing_rules:
                self._routing_rules[record_type] = agent

    def _load_template(self, xl: pd.ExcelFile) -> None:
        """Load output template from Output (Template) sheet."""
        df = xl.parse('Output (Template)')

        # Expected columns: Level 1, Level 2, Level 3
        level1_col = None
        level2_col = None
        level3_col = None

        for col in df.columns:
            col_str = str(col)
            if 'Level 1' in col_str or 'level1' in col_str.lower():
                level1_col = col
            elif 'Level 2' in col_str or 'level2' in col_str.lower():
                level2_col = col
            elif 'Level 3' in col_str or 'level3' in col_str.lower():
                level3_col = col

        if level1_col is None:
            # Try to use first three columns
            if len(df.columns) >= 3:
                level1_col = df.columns[0]
                level2_col = df.columns[1]
                level3_col = df.columns[2]
            else:
                print("Warning: Could not identify Level columns in template")
                return

        # Build hierarchical template structure
        current_level1 = None
        current_level2 = None

        for _, row in df.iterrows():
            l1 = row.get(level1_col)
            l2 = row.get(level2_col) if level2_col else None
            l3 = row.get(level3_col) if level3_col else None

            # Clean up values
            l1 = str(l1).strip() if pd.notna(l1) else None
            l2 = str(l2).strip() if pd.notna(l2) else None
            l3 = str(l3).strip() if pd.notna(l3) else None

            # Update current levels
            if l1 and l1 != 'nan':
                current_level1 = l1
                if current_level1 not in self._template:
                    self._template[current_level1] = {}

            if l2 and l2 != 'nan' and current_level1:
                current_level2 = l2
                if current_level2 not in self._template[current_level1]:
                    self._template[current_level1][current_level2] = []

            if l3 and l3 != 'nan' and current_level1 and current_level2:
                self._template[current_level1][current_level2].append(l3)

    def get_routing_rules(self) -> dict[str, str]:
        """
        Get the routing rules mapping.

        Returns:
            Dictionary mapping record_type to agent name
        """
        return self._routing_rules.copy()

    def get_template(self) -> dict:
        """
        Get the output template structure.

        Returns:
            Nested dictionary with Level 1 -> Level 2 -> [Level 3] structure
        """
        return self._template.copy()

    def get_agent_for_record_type(self, record_type: str) -> str:
        """
        Get the responsible agent for a record type.

        Uses routing rules first, then falls back to keyword matching.

        Args:
            record_type: The record type to look up

        Returns:
            Agent name ('doctor', 'nurse', or 'pharmacist')
        """
        # Handle NaN or empty values
        if record_type is None or (isinstance(record_type, float) and pd.isna(record_type)):
            return 'doctor'  # Default to doctor for unknown types

        record_type = str(record_type).strip()
        if not record_type or record_type.lower() == 'nan':
            return 'doctor'  # Default to doctor for unknown types

        # Check exact match
        if record_type in self._routing_rules:
            return self._routing_rules[record_type]

        # Fallback to keyword matching
        record_type_lower = record_type.lower()

        # Medication keywords
        if any(kw in record_type_lower for kw in ['약', 'med', 'drug', '처방', '투약']):
            return 'pharmacist'

        # Nursing keywords
        if any(kw in record_type_lower for kw in ['간호', 'nurs', '활력', 'vital', '낙상', '욕창']):
            return 'nurse'

        # Default to doctor for medical records
        return 'doctor'

    def route_records(self, records: list[dict]) -> dict[str, list[dict]]:
        """
        Route records to appropriate agents.

        Args:
            records: List of EMR records

        Returns:
            Dictionary with agent names as keys and lists of records as values
        """
        routed = {
            'doctor': [],
            'nurse': [],
            'pharmacist': []
        }

        for record in records:
            record_type = record.get('record_type', '')
            agent = self.get_agent_for_record_type(record_type)
            routed[agent].append(record)

        return routed

    def get_template_categories(self) -> list[dict]:
        """
        Get a flat list of all template categories.

        Returns:
            List of dicts with level1, level2, level3 keys
        """
        categories = []
        for level1, level2_dict in self._template.items():
            for level2, level3_list in level2_dict.items():
                for level3 in level3_list:
                    categories.append({
                        'level1': level1,
                        'level2': level2,
                        'level3': level3
                    })
        return categories


def load_template_from_file(file_path: str) -> TemplateParser:
    """
    Factory function to create a template parser.

    Args:
        file_path: Path to the template Excel file

    Returns:
        Configured TemplateParser instance
    """
    return TemplateParser(file_path)


def get_default_template() -> dict:
    """
    Get the default template structure for handover output.

    Returns:
        Default template dictionary
    """
    return {
        "환자상태": {
            "진단": ["주진단", "부진단", "감별진단"],
            "활력징후": ["현재상태", "추이"],
            "신경학적상태": ["의식수준", "신경학적소견"],
            "검사결과": ["혈액검사", "영상검사", "특수검사"]
        },
        "안전": {
            "낙상": ["위험도", "예방조치"],
            "욕창": ["위험도", "피부상태"],
            "감염": ["격리여부", "주의사항"]
        },
        "치료": {
            "치료계획": ["현재치료", "향후계획"],
            "시술수술": ["시행됨", "예정됨"],
            "협진": ["요청됨", "결과"]
        },
        "약물": {
            "현재약물": ["주요약물", "PRN약물"],
            "고위험약물": ["항응고제", "인슐린", "마약성진통제", "항생제"],
            "주의사항": ["용량조절", "상호작용", "모니터링"]
        },
        "간호": {
            "간호문제": ["현재문제", "중재계획"],
            "라인튜브": ["유지중", "관리사항"],
            "섭취배설": ["I/O현황", "특이사항"],
            "이동성": ["거동능력", "보조기구"]
        },
        "인수인계": {
            "주의사항": ["안전관련", "처치관련"],
            "확인필요": ["미확인정보", "보류사항"]
        }
    }
