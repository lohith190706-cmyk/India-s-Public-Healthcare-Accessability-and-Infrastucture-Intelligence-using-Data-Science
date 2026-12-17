"""
data_preprocessing.py - Reusable Data Loading & Cleaning Module
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

from pathlib import Path
from typing import Tuple
import pandas as pd


def load_raw_dataset(filepath: Path) -> pd.DataFrame:
    """Load the original immutable HMIS dataset from 01_Dataset/raw_dataset.csv."""
    if not filepath.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {filepath}")
    return pd.read_csv(filepath, low_memory=False)


def clean_dataset(raw_df: pd.DataFrame, output_path: Path | None = None) -> pd.DataFrame:
    """
    Clean raw HMIS records following Phase 1 rules:
    - Drop exact duplicate rows.
    - Strip whitespace and standardize district names to LGD (23 districts).
    - Preserve missing 'value' entries as NaN with explicit 'is_reported' flag.
    - Impute missing 'note' as 'Final / Standard Report'.
    - Validate non-negativity of clinical counts (value >= 0).
    """
    df = raw_df.drop_duplicates().copy()
    df.columns = [c.strip() for c in df.columns]

    df["district_as_per_source"] = df["district_as_per_source"].astype(str).str.strip()
    df["district_as_per_lgd"] = df["district_as_per_lgd"].astype(str).str.strip()
    df["district"] = df["district_as_per_lgd"]

    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["is_reported"] = df["value"].notna().astype(int)
    df["note"] = df["note"].fillna("Final / Standard Report").astype(str).str.strip()

    if (df["value"] < 0).any():
        raise ValueError("Invalid negative values detected in clinical counts.")

    ordered_cols = [
        "fiscal_year", "state", "state_code", "district", "district_lgd_code",
        "district_as_per_source", "indicator_head", "indicator",
        "facility_category", "category", "value", "unit", "is_reported", "note"
    ]
    df = df[ordered_cols].copy()

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

    return df


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    raw = load_raw_dataset(root / "01_Dataset" / "raw_dataset.csv")
    cleaned = clean_dataset(raw)
    print(f"Raw shape: {raw.shape} -> Cleaned shape: {cleaned.shape}")
