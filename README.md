# India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science

**Institution:** Maharaja Institute of Technology Mysore — Department of CSE (Artificial Intelligence)  
**Course:** Data Science (`M23BCA503`) | V Semester | Academic Year 2026–2027  
**Under the Guidance of:** Prof. Ganpath Singh B. (Assistant Professor, Dept. of CSE-AI, MIT Mysore)  
**Presented By:** Chandrashekhar M D (`4MH24CA010`) & H Lohith (`4MH24CA018`)

---

## 1. Problem Statement
Public healthcare delivery across India exhibits substantial regional disparities across districts in maternal-child health outcomes, surgical intervention rates, and infrastructure capacity. This project analyzes longitudinal Health Management Information System (HMIS) data for **West Bengal** (`23` standardized LGD districts, `2008-09` to `2021-22`) to uncover reporting patterns, clinical disparities, and district-level healthcare archetypes using Data Science and Unsupervised Machine Learning.

---

## 2. Dataset Information & Original Source
- **Dataset Name:** HMIS Data for West Bengal (Year, State and District for All Health Indicators)
- **Original Source:** AIKosh / Ministry of Health and Family Welfare (MoHFW), Government of India  
- **Source Link:** https://aikosh.indiaai.gov.in/home/datasets/all
- **Raw Dataset:** `01_Dataset/raw_dataset.csv` (`243,540` rows × `13` columns — preserved unchanged)
- **Cleaned Dataset:** `01_Dataset/cleaned_dataset.csv` (`242,082` rows × `14` columns)

---

## 3. Project Directory Structure

```text
Healthcare_Intelligence/
│
├── 01_Dataset/
│   ├── raw_dataset.csv                              # Original immutable raw HMIS dataset
│   ├── cleaned_dataset.csv                          # Cleaned dataset (duplicates removed, LGD standardized)
│   └── dataset_source.txt                           # Official dataset source & metadata
│
├── 02_Jupyter_Notebooks/
│   ├── 01_Problem_Definition_and_Data_Collection.ipynb
│   ├── 02_Data_Preparation.ipynb
│   ├── 03_Statistical_Analysis.ipynb
│   ├── 04_Exploratory_Data_Analysis.ipynb
│   ├── 05_Feature_Engineering_and_Selection.ipynb
│   ├── 06_Machine_Learning.ipynb
│   ├── 07_Model_Evaluation.ipynb
│   └── 08_Interpretation_and_Conclusion.ipynb
│
├── 03_Source_Code/
│   ├── data_preprocessing.py                        # Reusable loading & cleaning module
│   ├── visualization.py                             # Reusable plotting module
│   └── model_training.py                            # Reusable clustering & evaluation module
│
├── 04_Visualizations/
│   ├── histograms.png                               # Log10 distribution histogram
│   ├── boxplots.png                                 # Inpatient census boxplots
│   ├── scatterplots.png                             # Clinical quadrant & PCA 2D cluster projection
│   ├── correlation_heatmap.png                      # Correlation heatmap of key indicators
│   └── 01_... to 10_...png                          # Additional high-resolution EDA figures
│
├── 05_Model_Results/
│   ├── evaluation_metrics.csv                       # K-Means (k=2..6) & Agglomerative metrics
│   ├── model_results.txt                            # Complete ML evaluation & cluster summary
│   ├── cluster_assignments.csv                      # Final district cluster labels
│   ├── cluster_profiles.csv                         # Unscaled clinical averages per cluster
│   ├── feature_selection_summary.csv                # Feature variance & selection rationale
│   └── district_features_for_phase2.csv             # 23 districts x 23 engineered features
│
├── 06_Project_Report/
│   ├── Mini_Project_Report.pdf                      # Final project report (PDF)
│   └── Mini_Project_Report.docx                     # Final project report (Editable Word)
│
├── 07_Presentation/
│   └── Mini_Project_Presentation.pptx               # Final project presentation (PowerPoint)
│
├── README.md
└── requirements.txt
```

*(Note: Extended project modules in `src/`, `dashboard/`, `sql/`, `powerbi/`, and `notebooks/Healthcare_Intelligence_Project_Demo.ipynb` are also preserved in the workspace.)*

---

## 4. Key Methodology & Results Summary
1. **Data Preparation:** Removed `1,458` exact duplicates; mapped `34` historical district spellings to `23` official LGD districts; preserved `46,777` missing values as `NaN` with an explicit `is_reported` flag (`0`/`1`) instead of zero-imputation.
2. **Statistical Analysis:** Reported values (`195,305` rows) exhibit strong right-skewness (`19.64`), with **Mean = `38,387.01`** vs. **Median = `318.00`**.
3. **Exploratory Analysis:** C-section rates vary widely from `12.65%` (Purulia) to `61.18%` (Nadia) against the WHO `10–15%` benchmark. HMIS reporting templates expanded in `2017–18`.
4. **Machine Learning (`k=3`):** Standardized `6` orthogonal features using `StandardScaler` and trained K-Means (`k=3`):
   - **Silhouette Score:** `0.4282` | **Davies-Bouldin Index:** `0.7717`
   - **Cluster 0 (3 Districts):** Urban & Industrial Tertiary Referral Centres (*Kolkata, North 24 Parganas, Paschim Bardhaman*)
   - **Cluster 1 (19 Districts):** Rural & Semi-Urban Primary Healthcare Backbone
   - **Cluster 2 (1 District):** Isolated High-Altitude Hill District (*Kalimpong*)
   - *Limitation:* With $N = 23$ districts, clusters represent exploratory macro-level infrastructure archetypes rather than large-sample predictive classifications.

---

## 5. How to Run the Project
1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. Open the project folder `D:\Healthcare_Intelligence` in **JupyterLab Desktop**, **Jupyter Notebook** (`jupyter notebook`), or **VS Code**.
3. Run notebooks sequentially inside `02_Jupyter_Notebooks/` from `01_Problem_Definition_and_Data_Collection.ipynb` through `08_Interpretation_and_Conclusion.ipynb`.
4. Or run the modular Python scripts in `03_Source_Code/`:
   ```powershell
   python 03_Source_Code/data_preprocessing.py
   python 03_Source_Code/visualization.py
   python 03_Source_Code/model_training.py
   ```
