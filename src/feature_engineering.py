"""
feature_engineering.py - Phase 1: Feature Engineering for Phase 2 ML Readiness
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
from typing import Tuple
import pandas as pd
import numpy as np


def engineer_district_features(
    cleaned_filepath: str = "data/processed/cleaned_healthcare_data.csv",
    results_dir: str = "outputs/results"
) -> pd.DataFrame:
    """
    Transforms the cleaned long-format HMIS dataset into a standardized district-level
    feature matrix tailored specifically for Phase 2 Machine Learning (Clustering, PCA,
    and Streamlit interactive intelligence dashboard).

    Feature Engineering Rationales:
    1. Clinical Quality & Efficiency Rates:
       - `C_Section_Rate_Pct`: Captures tertiary/surgical intervention intensity.
       - `Low_Birth_Weight_Rate_Pct`: Measures neonatal & prenatal nutritional vulnerability.
       - `Early_ANC_Registration_Rate_Pct`: Assesses primary healthcare community outreach.
       - `Institutional_Delivery_Capture_Rate_Pct`: Evaluates maternal health continuum retention.
    2. Infrastructure & Service Volume Ratios:
       - `Public_Facility_Service_Share_Pct`: Degree of public sector dependency.
       - `Rural_Facility_Service_Share_Pct`: Rural vs urban delivery orientation.
    3. Variance Stabilization for Distance-Based Clustering:
       - `Log_Institutional_Deliveries`: Log10-transformed hospital births.
       - `Log_Inpatient_Census`: Log10-transformed midnight bed headcount.

    Outputs:
        outputs/results/district_features_for_phase2.csv

    Returns:
        pd.DataFrame: Engineered feature matrix (23 rows x N features).
    """
    os.makedirs(results_dir, exist_ok=True)
    print(f"[*] Loading data for feature engineering from '{cleaned_filepath}'...")
    df = pd.read_csv(cleaned_filepath, low_memory=False)

    # 1. Core Clinical Indicators from Combined Total Category
    tot_cat = "Public and Private Facilities OR Rural and Urban Facilities"
    combined_df = df[df["facility_category"] == tot_cat]

    inds_map = {
        "Number of Institutional Deliveries conducted (Including C-Sections)": "Inst_Deliveries",
        "Total C -Section deliveries performed": "C_Sections",
        "Number of newborns weighed at birth": "Newborns_Weighed",
        "Number of newborns having weight less than 2.5 kg": "LBW_Count",
        "Total number of pregnant women registered for ANC": "ANC_Total",
        "Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)": "Early_ANC",
        "Child immunisation - BCG": "BCG_Doses",
        "Child immunisation - OPV 0 (Birth Dose)": "OPV0_Doses",
        "In-Patient Head Count at midnight": "IPD_Census"
    }

    filtered_sub = combined_df[combined_df["indicator"].isin(inds_map.keys())].copy()
    filtered_sub["metric"] = filtered_sub["indicator"].map(inds_map)

    district_pivot = filtered_sub.pivot_table(
        index="district",
        columns="metric",
        values="value",
        aggfunc="sum",
        fill_value=0
    ).reset_index()

    # 2. Facility Tier Distribution (Public vs Private, Rural vs Urban)
    # Compute facility category totals per district
    fac_df = df[(df["is_reported"] == 1) & (df["facility_category"].isin(["Public", "Private", "Rural", "Urban"]))]
    fac_pivot = fac_df.pivot_table(
        index="district",
        columns="facility_category",
        values="value",
        aggfunc="sum",
        fill_value=0
    ).reset_index()

    # Merge pivots
    features_df = pd.merge(district_pivot, fac_pivot, on="district", how="left")

    # 3. Derived Rate Features (Normalized, Scale-Independent)
    # C-Section Rate (%)
    features_df["C_Section_Rate_Pct"] = np.where(
        features_df["Inst_Deliveries"] > 0,
        (features_df["C_Sections"] / features_df["Inst_Deliveries"] * 100).round(2),
        0.0
    )

    # Low Birth Weight Rate (%)
    features_df["Low_Birth_Weight_Rate_Pct"] = np.where(
        features_df["Newborns_Weighed"] > 0,
        (features_df["LBW_Count"] / features_df["Newborns_Weighed"] * 100).round(2),
        0.0
    )

    # Early ANC Registration Rate (%)
    features_df["Early_ANC_Registration_Rate_Pct"] = np.where(
        features_df["ANC_Total"] > 0,
        (features_df["Early_ANC"] / features_df["ANC_Total"] * 100).round(2),
        0.0
    )

    # Institutional Delivery Capture Rate (% of ANC who delivered in institution)
    features_df["Delivery_Capture_Rate_Pct"] = np.where(
        features_df["ANC_Total"] > 0,
        (features_df["Inst_Deliveries"] / features_df["ANC_Total"] * 100).round(2),
        0.0
    )

    # Public Facility Service Share (%)
    pub_pvt_sum = features_df["Public"] + features_df["Private"]
    features_df["Public_Facility_Share_Pct"] = np.where(
        pub_pvt_sum > 0,
        (features_df["Public"] / pub_pvt_sum * 100).round(2),
        0.0
    )

    # Rural Facility Service Share (%)
    rur_urb_sum = features_df["Rural"] + features_df["Urban"]
    features_df["Rural_Facility_Share_Pct"] = np.where(
        rur_urb_sum > 0,
        (features_df["Rural"] / rur_urb_sum * 100).round(2),
        0.0
    )

    # 4. Variance Stabilization via Log Transformations (Crucial for Phase 2 K-Means / Clustering)
    features_df["Log10_Inst_Deliveries"] = np.log10(features_df["Inst_Deliveries"] + 1).round(4)
    features_df["Log10_IPD_Census"] = np.log10(features_df["IPD_Census"] + 1).round(4)
    features_df["Log10_BCG_Doses"] = np.log10(features_df["BCG_Doses"] + 1).round(4)

    # 5. Export Feature Engineering Matrix
    feature_csv_path = os.path.join(results_dir, "district_features_for_phase2.csv")
    features_df.to_csv(feature_csv_path, index=False)
    print(f"[✓] Successfully saved engineered feature matrix to '{feature_csv_path}'")
    print(f"    Feature matrix shape: {features_df.shape[0]} districts x {features_df.shape[1]} features")

    return features_df


if __name__ == "__main__":
    feat_df = engineer_district_features()
    print("\n--- SAMPLE ENGINEERED FEATURES (TOP 5 DISTRICTS) ---")
    cols_to_show = [
        "district",
        "C_Section_Rate_Pct",
        "Low_Birth_Weight_Rate_Pct",
        "Early_ANC_Registration_Rate_Pct",
        "Public_Facility_Share_Pct",
        "Log10_Inst_Deliveries"
    ]
    print(feat_df[cols_to_show].head().to_string(index=False))
