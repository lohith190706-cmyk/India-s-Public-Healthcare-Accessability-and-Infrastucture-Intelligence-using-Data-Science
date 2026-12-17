-- ==============================================================================
-- 03_import_instructions.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Automated Data Ingestion, Dimensional Population, and Verification
-- ==============================================================================

USE healthcare_intelligence;

-- ==============================================================================
-- SECTION 1: SERVER & SESSION PRE-REQUISITES
-- ==============================================================================
-- Prior to executing LOAD DATA LOCAL INFILE, ensure local infile permissions are enabled:
-- 1. Server-side activation (run as root / administrator):
SET GLOBAL local_infile = 1;

-- 2. Client-side activation:
-- If using MySQL CLI, connect with the flag:
--    mysql --local-infile=1 -u root -p healthcare_intelligence
-- If using MySQL Workbench:
--    Edit -> Preferences -> SQL Editor -> Check "Allow LOAD DATA LOCAL INFILE"
--    Reconnect to the MySQL server instance.


-- ==============================================================================
-- SECTION 2: POPULATE DIMENSION TABLES FIRST (Referential Foundation)
-- ==============================================================================

-- 2.1 Populate dim_facility_category
-- Clarifies orthogonal breakdown dimensions to prevent double-counting
INSERT INTO dim_facility_category (facility_category, dimension_type, description)
VALUES 
    ('Public and Private Facilities OR Rural and Urban Facilities', 'Aggregate', 'Combined state-wide total encompassing all public, private, rural, and urban facilities. Use for state & district aggregates.'),
    ('Public', 'Ownership', 'All government health centres (Sub-Centres, PHCs, CHCs, SDHs, DHs, and Medical Colleges). Sums with Private to equal total volume.'),
    ('Private', 'Ownership', 'Accredited and registered private nursing homes and hospitals. Sums with Public to equal total volume.'),
    ('Rural', 'Geography', 'Facilities located in rural administrative tiers. Sums with Urban to equal total volume.'),
    ('Urban', 'Geography', 'Facilities located in municipal and metropolitan jurisdictions. Sums with Rural to equal total volume.')
ON DUPLICATE KEY UPDATE description = VALUES(description);

-- 2.2 Populate dim_fiscal_year
INSERT INTO dim_fiscal_year (fiscal_year, start_year, end_year, is_post_2017)
VALUES
    ('2015-16', 2015, 2016, 0),
    ('2016-17', 2016, 2017, 0),
    ('2017-18', 2017, 2018, 1),
    ('2018-19', 2018, 2019, 1),
    ('2019-20', 2019, 2020, 1),
    ('2020-21', 2020, 2021, 1),
    ('2021-22', 2021, 2022, 1)
ON DUPLICATE KEY UPDATE is_post_2017 = VALUES(is_post_2017);


-- ==============================================================================
-- SECTION 3: INGEST FACT TABLE (healthcare_records)
-- ==============================================================================
-- Path note: Update the absolute filepath to match your system.
-- On Windows, forward slashes '/' are required in MySQL paths.
-- Example: 'D:/Healthcare_Intelligence/data/processed/cleaned_healthcare_data.csv'

LOAD DATA LOCAL INFILE 'D:/Healthcare_Intelligence/data/processed/cleaned_healthcare_data.csv'
INTO TABLE healthcare_records
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' 
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
    fiscal_year,
    state,
    state_code,
    district,
    district_lgd_code,
    district_as_per_source,
    indicator_head,
    indicator,
    facility_category,
    category,
    @val_value,
    unit,
    is_reported,
    @val_note
)
SET 
    value = NULLIF(TRIM(@val_value), ''),
    note = NULLIF(TRIM(@val_note), '');


-- ==============================================================================
-- SECTION 4: POPULATE DERIVED DIMENSIONS FROM FACT TABLE
-- ==============================================================================

-- 4.1 Populate dim_district from imported records
INSERT IGNORE INTO dim_district (district_lgd_code, district, district_as_per_source, state, state_code)
SELECT DISTINCT 
    district_lgd_code,
    district,
    district_as_per_source,
    state,
    state_code
FROM healthcare_records
ORDER BY district;

-- 4.2 Populate dim_indicator from imported records
INSERT IGNORE INTO dim_indicator (indicator, indicator_head, category, unit)
SELECT DISTINCT 
    indicator,
    indicator_head,
    category,
    unit
FROM healthcare_records
ORDER BY indicator;


-- ==============================================================================
-- SECTION 5: INGEST PHASE 2 ML CLUSTER ASSIGNMENTS
-- ==============================================================================
-- Load district ML clustering results for Power BI segmentation and dashboard overlays

LOAD DATA LOCAL INFILE 'D:/Healthcare_Intelligence/outputs/results/cluster_assignments.csv'
INTO TABLE district_cluster_assignments
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' 
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(
    district,
    @ANC_Total,
    @BCG_Doses,
    @C_Sections,
    @Early_ANC,
    @IPD_Census,
    @Inst_Deliveries,
    @LBW_Count,
    @Newborns_Weighed,
    @OPV0_Doses,
    @Private,
    @Public,
    @Rural,
    @Urban,
    @C_Section_Rate_Pct,
    @Low_Birth_Weight_Rate_Pct,
    @Early_ANC_Registration_Rate_Pct,
    @Delivery_Capture_Rate_Pct,
    @Public_Facility_Share_Pct,
    @Rural_Facility_Share_Pct,
    @Log10_Inst_Deliveries,
    @Log10_IPD_Census,
    @Log10_BCG_Doses,
    kmeans_cluster,
    kmeans_cluster_name,
    kmeans_cluster_desc,
    agg_cluster
)
SET 
    district_lgd_code = (SELECT district_lgd_code FROM dim_district WHERE dim_district.district = district_cluster_assignments.district LIMIT 1),
    c_section_rate_pct = CAST(@C_Section_Rate_Pct AS DECIMAL(5, 2)),
    low_birth_weight_rate_pct = CAST(@Low_Birth_Weight_Rate_Pct AS DECIMAL(5, 2)),
    early_anc_registration_rate_pct = CAST(@Early_ANC_Registration_Rate_Pct AS DECIMAL(5, 2)),
    delivery_capture_rate_pct = CAST(@Delivery_Capture_Rate_Pct AS DECIMAL(5, 2)),
    public_facility_share_pct = CAST(@Public_Facility_Share_Pct AS DECIMAL(5, 2)),
    rural_facility_share_pct = CAST(@Rural_Facility_Share_Pct AS DECIMAL(5, 2));


-- ==============================================================================
-- SECTION 6: INGESTION AUDIT & ROW COUNT VERIFICATION
-- ==============================================================================
SELECT 'healthcare_records' AS table_name, COUNT(*) AS row_count, 242082 AS expected_count FROM healthcare_records
UNION ALL
SELECT 'dim_district', COUNT(*), 23 FROM dim_district
UNION ALL
SELECT 'dim_fiscal_year', COUNT(*), 7 FROM dim_fiscal_year
UNION ALL
SELECT 'dim_facility_category', COUNT(*), 5 FROM dim_facility_category
UNION ALL
SELECT 'dim_indicator', COUNT(*), 39 FROM dim_indicator
UNION ALL
SELECT 'district_cluster_assignments', COUNT(*), 23 FROM district_cluster_assignments;
