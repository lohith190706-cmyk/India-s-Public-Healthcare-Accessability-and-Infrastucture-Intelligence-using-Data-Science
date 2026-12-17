# Power BI Data Dictionary & Model Schema Reference

## 1. Overview
This document specifies the schema, data types, business definitions, and dimensional roles of all tables and analytical views imported into **Power BI Desktop** from the MySQL database `healthcare_intelligence`.

---

## 2. Fact Table: `healthcare_records`
The primary fact table storing 242,082 granular clinical observations across 23 districts and 7 fiscal reporting years.

| Column Name | Power BI Data Type | Sample Value | Role in Model | Description & Business Rules |
| :--- | :--- | :--- | :--- | :--- |
| `record_id` | Whole Number (`Int64`) | `1024` | Primary Key | Surrogate primary key generated during database ingestion. |
| `fiscal_year` | Text | `2017-18` | Foreign Key | Indian fiscal year (April 1 to March 31). Relates to `dim_fiscal_year[fiscal_year]`. |
| `state` | Text | `West Bengal` | Dimension | State jurisdiction name. Always `West Bengal`. |
| `state_code` | Whole Number (`Int64`) | `19` | Dimension | Official 2011 Census / LGD State Code for West Bengal. |
| `district` | Text | `Murshidabad` | Foreign Key | Standardised district name (23 distinct values). Relates to `dim_district[district]`. |
| `district_lgd_code` | Whole Number (`Int64`) | `314` | Foreign Key | Ministry of Panchayati Raj Local Government Directory Code. |
| `district_as_per_source` | Text | `Murshidabad` | Dimension | Original district name string appearing in raw source HMIS files prior to historical harmonization. |
| `indicator_head` | Text | `Maternal Health` | Dimension | HMIS high-level clinical group classification (e.g., Maternal Health, Child Health, Inpatient). |
| `indicator` | Text | `Total C -Section deliveries performed` | Foreign Key | Official HMIS clinical metric description. Relates to `dim_indicator[indicator]`. |
| `facility_category` | Text | `Public` | Foreign Key | Facility reporting tier (`Combined`, `Public`, `Private`, `Rural`, `Urban`). Relates to `dim_facility_category[facility_category]`. |
| `category` | Text | `Deliveries` | Dimension | Domain category classification. |
| `value` | Decimal Number (`Double`) | `24510.00` | Fact Metric | Reported clinical volume count or measurement. `NULL` if unreported. |
| `unit` | Text | `Numbers` | Dimension | Unit of measure for the reported value (`Numbers`, `%`, etc.). |
| `is_reported` | Whole Number (`Int64`) | `1` | Quality Flag | Binary indicator of data submission: `1` = Reported, `0` = Missing/Unreported. |
| `note` | Text | `Unreported in source` | Attribute | Qualitative annotation documenting reason for missing or adjusted value. |

---

## 3. Dimension Tables

### 3.1 `dim_district`
Provides standardized geographical attributes and administrative identifiers for West Bengal's 23 districts.

| Column Name | Power BI Data Type | Sample Value | Role in Model | Description |
| :--- | :--- | :--- | :--- | :--- |
| `district_lgd_code` | Whole Number (`Int64`) | `318` | Primary Key | Official Local Government Directory code. |
| `district` | Text | `Kolkata` | Unique Alternate Key | Standardised district name used across all visualizations and slicers. |
| `district_as_per_source` | Text | `Kolkata` | Attribute | Source district naming. |
| `state` | Text | `West Bengal` | Attribute | State jurisdiction name. |
| `state_code` | Whole Number (`Int64`) | `19` | Attribute | Census state code. |

### 3.2 `dim_fiscal_year`
Timeline dimension covering the 7 reporting periods from 2015-16 through 2021-22.

