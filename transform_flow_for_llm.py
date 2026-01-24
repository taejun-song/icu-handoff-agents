#!/usr/bin/env python3
"""
Transform Flow.xlsx into LLM-friendly formats.

Outputs:
  1. flow_long.csv - Long format (one row per observation)
  2. flow_summary.md - Markdown summary for LLM context
  3. flow_by_category.json - JSON grouped by category
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

import numpy as np
import pandas as pd


class FlowTransformer:
    """Transform Flow.xlsx into LLM-friendly formats."""

    # Measurement categories and their labels
    CATEGORIES = {
        'vital': {
            'labels': ['SBP', 'DBP', 'HR', 'PR', 'RR', 'RR(연동)', 'BT', 'SpO2'],
            'units': {'SBP': 'mmHg', 'DBP': 'mmHg', 'HR': 'bpm', 'PR': 'bpm',
                     'RR': '/min', 'RR(연동)': '/min', 'BT': '°C', 'SpO2': '%'},
            'display_names': {'SBP': '수축기혈압', 'DBP': '이완기혈압', 'HR': '심박수',
                            'PR': '맥박', 'RR': '호흡수', 'BT': '체온', 'SpO2': '산소포화도'}
        },
        'neuro': {
            'labels': ['Rt/Lt pupil size', '동공모양(Rt/Lt)', 'Rt/Lt light reflex',
                      'Muscle Power Rt/Lt arm', 'Muscle Power Rt/Lt leg',
                      'E(eye)/V(verbal)/M(motor)'],
            'units': {},
            'display_names': {
                'Rt/Lt pupil size': '동공크기(R/L)',
                '동공모양(Rt/Lt)': '동공모양',
                'Rt/Lt light reflex': '대광반사',
                'Muscle Power Rt/Lt arm': '상지근력(R/L)',
                'Muscle Power Rt/Lt leg': '하지근력(R/L)',
                'E(eye)/V(verbal)/M(motor)': 'GCS'
            }
        },
        'io': {
            'labels': ['정맥주입', '총섭취량', '유치도뇨', '총소변량', '총배설량', '경구'],
            'units': {'정맥주입': 'mL', '총섭취량': 'mL', '유치도뇨': 'mL',
                     '총소변량': 'mL', '총배설량': 'mL', '경구': 'mL'},
            'display_names': {}
        },
        'assessment': {
            'labels': ['의식수준(AVPU)', 'Sedation Scale', 'CAM-ICU',
                      'NRS(8세 이상) 수 개념 유', '신체보호대 적용', 'BST'],
            'units': {'BST': 'mg/dL'},
            'display_names': {
                '의식수준(AVPU)': '의식수준',
                'Sedation Scale': '진정점수',
                'CAM-ICU': 'CAM-ICU(섬망)',
                'NRS(8세 이상) 수 개념 유': '통증점수(NRS)',
                '신체보호대 적용': '억제대',
                'BST': '혈당'
            }
        }
    }

    def __init__(self, flow_path: str, output_dir: str = "transformed"):
        self.flow_path = flow_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def parse_flow(self) -> List[Dict[str, Any]]:
        """Parse Flow.xlsx into list of observations."""
        df = pd.read_excel(self.flow_path, sheet_name='Sheet1', header=None)

        # Find date section boundaries
        date_sections = []
        for i in range(len(df)):
            val = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ''
            if val.startswith('(') and '2024' in val:
                date_str = val.strip('() ').split()[0]
                date_sections.append((i, pd.to_datetime(date_str)))

        all_observations = []

        for section_idx, (date_row, base_date) in enumerate(date_sections):
            # Find section end
            if section_idx + 1 < len(date_sections):
                section_end = date_sections[section_idx + 1][0]
            else:
                section_end = len(df)

            # Find time row - look for row with time values in columns
            time_row_idx = None
            for check_row in range(date_row + 1, min(date_row + 5, section_end)):
                # Check if this row has time objects in columns
                row_vals = df.iloc[check_row, 1:10]
                time_count = sum(1 for v in row_vals if isinstance(v, (pd.Timestamp, datetime)) or
                                (hasattr(v, 'hour') and hasattr(v, 'minute')))
                if time_count >= 3:
                    time_row_idx = check_row
                    break

            if time_row_idx is None:
                # Try row with "구분" - times are in that same row
                for check_row in range(date_row + 1, min(date_row + 5, section_end)):
                    if str(df.iloc[check_row, 0]) == '구분':
                        time_row_idx = check_row
                        break

            if time_row_idx is None:
                time_row_idx = date_row + 1 if date_row > 0 else 2

            time_row = df.iloc[time_row_idx, 1:]

            # Build label map for this section
            label_map = {}
            for i in range(date_row, section_end):
                label = df.iloc[i, 0]
                if pd.notna(label):
                    label_map[str(label)] = i

            # Process each time column
            for col_idx, time_val in enumerate(time_row):
                if pd.isna(time_val):
                    continue

                # Parse time
                try:
                    if isinstance(time_val, str):
                        parts = time_val.replace(':', ' ').split()
                        hours, minutes = int(parts[0]), int(parts[1]) if len(parts) > 1 else 0
                    else:
                        hours, minutes = time_val.hour, time_val.minute
                    record_dt = base_date.replace(hour=hours, minute=minutes)
                except:
                    continue

                actual_col = col_idx + 1

                # Extract all measurements for this time point
                for category, config in self.CATEGORIES.items():
                    for label in config['labels']:
                        if label in label_map:
                            row_idx = label_map[label]
                            try:
                                value = df.iloc[row_idx, actual_col]
                                if pd.notna(value) and str(value).strip() != '':
                                    obs = {
                                        'record_datetime': record_dt,
                                        'date': record_dt.strftime('%Y-%m-%d'),
                                        'time': record_dt.strftime('%H:%M'),
                                        'category': category,
                                        'measurement': label,
                                        'measurement_kr': config['display_names'].get(label, label),
                                        'value': str(value).strip(),
                                        'unit': config['units'].get(label, '')
                                    }
                                    all_observations.append(obs)
                            except:
                                pass

        return all_observations

    def to_long_csv(self, observations: List[Dict]) -> pd.DataFrame:
        """Convert to long format CSV."""
        df = pd.DataFrame(observations)
        df = df.sort_values(['record_datetime', 'category', 'measurement'])
        return df[['record_datetime', 'date', 'time', 'category',
                   'measurement', 'measurement_kr', 'value', 'unit']]

    def to_markdown_summary(self, observations: List[Dict]) -> str:
        """Generate markdown summary for LLM context."""
        df = pd.DataFrame(observations)

        lines = []
        lines.append("# Flow Sheet 요약 (임상관찰기록)\n")

        # Get date range
        dates = df['date'].unique()
        lines.append(f"**기간**: {min(dates)} ~ {max(dates)}\n")

        # === VITALS SECTION ===
        lines.append("\n## 1. 활력징후 (Vital Signs)\n")

        vitals = df[df['category'] == 'vital'].copy()
        if not vitals.empty:
            # Summary statistics
            lines.append("### 요약 통계\n")
            lines.append("| 항목 | 최소 | 최대 | 평균 | 단위 |")
            lines.append("|------|------|------|------|------|")

            for measurement in ['SBP', 'DBP', 'HR', 'BT', 'SpO2']:
                subset = vitals[vitals['measurement'] == measurement]['value']
                if not subset.empty:
                    try:
                        numeric = pd.to_numeric(subset, errors='coerce').dropna()
                        if not numeric.empty:
                            unit = self.CATEGORIES['vital']['units'].get(measurement, '')
                            display = self.CATEGORIES['vital']['display_names'].get(measurement, measurement)
                            lines.append(f"| {display} | {numeric.min():.1f} | {numeric.max():.1f} | {numeric.mean():.1f} | {unit} |")
                    except:
                        pass

            # Key observations
            lines.append("\n### 주요 소견\n")

            # Check for hypertension
            sbp_vals = pd.to_numeric(vitals[vitals['measurement'] == 'SBP']['value'], errors='coerce').dropna()
            if not sbp_vals.empty:
                if sbp_vals.max() > 160:
                    lines.append(f"- ⚠️ **혈압 불안정**: SBP {sbp_vals.min():.0f}-{sbp_vals.max():.0f} mmHg")
                elif sbp_vals.max() > 140:
                    lines.append(f"- 혈압 경계: SBP {sbp_vals.min():.0f}-{sbp_vals.max():.0f} mmHg")

            # Check for fever
            temp_vals = pd.to_numeric(vitals[vitals['measurement'] == 'BT']['value'], errors='coerce').dropna()
            if not temp_vals.empty:
                if temp_vals.max() >= 38.0:
                    lines.append(f"- ⚠️ **발열**: 최고 체온 {temp_vals.max():.1f}°C")
                elif temp_vals.max() >= 37.5:
                    lines.append(f"- 미열: 최고 체온 {temp_vals.max():.1f}°C")

            # SpO2
            spo2_vals = pd.to_numeric(vitals[vitals['measurement'] == 'SpO2']['value'], errors='coerce').dropna()
            if not spo2_vals.empty:
                if spo2_vals.min() < 94:
                    lines.append(f"- ⚠️ **저산소증**: SpO2 {spo2_vals.min():.0f}%")
                else:
                    lines.append(f"- 산소포화도 유지: {spo2_vals.min():.0f}-{spo2_vals.max():.0f}%")

            # Recent vitals table
            lines.append("\n### 최근 활력징후 (최근 10건)\n")
            lines.append("| 시간 | SBP | DBP | HR | Temp | SpO2 |")
            lines.append("|------|-----|-----|----|----- |------|")

            # Pivot recent vitals
            recent_times = sorted(vitals['record_datetime'].unique())[-10:]
            for dt in recent_times:
                time_data = vitals[vitals['record_datetime'] == dt]
                row = {'time': dt.strftime('%m-%d %H:%M')}
                for m in ['SBP', 'DBP', 'HR', 'BT', 'SpO2']:
                    val = time_data[time_data['measurement'] == m]['value'].values
                    row[m] = val[0] if len(val) > 0 else '-'
                lines.append(f"| {row['time']} | {row.get('SBP', '-')} | {row.get('DBP', '-')} | {row.get('HR', '-')} | {row.get('BT', '-')} | {row.get('SpO2', '-')} |")

        # === NEURO SECTION ===
        lines.append("\n## 2. 신경학적 평가 (Neurological Assessment)\n")

        neuro = df[df['category'] == 'neuro'].copy()
        if not neuro.empty:
            lines.append("### 최근 신경학적 소견\n")
            lines.append("| 시간 | GCS | 동공(R/L) | 대광반사 | 상지근력(R/L) | 하지근력(R/L) |")
            lines.append("|------|-----|-----------|----------|---------------|---------------|")

            recent_times = sorted(neuro['record_datetime'].unique())[-8:]
            for dt in recent_times:
                time_data = neuro[neuro['record_datetime'] == dt]
                row = {'time': dt.strftime('%m-%d %H:%M')}

                for m, col in [('E(eye)/V(verbal)/M(motor)', 'GCS'),
                              ('Rt/Lt pupil size', 'Pupil'),
                              ('Rt/Lt light reflex', 'Reflex'),
                              ('Muscle Power Rt/Lt arm', 'Arm'),
                              ('Muscle Power Rt/Lt leg', 'Leg')]:
                    val = time_data[time_data['measurement'] == m]['value'].values
                    row[col] = val[0] if len(val) > 0 else '-'

                lines.append(f"| {row['time']} | {row.get('GCS', '-')} | {row.get('Pupil', '-')} | {row.get('Reflex', '-')} | {row.get('Arm', '-')} | {row.get('Leg', '-')} |")

        # === ASSESSMENT SECTION ===
        lines.append("\n## 3. 기타 평가 (Other Assessments)\n")

        assess = df[df['category'] == 'assessment'].copy()
        if not assess.empty:
            # Sedation/Delirium
            sedation = assess[assess['measurement'] == 'Sedation Scale']
            if not sedation.empty:
                lines.append(f"### 진정 상태 (Sedation Scale)")
                for _, row in sedation.iterrows():
                    lines.append(f"- {row['time']}: {row['value']}")

            cam = assess[assess['measurement'] == 'CAM-ICU']
            if not cam.empty:
                lines.append(f"\n### 섬망 평가 (CAM-ICU)")
                for _, row in cam.iterrows():
                    lines.append(f"- {row['time']}: {row['value']}")

            # Pain
            pain = assess[assess['measurement'] == 'NRS(8세 이상) 수 개념 유']
            if not pain.empty:
                lines.append(f"\n### 통증 (NRS)")
                for _, row in pain.iterrows():
                    lines.append(f"- {row['time']}: {row['value']}")

            # BST
            bst = assess[assess['measurement'] == 'BST']
            if not bst.empty:
                bst_vals = pd.to_numeric(bst['value'], errors='coerce').dropna()
                if not bst_vals.empty:
                    lines.append(f"\n### 혈당 (BST)")
                    lines.append(f"- 범위: {bst_vals.min():.0f} - {bst_vals.max():.0f} mg/dL")

        # === I/O SECTION ===
        lines.append("\n## 4. 섭취/배설 (I/O)\n")

        io = df[df['category'] == 'io'].copy()
        if not io.empty:
            lines.append("| 시간 | 정맥주입 | 경구 | 총섭취량 | 소변량 | 총배설량 |")
            lines.append("|------|----------|------|----------|--------|----------|")

            recent_times = sorted(io['record_datetime'].unique())[-6:]
            for dt in recent_times:
                time_data = io[io['record_datetime'] == dt]
                row = {'time': dt.strftime('%m-%d %H:%M')}
                for m in ['정맥주입', '경구', '총섭취량', '유치도뇨', '총배설량']:
                    val = time_data[time_data['measurement'] == m]['value'].values
                    row[m] = val[0] if len(val) > 0 else '-'
                lines.append(f"| {row['time']} | {row.get('정맥주입', '-')} | {row.get('경구', '-')} | {row.get('총섭취량', '-')} | {row.get('유치도뇨', '-')} | {row.get('총배설량', '-')} |")

        return '\n'.join(lines)

    def to_json(self, observations: List[Dict]) -> Dict:
        """Convert to JSON grouped by category."""
        df = pd.DataFrame(observations)

        result = {
            'metadata': {
                'source': self.flow_path,
                'generated_at': datetime.now().isoformat(),
                'date_range': {
                    'start': df['date'].min(),
                    'end': df['date'].max()
                },
                'total_observations': len(df)
            },
            'categories': {}
        }

        for category in df['category'].unique():
            cat_df = df[df['category'] == category]
            result['categories'][category] = {
                'count': len(cat_df),
                'measurements': list(cat_df['measurement'].unique()),
                'data': cat_df.to_dict('records')
            }

        return result

    def transform_all(self):
        """Transform Flow.xlsx to all formats."""
        print(f"Parsing {self.flow_path}...")
        observations = self.parse_flow()
        print(f"  Found {len(observations)} observations")

        # Long CSV
        long_df = self.to_long_csv(observations)
        csv_path = self.output_dir / "flow_long.csv"
        long_df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"  Saved flow_long.csv ({len(long_df)} rows)")

        # Markdown summary
        md_summary = self.to_markdown_summary(observations)
        md_path = self.output_dir / "flow_summary.md"
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(md_summary)
        print(f"  Saved flow_summary.md")

        # JSON
        json_data = self.to_json(observations)
        json_path = self.output_dir / "flow_by_category.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2, default=str)
        print(f"  Saved flow_by_category.json")

        return observations


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Transform Flow.xlsx for LLM')
    parser.add_argument('--flow', default='Flow.xlsx', help='Path to Flow.xlsx')
    parser.add_argument('--output-dir', default='transformed', help='Output directory')

    args = parser.parse_args()

    transformer = FlowTransformer(args.flow, args.output_dir)
    transformer.transform_all()

    print("\nTransformation complete!")


if __name__ == '__main__':
    main()
