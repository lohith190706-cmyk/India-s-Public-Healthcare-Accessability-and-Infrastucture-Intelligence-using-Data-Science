# Power BI Dashboard Visual Design & Implementation Blueprint

## 1. Executive Summary & Design System
This document provides exact, pixel-level blueprints and layout specifications for the 4-page interactive executive report in **Microsoft Power BI Desktop**.

### Design System & Theme Tokens:
- **Canvas Dimensions**: 16:9 widescreen ($1280 \times 720\text{ px}$ or $1920 \times 1080\text{ px}$).
- **Color Palette**:
  - **Primary Corporate**: `#1A365D` (Deep Navy - Headers, Cards, Primary Series)
  - **Secondary Brand**: `#008080` (Clinical Teal - Primary Healthcare Metrics)
  - **Accent / Alert**: `#E53E3E` (Crimson - High C-section & LBW Outlier Alerts)
  - **Success / Healthy**: `#38A169` (Forest Green - High Early ANC & Completeness)
  - **Background**: `#F7FAFC` (Soft Canvas Tint)
  - **Card / Visual Container**: `#FFFFFF` with `#E2E8F0` 1px border and 4px corner radius.
- **Typography**:
  - KPI Hero Numbers: *Segoe UI Semibold*, 24pt
  - Visual Titles: *Segoe UI Bold*, 12pt
  - Axis Labels & Data Labels: *Segoe UI*, 9pt

---

## 2. Page 1: Healthcare Overview

### 2.1 Purpose & Target Audience
Provides the State Health Secretary, National Health Mission (NHM) directors, and Chief Medical Officers with a high-level summary of total healthcare reporting volume, system-wide data completeness, and facility tier breakdowns across West Bengal.

### 2.2 Global Page Slicers (Top Filter Bar)
- **Slicer 1 (Fiscal Year)**: Dropdown or Tile slicer mapped to `dim_fiscal_year[fiscal_year]`. Default: *Select All*.
- **Slicer 2 (District)**: Dropdown with search mapped to `dim_district[district]`. Default: *Select All*.
- **Slicer 3 (Facility Dimension)**: Tile slicer mapped to `dim_facility_category[dimension_type]`.

### 2.3 Visual Layout Grid ($1280 \times 720\text{ px}$)

```
+---------------------------------------------------------------------------------------------------+
|  HEADER: India's Public Healthcare Accessibility & Infrastructure Intelligence (Statewide Overview) |
+---------------------------------------------------------------------------------------------------+
|  [KPI Card 1]      |  [KPI Card 2]       |  [KPI Card 3]      |  [KPI Card 4]     |  [KPI Card 5]     |
|  Total Records     |  Completeness %     |  Districts         |  Total Deliveries |  C-Section Rate % |
|  242,082           |  99.12%             |  23                |  5.56 M           |  35.85%           |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 1: Top 10 Districts by Volume    |  VISUAL 2: Facility Tier Breakdown (Donut Charts)     |
|  (Horizontal Bar Chart)                  |  - Chart A: Public (98.4%) vs Private (1.6%)          |
|  Y-Axis: district                        |  - Chart B: Rural (78.9%) vs Urban (21.1%)            |
|  X-Axis: [Total Service Volume]          |                                                       |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 3: Reporting Completeness Gauge  |  VISUAL 4: Indicator Submission Matrix by District     |
|  Value: [Reporting Completeness %]       |  Rows: district                                       |
|  Target: 99.5%                           |  Values: [Total Records], [Reported], [Completeness %]|
+---------------------------------------------------------------------------------------------------+
```

### 2.4 Visual Configuration Details:
1. **Top KPI Hero Cards (5 Cards)**:
   - Card 1: `[Total Records]` (Format: `#,##0`)
   - Card 2: `[Reporting Completeness %]` (Format: `0.0%`, Color rule: Green if $\ge 99.0\%$, Amber if $95-99\%$, Red if $<95\%$)
   - Card 3: `[District Count]` (Format: `0`)
   - Card 4: `[Total Institutional Deliveries]` (Display units: Millions `0.00 M`)
   - Card 5: `[C-Section Rate %]` (Format: `0.00%`, Callout color: `#E53E3E`)