| Column Name | Power BI Data Type | Sample Value | Role in Model | Description |
| :--- | :--- | :--- | :--- | :--- |
| `fiscal_year` | Text | `2018-19` | Primary Key | Fiscal year formatted string (`YYYY-YY`). |
| `start_year` | Whole Number (`Int64`) | `2018` | Attribute | Financial calendar year beginning in April. |
| `end_year` | Whole Number (`Int64`) | `2019` | Attribute | Financial calendar year ending in March. |
| `is_post_2017` | Whole Number (`Int64`) | `1` | Filter Flag | `1` = Post-2017 HMIS schema expansion (39 indicators); `0` = Pre-2017 (20 indicators). |

### 3.3 `dim_facility_category`
Controls facility tier filtering and establishes orthogonal reporting axes to prevent double-counting.

| Column Name | Power BI Data Type | Sample Value | Role in Model | Description |
| :--- | :--- | :--- | :--- | :--- |
| `facility_category` | Text | `Public` | Primary Key | Facility category string name. |
| `dimension_type` | Text | `Ownership` | Attribute | Orthogonal axis: `Aggregate`, `Ownership`, or `Geography`. |
| `description` | Text | `All government health centres...` | Attribute | Usage guideline explaining calculation rules. |

### 3.4 `dim_indicator`
Catalog of clinical indicators tracked across HMIS reporting portals.

| Column Name | Power BI Data Type | Sample Value | Role in Model | Description |
| :--- | :--- | :--- | :--- | :--- |
| `indicator_id` | Whole Number (`Int64`) | `12` | Primary Key | Surrogate unique indicator key. |
| `indicator` | Text | `Child immunisation - BCG` | Unique Alternate Key | Full official clinical metric name. |
| `indicator_head` | Text | `Immunisation` | Attribute | Grouping category heading. |
| `category` | Text | `Child Health` | Attribute | Domain classification. |
| `unit` | Text | `Numbers` | Attribute | Measurement unit. |

---

## 4. Machine Learning Table: `district_cluster_assignments`
Stores unsupervised machine learning results (K-Means and Agglomerative Clustering) developed in Phase 2.

