"""
statistical_analysis.py - Phase 1: Descriptive & District/Year-wise Statistical Analysis
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
from typing import Dict, Any, Tuple
import pandas as pd
import numpy as np
from scipy import stats


def run_statistical_analysis(
    cleaned_filepath: str = "data/processed/cleaned_healthcare_data.csv",
    results_dir: str = "outputs/results"
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Computes rigorous statistical summaries on the cleaned HMIS healthcare dataset:
    1. Global descriptive statistics (mean, median, mode, std, IQR, skewness, min, max).
    2. Fiscal year-wise longitudinal trends.
    3. District-wise healthcare service delivery comparisons across 23 LGD districts.
    4. Facility category breakdown (Public, Private, Rural, Urban).
    5. Core clinical indicators (C-Section rate, Low Birth Weight rate, Early ANC rate).

    Saves:
    - outputs/results/analysis_summary.csv
    - outputs/results/district_health_profile.csv
    - outputs/results/yearly_trends_summary.csv

    Returns:
        Tuple of (global_stats_df, yearly_stats_df, district_stats_df, district_clinical_df)
    """
    os.makedirs(results_dir, exist_ok=True)

    print(f"[*] Loading cleaned dataset from '{cleaned_filepath}'...")
    if not os.path.exists(cleaned_filepath):
        raise FileNotFoundError(f"Cleaned dataset not found at '{cleaned_filepath}'. Run data_cleaning.py first.")

    df = pd.read_csv(cleaned_filepath, low_memory=False)
    print(f"[✓] Loaded dataset with {len(df):,} records.")

    # 1. Global Descriptive Statistics
    print("[*] Computing global descriptive statistics...")
    reported_vals = df.loc[df["is_reported"] == 1, "value"]

    # Compute mode
    val_mode_res = stats.mode(reported_vals, keepdims=False)
    val_mode = float(val_mode_res.mode) if hasattr(val_mode_res, "mode") else float(val_mode_res[0])

    q25 = float(reported_vals.quantile(0.25))
    q50 = float(reported_vals.median())
    q75 = float(reported_vals.quantile(0.75))
    iqr = q75 - q25

    global_stats = {
        "Metric": [
            "Total Observations (Records)",
            "Reported Observations (Non-null)",
            "Unreported / Inapplicable Observations (NaN)",
            "Reporting Completeness (%)",
            "Zero Count Observations",
            "Zero Count Percentage (%)",
            "Mean",
            "Median (50th Percentile)",
            "Mode",
            "Standard Deviation",
            "Variance",
            "Minimum",
            "25th Percentile (Q1)",
            "75th Percentile (Q3)",
            "Interquartile Range (IQR)",
            "Maximum",
            "Skewness (Fisher-Pearson)",
            "Kurtosis"
        ],
        "Value": [
            f"{len(df):,}",
            f"{len(reported_vals):,}",
            f"{int(df['value'].isna().sum()):,}",
            f"{(len(reported_vals) / len(df) * 100):.2f}%",
            f"{int((reported_vals == 0).sum()):,}",
            f"{((reported_vals == 0).sum() / len(reported_vals) * 100):.2f}%",
            f"{reported_vals.mean():,.2f}",
            f"{q50:,.2f}",
            f"{val_mode:,.2f}",
            f"{reported_vals.std():,.2f}",
            f"{reported_vals.var():,.2f}",
            f"{reported_vals.min():,.2f}",
            f"{q25:,.2f}",
            f"{q75:,.2f}",
            f"{iqr:,.2f}",
            f"{reported_vals.max():,.2f}",
            f"{reported_vals.skew():.4f}",
            f"{reported_vals.kurt():.4f}"
        ]
    }
    global_stats_df = pd.DataFrame(global_stats)

    # 2. Year-wise Statistical Summary
    print("[*] Computing year-wise longitudinal trends...")
    yearly_grp = df[df["is_reported"] == 1].groupby("fiscal_year")["value"]
    yearly_stats = yearly_grp.agg(
        Total_Records="count",
        Total_Service_Volume="sum",
        Mean_Volume="mean",
        Median_Volume="median",
        Std_Dev="std",
        Min="min",
        Max="max"
    ).reset_index()

    yearly_stats["Total_Service_Volume"] = yearly_stats["Total_Service_Volume"].round(0)
    yearly_stats["Mean_Volume"] = yearly_stats["Mean_Volume"].round(2)
    yearly_stats["Median_Volume"] = yearly_stats["Median_Volume"].round(2)
    yearly_stats["Std_Dev"] = yearly_stats["Std_Dev"].round(2)

    # 3. District-wise Statistical Summary
    print("[*] Computing district-wise healthcare service delivery comparisons...")
    dist_grp = df[df["is_reported"] == 1].groupby("district")["value"]
    district_stats = dist_grp.agg(
        Reported_Indicators="count",
        Total_Healthcare_Events="sum",
        Mean_Event_Count="mean",
        Median_Event_Count="median",
        Std_Dev="std",
        Max_Single_Event="max"
    ).reset_index()

    district_stats = district_stats.sort_values("Total_Healthcare_Events", ascending=False).reset_index(drop=True)
    district_stats["Total_Healthcare_Events"] = district_stats["Total_Healthcare_Events"].round(0)
    district_stats["Mean_Event_Count"] = district_stats["Mean_Event_Count"].round(2)
    district_stats["Median_Event_Count"] = district_stats["Median_Event_Count"].round(2)
    district_stats["Std_Dev"] = district_stats["Std_Dev"].round(2)

    # 4. Core Clinical & Health Indicators Across Districts (Combined Facility Total)
    print("[*] Computing district clinical indicator profiles (ANC, Deliveries, C-Sections, LBW)...")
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

    district_clinical = filtered_sub.pivot_table(
        index="district",
        columns="metric",
        values="value",
        aggfunc="sum",
        fill_value=0
    ).reset_index()

    # Derived clinical performance ratios
    district_clinical["C_Section_Rate_Pct"] = np.where(
        district_clinical["Inst_Deliveries"] > 0,
        (district_clinical["C_Sections"] / district_clinical["Inst_Deliveries"] * 100).round(2),
        0.0
    )
    district_clinical["LBW_Rate_Pct"] = np.where(
        district_clinical["Newborns_Weighed"] > 0,
        (district_clinical["LBW_Count"] / district_clinical["Newborns_Weighed"] * 100).round(2),
        0.0
    )
    district_clinical["Early_ANC_Rate_Pct"] = np.where(
        district_clinical["ANC_Total"] > 0,
        (district_clinical["Early_ANC"] / district_clinical["ANC_Total"] * 100).round(2),
        0.0
    )

    # Sort by total institutional deliveries
    district_clinical = district_clinical.sort_values("Inst_Deliveries", ascending=False).reset_index(drop=True)

    # 5. Export Output Tables
    print(f"[*] Saving statistical outputs to '{results_dir}'...")
    analysis_summary_path = os.path.join(results_dir, "analysis_summary.csv")
    district_profile_path = os.path.join(results_dir, "district_health_profile.csv")
    yearly_trends_path = os.path.join(results_dir, "yearly_trends_summary.csv")

    global_stats_df.to_csv(analysis_summary_path, index=False)
    district_clinical.to_csv(district_profile_path, index=False)
    yearly_stats.to_csv(yearly_trends_path, index=False)

    print(f"[✓] Saved global analysis summary: {analysis_summary_path}")
    print(f"[✓] Saved district health profile: {district_profile_path}")
    print(f"[✓] Saved yearly trends summary: {yearly_trends_path}")
    print("[✓] Statistical analysis completed successfully.\n")

    return global_stats_df, yearly_stats, district_stats, district_clinical


if __name__ == "__main__":
    global_df, year_df, dist_df, clin_df = run_statistical_analysis()
    print("--- GLOBAL STATISTICAL SUMMARY ---")
    print(global_df.to_string(index=False))
    print("\n--- TOP 5 DISTRICTS BY INSTITUTIONAL DELIVERIES ---")
    print(clin_df[["district", "Inst_Deliveries", "C_Section_Rate_Pct", "LBW_Rate_Pct", "Early_ANC_Rate_Pct"]].head(5).to_string(index=False))
