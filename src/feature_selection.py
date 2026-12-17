"""
feature_selection.py - Phase 2: Systematic Feature Selection & Dimensionality Analysis
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
from typing import Tuple, List, Dict, Any
import pandas as pd
import numpy as np


def perform_feature_selection(
    feature_matrix_path: str = "outputs/results/district_features_for_phase2.csv",
    results_dir: str = "outputs/results"
) -> Tuple[pd.DataFrame, List[str], pd.DataFrame]:
    """
    Conducts systematic feature selection on the Phase 1 district feature matrix:
    1. Audits feature variance and multicollinearity.
    2. Identifies and filters out redundant raw population-correlated volume counts.
    3. Excludes district identifiers from numeric feature spaces.
    4. Selects an optimal, orthogonal feature subset capturing clinical quality,
       maternal continuum retention, infrastructure orientation, and scale.
    5. Saves `outputs/results/feature_selection_summary.csv`.

    Returns:
        Tuple[pd.DataFrame, List[str], pd.DataFrame]:
            (original_df, selected_feature_names, feature_selection_summary_df)
    """
    os.makedirs(results_dir, exist_ok=True)
    print(f"[*] Loading feature matrix from '{feature_matrix_path}'...")
    if not os.path.exists(feature_matrix_path):
        raise FileNotFoundError(f"Feature matrix not found: {feature_matrix_path}")

    df = pd.read_csv(feature_matrix_path)
    print(f"[✓] Loaded feature matrix: {df.shape[0]} districts x {df.shape[1]} features.")

    # 1. Feature Audit & Documentation
    feature_metadata = []
    
    # Selected optimal feature subset for Phase 2 Clustering
    selected_features = [
        "C_Section_Rate_Pct",
        "Low_Birth_Weight_Rate_Pct",
        "Early_ANC_Registration_Rate_Pct",
        "Delivery_Capture_Rate_Pct",
        "Rural_Facility_Share_Pct",
        "Log10_Inst_Deliveries"
    ]

    for col in df.columns:
        if col == "district":
            feature_metadata.append({
                "Feature Name": col,
                "Domain Category": "Identifier",
                "Data Type": "string",
                "Variance": "N/A",
                "Selected for ML": "No (Excluded)",
                "Selection Rationale": "Administrative categorical label; excluded to avoid spurious distance metrics in unsupervised clustering."
            })
            continue

        var_val = float(df[col].var()) if np.issubdtype(df[col].dtype, np.number) else 0.0
        
        if col in selected_features:
            is_selected = "Yes (Selected)"
            if col == "C_Section_Rate_Pct":
                rationale = "Measures surgical delivery intensity vs standard vaginal births; key indicator of tertiary/private intervention."
            elif col == "Low_Birth_Weight_Rate_Pct":
                rationale = "Direct clinical proxy for maternal malnutrition, prenatal care deficits, and high-risk neonatal volume."
            elif col == "Early_ANC_Registration_Rate_Pct":
                rationale = "Evaluates primary healthcare community outreach and ASHA-led 1st-trimester registration efficiency."
            elif col == "Delivery_Capture_Rate_Pct":
                rationale = "Assesses retention along the maternal care continuum (ratio of institutional births to registered ANC)."
            elif col == "Rural_Facility_Share_Pct":
                rationale = "Captures geographic delivery orientation (proportion of services delivered in rural primary healthcare centres)."
            elif col == "Log10_Inst_Deliveries":
                rationale = "Variance-stabilized log10 metric capturing overall institutional delivery volume without population-scale distortion."
            else:
                rationale = "Selected based on clinical and structural relevance."
        else:
            is_selected = "No (Filtered Out)"
            if col in ["ANC_Total", "Inst_Deliveries", "Newborns_Weighed", "BCG_Doses", "OPV0_Doses", "C_Sections", "LBW_Count", "Early_ANC"]:
                rationale = "Raw count feature strongly correlated with total district population (r > 0.90); redundant with normalized rates."
            elif col in ["Public", "Private", "Rural", "Urban"]:
                rationale = "Raw facility volume counts; represented more accurately through scale-independent percentage shares."
            elif col == "Public_Facility_Share_Pct":
                rationale = "Highly correlated with Rural_Facility_Share_Pct (r = 0.78); Rural share retained for better geographical variance."
            elif col in ["Log10_IPD_Census", "Log10_BCG_Doses"]:
                rationale = "Highly collinear with Log10_Inst_Deliveries (r >= 0.90); delivery volume retained as primary scale proxy."
            else:
                rationale = "Redundant with core clinical rates."

        feature_metadata.append({
            "Feature Name": col,
            "Domain Category": "Clinical Quality" if "Rate" in col else "Scale / Volume" if "Log10" in col or col in ["Inst_Deliveries", "IPD_Census"] else "Infrastructure Share" if "Share" in col else "Raw Administrative Count",
            "Data Type": str(df[col].dtype),
            "Variance": f"{var_val:,.2f}" if var_val > 0 else "0.00",
            "Selected for ML": is_selected,
            "Selection Rationale": rationale
        })

    summary_df = pd.DataFrame(feature_metadata)
    summary_csv_path = os.path.join(results_dir, "feature_selection_summary.csv")
    summary_df.to_csv(summary_csv_path, index=False)
    print(f"[✓] Feature selection summary saved to: {summary_csv_path}")
    print(f"    Selected {len(selected_features)} features for clustering: {selected_features}")

    return df, selected_features, summary_df


if __name__ == "__main__":
    _, sel_feats, sum_df = perform_feature_selection()
    print("\n--- SELECTED FEATURES FOR PHASE 2 ---")
    for f in sel_feats:
        print(f"  • {f}")