| Column Name | Power BI Data Type | Sample Value | Role in Model | Description |
| :--- | :--- | :--- | :--- | :--- |
| `district` | Text | `Kolkata` | Primary Key / FK | Standardised district name. Relates to `dim_district[district]`. |
| `district_lgd_code` | Whole Number (`Int64`) | `318` | Attribute | LGD code. |
| `kmeans_cluster` | Whole Number (`Int64`) | `0` | Attribute | K-Means cluster assignment (0, 1, or 2). |
| `kmeans_cluster_name` | Text | `Urban & Industrial Tertiary Referral Centres` | Attribute | Descriptive archetype title. |
| `kmeans_cluster_desc` | Text | `Predominantly urban tertiary infrastructure...` | Attribute | Detailed clinical & socio-demographic archetype description. |
| `agg_cluster` | Whole Number (`Int64`) | `1` | Attribute | Agglomerative Hierarchical clustering benchmark label (Ward's linkage). |
| `c_section_rate_pct` | Decimal Number (`Double`) | `54.84` | Attribute Metric | Total surgical delivery rate percentage. |
| `low_birth_weight_rate_pct`| Decimal Number (`Double`)| `29.43` | Attribute Metric | Low birth weight prevalence percentage (< 2.5 kg). |
| `early_anc_registration_rate_pct`| Decimal Number (`Double`)| `39.18`| Attribute Metric | First trimester antenatal care registration rate percentage. |
| `delivery_capture_rate_pct`| Decimal Number (`Double`) | `73.32` | Attribute Metric | Institutional delivery capture rate relative to ANC registrations. |
| `public_facility_share_pct`| Decimal Number (`Double`) | `94.15` | Attribute Metric | Public healthcare service volume dependency share. |
| `rural_facility_share_pct` | Decimal Number (`Double`) | `47.21` | Attribute Metric | Rural healthcare service volume dependency share. |

---

## 5. Analytical Views

### 5.1 `vw_district_kpi_summary`
Pre-aggregated district scorecard rolling up 7-year cumulative performance for visual efficiency.

| Column Name | Power BI Data Type | Sample Value | Description |
| :--- | :--- | :--- | :--- |
| `district` | Text | `Bankura` | Standardised district name. |
| `institutional_deliveries` | Whole Number (`Int64`) | `239259` | Cumulative institutional deliveries conducted. |
| `c_sections` | Whole Number (`Int64`) | `61748` | Cumulative caesarean sections performed. |
| `c_section_rate_pct` | Decimal Number (`Double`) | `25.81` | Ratio of C-sections to total institutional deliveries (%). |
| `anc_registrations_total` | Whole Number (`Int64`) | `281149` | Total pregnant women registered for antenatal care. |
| `early_anc_registrations` | Whole Number (`Int64`) | `266006` | Antenatal care registrations within the 1st trimester. |
| `early_anc_rate_pct` | Decimal Number (`Double`) | `94.61` | Percentage of ANC registrations made within 12 weeks. |
| `delivery_capture_rate_pct`| Decimal Number (`Double`) | `85.10` | Percentage of registered ANC women who delivered in an institution. |
| `newborns_weighed` | Whole Number (`Int64`) | `235164` | Total newborns weighed at birth. |
| `newborns_lbw` | Whole Number (`Int64`) | `64481` | Newborns with birth weight < 2.5 kg. |
| `lbw_rate_pct` | Decimal Number (`Double`) | `27.42` | Percentage of weighed newborns born with low birth weight. |
| `bcg_doses` | Whole Number (`Int64`) | `250351` | Total BCG birth vaccines administered. |
| `opv0_doses` | Whole Number (`Int64`) | `233415` | Total Oral Polio Vaccine birth doses administered. |
| `total_ipd_census` | Whole Number (`Int64`) | `8376150` | Cumulative midnight inpatient bed headcounts. |
| `public_facility_share_pct`| Decimal Number (`Double`) | `99.48` | Proportion of reported services delivered in public facilities. |
| `rural_facility_share_pct` | Decimal Number (`Double`) | `90.19` | Proportion of reported services delivered in rural facilities. |
| `total_aggregate_volume` | Decimal Number (`Double`) | `99508906` | Cumulative total clinical volume under combined category. |

### 5.2 `vw_yearly_kpi_trends`
Annual longitudinal trajectory view for time-series charts.

| Column Name | Power BI Data Type | Sample Value | Description |
| :--- | :--- | :--- | :--- |
| `fiscal_year` | Text | `2020-21` | Reporting fiscal year. |
| `institutional_deliveries` | Whole Number (`Int64`) | `1214080` | Statewide institutional deliveries in that fiscal year. |
| `c_sections` | Whole Number (`Int64`) | `463521` | Statewide caesarean sections performed. |
| `c_section_rate_pct` | Decimal Number (`Double`) | `38.18` | Statewide annual caesarean section rate (%). |
| `anc_registrations_total` | Whole Number (`Int64`) | `1412035` | Statewide annual antenatal care registrations. |
| `early_anc_rate_pct` | Decimal Number (`Double`) | `88.42` | Statewide annual early ANC registration rate (%). |
| `lbw_rate_pct` | Decimal Number (`Double`) | `21.84` | Statewide annual low birth weight prevalence (%). |
| `total_clinical_volume` | Decimal Number (`Double`) | `54210982` | Statewide total clinical service volume. |
| `prev_year_volume` | Decimal Number (`Double`) | `51023410` | Previous year's clinical service volume (via `LAG()`). |
| `yoy_volume_growth_pct` | Decimal Number (`Double`) | `6.25` | Annual volume growth rate percentage. |
| `reporting_completeness_pct`| Decimal Number (`Double`) | `99.12` | Percentage of expected data fields reported. |
