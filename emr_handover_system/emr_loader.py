"""
EMR data loader for Excel files.

This module handles loading and parsing EMR data from Excel files,
including date filtering for the 5-day window.
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple

import pandas as pd


class EMRLoader:
    """
    Loader for EMR data from Excel files.

    Expected Excel structure:
    - Sheet name: 'events'
    - Columns: record_type, record_datetime, author_dept, consult_dept, section, content
    """

    REQUIRED_COLUMNS = [
        'record_type',
        'record_datetime',
        'author_dept',
        'section',
        'content'
    ]

    OPTIONAL_COLUMNS = [
        'consult_dept'
    ]

    def __init__(self, file_path: str):
        """
        Initialize the EMR loader.

        Args:
            file_path: Path to the Excel file
        """
        self.file_path = file_path
        self._df: Optional[pd.DataFrame] = None
        self._load_data()

    def _load_data(self) -> None:
        """Load data from the Excel file."""
        try:
            self._df = pd.read_excel(
                self.file_path,
                sheet_name='events',
                engine='openpyxl'
            )
        except ValueError:
            # Try loading first sheet if 'events' doesn't exist
            self._df = pd.read_excel(
                self.file_path,
                sheet_name=0,
                engine='openpyxl'
            )

        self._validate_columns()
        self._parse_dates()

    def _validate_columns(self) -> None:
        """Validate that required columns exist."""
        if self._df is None:
            raise ValueError("No data loaded")

        missing_cols = []
        for col in self.REQUIRED_COLUMNS:
            if col not in self._df.columns:
                missing_cols.append(col)

        if missing_cols:
            raise ValueError(
                f"Missing required columns: {', '.join(missing_cols)}. "
                f"Available columns: {', '.join(self._df.columns)}"
            )

        # Add optional columns if missing
        for col in self.OPTIONAL_COLUMNS:
            if col not in self._df.columns:
                self._df[col] = None

    def _parse_dates(self) -> None:
        """Parse datetime column to datetime objects."""
        if self._df is None:
            return

        self._df['record_datetime'] = pd.to_datetime(
            self._df['record_datetime'],
            errors='coerce'
        )

        # Drop rows with invalid dates
        invalid_count = self._df['record_datetime'].isna().sum()
        if invalid_count > 0:
            print(f"Warning: {invalid_count} records with invalid dates will be excluded")
            self._df = self._df.dropna(subset=['record_datetime'])

    def get_all_records(self) -> list[dict]:
        """
        Get all EMR records as a list of dictionaries.

        Returns:
            List of record dictionaries
        """
        if self._df is None:
            return []

        return self._df.to_dict(orient='records')

    def get_date_range(self) -> Tuple[Optional[datetime], Optional[datetime]]:
        """
        Get the date range of records.

        Returns:
            Tuple of (min_date, max_date)
        """
        if self._df is None or self._df.empty:
            return None, None

        min_date = self._df['record_datetime'].min()
        max_date = self._df['record_datetime'].max()

        return min_date.to_pydatetime(), max_date.to_pydatetime()

    def get_records_in_window(
        self,
        window_start: Optional[datetime] = None,
        window_end: Optional[datetime] = None,
        window_days: int = 5
    ) -> list[dict]:
        """
        Get records within a specified time window.

        Args:
            window_start: Start of window (if None, calculated from window_end - window_days)
            window_end: End of window (if None, uses max record_datetime)
            window_days: Number of days in window (default 5)

        Returns:
            List of record dictionaries within the window
        """
        if self._df is None or self._df.empty:
            return []

        # Determine window end
        if window_end is None:
            window_end = self._df['record_datetime'].max().to_pydatetime()

        # Determine window start
        if window_start is None:
            window_start = window_end - timedelta(days=window_days)

        # Filter records
        mask = (
            (self._df['record_datetime'] >= window_start) &
            (self._df['record_datetime'] <= window_end)
        )
        filtered_df = self._df[mask].copy()

        # Sort by datetime
        filtered_df = filtered_df.sort_values('record_datetime')

        return filtered_df.to_dict(orient='records')

    def get_record_types(self) -> list[str]:
        """
        Get unique record types.

        Returns:
            List of unique record type values
        """
        if self._df is None:
            return []

        return self._df['record_type'].dropna().unique().tolist()

    def get_records_by_type(self, record_type: str) -> list[dict]:
        """
        Get records of a specific type.

        Args:
            record_type: The record type to filter by

        Returns:
            List of matching record dictionaries
        """
        if self._df is None:
            return []

        filtered = self._df[self._df['record_type'] == record_type]
        return filtered.to_dict(orient='records')

    def get_record_count(self) -> int:
        """Get total number of records."""
        if self._df is None:
            return 0
        return len(self._df)

    def get_summary(self) -> dict:
        """
        Get a summary of the EMR data.

        Returns:
            Dictionary with summary statistics
        """
        if self._df is None:
            return {"error": "No data loaded"}

        min_date, max_date = self.get_date_range()

        return {
            "total_records": len(self._df),
            "record_types": self.get_record_types(),
            "date_range": {
                "start": min_date.isoformat() if min_date else None,
                "end": max_date.isoformat() if max_date else None
            },
            "departments": self._df['author_dept'].dropna().unique().tolist(),
            "sections": self._df['section'].dropna().unique().tolist()
        }


def load_emr_from_file(file_path: str) -> EMRLoader:
    """
    Factory function to create an EMR loader.

    Args:
        file_path: Path to the Excel file

    Returns:
        Configured EMRLoader instance
    """
    return EMRLoader(file_path)


def filter_records_by_window(
    records: list[dict],
    window_start: datetime,
    window_end: datetime
) -> list[dict]:
    """
    Filter a list of records by time window.

    Args:
        records: List of record dictionaries
        window_start: Start of window
        window_end: End of window

    Returns:
        Filtered list of records
    """
    filtered = []
    for record in records:
        record_dt = record.get('record_datetime')
        if record_dt is None:
            continue

        # Handle both datetime objects and strings
        if isinstance(record_dt, str):
            record_dt = datetime.fromisoformat(record_dt)
        elif hasattr(record_dt, 'to_pydatetime'):
            record_dt = record_dt.to_pydatetime()

        if window_start <= record_dt <= window_end:
            filtered.append(record)

    return sorted(filtered, key=lambda x: x.get('record_datetime', datetime.min))


def format_datetime_for_display(dt: datetime) -> str:
    """
    Format datetime for display in Korean format.

    Args:
        dt: Datetime object

    Returns:
        Formatted string
    """
    if dt is None:
        return "미상"
    return dt.strftime("%Y-%m-%d %H:%M")
