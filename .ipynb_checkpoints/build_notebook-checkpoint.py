"""
build_notebook.py - Programmatic Generator for Phase1_Data_Cleaning_EDA.ipynb
Creates a clean, robust, and reproducible Jupyter Notebook conforming strictly to Phase 1 specs.
"""

import os
import nbformat as nbf


def generate_phase1_notebook(output_path: str = "notebooks/Phase1_Data_Cleaning_EDA.ipynb"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    nb = nbf.v4.new_notebook()

    cells = []

    # Title & Metadata
    cells.append(nbf.v4.new_markdown_cell("""# India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
## Phase 1: Dataset Inspection, Data Cleaning, Statistical Analysis, Exploratory Data Analysis & Feature Engineering

- **Project Lead (Phase 1)**: Senior Data Science Student
- **Academic Context**: College Data Science Mini Project
- **Domain**: Ministry of Health and Family Welfare (MoHFW) - Health Management Information System (HMIS)
- **Geographic Focus**: West Bengal, India (23 LGD Administrative Districts)
- **Temporal Horizon**: 14 Fiscal Years (2008-09 to 2021-22)

---"""))

    # Section 1
    cells.append(nbf.v4.new_markdown_cell("""## 1. Project Introduction
Public healthcare systems in India represent the lifeline of medical access for over 1.4 billion citizens. The **National Health Mission (NHM)** and state health directorates rely heavily on administrative monitoring systems to measure primary, secondary, and tertiary health coverage. 

Under the Ministry of Health and Family Welfare (MoHFW), the **Health Management Information System (HMIS)** systematically captures monthly service delivery records across public health centres (Sub-Centres, Primary Health Centres, Community Health Centres, Sub-Divisional Hospitals, and District Hospitals) as well as accredited private facilities.

This project, titled *"India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science"*, investigates the spatial and temporal dynamics of healthcare delivery in West Bengal across 23 standardized districts and 14 fiscal years. 

This notebook encompasses the entirety of **Phase 1**, preparing a verified, clean, and engineered data foundation for Phase 2 machine learning clustering and interactive intelligence dashboard development."""))

    # Section 2
    cells.append(nbf.v4.new_markdown_cell("""## 2. Problem Statement
Despite extensive investments through central and state health schemes, healthcare infrastructure and accessibility in India exhibit acute regional disparities:
1. **Maternal Care Utilization**: Early antenatal registration (1st trimester) varies across rural-urban gradients, influencing delivery outcomes.
2. **Caesarean Section Over-Intervention**: While the World Health Organization (WHO) identifies an optimal population C-section rate of 10-15%, several developing districts and private medical centres show surgical delivery rates exceeding 40-50%, signaling potential commercialization and over-medicalization.
3. **Neonatal Vulnerability**: Low birth weight (< 2.5 kg) remains a persistent driver of neonatal mortality, reflecting underlying maternal malnutrition and socioeconomic gaps.
4. **Capacity Pressures**: Inpatient midnight headcounts demonstrate severe bed-occupancy surges in tertiary referral centres while rural primary centres remain under-utilized.

Solving these challenges requires evidence-based data science pipelines that transform multi-dimensional administrative records into actionable intelligence."""))

    # Section 3
    cells.append(nbf.v4.new_markdown_cell("""## 3. Objectives
The explicit objectives of Phase 1 are:
1. **Dataset Inspection**: Characterize raw HMIS dataset dimensions, column data types, missing value distributions, duplicate records, and row representation semantics.
2. **Rigorous Data Cleaning**: Standardize historical source district naming variations to the 23 official Local Government Directory (LGD) districts; remove administrative duplicate records; and treat missing values with epidemiologically justified methods without corrupting genuine zero counts.
3. **Descriptive & Comparative Statistical Analysis**: Calculate central tendency, dispersion, skewness, district-wise aggregates, and longitudinal year-wise trends.
4. **Exploratory Data Analysis (EDA)**: Produce high-resolution visualizations analyzing maternal-child health, facility tier contributions, hospital bed occupancy, and feature correlations.
5. **Feature Engineering for Phase 2 Readiness**: Construct scale-independent clinical quality rates, infrastructure ratios, and variance-stabilized logarithmic features to empower Phase 2 unsupervised clustering and predictive modeling.
6. **Data Artifact Preservation**: Save cleaned datasets, data dictionaries, cleaning summaries, and feature matrices for seamless hand-off to Phase 2."""))

    # Section 4
    cells.append(nbf.v4.new_markdown_cell("""## 4. Dataset Description
The dataset analyzed in this project is the official **HMIS West Bengal District-Year Health Dataset**:
- **Source**: Ministry of Health and Family Welfare (MoHFW), Government of India
- **File Name**: `data/raw/output.csv` (uncompressed from `hmis_data_for_west_bengal_year_state_and_district_for_all_health_indicators_v1.zip`)
- **Total Records**: 243,540 rows
- **Total Attributes**: 13 columns
- **Temporal Span**: 14 Fiscal Years (`2008-09` through `2021-22`)
- **Geographic Granularity**: 23 official LGD Districts of West Bengal (mapped from 34 historical reporting source names)
- **Clinical Breadth**: 599 unique health indicators categorized under 36 functional heads (Maternal Health/ANC, Child Immunization, Patient Services, Laboratory Diagnostics, Family Planning, Mortality)
- **Facility Disaggregation**: 5 tiers (Public, Private, Rural, Urban, Combined Total)"""))

    # Section 5
    cells.append(nbf.v4.new_markdown_cell("""## 5. Importing Libraries
We initialize standard data science libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`) and modular project components developed in `src/`."""))

    cells.append(nbf.v4.new_code_cell("""import os
import sys
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import seaborn as sns
from IPython.display import Image, display

# Add project root directory to path for modular imports
project_root = os.path.abspath("..")
if project_root not in sys.path:
    sys.path.append(project_root)

# Import custom Phase 1 modules
from src.data_loader import load_raw_data, inspect_dataset, load_processed_data
from src.data_cleaning import clean_healthcare_data
from src.statistical_analysis import run_statistical_analysis
from src.eda import generate_all_eda_charts
from src.feature_engineering import engineer_district_features

warnings.filterwarnings("ignore")

# Configure publication-quality visualization defaults
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "figure.titlesize": 14,
    "figure.dpi": 150
})

print("✓ Libraries and custom src modules loaded successfully.")"""))

    # Section 6
    cells.append(nbf.v4.new_markdown_cell("""## 6. Loading Dataset
We load the raw HMIS dataset using `load_raw_data()` from `src/data_loader.py`. The original dataset in `data/raw/` is treated as immutable and preserved without modification."""))

    cells.append(nbf.v4.new_code_cell("""raw_csv_path = os.path.join(project_root, "data", "raw", "output.csv")
df_raw = load_raw_data(raw_csv_path)

# Display first 5 records
df_raw.head()"""))

    # Section 7
    cells.append(nbf.v4.new_markdown_cell("""## 7. Dataset Inspection
We perform systematic inspection of the dataset structure: row and column dimensions, data types, distinct fiscal years, and district nomenclature."""))

    cells.append(nbf.v4.new_code_cell("""inspection_dict = inspect_dataset(df_raw)

print("=" * 60)
print("             HMIS RAW DATASET INSPECTION SUMMARY")
print("=" * 60)
print(f"Total Number of Rows      : {inspection_dict['rows']:,}")
print(f"Total Number of Columns   : {inspection_dict['num_columns']}")
print(f"Number of Fiscal Years    : {inspection_dict['num_fiscal_years']} ({inspection_dict['fiscal_years'][0]} to {inspection_dict['fiscal_years'][-1]})")
print(f"Official LGD Districts    : {inspection_dict['num_districts']}")
print(f"Exact Duplicate Rows      : {inspection_dict['duplicate_rows']:,}")
print(f"Total Unique Indicators   : {inspection_dict['total_unique_indicators']:,}")
print(f"Unique Indicator Heads    : {inspection_dict['num_indicator_heads']}")
print("=" * 60)"""))

    cells.append(nbf.v4.new_code_cell("""# Display column data types and memory footprint
df_raw.info()"""))

    cells.append(nbf.v4.new_code_cell("""# Unique reporting categories
print("Facility Categories:\\n", df_raw['facility_category'].value_counts())
print("\\nDemographic Sub-Categories (Top 8):\\n", df_raw['category'].value_counts().head(8))"""))

    # Section 8
    cells.append(nbf.v4.new_markdown_cell("""## 8. Data Quality Analysis
Before applying transformations, we audit data quality issues: missing value distribution, exact duplicates, and numerical boundary compliance."""))

    cells.append(nbf.v4.new_code_cell("""# Missing Value Distribution Audit
missing_summary = pd.DataFrame({
    "Column": df_raw.columns,
    "Missing Count": df_raw.isnull().sum().values,
    "Missing Percentage (%)": ((df_raw.isnull().sum() / len(df_raw)) * 100).round(2).values,
    "Data Type": [str(t) for t in df_raw.dtypes.values]
})
missing_summary"""))

    cells.append(nbf.v4.new_code_cell("""# Duplicate Records Audit
raw_dups = df_raw[df_raw.duplicated(keep=False)]
print(f"Number of rows involved in duplicate pairings: {len(raw_dups):,}")
print(f"Net redundant duplicate rows to remove       : {df_raw.duplicated().sum():,}")

# Display sample duplicate records
raw_dups.head(4)[['fiscal_year', 'district_as_per_source', 'district_as_per_lgd', 'indicator', 'facility_category', 'value', 'note']]"""))

    # Section 9
    cells.append(nbf.v4.new_markdown_cell("""## 9. Data Cleaning
We execute the fully documented cleaning pipeline from `src/data_cleaning.py`.

### Justified Cleaning Decisions:
1. **Deduplication**: 1,458 exact duplicate rows are removed. In administrative database dumps, duplicate queries occur when multiple extraction batches overlap. Removing them eliminates artificial double-counting.
2. **District Standardization**: Source records contain 34 spelling variations (e.g., `Maldah` vs `Malda`, `Hugli` vs `Hooghly`, `Koch Bihar` vs `Cooch Behar`, `Barddhaman` vs `Purba Bardhaman`). We harmonize these using the official 23 LGD district names.
3. **Missing Value Treatment (`value`)**: 46,777 values are NaN (19.3%). In healthcare HMIS datasets, missing values represent non-reporting or non-applicability of a specific indicator for a given facility tier. **We do not automatically replace missing values with zero**, as zero indicates an active report of 0 cases (which has clinical meaning). Instead, an explicit `is_reported` binary feature is engineered.
4. **Missing Value Treatment (`note`)**: Unannotated records (NaN) represent finalized standard reports; we impute them as `'Final / Standard Report'`.
5. **Boundary Validation**: Non-negativity constraint validated (min value = 0.0)."""))

    cells.append(nbf.v4.new_code_cell("""processed_dir = os.path.join(project_root, "data", "processed")
results_dir = os.path.join(project_root, "outputs", "results")

df_clean, cleaning_summary_df, data_dict_df = clean_healthcare_data(
    raw_filepath=raw_csv_path,
    processed_dir=processed_dir,
    results_dir=results_dir
)

# Display Cleaning Decisions Log
cleaning_summary_df[['Cleaning Step', 'Records Affected', 'Action Taken', 'Justification']]"""))

    cells.append(nbf.v4.new_code_cell("""# Display Data Dictionary
data_dict_df"""))

    # Section 10
    cells.append(nbf.v4.new_markdown_cell("""## 10. Statistical Analysis
We compute descriptive metrics, longitudinal fiscal year trends, district health comparisons, and core clinical indicators using `src/statistical_analysis.py`."""))

    cells.append(nbf.v4.new_code_cell("""cleaned_csv_path = os.path.join(processed_dir, "cleaned_healthcare_data.csv")

global_stats_df, yearly_stats_df, district_stats_df, clin_profile_df = run_statistical_analysis(
    cleaned_filepath=cleaned_csv_path,
    results_dir=results_dir
)

# Display Global Descriptive Statistics
global_stats_df"""))

    cells.append(nbf.v4.new_code_cell("""# Display Longitudinal Yearly Trends
yearly_stats_df"""))

    cells.append(nbf.v4.new_code_cell("""# Display District Clinical Performance Profiles (Top 10 Districts by Delivery Volume)
cols_to_display = [
    "district", "Inst_Deliveries", "C_Sections", "C_Section_Rate_Pct",
    "Newborns_Weighed", "LBW_Rate_Pct", "ANC_Total", "Early_ANC_Rate_Pct"
]
clin_profile_df[cols_to_display].head(10)"""))

    # Section 11
    cells.append(nbf.v4.new_markdown_cell("""## 11. Exploratory Data Analysis (EDA)
We generate and visualize 10 publication-quality charts using Matplotlib and Seaborn via `src/eda.py`."""))

    cells.append(nbf.v4.new_code_cell("""charts_dir = os.path.join(project_root, "outputs", "charts")

# Generate all 10 high-resolution charts
eda_notes = generate_all_eda_charts(
    cleaned_filepath=cleaned_csv_path,
    charts_dir=charts_dir,
    results_dir=results_dir
)
print("✓ All 10 EDA charts generated successfully.")"""))

    # Display Charts 1-10
    charts = [
        ("01_yearly_reporting_and_volume_trend.png", "Figure 1: Longitudinal Growth in HMIS Healthcare Reporting"),
        ("02_top_districts_institutional_deliveries.png", "Figure 2: Total Institutional Deliveries Across West Bengal Districts"),
        ("03_csection_rates_by_district.png", "Figure 3: C-Section Rates by District vs WHO 15% Benchmark"),
        ("04_low_birth_weight_rate_by_district.png", "Figure 4: Prevalence of Low Birth Weight Newborns Across Districts"),
        ("05_child_immunization_coverage_trends.png", "Figure 5: Annual Trends in Key Childhood Vaccine Doses"),
        ("06_facility_category_distribution.png", "Figure 6: Share of Healthcare Events by Facility Tier"),
        ("07_inpatient_census_distribution_boxplot.png", "Figure 7: Midnight Inpatient Census Distribution & Outlier Detection"),
        ("08_indicator_values_distribution_hist.png", "Figure 8: Indicator Value Distribution (Raw Skewness vs Log-Scale)"),
        ("09_key_indicators_correlation_heatmap.png", "Figure 9: Correlation Heatmap Across Core Healthcare Indicators"),
        ("10_district_health_performance_matrix.png", "Figure 10: Multi-Dimensional District Healthcare Performance Matrix")
    ]

    for filename, title in charts:
        cells.append(nbf.v4.new_markdown_cell(f"### {title}"))
        cells.append(nbf.v4.new_code_cell(f"""display(Image(filename=os.path.join(charts_dir, "{filename}")))
print("Analytical Observation:\\n" + eda_notes["{filename}"])"""))

    # Section 12
    cells.append(nbf.v4.new_markdown_cell("""## 12. Feature Engineering
For Phase 2 Machine Learning (Clustering, PCA, and the Streamlit intelligence dashboard), raw long-format counts must be transformed into a standardized district-level feature matrix.

### Engineered Features:
1. `C_Section_Rate_Pct`: Ratio of C-section deliveries to total institutional deliveries (%).
2. `Low_Birth_Weight_Rate_Pct`: Proportion of weighed newborns weighing under 2.5 kg (%).
3. `Early_ANC_Registration_Rate_Pct`: Percentage of pregnant women registered in 1st trimester (within 12 weeks).
4. `Delivery_Capture_Rate_Pct`: Ratio of institutional deliveries to total ANC registrations (%).
5. `Public_Facility_Share_Pct`: Proportion of healthcare volume handled by public vs private facilities.
6. `Rural_Facility_Share_Pct`: Proportion of healthcare volume handled in rural facilities.
7. `Log10_Inst_Deliveries`, `Log10_IPD_Census`, `Log10_BCG_Doses`: Log10-transformed volume metrics providing variance stabilization for distance-based clustering algorithms."""))

    cells.append(nbf.v4.new_code_cell("""df_features = engineer_district_features(
    cleaned_filepath=cleaned_csv_path,
    results_dir=results_dir
)

print(f"Engineered Feature Matrix Shape: {df_features.shape[0]} districts x {df_features.shape[1]} features")
df_features.head()"""))

    cells.append(nbf.v4.new_code_cell("""# Summary of core engineered features for Phase 2 handoff
summary_cols = [
    "district", "C_Section_Rate_Pct", "Low_Birth_Weight_Rate_Pct",
    "Early_ANC_Registration_Rate_Pct", "Delivery_Capture_Rate_Pct",
    "Public_Facility_Share_Pct", "Log10_Inst_Deliveries", "Log10_IPD_Census"
]
df_features[summary_cols].describe().round(2)"""))

    # Section 13
    cells.append(nbf.v4.new_markdown_cell("""## 13. Key Findings

From our systematic Phase 1 analysis of 242,082 verified HMIS health records:
1. **Severe Surgical Delivery Overuse**: Every district in West Bengal surpasses the WHO 15% upper threshold for C-sections. Leading districts like Purba Medinipur (48.19%), Purba Bardhaman (44.55%), and Hooghly (43.76%) exhibit rates above 40%, pointing to high private-sector hospital surgical intervention.
2. **Neonatal Vulnerability Concentrations**: Low birth weight prevalence averages ~20% across the state, peaking in Paschim Bardhaman (23.8%) and Uttar Dinajpur (21.9%), identifying priority zones for targeted maternal nutritional programs.
3. **Robust Primary Outreach (Early ANC)**: Antenatal registration in the 1st trimester exceeds 88% across nearly all districts, demonstrating the effectiveness of village-level ASHA and Anganwadi worker networks.
4. **Dominance of Public Rural Healthcare**: Public facilities deliver ~65% of all reported health services, with rural primary centres managing the vast majority of outpatient encounters and basic maternal checks.
5. **Collinearity and Scale Disparity**: Population-scaled volume metrics are heavily correlated (r > 0.95), proving that normalized rate metrics and log-transformed scales are mathematically required for Phase 2 clustering to avoid population-size bias."""))

    # Section 14
    cells.append(nbf.v4.new_markdown_cell("""## 14. Limitations

1. **HMIS Schema Evolution**: The dataset undergoes a structural transition in fiscal year 2017-18, when MoHFW expanded indicator granularity from ~6,000 records to ~37,000 records annually. Longitudinal comparisons across the entire 14-year period must account for this schema break.
2. **Private Facility Under-Reporting**: While public facilities adhere to mandatory monthly digital reporting, private nursing homes and clinics report selectively, leading to potential underestimation of private healthcare delivery volumes.
3. **Absence of Denominator Census Data**: HMIS records count absolute events rather than population denominators. While rate features (e.g., C-section %) overcome this limitation, per-capita indicators require external Census/NFHS projections."""))

    # Section 15
    cells.append(nbf.v4.new_markdown_cell("""## 15. Phase 1 Conclusion & Handoff to Phase 2

Phase 1 has successfully met all technical and academic requirements:
- **Cleaned Data Asset**: `data/processed/cleaned_healthcare_data.csv` (242,082 rows x 14 columns).
- **Data Dictionary**: `outputs/results/data_dictionary.csv`.
- **Cleaning Decision Audit**: `outputs/results/cleaning_summary.csv`.
- **Statistical Summaries**: `outputs/results/analysis_summary.csv`, `district_health_profile.csv`, `yearly_trends_summary.csv`.
- **Publication Charts**: 10 high-resolution charts in `outputs/charts/`.
- **ML Feature Matrix**: `outputs/results/district_features_for_phase2.csv` (23 districts with 23 engineered features ready for K-Means / Hierarchical Clustering).

### Ready for Teammate (Phase 2):
With these clean, validated datasets in place, my teammate can immediately begin Phase 2:
1. Feature selection and scaling.
2. Machine learning (unsupervised clustering of districts into health infrastructure tiers).
3. Cluster profiling and evaluation.
4. Building the interactive Streamlit intelligence dashboard."""))

    nb.cells = cells

    with open(output_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print(f"[✓] Successfully generated Phase 1 notebook at '{output_path}' with {len(cells)} cells.")


if __name__ == "__main__":
    generate_phase1_notebook()
