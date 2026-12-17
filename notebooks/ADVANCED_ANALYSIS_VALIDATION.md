# Advanced Analysis & Notebook Validation Report

**Notebook Validated:** `notebooks/Healthcare_Intelligence_Project_Demo.ipynb`  
**Advanced Feature Output:** `outputs/results/advanced_district_features.csv`  
**Execution Command:** `jupyter nbconvert --to notebook --execute --inplace notebooks/Healthcare_Intelligence_Project_Demo.ipynb`

---

## 1. Execution & Cell Summary

| Metric | Observed Result |
| :--- | :--- |
| **Total Notebook Cells** | `58` (`32` Markdown, `26` Code) |
| **Code Cells Executed Successfully** | `26 / 26` (`0` errors) |
| **Embedded Visualizations (PNG Figures)** | `14` multi-panel and single-panel figures |
| **Statistical Hypothesis Tests Conducted** | `4` formal test suites (Shapiro-Wilk, Mann-Whitney U, Kruskal-Wallis, Chi-Square) |
| **ML Clustering Algorithms Compared** | `5` (K-Means, Agglomerative Ward, Hierarchical Average, GMM, DBSCAN) |
| **Classification Accuracy Reported?** | **No** — explicitly omitted because no ground-truth cluster labels exist |

---

## 2. Visualizations Verified Inline
All `14` embedded figures rendered cleanly with titles, axis labels, legends, annotations, and interpretations:
1. Missing values horizontal bar chart (raw dataset).
2. Top 10 & Bottom 10 districts by institutional deliveries.
3. Top 10 healthcare indicators & Top 10 indicator heads bar charts.
4. 4-panel district clinical rates comparison (C-section vs WHO 15%, LBW, Early ANC, Institutional Deliveries).
5. 5-panel histograms (`Log10` values, Deliveries, C-section %, LBW %, Early ANC %).
6. 4-panel valid additive-whole donut charts (Reporting status, Public vs Private, Rural vs Urban, Top 5 districts share).
7. 4-panel box plots (`Log10` values, C-section %, LBW %, Early ANC %) for outlier detection.
8. 4-panel scatter plots with regression lines (C-section vs LBW, Early ANC vs Capture, Rural share vs C-section, Log10 Deliveries vs Capture).
9. 3-panel longitudinal line charts (Total volume with `2017-18` expansion marker, Deliveries/C-sections, Clinical rates).
10. Pearson correlation heatmap + Violin plots.
11. Pair plot of core district healthcare indicators.
12. District-wise standardized Z-score comparison heatmap.
13. 4-panel optimal $k$ selection curves ($k = 2 \dots 6$: Inertia, Silhouette, Davies-Bouldin, Calinski-Harabasz).
14. 4-panel ML evaluation suite (Hierarchical Ward dendrogram, PCA 2D cluster projection, Cluster profile heatmap, Algorithm Silhouette comparison).

---

## 3. Statistical Tests Summary

| Test | Scope / Groups | Test Statistic | p-value | Key Conclusion |
| :--- | :--- | :--- | :--- | :--- |
| **Shapiro-Wilk** | 6 district features ($N=23$) | $W \in [0.6735, 0.9712]$ | $p < 0.05$ for 3 features | `Early_ANC`, `Rural_Share`, and `Log10_Inst_Deliveries` are non-normal $\to$ non-parametric tests justified. |
| **Mann-Whitney U** | High-Rural ($n=12$) vs Lower-Rural ($n=11$) | $U = 106.0$ (Early ANC), $U = 22.0$ (C-Sec) | $p = 0.0074$ (ANC), $p = 0.0107$ (C-Sec) | High-rural districts have significantly higher Early ANC and lower C-section rates; LBW difference is not significant ($p = 0.9247$). |
| **Kruskal-Wallis H** | 3 HMIS Eras (`2008-12`, `2013-16`, `2017-22`) | $H = 2,142.47$ | $p < 0.0001$ | Reported value distributions differ significantly across HMIS reporting eras. |
| **Chi-Square** | `facility_category` $\times$ `is_reported` | $\chi^2 = 16,287.29$ ($\text{dof}=4$) | $p < 0.0001$ | Reporting completeness is strongly associated with facility category. |

---

## 4. New Features Introduced (`outputs/results/advanced_district_features.csv`)
Expanded the `23 × 23` Phase 1 feature matrix to **`23 × 30`** (`0` missing values):
1. `Reporting_Completeness_Pct` (variance `17.85`)
2. `Unique_Indicators_Reported`
3. `Indicator_Coverage_Pct` (variance `89.15`)
4. `Private_Facility_Share_Pct` (`= 100 - Public_Facility_Share_Pct`, exact complement — excluded from ML)
5. `Urban_Facility_Share_Pct` (`= 100 - Rural_Facility_Share_Pct`, exact complement — excluded from ML)
6. `IPD_to_Delivery_Ratio` (variance `93.33`)
7. `Post2017_Volume_Share_Pct` (variance `245.66`)

---

## 5. Model Evaluation Comparison ($k = 3$, 6 Selected Features)

| Algorithm | Parameters | Clusters | Noise | Silhouette | Davies-Bouldin | Calinski-Harabasz | Cluster Sizes |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **K-Means (6 features)** | `k=3, n_init=20, random_state=42` | 3 | 0 | **0.4282** | **0.7717** | **9.32** | `{0: 3, 1: 19, 2: 1}` |
| **Agglomerative (Ward)** | `k=3, linkage='ward'` | 3 | 0 | 0.3956 | 0.8821 | 9.18 | `{0: 18, 1: 4, 2: 1}` |
| **Hierarchical (Average)** | `k=3, linkage='average'` | 3 | 0 | 0.4627 | 0.6204 | 8.58 | `{0: 2, 1: 1, 2: 20}` |
| **Gaussian Mixture (GMM)** | `n_components=3, cov='diag'` | 3 | 0 | 0.4627 | 0.6204 | 8.58 | `{0: 20, 1: 2, 2: 1}` |
| **DBSCAN** | `eps=1.8, min_samples=3` | 1 | 5 | N/A | N/A | N/A | `{-1: 5, 0: 18}` |

- **Feature-Set Sensitivity:** Expanding to 8 features reduced Silhouette to `0.3219` (`ARI = 0.6758`); reducing to 4 features lowered Silhouette to `0.3106` (`ARI = 0.1650`). The 6-feature K-Means (`k=3`) model remains best-supported, with strong agreement against Agglomerative Ward (`ARI = 0.8163`).

---

## 6. Remaining Limitations
1. **Small Sample Size ($N = 23$):** Clustering segments 23 districts into exploratory infrastructure archetypes; single-district Cluster 2 (Kalimpong) must not be generalized to all hill districts, and DBSCAN struggles with density estimation at $N=23$.
2. **2017–18 HMIS Schema Expansion:** Raw volume jumps after `2017-18` reflect reporting template expansion and new district formations alongside true service changes.
3. **No Ground-Truth Labels:** Conventional classification metrics (accuracy, precision, recall, F1, ROC-AUC) cannot be applied without fabricating labels.
