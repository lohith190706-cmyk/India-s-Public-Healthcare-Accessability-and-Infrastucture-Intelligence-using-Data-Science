"""
data_cleaning.py - Phase 1: Data Cleaning & Preprocessing Pipeline
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
from typing import Tuple, Dict, Any
import pandas as pd
import numpy as np


def clean_healthcare_data(raw_filepath: str = "data/raw/output.csv",
                          processed_dir: str = "data/processed",
                          results_dir: str = "outputs/results") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Executes an end-to-end justified data cleaning pipeline on the HMIS healthcare dataset.

    Cleaning Steps:
    1. Removes exact duplicate records with documented justification.
    2. Standardizes column names and strips surrounding whitespace.
    3. Standardizes district nomenclature using official LGD (Local Government Directory) 23 districts.
    4. Casts columns to appropriate and memory-efficient data types.
    5. Handles missing values without corrupting epidemiological zeroes:
       - Adds an explicit `is_reported` boolean flag.
       - Imputes missing `note` with 'Final / Standard Report'.
    6. Conducts boundary validation (confirms non-negativity).
    7. Exports cleaned dataset, data dictionary, and cleaning summary log.

    Returns:
        Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
            (cleaned_df, cleaning_summary_df, data_dictionary_df)
    """
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(results_dir, exist_ok=True)

    # 1. Load raw data
    print(f"[*] Step 1: Loading raw data from '{raw_filepath}'...")
    if not os.path.exists(raw_filepath):
        alt_path = os.path.join(
            "data/raw",
            "hmis_data_for_west_bengal_year_state_and_district_for_all_health_indicators_v1",
            "output.csv",
        )
        if os.path.exists(alt_path):
            raw_filepath = alt_path
        else:
            raise FileNotFoundError(f"Raw data file not found: {raw_filepath}")

    df = pd.read_csv(raw_filepath, low_memory=False)
    initial_rows, initial_cols = df.shape
    print(f"    Raw shape: {initial_rows:,} rows x {initial_cols} columns")

    cleaning_log = []

    # 2. Duplicate Detection and Handling
    print("[*] Step 2: Checking and handling duplicate records...")
    duplicate_mask = df.duplicated()
    num_duplicates = int(duplicate_mask.sum())
    print(f"    Found {num_duplicates:,} exact duplicate rows.")

    if num_duplicates > 0:
        df = df.drop_duplicates().copy()
        post_dedup_rows = len(df)
        cleaning_log.append({
            "Cleaning Step": "Duplicate Removal",
            "Affected Column(s)": "All columns (entire row match)",
            "Records Affected": num_duplicates,
            "Action Taken": "Dropped exact duplicates (keep='first')",
            "Justification": "Exact duplicates occurred due to multi-source extraction redundancy. Dropping avoids double-counting health metrics."
        })
        print(f"    [✓] Dropped {num_duplicates:,} duplicates. Remaining rows: {post_dedup_rows:,}")
    else:
        post_dedup_rows = len(df)
        cleaning_log.append({
            "Cleaning Step": "Duplicate Removal",
            "Affected Column(s)": "None",
            "Records Affected": 0,
            "Action Taken": "No duplicates found",
            "Justification": "Dataset was free of exact duplicate records."
        })

    # 3. Column Whitespace Standardization
    print("[*] Step 3: Standardizing column names...")
    original_cols = list(df.columns)
    df.columns = [col.strip() for col in df.columns]
    cleaning_log.append({
        "Cleaning Step": "Column Name Standardization",
        "Affected Column(s)": "All columns",
        "Records Affected": len(df),
        "Action Taken": "Stripped leading/trailing whitespace from column headers",
        "Justification": "Ensures programmatic consistency and prevents indexing errors caused by invisible whitespace."
    })

    # 4. District Standardization
    print("[*] Step 4: Standardizing administrative district naming...")
    # Clean text values in district fields
    df["district_as_per_source"] = df["district_as_per_source"].astype(str).str.strip()
    df["district_as_per_lgd"] = df["district_as_per_lgd"].astype(str).str.strip()
    
    # Create unified 'district' column mapped to LGD standard
    df["district"] = df["district_as_per_lgd"]
    unique_districts = df["district"].nunique()
    source_variations = df["district_as_per_source"].nunique()

    cleaning_log.append({
        "Cleaning Step": "District Nomenclature Standardization",
        "Affected Column(s)": "district_as_per_source -> district (LGD)",
        "Records Affected": len(df),
        "Action Taken": f"Mapped {source_variations} historical source spelling variations to {unique_districts} official LGD districts",
        "Justification": "Historical reporting contained archaic spelling variations (e.g. Maldah vs Malda, Hugli vs Hooghly, Barddhaman vs Purba Bardhaman). Harmonization enables longitudinal comparison."
    })
    print(f"    [✓] Standardized {source_variations} source variations into {unique_districts} standard LGD districts.")

    # 5. Missing Values Treatment
    print("[*] Step 5: Auditing and treating missing values with domain justification...")
    null_value_count = int(df["value"].isnull().sum())
    null_note_count = int(df["note"].isnull().sum())

    # Add is_reported tracking flag
    df["is_reported"] = df["value"].notna().astype(int)

    cleaning_log.append({
        "Cleaning Step": "Missing Value Handling: 'value'",
        "Affected Column(s)": "value",
        "Records Affected": null_value_count,
        "Action Taken": "Preserved NaN values; created explicit binary flag 'is_reported' (1=Reported, 0=Missing)",
        "Justification": "In HMIS epidemiological reporting, missing data denotes non-reporting or facility-level non-applicability. Replacing with 0 would create false zero-cases and corrupt rate metrics."
    })

    # Impute note with informative label
    df["note"] = df["note"].fillna("Final / Standard Report").astype(str).str.strip()
    cleaning_log.append({
        "Cleaning Step": "Missing Value Handling: 'note'",
        "Affected Column(s)": "note",
        "Records Affected": null_note_count,
        "Action Taken": "Imputed NaN with 'Final / Standard Report'",
        "Justification": "Raw note is only populated when marked provisional. Missing values represent finalized, validated HMIS administrative reports."
    })
    print(f"    [✓] 'value' missing ({null_value_count:,} rows) flagged via 'is_reported'. 'note' imputed as 'Final / Standard Report'.")

    # 6. Data Type Normalization
    print("[*] Step 6: Normalizing data types...")
    df["fiscal_year"] = df["fiscal_year"].astype(str).str.strip()
    df["state"] = df["state"].astype(str).str.strip()
    df["state_code"] = pd.to_numeric(df["state_code"], errors="coerce").astype("int64")
    df["district_lgd_code"] = pd.to_numeric(df["district_lgd_code"], errors="coerce").astype("int64")
    df["indicator_head"] = df["indicator_head"].astype(str).str.strip()
    df["indicator"] = df["indicator"].astype(str).str.strip()
    df["facility_category"] = df["facility_category"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()
    df["unit"] = df["unit"].astype(str).str.strip()
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    cleaning_log.append({
        "Cleaning Step": "Data Type Casting",
        "Affected Column(s)": "All columns",
        "Records Affected": len(df),
        "Action Taken": "Casted identifiers to int64, text fields to trimmed strings, 'value' to float64, and added integer flag 'is_reported'",
        "Justification": "Ensures numeric computations are exact and categorical grouping operations run reliably without type mismatch."
    })

    # 7. Sanity & Boundary Validation
    print("[*] Step 7: Validating value boundaries...")
    negative_values = int((df["value"] < 0).sum())
    if negative_values > 0:
        raise ValueError(f"Found {negative_values} invalid negative values in health indicator counts!")
    cleaning_log.append({
        "Cleaning Step": "Boundary & Sanity Validation",
        "Affected Column(s)": "value",
        "Records Affected": len(df),
        "Action Taken": "Validated non-negativity constraint (min value >= 0)",
        "Justification": "All indicators in this HMIS dataset represent positive counts (deliveries, headcounts, doses, tests)."
    })
    print(f"    [✓] All reported values strictly >= 0. Min: {df['value'].min()}, Max: {df['value'].max():,}")

    # 8. Reorder Columns Logically
    reordered_columns = [
        "fiscal_year",
        "state",
        "state_code",
        "district",
        "district_lgd_code",
        "district_as_per_source",
        "indicator_head",
        "indicator",
        "facility_category",
        "category",
        "value",
        "unit",
        "is_reported",
        "note"
    ]
    df = df[reordered_columns].copy()

    # 9. Build Data Dictionary
    data_dict_records = [
        {"column_name": "fiscal_year", "data_type": "string", "domain_category": "Temporal", "description": "Financial year of reporting (e.g., 2008-09 to 2021-22)."},
        {"column_name": "state", "data_type": "string", "domain_category": "Geographic", "description": "State name within India ('West Bengal')."},
        {"column_name": "state_code", "data_type": "int64", "domain_category": "Geographic", "description": "Official Census / MoHFW state identification code (19 for West Bengal)."},
        {"column_name": "district", "data_type": "string", "domain_category": "Geographic", "description": "Standardized district name as per Local Government Directory (LGD), 23 districts."},
        {"column_name": "district_lgd_code", "data_type": "int64", "domain_category": "Geographic", "description": "Official Ministry of Panchayati Raj / LGD unique district code."},
        {"column_name": "district_as_per_source", "data_type": "string", "domain_category": "Geographic", "description": "Original historical reporting name from the source administrative database."},
        {"column_name": "indicator_head", "data_type": "string", "domain_category": "Clinical / Programmatic", "description": "Broad healthcare functional section (e.g., Patient Services, Child Immunisation, ANC)."},
        {"column_name": "indicator", "data_type": "string", "domain_category": "Clinical / Programmatic", "description": "Specific measurable public health indicator (599 unique measures)."},
        {"column_name": "facility_category", "data_type": "string", "domain_category": "Infrastructure Tier", "description": "Facility breakdown: Public, Private, Rural, Urban, or Combined Total."},
        {"column_name": "category", "data_type": "string", "domain_category": "Demographic Sub-cohort", "description": "Age, clinical sub-type, or classification breakdown (e.g., Total, 6-14 yrs, Above 55 yrs)."},
        {"column_name": "value", "data_type": "float64", "domain_category": "Quantitative Metric", "description": "Observed quantitative count or volume in absolute numbers. NaN indicates non-reported."},
        {"column_name": "unit", "data_type": "string", "domain_category": "Measurement Unit", "description": "Unit of measurement ('value in Absolute Number')."},
        {"column_name": "is_reported", "data_type": "int64", "domain_category": "Data Quality Flag", "description": "Binary flag indicating reporting status (1 = value reported, 0 = non-reported / missing)."},
        {"column_name": "note", "data_type": "string", "domain_category": "Administrative Metadata", "description": "Reporting status annotation ('Final / Standard Report' vs 'value: data is provisional')."}
    ]
    data_dictionary_df = pd.DataFrame(data_dict_records)
    cleaning_summary_df = pd.DataFrame(cleaning_log)

    # 10. Save Outputs
    cleaned_csv_path = os.path.join(processed_dir, "cleaned_healthcare_data.csv")
    cleaning_summary_path = os.path.join(results_dir, "cleaning_summary.csv")
    data_dict_path = os.path.join(results_dir, "data_dictionary.csv")

    print(f"[*] Step 8: Saving cleaned dataset to '{cleaned_csv_path}'...")
    df.to_csv(cleaned_csv_path, index=False)
    print(f"    [✓] Cleaned dataset saved. Final size: {len(df):,} rows x {df.shape[1]} columns.")

    print(f"[*] Step 9: Saving cleaning summary to '{cleaning_summary_path}'...")
    cleaning_summary_df.to_csv(cleaning_summary_path, index=False)

    print(f"[*] Step 10: Saving data dictionary to '{data_dict_path}'...")
    data_dictionary_df.to_csv(data_dict_path, index=False)

    print("[✓] Data cleaning pipeline completed successfully.\n")
    return df, cleaning_summary_df, data_dictionary_df


if __name__ == "__main__":
    clean_healthcare_data()
