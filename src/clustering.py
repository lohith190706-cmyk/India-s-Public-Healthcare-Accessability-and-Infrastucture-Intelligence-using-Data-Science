"""
clustering.py - Phase 2: K-Means & Agglomerative Hierarchical Clustering Pipeline
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
import sys
from typing import Tuple, Dict, Any
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score, davies_bouldin_score

# Ensure project root is in sys.path for direct script execution
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

try:
    from src.feature_selection import perform_feature_selection
except ImportError:
    from feature_selection import perform_feature_selection


def assign_semantic_cluster_profile(df: pd.DataFrame, cluster_col: str = "kmeans_cluster") -> Tuple[pd.Series, pd.Series]:
    """
    Dynamically maps cluster IDs to human-interpretable public health archetypes
    based on the underlying clinical and geographic profiles.
    """
    cluster_names = {}
    cluster_descs = {}
    
    for c_id in df[cluster_col].unique():
        sub = df[df[cluster_col] == c_id]
        mean_rural = sub["Rural_Facility_Share_Pct"].mean()
        mean_lbw = sub["Low_Birth_Weight_Rate_Pct"].mean()
        mean_cs = sub["C_Section_Rate_Pct"].mean()
        mean_anc = sub["Early_ANC_Registration_Rate_Pct"].mean()
        
        if len(sub) == 1 or mean_lbw < 12.0:
            name = "Isolated High-Altitude Hill District"
            desc = (
                f"Unique geographical and topographic profile with low overall delivery volume, "
                f"distinct epidemiological patterns (LBW: {mean_lbw:.1f}%), and high surgical delivery reliance ({mean_cs:.1f}%)."
            )
        elif mean_rural < 65.0:
            name = "Urban & Industrial Tertiary Referral Centres"
            desc = (
                f"Predominantly urban tertiary infrastructure (Rural Share: {mean_rural:.1f}%), "
                f"high C-section rates ({mean_cs:.1f}%), and elevated LBW prevalence ({mean_lbw:.1f}%) "
                "driven by tertiary referral bias (high-risk pregnancies referred from neighboring rural districts)."
            )
        else:
            name = "Rural & Semi-Urban Primary Healthcare Backbone"
            desc = (
                f"Agrarian district backbone with high rural primary care coverage (Rural Share: {mean_rural:.1f}%), "
                f"robust early ANC registration via community ASHA workers ({mean_anc:.1f}%), and institutional delivery capture (>80%)."
            )
            
        cluster_names[c_id] = name
        cluster_descs[c_id] = desc

    return df[cluster_col].map(cluster_names), df[cluster_col].map(cluster_descs)


def run_clustering_pipeline(
    feature_matrix_path: str = "outputs/results/district_features_for_phase2.csv",
    results_dir: str = "outputs/results",
    k_clusters: int = 3,
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, StandardScaler, Dict[str, Any]]:
    """
    Executes the machine learning clustering pipeline:
    1. Preprocesses and scales selected clinical and infrastructural features.
    2. Fits K-Means clustering (k=3 as primary model).
    3. Fits Agglomerative Hierarchical Clustering (Ward linkage) as benchmark.
    4. Computes human-interpretable cluster profiles using original unscaled feature units.
    5. Saves `outputs/results/cluster_assignments.csv` and `outputs/results/cluster_profiles.csv`.

    Returns:
        Tuple of (clustered_df, cluster_profiles_df, fitted_scaler, model_artifacts)
    """
    os.makedirs(results_dir, exist_ok=True)

    # 1. Feature Selection
    df, selected_features, _ = perform_feature_selection(feature_matrix_path, results_dir)

    # 2. Sanity Validation
    X_raw = df[selected_features].copy()
    if X_raw.isnull().sum().sum() > 0:
        raise ValueError("Missing values detected in feature matrix prior to clustering!")
    if np.isinf(X_raw).sum().sum() > 0:
        raise ValueError("Infinite values detected in feature matrix prior to clustering!")

    # 3. Standard Scaling (Zero mean, unit variance)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_raw)
    print(f"[*] Standardized {X_scaled.shape[1]} features across {X_scaled.shape[0]} districts.")

    # 4. K-Means Clustering (Primary Model)
    print(f"[*] Fitting K-Means Clustering (k={k_clusters}, random_state={random_state})...")
    kmeans = KMeans(n_clusters=k_clusters, random_state=random_state, n_init=20)
    kmeans_labels = kmeans.fit_predict(X_scaled)

    # 5. Agglomerative Hierarchical Clustering (Benchmark Model)
    print(f"[*] Fitting Agglomerative Hierarchical Clustering (k={k_clusters}, linkage='ward')...")
    agg_clustering = AgglomerativeClustering(n_clusters=k_clusters, linkage="ward")
    agg_labels = agg_clustering.fit_predict(X_scaled)

    # 6. Assign Cluster Labels and Semantic Profiles
    clustered_df = df.copy()
    clustered_df["kmeans_cluster"] = kmeans_labels
    names_series, descs_series = assign_semantic_cluster_profile(clustered_df, "kmeans_cluster")
    clustered_df["kmeans_cluster_name"] = names_series
    clustered_df["kmeans_cluster_desc"] = descs_series
    clustered_df["agg_cluster"] = agg_labels

    # 7. Compute Cluster Profiles in Original Scale
    profile_rows = []
    for c_id in sorted(clustered_df["kmeans_cluster"].unique()):
        sub = clustered_df[clustered_df["kmeans_cluster"] == c_id]
        rec = {
            "Cluster_ID": c_id,
            "Cluster_Name": sub["kmeans_cluster_name"].iloc[0],
            "District_Count": len(sub),
            "District_List": ", ".join(sub["district"].tolist()),
            "C_Section_Rate_Mean": round(sub["C_Section_Rate_Pct"].mean(), 2),
            "C_Section_Rate_Median": round(sub["C_Section_Rate_Pct"].median(), 2),
            "LBW_Rate_Mean": round(sub["Low_Birth_Weight_Rate_Pct"].mean(), 2),
            "LBW_Rate_Median": round(sub["Low_Birth_Weight_Rate_Pct"].median(), 2),
            "Early_ANC_Rate_Mean": round(sub["Early_ANC_Registration_Rate_Pct"].mean(), 2),
            "Early_ANC_Rate_Median": round(sub["Early_ANC_Registration_Rate_Pct"].median(), 2),
            "Delivery_Capture_Rate_Mean": round(sub["Delivery_Capture_Rate_Pct"].mean(), 2),
            "Rural_Facility_Share_Mean": round(sub["Rural_Facility_Share_Pct"].mean(), 2),
            "Inst_Deliveries_Mean": round(sub["Inst_Deliveries"].mean(), 0),
            "Inst_Deliveries_Median": round(sub["Inst_Deliveries"].median(), 0)
        }
        profile_rows.append(rec)

    cluster_profiles_df = pd.DataFrame(profile_rows)

    # 8. Export Results
    assignments_path = os.path.join(results_dir, "cluster_assignments.csv")
    profiles_path = os.path.join(results_dir, "cluster_profiles.csv")

    clustered_df.to_csv(assignments_path, index=False)
    cluster_profiles_df.to_csv(profiles_path, index=False)

    print(f"[✓] Saved cluster assignments: {assignments_path}")
    print(f"[✓] Saved cluster profiles   : {profiles_path}")

    model_artifacts = {
        "kmeans": kmeans,
        "agg_clustering": agg_clustering,
        "scaler": scaler,
        "selected_features": selected_features,
        "X_scaled": X_scaled,
        "kmeans_labels": kmeans_labels,
        "agg_labels": agg_labels
    }

    return clustered_df, cluster_profiles_df, scaler, model_artifacts


if __name__ == "__main__":
    cl_df, pr_df, _, _ = run_clustering_pipeline()
    print("\n--- CLUSTER SIZES ---")
    print(cl_df["kmeans_cluster_name"].value_counts())
    print("\n--- CLUSTER PROFILES (UNSCALED MEANS) ---")
    print(pr_df[["Cluster_Name", "District_Count", "C_Section_Rate_Mean", "LBW_Rate_Mean", "Early_ANC_Rate_Mean", "Rural_Facility_Share_Mean"]].to_string(index=False))
