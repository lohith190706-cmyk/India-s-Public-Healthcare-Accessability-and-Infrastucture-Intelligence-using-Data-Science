"""
data_loader.py - Phase 1: Data Loading & Initial Inspection Module
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


def load_raw_data(filepath: str = "data/raw/output.csv") -> pd.DataFrame:
    """
    Loads the raw healthcare dataset from the specified CSV path.
    Preserves original data and avoids altering data types prematurely.

    Parameters:
        filepath (str): Relative or absolute path to the raw CSV file.

    Returns:
        pd.DataFrame: Raw dataset.
    """
    if not os.path.exists(filepath):
        # Fallback check inside subdirectory if extracted there
        alt_path = os.path.join(
            "data/raw",
            "hmis_data_for_west_bengal_year_state_and_district_for_all_health_indicators_v1",
            "output.csv",
        )
        if os.path.exists(alt_path):
            filepath = alt_path
        else:
            raise FileNotFoundError(
                f"Raw dataset not found at '{filepath}'. Please ensure 'output.csv' is in 'data/raw/'."
            )

    print(f"[*] Loading raw dataset from: {filepath}")
    df = pd.read_csv(filepath, low_memory=False)
    print(f"[✓] Successfully loaded raw dataset. Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


def inspect_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Performs comprehensive technical inspection of the loaded dataset.

    Parameters:
        df (pd.DataFrame): Dataset to inspect.

    Returns:
        Dict[str, Any]: Dictionary containing inspection metrics.
    """
    rows, cols = df.shape
    columns = list(df.columns)
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}
    missing_counts = df.isnull().sum().to_dict()
    missing_pcts = ((df.isnull().sum() / len(df)) * 100).round(2).to_dict()
    duplicate_count = int(df.duplicated().sum())

    numeric_cols = list(df.select_dtypes(include=[np.number]).columns)
    categorical_cols = list(df.select_dtypes(include=["object", "category", "string", "str"]).columns)

    fiscal_years = sorted(df["fiscal_year"].dropna().unique().tolist()) if "fiscal_year" in df.columns else []
    districts = sorted(df["district_as_per_lgd"].dropna().unique().tolist()) if "district_as_per_lgd" in df.columns else []
    indicator_heads = df["indicator_head"].dropna().unique().tolist() if "indicator_head" in df.columns else []

    inspection_results = {
        "rows": rows,
        "columns": columns,
        "num_columns": cols,
        "dtypes": dtypes,
        "missing_counts": missing_counts,
        "missing_pcts": missing_pcts,
        "duplicate_rows": duplicate_count,
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
        "fiscal_years": fiscal_years,
        "num_fiscal_years": len(fiscal_years),
        "districts": districts,
        "num_districts": len(districts),
        "num_indicator_heads": len(indicator_heads),
        "total_unique_indicators": df["indicator"].nunique() if "indicator" in df.columns else 0,
    }
    return inspection_results


def load_processed_data(filepath: str = "data/processed/cleaned_healthcare_data.csv") -> pd.DataFrame:
    """
    Loads the cleaned and processed dataset for statistical analysis and EDA.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Cleaned dataset not found at '{filepath}'. Please run data cleaning first.")
    print(f"[*] Loading processed dataset from: {filepath}")
    df = pd.read_csv(filepath, low_memory=False)
    print(f"[✓] Loaded processed dataset. Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


if __name__ == "__main__":
    raw_df = load_raw_data()
    info = inspect_dataset(raw_df)
    print("\n--- DATASET INSPECTION SUMMARY ---")
    print(f"Total Rows: {info['rows']:,}")
    print(f"Total Columns: {info['num_columns']}")
    print(f"Fiscal Years ({info['num_fiscal_years']}): {info['fiscal_years']}")
    print(f"Official LGD Districts ({info['num_districts']}): {info['districts'][:5]}... (and 18 more)")
    print(f"Exact Duplicate Rows: {info['duplicate_rows']:,}")
    print(f"Unique Health Indicators: {info['total_unique_indicators']:,}")
