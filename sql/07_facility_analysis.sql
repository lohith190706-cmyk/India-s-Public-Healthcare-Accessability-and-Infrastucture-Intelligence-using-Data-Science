-- ==============================================================================
-- 07_facility_analysis.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Orthogonal Facility Analysis: Public vs Private & Rural vs Urban Disaggregation
-- ==============================================================================

USE healthcare_intelligence;

-- ------------------------------------------------------------------------------
-- 1. ORTHOGONAL DIMENSIONS PROOF (PREVENTING DOUBLE-COUNTING)
-- Demonstrates that Ownership (Public + Private) equals Geography (Rural + Urban)
-- and that Combined Aggregate is approximately 2x the single axis total.
-- ------------------------------------------------------------------------------
SELECT 
    CASE 
        WHEN facility_category = 'Public and Private Facilities OR Rural and Urban Facilities' THEN 'Aggregate Total'
        WHEN facility_category IN ('Public', 'Private') THEN 'Ownership Dimension (Public + Private)'
        WHEN facility_category IN ('Rural', 'Urban') THEN 'Geographic Dimension (Rural + Urban)'
    END AS dimension_axis,
    facility_category,
    COUNT(*) AS total_records,
    ROUND(SUM(value), 0) AS total_service_volume,
    ROUND(SUM(value) * 100.0 / SUM(SUM(value)) OVER (), 2) AS overall_volume_share_pct
FROM healthcare_records
WHERE is_reported = 1
GROUP BY 
    CASE 
        WHEN facility_category = 'Public and Private Facilities OR Rural and Urban Facilities' THEN 'Aggregate Total'
        WHEN facility_category IN ('Public', 'Private') THEN 'Ownership Dimension (Public + Private)'
        WHEN facility_category IN ('Rural', 'Urban') THEN 'Geographic Dimension (Rural + Urban)'
    END,
    facility_category
ORDER BY dimension_axis, total_service_volume DESC;


-- ------------------------------------------------------------------------------
-- 2. PUBLIC VS PRIVATE SECTOR SERVICE SPLIT (OWNERSHIP AXIS)
-- Calculates relative delivery and outpatient load between state and private tiers
-- ------------------------------------------------------------------------------
WITH OwnershipMetrics AS (
    SELECT 
        facility_category,
        ROUND(SUM(value), 0) AS total_volume,
        ROUND(AVG(value), 2) AS avg_indicator_value,
        COUNT(*) AS total_rows
    FROM healthcare_records
    WHERE facility_category IN ('Public', 'Private')
      AND is_reported = 1
    GROUP BY facility_category
)
SELECT 
    facility_category,
    total_volume,
    ROUND(total_volume * 100.0 / SUM(total_volume) OVER (), 2) AS ownership_market_share_pct,
    avg_indicator_value,
    total_rows
FROM OwnershipMetrics;


-- ------------------------------------------------------------------------------
-- 3. RURAL VS URBAN HEALTHCARE DELIVERY SPLIT (GEOGRAPHIC AXIS)
-- Highlights the heavy rural orientation of healthcare infrastructure in the state
-- ------------------------------------------------------------------------------
WITH GeoMetrics AS (
    SELECT 
        facility_category,
        ROUND(SUM(value), 0) AS total_volume,
        ROUND(AVG(value), 2) AS avg_indicator_value,
        COUNT(*) AS total_rows
    FROM healthcare_records
    WHERE facility_category IN ('Rural', 'Urban')
      AND is_reported = 1
    GROUP BY facility_category
)
SELECT 
    facility_category,
    total_volume,
    ROUND(total_volume * 100.0 / SUM(total_volume) OVER (), 2) AS geographic_volume_share_pct,
    avg_indicator_value,
    total_rows
FROM GeoMetrics;


-- ------------------------------------------------------------------------------
-- 4. PUBLIC VS PRIVATE C-SECTION SURGICAL INTENSITY
-- Compares caesarean section propensity between government and private facilities
-- Note: Evaluates specific indicators reported under Public and Private tiers
-- ------------------------------------------------------------------------------
WITH SectorDeliveries AS (
    SELECT 
        facility_category,
        SUM(CASE 
            WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' 
            THEN value ELSE 0 END) AS institutional_deliveries,
        SUM(CASE 
            WHEN indicator = 'Total C -Section deliveries performed' 
            THEN value ELSE 0 END) AS c_sections
    FROM healthcare_records
    WHERE facility_category IN ('Public', 'Private')
    GROUP BY facility_category
)
SELECT 
    facility_category,
    ROUND(institutional_deliveries, 0) AS institutional_deliveries,
    ROUND(c_sections, 0) AS c_sections,
    ROUND((c_sections / NULLIF(institutional_deliveries, 0)) * 100.0, 2) AS c_section_rate_pct
FROM SectorDeliveries;


-- ------------------------------------------------------------------------------
-- 5. DISTRICT-WISE PUBLIC AND RURAL INFRASTRUCTURE DEPENDENCE SHARES
-- Critical feature engineered for Phase 2 Machine Learning Clustering
-- ------------------------------------------------------------------------------
WITH DistrictTiers AS (
    SELECT 
        district,
        SUM(CASE WHEN facility_category = 'Public' THEN value ELSE 0 END) AS public_vol,
        SUM(CASE WHEN facility_category = 'Private' THEN value ELSE 0 END) AS private_vol,
        SUM(CASE WHEN facility_category = 'Rural' THEN value ELSE 0 END) AS rural_vol,
        SUM(CASE WHEN facility_category = 'Urban' THEN value ELSE 0 END) AS urban_vol
    FROM healthcare_records
    WHERE facility_category IN ('Public', 'Private', 'Rural', 'Urban')
      AND is_reported = 1
    GROUP BY district
)
SELECT 
    district,
    ROUND(public_vol, 0) AS public_volume,
    ROUND(private_vol, 0) AS private_volume,
    ROUND((public_vol / NULLIF(public_vol + private_vol, 0)) * 100.0, 2) AS public_facility_share_pct,
    ROUND(rural_vol, 0) AS rural_volume,
    ROUND(urban_vol, 0) AS urban_volume,
    ROUND((rural_vol / NULLIF(rural_vol + urban_vol, 0)) * 100.0, 2) AS rural_facility_share_pct
FROM DistrictTiers
ORDER BY public_facility_share_pct ASC, district ASC;
