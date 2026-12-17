-- ==============================================================================
-- 05_district_analysis.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- District-Level Clinical Performance, Volume Ranking, and Key Ratios
-- ==============================================================================

USE healthcare_intelligence;

-- ------------------------------------------------------------------------------
-- 1. DISTRICT TOTAL REPORTED HEALTHCARE VOLUME RANKING
-- Uses the combined aggregate facility tier to prevent double-counting.
-- ------------------------------------------------------------------------------
SELECT 
    district,
    ROUND(SUM(value), 0) AS total_clinical_service_volume,
    COUNT(DISTINCT fiscal_year) AS reporting_years_count,
    ROUND(AVG(value), 2) AS avg_indicator_value,
    DENSE_RANK() OVER (ORDER BY SUM(value) DESC) AS district_volume_rank
FROM healthcare_records
WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
  AND is_reported = 1
GROUP BY district
ORDER BY total_clinical_service_volume DESC;


-- ------------------------------------------------------------------------------
-- 2. INSTITUTIONAL DELIVERIES & SURGICAL C-SECTION RATE BY DISTRICT
-- Formula: C_Section_Rate = (Total C-Sections / Total Institutional Deliveries) * 100
-- Reference Benchmark: WHO recommended optimal C-section rate is 10% - 15%.
-- ------------------------------------------------------------------------------
WITH DeliveryMetrics AS (
    SELECT 
        district,
        SUM(CASE 
            WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' 
            THEN value ELSE 0 END) AS total_institutional_deliveries,
        SUM(CASE 
            WHEN indicator = 'Total C -Section deliveries performed' 
            THEN value ELSE 0 END) AS total_c_sections
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY district
)
SELECT 
    district,
    ROUND(total_institutional_deliveries, 0) AS total_institutional_deliveries,
    ROUND(total_c_sections, 0) AS total_c_sections,
    ROUND((total_c_sections / NULLIF(total_institutional_deliveries, 0)) * 100.0, 2) AS c_section_rate_pct,
    CASE 
        WHEN (total_c_sections / NULLIF(total_institutional_deliveries, 0)) * 100.0 > 40.0 THEN 'Severely Elevated (>40%)'
        WHEN (total_c_sections / NULLIF(total_institutional_deliveries, 0)) * 100.0 > 25.0 THEN 'High (25-40%)'
        WHEN (total_c_sections / NULLIF(total_institutional_deliveries, 0)) * 100.0 BETWEEN 10.0 AND 25.0 THEN 'Moderate (10-25%)'
        ELSE 'Low (<10%)'
    END AS surgical_intensity_classification,
    DENSE_RANK() OVER (ORDER BY (total_c_sections / NULLIF(total_institutional_deliveries, 0)) DESC) AS c_section_rate_rank
FROM DeliveryMetrics
ORDER BY c_section_rate_pct DESC;


-- ------------------------------------------------------------------------------
-- 3. NEONATAL NUTRITIONAL VULNERABILITY: LOW BIRTH WEIGHT (LBW) RATE
-- Formula: LBW_Rate = (Newborns < 2.5 kg / Newborns Weighed at Birth) * 100
-- ------------------------------------------------------------------------------
WITH NeonatalMetrics AS (
    SELECT 
        district,
        SUM(CASE 
            WHEN indicator = 'Number of newborns weighed at birth' 
            THEN value ELSE 0 END) AS newborns_weighed,
        SUM(CASE 
            WHEN indicator = 'Number of newborns having weight less than 2.5 kg' 
            THEN value ELSE 0 END) AS newborns_lbw
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY district
)
SELECT 
    district,
    ROUND(newborns_weighed, 0) AS newborns_weighed,
    ROUND(newborns_lbw, 0) AS newborns_lbw,
    ROUND((newborns_lbw / NULLIF(newborns_weighed, 0)) * 100.0, 2) AS lbw_rate_pct,
    DENSE_RANK() OVER (ORDER BY (newborns_lbw / NULLIF(newborns_weighed, 0)) DESC) AS lbw_vulnerability_rank
FROM NeonatalMetrics
ORDER BY lbw_rate_pct DESC;


-- ------------------------------------------------------------------------------
-- 4. PRIMARY HEALTHCARE COMMUNITY OUTREACH: EARLY ANC REGISTRATION RATE
-- Formula: Early_ANC_Rate = (1st Trimester ANC Reg / Total ANC Reg) * 100
-- ------------------------------------------------------------------------------
WITH ANCMetrics AS (
    SELECT 
        district,
        SUM(CASE 
            WHEN indicator = 'Total number of pregnant women registered for ANC' 
            THEN value ELSE 0 END) AS total_anc_registered,
        SUM(CASE 
            WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' 
            THEN value ELSE 0 END) AS early_anc_registered
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY district
)
SELECT 
    district,
    ROUND(total_anc_registered, 0) AS total_anc_registered,
    ROUND(early_anc_registered, 0) AS early_anc_registered,
    ROUND((early_anc_registered / NULLIF(total_anc_registered, 0)) * 100.0, 2) AS early_anc_rate_pct,
    DENSE_RANK() OVER (ORDER BY (early_anc_registered / NULLIF(total_anc_registered, 0)) DESC) AS early_anc_rank
FROM ANCMetrics
ORDER BY early_anc_rate_pct DESC;


-- ------------------------------------------------------------------------------
-- 5. COMPOSITE DISTRICT SCORECARD (MATERNAL & CHILD HEALTH KPIS)
-- Merges all clinical quality and continuum of care metrics into a unified view
-- ------------------------------------------------------------------------------
WITH Aggregates AS (
    SELECT 
        district,
        SUM(CASE WHEN indicator = 'Total number of pregnant women registered for ANC' THEN value ELSE 0 END) AS anc_total,
        SUM(CASE WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' THEN value ELSE 0 END) AS anc_early,
        SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END) AS inst_deliveries,
        SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) AS c_sections,
        SUM(CASE WHEN indicator = 'Number of newborns weighed at birth' THEN value ELSE 0 END) AS newborns_weighed,
        SUM(CASE WHEN indicator = 'Number of newborns having weight less than 2.5 kg' THEN value ELSE 0 END) AS newborns_lbw,
        SUM(CASE WHEN indicator = 'In-Patient Head Count at midnight' THEN value ELSE 0 END) AS ipd_census
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY district
)
SELECT 
    district,
    ROUND(inst_deliveries, 0) AS institutional_deliveries,
    ROUND((c_sections / NULLIF(inst_deliveries, 0)) * 100.0, 2) AS c_section_rate_pct,
    ROUND((newborns_lbw / NULLIF(newborns_weighed, 0)) * 100.0, 2) AS lbw_rate_pct,
    ROUND((anc_early / NULLIF(anc_total, 0)) * 100.0, 2) AS early_anc_rate_pct,
    ROUND((inst_deliveries / NULLIF(anc_total, 0)) * 100.0, 2) AS delivery_capture_rate_pct,
    ROUND(ipd_census, 0) AS total_ipd_census
FROM Aggregates
ORDER BY institutional_deliveries DESC;
