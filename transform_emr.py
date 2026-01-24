#!/usr/bin/env python3
"""
EMR Data Transformation Script

Transforms emr_input.xlsx and Flow.xlsx into standardized CSV files
for the ICU Handoff Multi-Agent System.

Input Files:
  - emr_input.xlsx: Contains 입원경과, 검체검사, 처방, 간호일지, 욕창위험도평가, 간호활동수행기록
  - Flow.xlsx: Contains vitals and clinical observations in transposed format

Output Files:
  - transformed/admission.csv: Admission notes and clinical history
  - transformed/labs.csv: Laboratory results
  - transformed/orders.csv: Medical orders (medications, procedures)
  - transformed/nursing_notes.csv: Nursing observations and interventions
  - transformed/vitals.csv: Vital signs time series
  - transformed/assessments.csv: Neurological and other assessments
  - transformed/io_records.csv: Intake/Output records

Usage:
  python transform_emr.py [--emr-input emr_input.xlsx] [--flow Flow.xlsx] [--output-dir transformed]
"""

import argparse
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


class EMRTransformer:
    """Transforms raw EMR Excel files into standardized CSV format."""

    # Row labels to extract from Flow.xlsx for each category
    VITAL_LABELS = ['SBP', 'DBP', 'HR', 'PR', 'RR', 'RR(연동)', 'BT', 'SpO2', 'mean BP(연동)', 'ASBP', 'ADBP', 'mean ABP']
    NEURO_LABELS = ['Rt/Lt pupil size', '동공모양(Rt/Lt)', 'Rt/Lt light reflex',
                    'Muscle Power Rt/Lt arm', 'Muscle Power Rt/Lt leg', 'E(eye)/V(verbal)/M(motor)']
    IO_LABELS = ['정맥주입', '총섭취량', '유치도뇨', '총소변량', '총배설량', '총배설량+총배액량', '경구']
    ASSESSMENT_LABELS = ['의식수준(AVPU)', 'Sedation Scale', 'CAM-ICU', 'NRS(8세 이상) 수 개념 유',
                         '신체보호대 적용', 'BST', 'cooling 적용']

    def __init__(self, emr_input_path: str, flow_path: str, output_dir: str = "transformed"):
        """Initialize transformer with input file paths.

        Args:
            emr_input_path: Path to emr_input.xlsx
            flow_path: Path to Flow.xlsx
            output_dir: Directory for output CSV files
        """
        self.emr_input_path = emr_input_path
        self.flow_path = flow_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def transform_all(self) -> Dict[str, pd.DataFrame]:
        """Transform all data and save to CSV files.

        Returns:
            Dictionary of transformed DataFrames
        """
        print(f"Transforming EMR data...")
        print(f"  Input: {self.emr_input_path}, {self.flow_path}")
        print(f"  Output: {self.output_dir}/")

        results = {}

        # Transform emr_input.xlsx sheets
        results['admission'] = self.transform_admission()
        results['labs'] = self.transform_labs()
        results['orders'] = self.transform_orders()
        results['nursing_notes'] = self.transform_nursing_notes()

        # Transform Flow.xlsx
        flow_data = self.transform_flow()
        results['vitals'] = flow_data['vitals']
        results['assessments'] = flow_data['assessments']
        results['io_records'] = flow_data['io_records']

        # Save all to CSV
        for name, df in results.items():
            output_path = self.output_dir / f"{name}.csv"
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"  Saved {name}.csv ({len(df)} rows)")

        # Create summary
        self._create_summary(results)

        return results

    def transform_admission(self) -> pd.DataFrame:
        """Transform 입원경과 sheet to admission.csv."""
        df = pd.read_excel(self.emr_input_path, sheet_name='입원경과')

        # Standardize columns
        df = df.rename(columns={
            'record_type': 'record_type',
            'record_datetime': 'record_datetime',
            'section': 'section',
            'content': 'content'
        })

        # Parse datetime
        df['record_datetime'] = pd.to_datetime(df['record_datetime'], errors='coerce')

        # Add category based on section
        def categorize_section(section):
            if section in ['Present Illness', 'Past History', 'Social History', 'Family History']:
                return 'history'
            elif section in ['Physical Examination', 'Review Of System']:
                return 'examination'
            elif section in ['Assessment', '소견']:
                return 'assessment'
            elif section in ['Plan', '소견 및 계획']:
                return 'plan'
            else:
                return 'other'

        df['category'] = df['section'].apply(categorize_section)

        return df[['record_datetime', 'record_type', 'section', 'category', 'content']]

    def transform_labs(self) -> pd.DataFrame:
        """Transform 검체검사 sheet to labs.csv."""
        df = pd.read_excel(self.emr_input_path, sheet_name='검체검사')

        # Standardize columns
        df = df.rename(columns={
            'record_datetime': 'record_datetime',
            '검사명': 'test_category',
            '검체명': 'specimen',
            '항목': 'test_name',
            '검사결과': 'result',
            '참고치': 'reference_range'
        })

        # Parse datetime
        df['record_datetime'] = pd.to_datetime(df['record_datetime'], errors='coerce')

        # Add flag for abnormal results
        def check_abnormal(row):
            result = str(row['result']).strip()
            ref = str(row['reference_range']).strip()

            if result in ['', 'nan', 'NaN', 'None']:
                return ''
            if '+' in result and ref.lower() in ['negative', '', 'nan']:
                return 'abnormal'
            if ref == '' or ref == 'nan':
                return ''

            # Try numeric comparison
            try:
                val = float(result.replace(',', ''))
                # Parse reference range like "4 ~ 10"
                if '~' in ref:
                    parts = ref.replace(' ', '').split('~')
                    low = float(parts[0].split()[0])
                    high = float(parts[1].split()[0])
                    if val < low:
                        return 'L'
                    elif val > high:
                        return 'H'
            except:
                pass

            return ''

        df['flag'] = df.apply(check_abnormal, axis=1)

        return df[['record_datetime', 'test_category', 'specimen', 'test_name', 'result', 'reference_range', 'flag']]

    def transform_orders(self) -> pd.DataFrame:
        """Transform 처방 sheet to orders.csv."""
        df = pd.read_excel(self.emr_input_path, sheet_name='처방')

        # Standardize columns
        df = df.rename(columns={
            'record_datetime': 'record_datetime',
            'category': 'order_type',
            'content': 'content'
        })

        # Parse datetime
        df['record_datetime'] = pd.to_datetime(df['record_datetime'], errors='coerce')

        # Translate order types
        type_map = {
            '행위처방': 'procedure',
            '약물처방': 'medication',
            '검사처방': 'lab_order',
            'Text': 'note'
        }
        df['order_type_en'] = df['order_type'].map(type_map).fillna('other')

        # Extract drug name for medications
        def extract_drug(content):
            if '(' in content:
                # Extract text inside parentheses
                start = content.rfind('(')
                end = content.rfind(')')
                if start < end:
                    return content[start+1:end]
            return ''

        df['drug_name'] = df.apply(
            lambda r: extract_drug(r['content']) if r['order_type'] == '약물처방' else '',
            axis=1
        )

        return df[['record_datetime', 'order_type', 'order_type_en', 'content', 'drug_name']]

    def transform_nursing_notes(self) -> pd.DataFrame:
        """Transform 간호일지 and 간호활동수행기록 to nursing_notes.csv."""
        # Load both sheets
        nursing_df = pd.read_excel(self.emr_input_path, sheet_name='간호일지')
        activity_df = pd.read_excel(self.emr_input_path, sheet_name='간호활동수행기록')

        # Also load 욕창위험도평가
        pressure_df = pd.read_excel(self.emr_input_path, sheet_name='욕창위험도평가')

        # Standardize nursing notes
        nursing_df = nursing_df.rename(columns={'contents': 'content'})
        nursing_df['note_type'] = 'observation'
        nursing_df['source'] = '간호일지'

        # Standardize activity records
        activity_df['note_type'] = 'activity'
        activity_df['source'] = '간호활동수행기록'
        # Combine content and section
        activity_df['content'] = activity_df['content'] + ' (' + activity_df['section'].astype(str) + ')'

        # Standardize pressure ulcer assessment
        pressure_df['note_type'] = 'assessment'
        pressure_df['source'] = '욕창위험도평가'
        pressure_df['content'] = pressure_df['section'].astype(str) + ': ' + pressure_df['content'].astype(str)
        if 'score' in pressure_df.columns:
            pressure_df.loc[pressure_df['score'].notna(), 'content'] += ' (score: ' + pressure_df['score'].astype(str) + ')'

        # Combine all
        combined = pd.concat([
            nursing_df[['record_datetime', 'record_type', 'content', 'note_type', 'source']],
            activity_df[['record_datetime', 'record_type', 'content', 'note_type', 'source']],
            pressure_df[['record_datetime', 'record_type', 'content', 'note_type', 'source']]
        ], ignore_index=True)

        # Parse datetime
        combined['record_datetime'] = pd.to_datetime(combined['record_datetime'], errors='coerce')

        # Sort by datetime
        combined = combined.sort_values('record_datetime').reset_index(drop=True)

        # Categorize content
        def categorize_content(content):
            content_lower = str(content).lower()
            if any(x in content for x in ['GCS', '의식수준', 'Glasgow', '동공']):
                return 'neuro'
            elif any(x in content for x in ['통증', 'NRS', 'pain', '두통']):
                return 'pain'
            elif any(x in content for x in ['체온', 'BT', '발열', 'fever']):
                return 'vital'
            elif any(x in content for x in ['욕창', 'redness', '피부']):
                return 'skin'
            elif any(x in content for x in ['억제대', 'restraint', '낙상']):
                return 'safety'
            elif any(x in content for x in ['투여', '주입', 'infusion', 'IV']):
                return 'medication'
            else:
                return 'general'

        combined['category'] = combined['content'].apply(categorize_content)

        return combined

    def transform_flow(self) -> Dict[str, pd.DataFrame]:
        """Transform Flow.xlsx to vitals, assessments, and io_records.

        Flow.xlsx structure:
        - Row 0: Header "임상관찰기록"
        - Row 1: Date marker "(2024-09-10 00:00:00)"
        - Row 2: Time columns
        - Rows 3+: Data rows with row labels in column 0
        - Multiple date sections (rows 89, 176 mark new dates)

        Returns:
            Dictionary with 'vitals', 'assessments', 'io_records' DataFrames
        """
        df = pd.read_excel(self.flow_path, sheet_name='Sheet1', header=None)

        # Find date section boundaries
        date_rows = []
        for i in range(len(df)):
            val = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ''
            if val.startswith('(') and '2024' in val:
                date_str = val.strip('() ').split()[0]
                date_rows.append((i, pd.to_datetime(date_str)))

        # Process each date section
        vitals_records = []
        assessment_records = []
        io_records = []

        for section_idx, (date_row, base_date) in enumerate(date_rows):
            # Find end of this section
            if section_idx + 1 < len(date_rows):
                section_end = date_rows[section_idx + 1][0]
            else:
                section_end = len(df)

            # Time row is 1 row after date row (or 2 for first section)
            time_row_idx = date_row + 1 if date_row > 0 else 2

            # Get time columns
            time_row = df.iloc[time_row_idx, 1:]

            # Build row label to index mapping for this section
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

                    record_datetime = base_date.replace(hour=hours, minute=minutes)
                except:
                    continue

                actual_col = col_idx + 1

                # Extract vitals
                vital_record = {'record_datetime': record_datetime}
                for label in self.VITAL_LABELS:
                    if label in label_map:
                        row_idx = label_map[label]
                        try:
                            value = df.iloc[row_idx, actual_col]
                            if pd.notna(value):
                                vital_record[label] = value
                        except:
                            pass

                if len(vital_record) > 1:  # Has at least one vital
                    vitals_records.append(vital_record)

                # Extract neurological assessments
                assess_record = {'record_datetime': record_datetime}
                for label in self.NEURO_LABELS + self.ASSESSMENT_LABELS:
                    if label in label_map:
                        row_idx = label_map[label]
                        try:
                            value = df.iloc[row_idx, actual_col]
                            if pd.notna(value):
                                assess_record[label] = value
                        except:
                            pass

                if len(assess_record) > 1:
                    assessment_records.append(assess_record)

                # Extract I/O records
                io_record = {'record_datetime': record_datetime}
                for label in self.IO_LABELS:
                    if label in label_map:
                        row_idx = label_map[label]
                        try:
                            value = df.iloc[row_idx, actual_col]
                            if pd.notna(value):
                                io_record[label] = value
                        except:
                            pass

                if len(io_record) > 1:
                    io_records.append(io_record)

        # Create DataFrames
        vitals_df = pd.DataFrame(vitals_records)
        assess_df = pd.DataFrame(assessment_records)
        io_df = pd.DataFrame(io_records)

        # Standardize vitals columns
        if not vitals_df.empty:
            vitals_df = self._standardize_vitals(vitals_df)

        return {
            'vitals': vitals_df,
            'assessments': assess_df,
            'io_records': io_df
        }

    def _standardize_vitals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize vital signs column names."""
        # Map to standard names
        rename_map = {
            'SBP': 'sbp',
            'DBP': 'dbp',
            'HR': 'hr',
            'PR': 'pulse',
            'RR': 'rr',
            'RR(연동)': 'rr_monitor',
            'BT': 'temp',
            'SpO2': 'spo2',
            'mean BP(연동)': 'map',
            'ASBP': 'asbp',
            'ADBP': 'adbp',
            'mean ABP': 'mean_abp'
        }

        df = df.rename(columns=rename_map)

        # Convert numeric columns
        numeric_cols = ['sbp', 'dbp', 'hr', 'pulse', 'rr', 'rr_monitor', 'temp', 'spo2', 'map', 'asbp', 'adbp', 'mean_abp']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # Use HR if available, otherwise pulse
        if 'hr' in df.columns and 'pulse' in df.columns:
            df['hr'] = df['hr'].fillna(df['pulse'])
        elif 'pulse' in df.columns and 'hr' not in df.columns:
            df['hr'] = df['pulse']

        # Use RR(연동) if RR is missing
        if 'rr' in df.columns and 'rr_monitor' in df.columns:
            df['rr'] = df['rr'].fillna(df['rr_monitor'])
        elif 'rr_monitor' in df.columns and 'rr' not in df.columns:
            df['rr'] = df['rr_monitor']

        # Ensure standard columns exist
        standard_cols = ['record_datetime', 'sbp', 'dbp', 'hr', 'rr', 'temp', 'spo2', 'map']
        for col in standard_cols:
            if col not in df.columns:
                df[col] = np.nan

        # Sort by datetime
        df = df.sort_values('record_datetime').reset_index(drop=True)

        # Select and order columns
        output_cols = ['record_datetime', 'sbp', 'dbp', 'hr', 'rr', 'temp', 'spo2', 'map', 'asbp', 'adbp', 'mean_abp']
        available_cols = [c for c in output_cols if c in df.columns]

        return df[available_cols]

    def _create_summary(self, results: Dict[str, pd.DataFrame]) -> None:
        """Create a summary markdown file."""
        summary_path = self.output_dir / "README.md"

        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("# Transformed EMR Data\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            f.write("## Files\n\n")
            f.write("| File | Rows | Description |\n")
            f.write("|------|------|-------------|\n")

            descriptions = {
                'admission': 'Admission notes, history, assessment, plan',
                'labs': 'Laboratory results with reference ranges and flags',
                'orders': 'Medical orders (medications, procedures, labs)',
                'nursing_notes': 'Nursing observations, activities, assessments',
                'vitals': 'Vital signs time series (SBP, DBP, HR, RR, Temp, SpO2)',
                'assessments': 'Neurological and clinical assessments',
                'io_records': 'Intake/Output records'
            }

            for name, df in results.items():
                f.write(f"| {name}.csv | {len(df)} | {descriptions.get(name, '')} |\n")

            f.write("\n## Data Overview\n\n")

            # Vitals summary
            if 'vitals' in results and not results['vitals'].empty:
                vitals = results['vitals']
                f.write("### Vital Signs Summary\n\n")
                f.write("| Vital | Min | Max | Mean |\n")
                f.write("|-------|-----|-----|------|\n")
                for col in ['sbp', 'dbp', 'hr', 'temp', 'spo2']:
                    if col in vitals.columns and vitals[col].notna().any():
                        f.write(f"| {col.upper()} | {vitals[col].min():.1f} | {vitals[col].max():.1f} | {vitals[col].mean():.1f} |\n")

            # Labs with abnormal flags
            if 'labs' in results:
                labs = results['labs']
                abnormal = labs[labs['flag'].isin(['H', 'L', 'abnormal'])]
                if not abnormal.empty:
                    f.write("\n### Abnormal Lab Results\n\n")
                    f.write("| Test | Result | Reference | Flag |\n")
                    f.write("|------|--------|-----------|------|\n")
                    for _, row in abnormal.head(20).iterrows():
                        f.write(f"| {row['test_name']} | {row['result']} | {row['reference_range']} | {row['flag']} |\n")

        print(f"  Saved README.md (summary)")


def main():
    parser = argparse.ArgumentParser(description='Transform EMR Excel files to CSV')
    parser.add_argument('--emr-input', default='emr_input.xlsx', help='Path to emr_input.xlsx')
    parser.add_argument('--flow', default='Flow.xlsx', help='Path to Flow.xlsx')
    parser.add_argument('--output-dir', default='transformed', help='Output directory')

    args = parser.parse_args()

    if not os.path.exists(args.emr_input):
        print(f"Error: {args.emr_input} not found")
        return 1

    if not os.path.exists(args.flow):
        print(f"Error: {args.flow} not found")
        return 1

    transformer = EMRTransformer(args.emr_input, args.flow, args.output_dir)
    transformer.transform_all()

    print("\nTransformation complete!")
    return 0


if __name__ == '__main__':
    exit(main())
