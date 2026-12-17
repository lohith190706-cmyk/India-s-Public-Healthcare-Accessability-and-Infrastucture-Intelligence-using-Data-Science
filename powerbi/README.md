# Power BI Desktop Integration Guide

## 1. Executive Summary & Architecture Overview
This directory provides complete specifications, data dictionaries, DAX formulas, and dashboard blueprints to integrate the **India's Public Healthcare Accessibility & Infrastructure Intelligence** MySQL database with **Microsoft Power BI Desktop**.

The end-to-end data flow operates as follows:

```
[HMIS Raw CSV Data] 
       ↓ (Phase 1: Pandas / NumPy Data Cleaning & Normalization)
[Cleaned Healthcare CSV & ML Feature Outputs]
       ↓ (Part 1: MySQL Ingestion via LOAD DATA LOCAL INFILE)
[MySQL Database: healthcare_intelligence]
  ├── Fact Table: healthcare_records (242,082 rows)
  ├── Dimension Tables: dim_district, dim_fiscal_year, dim_facility_category, dim_indicator
  ├── ML Cluster Assignments: district_cluster_assignments (23 districts)
  └── Analytical Views: vw_district_kpi_summary, vw_yearly_kpi_trends, etc.
       ↓ (Part 2: MySQL Connector/NET & Power BI Power Query Import)
[Power BI Desktop Star Schema Model]
       ↓ (Part 3: DAX Calculated Measures & Dimensional Modeling)
[Interactive 4-Page Power BI Executive Dashboard]
  ├── Page 1: Healthcare Overview (State KPIs & Governance)
  ├── Page 2: District Healthcare Analysis (Clinical Rankings & Outliers)
  ├── Page 3: Healthcare Trends (Longitudinal Trajectory 2015-16 to 2021-22)
  └── Page 4: Machine Learning Insights (Unsupervised Cluster Archetypes)
```

---

## 2. Prerequisites & Driver Installation
Before connecting Power BI Desktop to MySQL, install the official database driver:

1. **Download Connector**:
   - Download the official **MySQL Connector/NET** (Version 8.0.33 or 8.4.x) from the [MySQL Official Community Downloads](https://dev.mysql.com/downloads/connector/net/).
   - Alternatively, install the **MySQL ODBC 8.0 Unicode Driver** (64-bit).
2. **Installation Verification**:
   - Run the installer with default settings (`Typical`).
   - Restart Power BI Desktop to register the new database provider.
3. **Database Server Readiness**:
   - Ensure the MySQL service is active and listening on port `3306`.
   - Verify that the database `healthcare_intelligence` has been created and populated using scripts `sql/01_create_database.sql` through `sql/03_import_instructions.sql`.

---

## 3. Connecting Power BI Desktop to MySQL

### Step-by-Step Connection Instructions:
1. Open **Power BI Desktop**.
2. On the **Home** ribbon, click **Get Data** -> **More...** -> **Database** -> **MySQL Database** -> click **Connect**.
3. In the **MySQL database** configuration modal:
   - **Server**: `127.0.0.1:3306` (or `localhost`)
   - **Database**: `healthcare_intelligence`
   - **Data Connectivity mode**: Select **Import** (*Recommended* for fast in-memory DAX evaluation and star-schema relationships).
   - Under *Advanced options*, leave SQL statement blank to import tables/views directly.
4. Click **OK**.
5. When prompted for credentials:
   - Select **Database** on the left menu.
   - Enter your MySQL **Username** (e.g., `root`) and **Password**.
   - Set encryption to *Unencrypted* if connecting to a local developer instance without SSL certificates, then click **Connect**.

---

## 4. Tables and Analytical Views to Import

In the **Navigator** dialog, select the following objects:

| Object Name | Object Type | Business Purpose in Model |
| :--- | :--- | :--- |
| `dim_district` | Dimension Table | District geographic attributes, LGD codes, source names |
| `dim_fiscal_year` | Dimension Table | Reporting year timeline, pre/post-2017 schema flags |
| `dim_facility_category`| Dimension Table | Facility classification tiers, orthogonal axes |
| `dim_indicator` | Dimension Table | Clinical indicator catalogue, headings, units |
| `healthcare_records` | Fact Table | Granular 242,082 observations (for detailed filtering) |
| `district_cluster_assignments` | ML Dimension | Phase 2 K-Means & Agglomerative cluster labels & descriptions |
| `vw_district_kpi_summary` | Analytical View | District scorecard rollups (optimized for Pages 1 & 2) |
| `vw_yearly_kpi_trends` | Analytical View | Annual trend metrics & YoY growth (for Page 3) |
| `vw_district_cluster_insights` | Analytical View | Pre-joined district metrics with ML clusters (for Page 4) |

> [!TIP]
> If building a lightweight executive dashboard, importing the 4 dimension tables, `district_cluster_assignments`, and the 3 analytical views (`vw_district_kpi_summary`, `vw_yearly_kpi_trends`, `vw_facility_ownership_comparison`) provides instantaneous rendering speeds (< 100 ms per visual).

---

## 5. Star-Schema Dimensional Data Model

In the **Model View** of Power BI Desktop, establish the following 1-to-many (`1:*`) relationships with **Single** cross-filter direction:

```mermaid
erDiagram
    dim_district ||--o{ healthcare_records : "district"
    dim_fiscal_year ||--o{ healthcare_records : "fiscal_year"
    dim_facility_category ||--o{ healthcare_records : "facility_category"
    dim_indicator ||--o{ healthcare_records : "indicator"
    dim_district ||--|| district_cluster_assignments : "district"
    dim_district ||--|| vw_district_kpi_summary : "district"
    dim_fiscal_year ||--o{ vw_yearly_kpi_trends : "fiscal_year"
```

### Relationship Properties:
1. `dim_district[district]` (1) $\to$ `healthcare_records[district]` (*) [Active]
2. `dim_fiscal_year[fiscal_year]` (1) $\to$ `healthcare_records[fiscal_year]` (*) [Active]
3. `dim_facility_category[facility_category]` (1) $\to$ `healthcare_records[facility_category]` (*) [Active]
4. `dim_indicator[indicator]` (1) $\to$ `healthcare_records[indicator]` (*) [Active]
5. `dim_district[district]` (1) $\to$ `district_cluster_assignments[district]` (1) [Active, Both directions]

---

## 6. Data Refresh Procedures

### Scheduled & Manual Refresh:
- **Manual Refresh in Desktop**: Click the **Refresh** button on the **Home** ribbon. Power BI Desktop will query MySQL and refresh all tables in seconds.
- **Power BI Service (Cloud)**:
  1. Publish the `.pbix` file to Power BI Service (**Home** -> **Publish**).
  2. Install and configure the **On-premises Data Gateway (Standard Mode)** on the Windows host machine hosting MySQL.
  3. Under Dataset Settings -> **Gateway connection**, bind the dataset to the local MySQL instance.
  4. Schedule daily or weekly automated data refreshes.

---

## 7. Documentation Roadmap
- Detailed schema definitions: [data_dictionary.md](file:///d:/Healthcare_Intelligence/powerbi/data_dictionary.md)
- Complete DAX formula library: [dax_measures.md](file:///d:/Healthcare_Intelligence/powerbi/dax_measures.md)
- Visual page wireframes & specifications: [dashboard_design.md](file:///d:/Healthcare_Intelligence/powerbi/dashboard_design.md)