2. **Visual 1 (Horizontal Bar Chart)**:
   - **X-Axis**: `[Total Service Volume]`
   - **Y-Axis**: `dim_district[district]` (Sorted descending by volume)
   - **Data Labels**: Enabled (Formatted in Millions)
3. **Visual 2 (Dual Donut Charts)**:
   - **Donut A (Ownership)**: Legend = `Public`, `Private`; Values = `[Public Facility Volume]`, `[Private Facility Volume]`.
   - **Donut B (Geography)**: Legend = `Rural`, `Urban`; Values = `[Rural Facility Volume]`, `[Urban Facility Volume]`.
4. **Visual 3 (Radial Gauge)**:
   - **Value**: `[Reporting Completeness %]`
   - **Minimum**: `0.80` (80%), **Target**: `0.995` (99.5%), **Maximum**: `1.00` (100%).

---

## 3. Page 2: District Healthcare Analysis

### 3.1 Purpose & Target Audience
Enables District Magistrates (DMs), Chief Medical Officers of Health (CMOHs), and program officers to benchmark their district's maternal and child health indicators against state averages, detect surgical delivery anomalies, and identify neonatal vulnerability hotspots.

### 3.2 Visual Layout Grid

```
+---------------------------------------------------------------------------------------------------+
|  HEADER: District Healthcare Performance & Clinical Disparities Analysis                          |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 1: Institutional Deliveries vs. C-Sections |  VISUAL 2: Clinical Risk Scatter Quadrant    |
|  (Clustered Column Chart)                          |  (Scatter Plot: 23 District Bubbles)          |
|  X-Axis: district                                  |  X-Axis: [C-Section Rate %] (10% to 65%)      |
|  Y-Axis 1: [Total Institutional Deliveries]        |  Y-Axis: [Low Birth Weight Rate %] (5% to 35%)|
|  Y-Axis 2 (Line): [C-Section Rate %]               |  Size: [Total Institutional Deliveries]       |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 3: Early ANC Registration Outreach         |  VISUAL 4: Comprehensive District Scorecard  |
|  (Ranked Horizontal Bar Chart)                     |  (Matrix Table with Conditional Formatting)  |
|  Y-Axis: district                                  |  Columns: Deliveries, C-Sec %, LBW %, ANC %  |
|  X-Axis: [Early ANC Rate %]                        |  Data Bars & Color Gradients Enabled         |
+---------------------------------------------------------------------------------------------------+
```

### 3.3 Visual Configuration Details:
1. **Visual 1 (Line and Clustered Column Chart)**:
   - **Shared X-Axis**: `dim_district[district]`
   - **Column Values**: `[Total Institutional Deliveries]` (Teal bars `#008080`)
   - **Line Values**: `[C-Section Rate %]` (Crimson line `#E53E3E`, marker size 5)
   - **Reference Line**: Constant line at $15.0\%$ representing the **WHO Upper Threshold for Medically Justified C-Sections**.
2. **Visual 2 (Scatter Plot - Clinical Quadrant Analysis)**:
   - **X-Axis**: `[C-Section Rate %]`
   - **Y-Axis**: `[Low Birth Weight Rate %]`
   - **Details / Legend**: `dim_district[district]`
   - **Size**: `[Total Institutional Deliveries]`
   - **Quadrants Interpretation**:
     - *Top-Right*: High Surgical Intervention & High Neonatal Risk (Tertiary referral centres: Kolkata, North 24 Parganas).
     - *Bottom-Left*: Low Surgical Intervention & Low LBW (Specialized profile: Kalimpong).
     - *Bottom-Right*: High C-section with Normal LBW (Excess elective caesarean sections: Nadia, Hooghly).
3. **Visual 3 (Ranked Bar Chart - Early ANC Outreach)**:
   - **Y-Axis**: `dim_district[district]`
   - **X-Axis**: `[Early ANC Rate %]`
   - **Color Alert**: Highlight Jhargram ($97.95\%$) and Bankura ($94.61\%$) in green; highlight Kolkata ($39.18\%$) in red (capturing late registration/out-of-district referrals).
