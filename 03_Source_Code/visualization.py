"""
visualization.py - Reusable Statistical & ML Visualization Module
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA


def generate_scatterplots(
    cluster_assignments_path: Path,
    selected_features: list[str],
    output_path: Path
) -> None:
    """
    Generate scatterplots.png combining:
    1. Clinical Risk Quadrant: C-Section Rate (%) vs Low Birth Weight Rate (%)
    2. PCA 2D Projection of K-Means (k=3) District Clusters
    """
    df = pd.read_csv(cluster_assignments_path)
    X_scaled = StandardScaler().fit_transform(df[selected_features])
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_scaled)
    var_exp = pca.explained_variance_ratio_ * 100

    df["PC1"] = coords[:, 0]
    df["PC2"] = coords[:, 1]

    palette = {
        "Urban & Industrial Tertiary Referral Centres": "#e74c3c",
        "Rural & Semi-Urban Primary Healthcare Backbone": "#2ecc71",
        "Isolated High-Altitude Hill District": "#f39c12"
    }

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    # Panel 1: Clinical Risk Quadrant
    for cname, grp in df.groupby("kmeans_cluster_name"):
        axes[0].scatter(
            grp["C_Section_Rate_Pct"],
            grp["Low_Birth_Weight_Rate_Pct"],
            s=grp["Inst_Deliveries"] / 2500,
            color=palette[cname],
            label=cname,
            edgecolor="black",
            alpha=0.85
        )
    for _, row in df.iterrows():
        if row["district"] in ["Kolkata", "Nadia", "Purulia", "Kalimpong", "Murshidabad"]:
            axes[0].annotate(
                row["district"],
                (row["C_Section_Rate_Pct"], row["Low_Birth_Weight_Rate_Pct"]),
                xytext=(5, 4),
                textcoords="offset points",
                fontsize=8.5
            )
    axes[0].axvline(15.0, color="green", linestyle="--", linewidth=1.2, label="WHO C-Section Max (15%)")
    axes[0].set_title("Clinical Quadrant: C-Section Rate vs Low Birth Weight (%)")
    axes[0].set_xlabel("C-Section Rate (%)")
    axes[0].set_ylabel("Low Birth Weight Rate (%)")
    axes[0].legend(loc="lower right", fontsize=8)

    # Panel 2: PCA 2D Cluster Projection
    for cname, grp in df.groupby("kmeans_cluster_name"):
        axes[1].scatter(
            grp["PC1"],
            grp["PC2"],
            s=110,
            color=palette[cname],
            label=cname,
            edgecolor="black",
            alpha=0.9
        )
        for _, row in grp.iterrows():
            axes[1].annotate(
                row["district"],
                (row["PC1"], row["PC2"]),
                xytext=(5, 4),
                textcoords="offset points",
                fontsize=8
            )
    axes[1].set_title(f"PCA 2D District Clusters (Var Explained: {var_exp.sum():.1f}%)")
    axes[1].set_xlabel(f"PC1 ({var_exp[0]:.1f}% variance)")
    axes[1].set_ylabel(f"PC2 ({var_exp[1]:.1f}% variance)")
    axes[1].legend(loc="best", fontsize=8)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    features = [
        "C_Section_Rate_Pct",
        "Low_Birth_Weight_Rate_Pct",
        "Early_ANC_Registration_Rate_Pct",
        "Delivery_Capture_Rate_Pct",
        "Rural_Facility_Share_Pct",
        "Log10_Inst_Deliveries"
    ]
    generate_scatterplots(
        root / "05_Model_Results" / "cluster_assignments.csv",
        features,
        root / "04_Visualizations" / "scatterplots.png"
    )
    print("Generated 04_Visualizations/scatterplots.png")
