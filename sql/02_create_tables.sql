-- ==============================================================================
-- 02_create_tables.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Table Definitions: Fact Table, Dimensional Models, and ML Output Storage
-- ==============================================================================

USE healthcare_intelligence;

-- Drop tables in reverse dependency order if needed for clean re-runs
DROP TABLE IF EXISTS healthcare_records;
DROP TABLE IF EXISTS district_cluster_assignments;
DROP TABLE IF EXISTS dim_facility_category;
DROP TABLE IF EXISTS dim_indicator;
DROP TABLE IF EXISTS dim_fiscal_year;
DROP TABLE IF EXISTS dim_district;

-- ------------------------------------------------------------------------------
-- 1. FACT TABLE: healthcare_records
-- Main repository of 242,082 HMIS public healthcare observations (2015-16 to 2021-22)
-- ------------------------------------------------------------------------------
CREATE TABLE healthcare_records (
    record_id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT 'Surrogate primary key',
    fiscal_year VARCHAR(10) NOT NULL COMMENT 'Indian fiscal reporting year (e.g., 2015-16)',
    state VARCHAR(50) NOT NULL COMMENT 'State jurisdiction (West Bengal)',
    state_code INT NOT NULL COMMENT 'National Census/LGD State Code (19)',
    district VARCHAR(50) NOT NULL COMMENT 'Standardised 23-district administrative name',
    district_lgd_code INT NOT NULL COMMENT 'Ministry of Panchayati Raj Local Government Directory Code',
    district_as_per_source VARCHAR(50) NOT NULL COMMENT 'Raw source district name before historical standardization',
    indicator_head VARCHAR(150) NOT NULL COMMENT 'HMIS clinical group heading (e.g., Maternal Health)',
    indicator VARCHAR(255) NOT NULL COMMENT 'Specific HMIS clinical metric description',
    facility_category VARCHAR(100) NOT NULL COMMENT 'Reporting facility category (Combined, Public, Private, Rural, Urban)',
    category VARCHAR(50) NOT NULL COMMENT 'Classification domain (e.g., Inpatient, Deliveries, Immunisation)',
    value DECIMAL(15, 2) NULL COMMENT 'Reported clinical value (NULL preserved for missing/unreported items)',
    unit VARCHAR(50) NOT NULL COMMENT 'Measurement unit (Numbers, %, etc.)',
    is_reported TINYINT(1) NOT NULL DEFAULT 1 COMMENT 'Data quality flag: 1 = Reported, 0 = Missing/Unreported',
    note VARCHAR(50) NULL COMMENT 'Quality notes (e.g., Unreported in source)',

    -- Composite and single-column indexes for high-frequency Power BI & SQL aggregation
    INDEX idx_district (district),
    INDEX idx_fiscal_year (fiscal_year),
    INDEX idx_indicator (indicator(191)),
    INDEX idx_facility_category (facility_category),
    INDEX idx_is_reported (is_reported),
    INDEX idx_district_year (district, fiscal_year),
    INDEX idx_dist_year_fac (district, fiscal_year, facility_category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='HMIS healthcare performance observations fact table';


-- ------------------------------------------------------------------------------
-- 2. DIMENSION TABLE: dim_district
-- Standardised 23 districts of West Bengal with LGD Codes and source tracking
-- ------------------------------------------------------------------------------
CREATE TABLE dim_district (
    district_lgd_code INT PRIMARY KEY COMMENT 'LGD unique code',
    district VARCHAR(50) NOT NULL UNIQUE COMMENT 'Standardised district name',
    district_as_per_source VARCHAR(50) NOT NULL COMMENT 'Source district naming',
    state VARCHAR(50) NOT NULL DEFAULT 'West Bengal',
    state_code INT NOT NULL DEFAULT 19
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Standardised District Dimension';


-- ------------------------------------------------------------------------------
-- 3. DIMENSION TABLE: dim_fiscal_year
-- Financial year timeline dimension spanning 2015-16 to 2021-22
-- ------------------------------------------------------------------------------
CREATE TABLE dim_fiscal_year (
    fiscal_year VARCHAR(10) PRIMARY KEY COMMENT 'Fiscal year formatted as YYYY-YY',
    start_year INT NOT NULL COMMENT 'Calendar year starting in April',
    end_year INT NOT NULL COMMENT 'Calendar year ending in March',
    is_post_2017 TINYINT(1) NOT NULL COMMENT '1 = Post-2017 HMIS schema expansion (39 indicators), 0 = Pre-2017 (20 indicators)'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Fiscal Year Dimension';


-- ------------------------------------------------------------------------------
-- 4. DIMENSION TABLE: dim_facility_category
-- Clarifies orthogonal breakdown tiers to prevent double-counting
-- ------------------------------------------------------------------------------
CREATE TABLE dim_facility_category (
    facility_category VARCHAR(100) PRIMARY KEY COMMENT 'Facility category string',
    dimension_type ENUM('Aggregate', 'Ownership', 'Geography') NOT NULL COMMENT 'Orthogonal reporting axis',
    description VARCHAR(255) NOT NULL COMMENT 'Methodological usage notes to prevent double-counting'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Facility Category Dimension';


-- ------------------------------------------------------------------------------
-- 5. DIMENSION TABLE: dim_indicator
-- Registry of unique healthcare performance indicators
-- ------------------------------------------------------------------------------
CREATE TABLE dim_indicator (
    indicator_id INT AUTO_INCREMENT PRIMARY KEY,
    indicator VARCHAR(255) NOT NULL UNIQUE,
    indicator_head VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit VARCHAR(50) NOT NULL,
    INDEX idx_dim_ind_cat (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Clinical Indicator Dimension';


-- ------------------------------------------------------------------------------
-- 6. MACHINE LEARNING & CLUSTER ASSIGNMENTS TABLE: district_cluster_assignments
-- Stores Phase 2 K-Means and Agglomerative Clustering outputs for Power BI overlay
-- ------------------------------------------------------------------------------
CREATE TABLE district_cluster_assignments (
    district VARCHAR(50) PRIMARY KEY COMMENT 'Standardised district name',
    district_lgd_code INT NOT NULL COMMENT 'LGD Code',
    kmeans_cluster INT NOT NULL COMMENT 'K-Means cluster label (0, 1, 2)',
    kmeans_cluster_name VARCHAR(100) NOT NULL COMMENT 'Descriptive archetype title',
    kmeans_cluster_desc TEXT NOT NULL COMMENT 'Clinical and policy description',
    agg_cluster INT NOT NULL COMMENT 'Agglomerative clustering benchmark label',
    c_section_rate_pct DECIMAL(5, 2) NOT NULL COMMENT 'Surgical delivery rate (%)',
    low_birth_weight_rate_pct DECIMAL(5, 2) NOT NULL COMMENT 'Low birth weight prevalence (%)',
    early_anc_registration_rate_pct DECIMAL(5, 2) NOT NULL COMMENT '1st trimester ANC registration rate (%)',
    delivery_capture_rate_pct DECIMAL(5, 2) NOT NULL COMMENT 'Institutional delivery capture rate (%)',
    public_facility_share_pct DECIMAL(5, 2) NOT NULL COMMENT 'Public sector dependency share (%)',
    rural_facility_share_pct DECIMAL(5, 2) NOT NULL COMMENT 'Rural healthcare dependency share (%)',
    FOREIGN KEY (district) REFERENCES dim_district(district) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Phase 2 ML District Clustering Results';