4. **Visual 4 (Matrix Scorecard)**:
   - **Rows**: `dim_district[district]`
   - **Values**: `[Total Institutional Deliveries]`, `[C-Section Rate %]`, `[Low Birth Weight Rate %]`, `[Early ANC Rate %]`, `[Public Facility Share %]`.
   - **Conditional Formatting**: Background color gradient on `[C-Section Rate %]` (Green $\to$ Yellow $\to$ Red).

---

## 4. Page 3: Healthcare Trends (Longitudinal Trajectory 2015-16 to 2021-22)

### 4.1 Purpose & Target Audience
Tracks 7-year multi-year evolutions, identifies pandemic shocks (e.g. 2020-21 COVID-19 disruption), analyzes the secular growth in surgical deliveries, and documents the structural portal transition in 2017-18.

### 4.2 Visual Layout Grid

```
+---------------------------------------------------------------------------------------------------+
|  HEADER: Longitudinal Healthcare Delivery & Policy Trajectories (2015-16 to 2021-22)             |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 1: Maternal Delivery Trajectory            |  VISUAL 2: Clinical Quality Rates Over Time   |
|  (Line & Area Chart)                               |  (Multi-Line Chart)                           |
|  X-Axis: fiscal_year                               |  X-Axis: fiscal_year                          |
|  Values: [Institutional Deliveries], [C-Sections]  |  Series: [C-Section Rate %], [Early ANC Rate %|
+---------------------------------------------------------------------------------------------------+
|  VISUAL 3: Year-over-Year Service Volume Growth    |  VISUAL 4: Essential Birth Vaccines Delivery  |
|  (Waterfall or Clustered Column Chart)             |  (Stacked Column Chart)                       |
|  X-Axis: fiscal_year                               |  X-Axis: fiscal_year                          |
|  Values: [YoY Delivery Growth %]                   |  Values: [BCG Birth Doses], [OPV 0 Doses]     |
+---------------------------------------------------------------------------------------------------+
```

### 4.3 Visual Configuration Details:
1. **Visual 1 (Area & Line Chart)**:
   - **X-Axis**: `dim_fiscal_year[fiscal_year]` (Sorted chronologically)
   - **Values**: `[Total Institutional Deliveries]`, `[Total C-Sections]`
   - **Annotation Markers**:
     - *2017-18*: Portal transition to 39 comprehensive indicators.
     - *2020-21*: Impact of COVID-19 pandemic on institutional deliveries.
2. **Visual 2 (Multi-Line Chart - Clinical Rates Evolution)**:
   - **X-Axis**: `dim_fiscal_year[fiscal_year]`
   - **Line 1 (Crimson)**: `[C-Section Rate %]` (Shows steady increase from $28.3\%$ in 2015-16 to $>40\%$ in 2021-22).
   - **Line 2 (Teal)**: `[Early ANC Rate %]` (Shows improvement from $82.1\%$ to $90.5\%$).
   - **Line 3 (Amber)**: `[Low Birth Weight Rate %]` (Monitors neonatal trend around $20\%-24\%$).
3. **Visual 3 (YoY Volume Growth Column Chart)**:
   - **X-Axis**: `dim_fiscal_year[fiscal_year]`
   - **Y-Axis**: `[YoY Delivery Growth %]`
   - **Conditional Color**: Green if positive, Red if negative.
4. **Visual 4 (Stacked Column Chart - Birth Immunizations)**:
   - **X-Axis**: `dim_fiscal_year[fiscal_year]`
   - **Values**: `[BCG Birth Doses]`, `[OPV 0 Birth Doses]`

---

## 5. Page 4: Machine Learning Insights (Clustering Archetypes)

### 5.1 Purpose & Target Audience
Presents the unsupervised machine learning findings developed in Phase 2 (K-Means and Agglomerative Clustering), segmenting the 23 districts into three distinct operational archetypes to guide differentiated resource allocation and healthcare interventions.

### 5.2 Visual Layout Grid

