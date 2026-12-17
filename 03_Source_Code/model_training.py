"""
model_training.py - Reusable Feature Selection, Clustering & Evaluation Module
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

from pathlib import Path
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

SELECTED_FEATURES = [
    "C_Section_Rate_Pct",
    "Low_Birth_Weight_Rate_Pct",
    "Early_ANC_Registration_Rate_Pct",
    "Delivery_Capture_Rate_Pct",
    "Rural_Facility_Share_Pct",
    "Log10_Inst_Deliveries"
]


def train_and_evaluate(feature_matrix_path: Path, k: int = 3) -> pd.DataFrame:
    """Fit K-Means and Agglomerative Clustering on scaled features and return metrics."""
    df = pd.read_csv(feature_matrix_path)
    X_scaled = StandardScaler().fit_transform(df[SELECTED_FEATURES])

    km = KMeans(n_clusters=k, random_state=42, n_init=20)
    km_labels = km.fit_predict(X_scaled)

    agg = AgglomerativeClustering(n_clusters=k, linkage="ward")
    agg_labels = agg.fit_predict(X_scaled)

    metrics = [
        {
            "Algorithm": "K-Means",
            "k": k,
            "Inertia": round(float(km.inertia_), 2),
            "Silhouette_Score": round(float(silhouette_score(X_scaled, km_labels)), 4),
            "Davies_Bouldin_Index": round(float(davies_bouldin_score(X_scaled, km_labels)), 4),
            "Calinski_Harabasz_Index": round(float(calinski_harabasz_score(X_scaled, km_labels)), 2),
        },
        {
            "Algorithm": "Agglomerative Hierarchical (Ward)",
            "k": k,
            "Inertia": None,
            "Silhouette_Score": round(float(silhouette_score(X_scaled, agg_labels)), 4),
            "Davies_Bouldin_Index": round(float(davies_bouldin_score(X_scaled, agg_labels)), 4),
            "Calinski_Harabasz_Index": round(float(calinski_harabasz_score(X_scaled, agg_labels)), 2),
        }
    ]
    return pd.DataFrame(metrics)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    res = train_and_evaluate(root / "05_Model_Results" / "district_features_for_phase2.csv")
    print(res.to_string(index=False))
