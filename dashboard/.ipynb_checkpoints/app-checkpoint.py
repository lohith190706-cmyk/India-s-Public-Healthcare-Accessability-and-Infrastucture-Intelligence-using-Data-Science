"""
app.py - Interactive Streamlit Intelligence Dashboard (Phase 2)
India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science
"""

import os
import sys
import json
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Ensure project root is in sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="India Healthcare Intelligence | West Bengal",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Academic Polish
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .cluster-tag {
        font-weight: 600;
        padding: 4px 8px;
        border-radius: 4px;
        display: inline-block;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_all_artifacts():
    """
    Loads all Phase 1 and Phase 2 outputs securely with caching.
    """
    base_results = os.path.join(project_root, "outputs", "results")
    base_processed = os.path.join(project_root, "data", "processed")

    cluster_assignments = pd.read_csv(os.path.join(base_results, "cluster_assignments.csv"))
    cluster_profiles = pd.read_csv(os.path.join(base_results, "cluster_profiles.csv"))
    data_dictionary = pd.read_csv(os.path.join(base_results, "data_dictionary.csv"))
    cleaning_summary = pd.read_csv(os.path.join(base_results, "cleaning_summary.csv"))
    analysis_summary = pd.read_csv(os.path.join(base_results, "analysis_summary.csv"))
    district_profile = pd.read_csv(os.path.join(base_results, "district_health_profile.csv"))
    yearly_trends = pd.read_csv(os.path.join(base_results, "yearly_trends_summary.csv"))
    feature_selection_summary = pd.read_csv(os.path.join(base_results, "feature_selection_summary.csv"))

    with open(os.path.join(base_results, "model_metrics.json"), "r", encoding="utf-8") as f:
        model_metrics = json.load(f)

    return {
        "cluster_assignments": cluster_assignments,
        "cluster_profiles": cluster_profiles,
        "data_dictionary": data_dictionary,
        "cleaning_summary": cleaning_summary,
        "analysis_summary": analysis_summary,
        "district_profile": district_profile,
        "yearly_trends": yearly_trends,
        "feature_selection_summary": feature_selection_summary,
        "model_metrics": model_metrics
    }


try:
    data = load_all_artifacts()
except Exception as e:
    st.error(f"Error loading project artifacts: {e}. Please ensure Phase 1 and Phase 2 pipelines have been executed.")
    st.stop()

# Unpack artifacts
clusters_df = data["cluster_assignments"]
profiles_df = data["cluster_profiles"]
data_dict = data["data_dictionary"]
cleaning_log = data["cleaning_summary"]
analysis_stat = data["analysis_summary"]
dist_prof = data["district_profile"]
year_trends = data["yearly_trends"]
feat_summary = data["feature_selection_summary"]
metrics_dict = data["model_metrics"]

# -------------------------------------------------------------
# SIDEBAR NAVIGATION & GLOBAL FILTERS
# -------------------------------------------------------------
st.sidebar.image("https://img.icons8.com/fluency/96/hospital.png", width=64)
st.sidebar.title("Healthcare Intelligence")
st.sidebar.caption("West Bengal Public Health Infrastructure (HMIS)")

nav_selection = st.sidebar.radio(
    "Navigation Sections",
    [
        "🏛️ 1. Project Overview",
        "📋 2. Dataset Overview",
        "🏥 3. District Healthcare Analysis",
        "⚖️ 4. Indicator Comparisons",
        "📈 5. Year-wise Trends",
        "🤖 6. Machine Learning Clusters",
        "🧬 7. Cluster Profiles",
        "🔍 8. Data Quality & Audit",
        "📥 9. Downloadable Reports"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("Global Filters")
all_districts = sorted(clusters_df["district"].unique().tolist())
selected_cluster_filter = st.sidebar.selectbox(
    "Filter by ML Cluster:",
    ["All Clusters"] + sorted(clusters_df["kmeans_cluster_name"].unique().tolist())
)

filtered_districts = (
    clusters_df[clusters_df["kmeans_cluster_name"] == selected_cluster_filter]["district"].tolist()
    if selected_cluster_filter != "All Clusters"
    else all_districts
)

selected_district = st.sidebar.selectbox("Focus District:", filtered_districts)

st.sidebar.info(
    "**Academic Context**:\n"
    "College Data Science Mini Project.\n"
    "• Phase 1: Data Cleaning & EDA\n"
    "• Phase 2: ML & Dashboard"
)

# -------------------------------------------------------------
# SECTION 1: PROJECT OVERVIEW
# -------------------------------------------------------------
if nav_selection == "🏛️ 1. Project Overview":
    st.markdown('<div class="main-header">India\'s Public Healthcare Accessibility & Infrastructure Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Data-driven analysis of public health capacity, maternal-child outcomes, and spatial disparities across 23 districts of West Bengal</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Health Records", "242,082", "Cleaned & Audited")
    with col2:
        st.metric("Standardized Districts", "23 LGD", "Mapped from 34 sources")
    with col3:
        st.metric("Temporal Span", "14 Fiscal Years", "2008-09 to 2021-22")
    with col4:
        st.metric("Unique Health Indicators", "599 Measures", "36 Functional Heads")

    st.markdown("---")
    st.subheader("Executive Project Objectives")
    st.markdown("""
    This project leverages **Health Management Information System (HMIS)** administrative data from the Ministry of Health and Family Welfare (MoHFW), Government of India, to provide public health decision-support intelligence:
    * **Maternal Health Continuum**: Monitor early antenatal care (1st trimester) and evaluate institutional delivery capture.
    * **Surgical Delivery Vigilance**: Track Caesarean Section (C-section) delivery rates against the **World Health Organization (WHO) 10-15% benchmark**.
    * **Neonatal Vulnerability Assessment**: Identify spatial concentrations of Low Birth Weight (LBW < 2.5 kg) to direct nutritional interventions.
    * **Facility Tier Disparities**: Unpack public vs. private and rural vs. urban healthcare dependency.
    * **Unsupervised District Archetyping**: Segment 23 districts into actionable infrastructure clusters using **K-Means** and **Agglomerative Hierarchical Clustering**.
    """)

    st.subheader("Team Collaboration & Project Phases")
    team_col1, team_col2 = st.columns(2)
    with team_col1:
        st.success("**Phase 1 (Data Foundation & EDA)**\n\n"
                   "• Raw dataset audit & 100% duplicate removal (1,458 rows)\n"
                   "• LGD district standardization across 34 source variants\n"
                   "• Descriptive & longitudinal statistical analysis\n"
                   "• 10 publication-quality visualizations\n"
                   "• Scale-independent feature engineering")
    with team_col2:
        st.info("**Phase 2 (Machine Learning & Intelligence)**\n\n"
                "• Systematic feature selection & variance audit\n"
                "• K-Means clustering ($k=3$) with Silhouette & Elbow optimization\n"
                "• Agglomerative Hierarchical benchmark comparison\n"
                "• Interpretable cluster profiling in original clinical units\n"
                "• Interactive multi-module Streamlit dashboard")

# -------------------------------------------------------------
# SECTION 2: DATASET OVERVIEW
# -------------------------------------------------------------
elif nav_selection == "📋 2. Dataset Overview":
    st.markdown('<div class="main-header">Dataset Overview & Data Dictionary</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Schema architecture, metadata definitions, and sample observations</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Data Dictionary", "Global Statistics", "Raw vs Cleaned Metrics"])
    with tab1:
        st.dataframe(data_dict, use_container_width=True)
    with tab2:
        st.dataframe(analysis_stat, use_container_width=True)
    with tab3:
        st.markdown("""
        | Attribute | Raw Dataset (`data/raw/output.csv`) | Cleaned Dataset (`data/processed/`) |
        |---|---|---|
        | **Total Rows** | 243,540 | 242,082 (-1,458 duplicates) |
        | **Columns** | 13 | 14 (`+ is_reported` flag) |
        | **Exact Duplicate Rows** | 1,458 (0.60%) | **0 (100% Deduplicated)** |
        | **Missing Value Handling** | 47,823 NaNs in `value` | Preserved via `is_reported` (no zero-corruption) |
        | **District Naming** | 34 legacy/source variants | 23 standardized LGD districts |
        | **Boundary Validation** | Checked | All values strictly >= 0 |
        """)

# -------------------------------------------------------------
# SECTION 3: DISTRICT HEALTHCARE ANALYSIS
# -------------------------------------------------------------
elif nav_selection == "🏥 3. District Healthcare Analysis":
    st.markdown('<div class="main-header">District Healthcare Deep-Dive</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">Individual infrastructure and performance scorecard for <b>{selected_district}</b></div>', unsafe_allow_html=True)

    d_row = clusters_df[clusters_df["district"] == selected_district].iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("C-Section Rate", f"{d_row['C_Section_Rate_Pct']:.1f}%", f"{d_row['C_Section_Rate_Pct'] - 15.0:+.1f}% vs WHO 15%")
    with col2:
        st.metric("Low Birth Weight Rate", f"{d_row['Low_Birth_Weight_Rate_Pct']:.1f}%", "Target: < 10%")
    with col3:
        st.metric("Early ANC (1st Tri)", f"{d_row['Early_ANC_Registration_Rate_Pct']:.1f}%", "Community Outreach")
    with col4:
        st.metric("Rural Facility Share", f"{d_row['Rural_Facility_Share_Pct']:.1f}%", "Infrastructure Mix")

    st.markdown("---")
    c_col1, c_col2 = st.columns([1, 1])

    with c_col1:
        st.subheader("Key Clinical Indicators (Volume)")
        vol_df = pd.DataFrame({
            "Indicator": ["Institutional Deliveries", "C-Sections Performed", "Newborns Weighed", "Low Birth Weight (<2.5kg)", "ANC Registrations"],
            "Reported Volume": [d_row["Inst_Deliveries"], d_row["C_Sections"], d_row["Newborns_Weighed"], d_row["LBW_Count"], d_row["ANC_Total"]]
        })
        fig_vol = px.bar(vol_df, x="Indicator", y="Reported Volume", text_auto=".2s", color="Indicator", title=f"Delivery & Maternal Volumes in {selected_district}")
        fig_vol.update_layout(showlegend=False, xaxis_tickangle=-30)
        st.plotly_chart(fig_vol, use_container_width=True)

    with c_col2:
        st.subheader("Performance Metric Comparison vs State Average")
        state_means = clusters_df[["C_Section_Rate_Pct", "Low_Birth_Weight_Rate_Pct", "Early_ANC_Registration_Rate_Pct", "Delivery_Capture_Rate_Pct", "Rural_Facility_Share_Pct"]].mean()
        comp_df = pd.DataFrame({
            "Metric": ["C-Section %", "Low Birth Wt %", "Early ANC %", "Delivery Capture %", "Rural Share %"],
            selected_district: [d_row["C_Section_Rate_Pct"], d_row["Low_Birth_Weight_Rate_Pct"], d_row["Early_ANC_Registration_Rate_Pct"], d_row["Delivery_Capture_Rate_Pct"], d_row["Rural_Facility_Share_Pct"]],
            "State Average": [state_means["C_Section_Rate_Pct"], state_means["Low_Birth_Weight_Rate_Pct"], state_means["Early_ANC_Registration_Rate_Pct"], state_means["Delivery_Capture_Rate_Pct"], state_means["Rural_Facility_Share_Pct"]]
        })
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(x=comp_df["Metric"], y=comp_df[selected_district], name=selected_district, marker_color="#1E3A8A"))
        fig_comp.add_trace(go.Bar(x=comp_df["Metric"], y=comp_df["State Average"], name="State Average", marker_color="#94A3B8"))
        fig_comp.update_layout(barmode="group", title="District vs State Benchmark (%)", yaxis_title="Percentage (%)")
        st.plotly_chart(fig_comp, use_container_width=True)

# -------------------------------------------------------------
# SECTION 4: HEALTHCARE INDICATOR COMPARISONS
# -------------------------------------------------------------
elif nav_selection == "⚖️ 4. Indicator Comparisons":
    st.markdown('<div class="main-header">Cross-District Indicator Comparisons</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Benchmarking all 23 districts across clinical rates and infrastructure ratios</div>', unsafe_allow_html=True)

    metric_choice = st.selectbox(
        "Select Metric to Rank Across Districts:",
        [
            "C_Section_Rate_Pct",
            "Low_Birth_Weight_Rate_Pct",
            "Early_ANC_Registration_Rate_Pct",
            "Delivery_Capture_Rate_Pct",
            "Rural_Facility_Share_Pct",
            "Inst_Deliveries"
        ],
        format_func=lambda x: {
            "C_Section_Rate_Pct": "C-Section Delivery Rate (%)",
            "Low_Birth_Weight_Rate_Pct": "Low Birth Weight Rate (%)",
            "Early_ANC_Registration_Rate_Pct": "Early ANC Registration Rate (%)",
            "Delivery_Capture_Rate_Pct": "Delivery Capture Rate (%)",
            "Rural_Facility_Share_Pct": "Rural Facility Share (%)",
            "Inst_Deliveries": "Total Institutional Deliveries"
        }.get(x, x)
    )

    sorted_df = clusters_df.sort_values(metric_choice, ascending=True)
    fig_rank = px.bar(
        sorted_df,
        y="district",
        x=metric_choice,
        orientation="h",
        color=metric_choice,
        color_continuous_scale="Viridis",
        title=f"All 23 Districts Ranked by {metric_choice.replace('_', ' ')}",
        labels={metric_choice: "Value", "district": "District"}
    )
    if "C_Section" in metric_choice:
        fig_rank.add_vline(x=15, line_dash="dash", line_color="red", annotation_text="WHO 15% Upper Threshold")

    fig_rank.update_layout(height=700)
    st.plotly_chart(fig_rank, use_container_width=True)

# -------------------------------------------------------------
# SECTION 5: YEAR-WISE TRENDS
# -------------------------------------------------------------
elif nav_selection == "📈 5. Year-wise Trends":
    st.markdown('<div class="main-header">Longitudinal Healthcare Trends (2008-09 to 2021-22)</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tracking 14 fiscal years of administrative healthcare expansion across West Bengal</div>', unsafe_allow_html=True)

    fig_trends = px.line(
        year_trends,
        x="fiscal_year",
        y="Total_Service_Volume",
        markers=True,
        title="Total Annual Healthcare Service Volume (Absolute Count)",
        labels={"fiscal_year": "Fiscal Year", "Total_Service_Volume": "Total Health Service Volume"}
    )
    st.plotly_chart(fig_trends, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig_recs = px.bar(
            year_trends,
            x="fiscal_year",
            y="Total_Records",
            color="Total_Records",
            title="Active HMIS Indicator Records Per Year (Schema Expansion in 2017-18)",
            labels={"fiscal_year": "Fiscal Year", "Total_Records": "Reported Records"}
        )
        st.plotly_chart(fig_recs, use_container_width=True)
    with col2:
        fig_med = px.line(
            year_trends,
            x="fiscal_year",
            y="Median_Volume",
            markers=True,
            line_shape="spline",
            title="Annual Median Volume per Reported Indicator",
            labels={"fiscal_year": "Fiscal Year", "Median_Volume": "Median Event Count"}
        )
        st.plotly_chart(fig_med, use_container_width=True)

# -------------------------------------------------------------
# SECTION 6: MACHINE LEARNING CLUSTERS
# -------------------------------------------------------------
elif nav_selection == "🤖 6. Machine Learning Clusters":
    st.markdown('<div class="main-header">Machine Learning District Clustering</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Unsupervised segmentation of 23 districts into actionable healthcare archetypes</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    rec = metrics_dict["primary_model_recommendation"]
    with col1:
        st.metric("Primary Algorithm", rec["algorithm"], f"Optimal k={rec['optimal_k']}")
    with col2:
        st.metric("Silhouette Score", f"{rec['silhouette_score']:.4f}", "Optimal Cluster Separation")
    with col3:
        st.metric("Davies-Bouldin Index", f"{rec['davies_bouldin_index']:.4f}", "Lower is Better (<1.0)")

    st.markdown("---")
    st.subheader("Multi-Dimensional Cluster Visualization")

    fig_cluster = px.scatter(
        clusters_df,
        x="Early_ANC_Registration_Rate_Pct",
        y="C_Section_Rate_Pct",
        color="kmeans_cluster_name",
        size="Inst_Deliveries",
        hover_name="district",
        hover_data=["Low_Birth_Weight_Rate_Pct", "Rural_Facility_Share_Pct"],
        title="District Clusters: Early ANC vs C-Section Rate (Bubble Size = Deliveries)",
        labels={
            "Early_ANC_Registration_Rate_Pct": "Early ANC Registration Rate (%) [1st Trimester]",
            "C_Section_Rate_Pct": "C-Section Delivery Rate (%)",
            "kmeans_cluster_name": "Cluster Archetype"
        }
    )
    fig_cluster.add_hline(y=15, line_dash="dash", line_color="gray", annotation_text="WHO 15% Benchmark")
    fig_cluster.update_layout(height=600)
    st.plotly_chart(fig_cluster, use_container_width=True)

    st.subheader("Model Comparison: K-Means vs Agglomerative Hierarchical")
    k_eval_df = pd.DataFrame(metrics_dict["detailed_k_sweep"]["kmeans"])
    agg_eval_df = pd.DataFrame(metrics_dict["detailed_k_sweep"]["agglomerative"])

    comp_table = pd.merge(k_eval_df, agg_eval_df, on="k", suffixes=("_kmeans", "_agglomerative"))
    st.dataframe(
        comp_table[["k", "inertia", "silhouette_score_kmeans", "silhouette_score_agglomerative", "davies_bouldin_index_kmeans", "davies_bouldin_index_agglomerative"]],
        use_container_width=True
    )

    st.caption("Note: With N=23 district observations, clustering captures macro-level health infrastructure archetypes rather than large-N statistical generalizations.")

# -------------------------------------------------------------
# SECTION 7: CLUSTER PROFILES
# -------------------------------------------------------------
elif nav_selection == "🧬 7. Cluster Profiles":
    st.markdown('<div class="main-header">Cluster Archetype Profiles & Policy Implications</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Interpreting public health dynamics using unscaled clinical and infrastructural averages</div>', unsafe_allow_html=True)

    for _, row in profiles_df.iterrows():
        with st.expander(f"📁 Cluster {row['Cluster_ID']}: {row['Cluster_Name']} ({row['District_Count']} Districts)", expanded=True):
            st.markdown(f"**Member Districts**: `{row['District_List']}`")
            m_col1, m_col2, m_col3, m_col4 = st.columns(4)
            with m_col1:
                st.metric("Mean C-Section Rate", f"{row['C_Section_Rate_Mean']:.1f}%")
            with m_col2:
                st.metric("Mean Low Birth Weight", f"{row['LBW_Rate_Mean']:.1f}%")
            with m_col3:
                st.metric("Mean Early ANC (1st Tri)", f"{row['Early_ANC_Rate_Mean']:.1f}%")
            with m_col4:
                st.metric("Mean Rural Facility Share", f"{row['Rural_Facility_Share_Mean']:.1f}%")

    st.markdown("---")
    st.subheader("Comparative Radar / Grouped Analysis")
    prof_comp = profiles_df.melt(
        id_vars=["Cluster_Name"],
        value_vars=["C_Section_Rate_Mean", "LBW_Rate_Mean", "Early_ANC_Rate_Mean", "Delivery_Capture_Rate_Mean", "Rural_Facility_Share_Mean"],
        var_name="Metric",
        value_name="Percentage"
    )
    fig_prof = px.bar(
        prof_comp,
        x="Metric",
        y="Percentage",
        color="Cluster_Name",
        barmode="group",
        title="Clinical & Infrastructure Profile Across Clusters (%)"
    )
    st.plotly_chart(fig_prof, use_container_width=True)

# -------------------------------------------------------------
# SECTION 8: DATA QUALITY & AUDIT
# -------------------------------------------------------------
elif nav_selection == "🔍 8. Data Quality & Audit":
    st.markdown('<div class="main-header">Data Quality, Cleaning Log & Boundary Audit</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Transparent audit log of all preprocessing decisions applied to the raw HMIS data</div>', unsafe_allow_html=True)

    st.subheader("1. Transparent Cleaning Log")
    st.dataframe(cleaning_log, use_container_width=True)

    st.subheader("2. Administrative Boundary Change Audit")
    st.markdown("""
    Between 2014 and 2017, the Government of West Bengal bifurcated multiple administrative districts:
    * **Alipurduar**: Carved out of Jalpaiguri on 25 June 2014. HMIS reporting starts in 2015-16 (7 fiscal years).
    * **Kalimpong**: Carved out of Darjeeling on 14 February 2017. HMIS reporting starts in 2016-17 (6 fiscal years).
    * **Jhargram**: Carved out of Paschim Medinipur on 4 April 2017. HMIS reporting starts in 2016-17 (6 fiscal years).
    * **Paschim Bardhaman vs Purba Bardhaman**: Undivided Bardhaman was split on 7 April 2017. In HMIS source files, earlier records (2015-2020) were reported under `'Barddhaman'`, officially mapped to `'Purba Bardhaman'` (LGD code `306`), while `'Paschim Bardhaman'` (LGD code `704`) only appears separately from `2020-21` onward.
    
    *Conclusion*: Feature engineering uses normalized rates rather than cumulative sums to ensure newly bifurcated districts are evaluated fairly without temporal bias.
    """)

# -------------------------------------------------------------
# SECTION 9: DOWNLOADABLE REPORTS
# -------------------------------------------------------------
elif nav_selection == "📥 9. Downloadable Reports":
    st.markdown('<div class="main-header">Download Verified Data Artifacts</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Export Phase 1 and Phase 2 outputs in CSV and JSON formats for academic submission</div>', unsafe_allow_html=True)

    d_col1, d_col2 = st.columns(2)

    with d_col1:
        st.subheader("Phase 2 Machine Learning Outputs")
        st.download_button(
            "📥 Download Cluster Assignments (CSV)",
            data=clusters_df.to_csv(index=False),
            file_name="cluster_assignments.csv",
            mime="text/csv"
        )
        st.download_button(
            "📥 Download Cluster Profiles (CSV)",
            data=profiles_df.to_csv(index=False),
            file_name="cluster_profiles.csv",
            mime="text/csv"
        )
        st.download_button(
            "📥 Download Model Metrics (JSON)",
            data=json.dumps(metrics_dict, indent=4),
            file_name="model_metrics.json",
            mime="application/json"
        )
        st.download_button(
            "📥 Download Feature Selection Summary (CSV)",
            data=feat_summary.to_csv(index=False),
            file_name="feature_selection_summary.csv",
            mime="text/csv"
        )

    with d_col2:
        st.subheader("Phase 1 Foundational Data Artifacts")
        st.download_button(
            "📥 Download District Health Profiles (CSV)",
            data=dist_prof.to_csv(index=False),
            file_name="district_health_profile.csv",
            mime="text/csv"
        )
        st.download_button(
            "📥 Download Yearly Trends Summary (CSV)",
            data=year_trends.to_csv(index=False),
            file_name="yearly_trends_summary.csv",
            mime="text/csv"
        )
        st.download_button(
            "📥 Download Data Dictionary (CSV)",
            data=data_dict.to_csv(index=False),
            file_name="data_dictionary.csv",
            mime="text/csv"
        )
        st.download_button(
            "📥 Download Cleaning Decision Log (CSV)",
            data=cleaning_log.to_csv(index=False),
            file_name="cleaning_summary.csv",
            mime="text/csv"
        )

st.markdown("---")
st.caption("College Data Science Mini Project | India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science")