```
+---------------------------------------------------------------------------------------------------+
|  HEADER: Machine Learning District Clustering & Healthcare Archetype Intelligence                  |
+---------------------------------------------------------------------------------------------------+
|  [Archetype Card 1]           |  [Archetype Card 2]           |  [Archetype Card 3]               |
|  Urban & Tertiary Centres     |  Rural Primary Backbone       |  Isolated Hill District           |
|  3 Districts (Kolkata, etc.)  |  19 Districts (Bankura, etc.) |  1 District (Kalimpong)           |
|  Avg C-Sec: 45.72%            |  Avg C-Sec: 33.72%            |  Avg C-Sec: 40.71%                |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 1: Unsupervised ML Cluster Segmentation   |  VISUAL 2: Archetype Profile Comparison       |
|  (Scatter Plot / PCA Coordinates)                  |  (Clustered Column or Radar Chart)            |
|  X-Axis: [Public Facility Share %]                 |  X-Axis: Clinical Feature                     |
|  Y-Axis: [C-Section Rate %]                        |  Series: Cluster 0, Cluster 1, Cluster 2      |
|  Color: kmeans_cluster_name                        |                                               |
+---------------------------------------------------------------------------------------------------+
|  VISUAL 3: District Cluster Roster Table with Policy Recommendations                              |
|  Columns: district, Cluster Name, Institutional Deliveries, C-Sec %, LBW %, ASHA Early ANC %     |
+---------------------------------------------------------------------------------------------------+
```

### 5.3 Cluster Archetype Profile Summary:

| Cluster ID | Archetype Title | District Count | Constituent Districts | Key Defining Characteristics | Policy Action |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **Cluster 0** | **Urban & Industrial Tertiary Referral Centres** | 3 | Kolkata, North 24 Parganas, Paschim Bardhaman | High urban share ($>50\%$), elevated C-section rate ($45.7\%$), high LBW ($25.9\%$) due to tertiary referral bias. | Strengthen suburban secondary hospitals to filter uncomplicated deliveries. |
| **Cluster 1** | **Rural & Semi-Urban Primary Healthcare Backbone** | 19 | Bankura, Birbhum, Murshidabad, Nadia, Purulia, South 24 Parganas, etc. | Overwhelming public facility dependence ($>98\%$), high rural share ($84.1\%$), excellent ASHA early ANC outreach ($90.5\%$). | Expand First Referral Units (FRUs) and 24x7 blood storage to support institutional births. |
| **Cluster 2** | **Isolated High-Altitude Hill District** | 1 | Kalimpong | Low absolute delivery volume ($7,770$), unique epidemiological profile (lowest LBW: $7.5\%$), high C-section reliance ($40.7\%$). | Strengthen high-altitude emergency obstetric transport and cold-chain resilience. |

### 5.4 Visual Configuration Details:
1. **Visual 1 (Scatter Plot - Cluster Segmentation)**:
   - **X-Axis**: `district_cluster_assignments[public_facility_share_pct]`
   - **Y-Axis**: `district_cluster_assignments[c_section_rate_pct]`
   - **Legend / Color**: `district_cluster_assignments[kmeans_cluster_name]`
   - **Size**: `district_cluster_assignments[institutional_deliveries]`
   - **Tooltips**: `district`, `kmeans_cluster_desc`, `early_anc_registration_rate_pct`, `low_birth_weight_rate_pct`.
2. **Visual 2 (Archetype Clustered Column Chart)**:
   - **X-Axis**: Metric Names (`C-Section Rate %`, `Early ANC Rate %`, `Low Birth Weight Rate %`, `Rural Share %`)
   - **Legend**: `kmeans_cluster_name`
   - **Y-Axis**: Percentage Value ($0\% - 100\%$)
3. **Visual 3 (Table - Cluster Roster & Clinical Attributes)**:
   - **Fields**: `district`, `kmeans_cluster_name`, `institutional_deliveries`, `c_section_rate_pct`, `low_birth_weight_rate_pct`, `early_anc_registration_rate_pct`, `public_facility_share_pct`.
   - **Conditional Color Formatting**: Color rows by `kmeans_cluster`.
