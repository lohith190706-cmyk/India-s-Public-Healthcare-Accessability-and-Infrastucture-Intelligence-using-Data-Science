-- ==============================================================================
-- 08_healthcare_indicator_analysis.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Indicator-Level Deep Dives: Maternal, Child Health, and Hospital Operations
-- ==============================================================================

USE healthcare_intelligence;

-- ------------------------------------------------------------------------------
-- 1. TOP 10 HIGHEST-VOLUME HEALTHCARE INDICATORS STATE-WIDE
-- Uses aggregate tier to analyze the most reported clinical interventions
-- ------------------------------------------------------------------------------
SELECT 
    indicator_head,
    indicator,
    ROUND(SUM(value), 0) AS total_cumulative_volume,
    ROUND(AVG(value), 2) AS avg_per_observation,
    ROUND(MAX(value), 0) AS max_single_observation,
    COUNT(DISTINCT fiscal_year) AS years_reported_count
FROM healthcare_records
WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
  AND is_reported = 1
GROUP BY indicator_head, indicator
ORDER BY total_cumulative_volume DESC
LIMIT 10;


-- ------------------------------------------------------------------------------
-- 2. MATERNAL HEALTH CONTINUUM OF CARE ANALYSIS
-- Tracks the progression from ANC registration to early detection and delivery
-- ------------------------------------------------------------------------------
SELECT 
    fiscal_year,
    SUM(CASE 
        WHEN indicator = 'Total number of pregnant women registered for ANC' 
        THEN value ELSE 0 END) AS total_anc_registered,
    SUM(CASE 
        WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' 
        THEN value ELSE 0 END) AS early_anc_1st_trimester,
    ROUND(
        SUM(CASE WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' THEN value ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN indicator = 'Total number of pregnant women registered for ANC' THEN value ELSE 0 END), 0),
        2
    ) AS early_anc_rate_pct,
    SUM(CASE 
        WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' 
        THEN value ELSE 0 END) AS institutional_deliveries,
    SUM(CASE 
        WHEN indicator = 'Total C -Section deliveries performed' 
        THEN value ELSE 0 END) AS total_c_sections,
    ROUND(
        SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END), 0),
        2
    ) AS c_section_rate_pct
FROM healthcare_records
WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
GROUP BY fiscal_year
ORDER BY fiscal_year ASC;


-- ------------------------------------------------------------------------------
-- 3. CHILD HEALTH & NEONATAL IMMUNIZATION AT BIRTH
-- Evaluates neonatal weighing coverage and essential birth vaccines (BCG, OPV-0)
-- ------------------------------------------------------------------------------
SELECT 
    fiscal_year,
    SUM(CASE 
        WHEN indicator = 'Number of newborns weighed at birth' 
        THEN value ELSE 0 END) AS newborns_weighed,
    SUM(CASE 
        WHEN indicator = 'Number of newborns having weight less than 2.5 kg' 
        THEN value ELSE 0 END) AS newborns_lbw,
    ROUND(
        SUM(CASE WHEN indicator = 'Number of newborns having weight less than 2.5 kg' THEN value ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN indicator = 'Number of newborns weighed at birth' THEN value ELSE 0 END), 0),
        2
    ) AS lbw_rate_pct,
    SUM(CASE 
        WHEN indicator = 'Child immunisation - BCG' 
        THEN value ELSE 0 END) AS bcg_vaccines_administered,
    SUM(CASE 
        WHEN indicator = 'Child immunisation - OPV 0 (Birth Dose)' 
        THEN value ELSE 0 END) AS opv0_vaccines_administered
FROM healthcare_records
WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
GROUP BY fiscal_year
ORDER BY fiscal_year ASC;


-- ------------------------------------------------------------------------------
-- 4. INPATIENT HOSPITAL UTILIZATION (MIDNIGHT HEADCOUNT)
-- Midnight bed occupancy proxy across districts
-- ------------------------------------------------------------------------------
SELECT 
    district,
    ROUND(SUM(CASE WHEN indicator = 'In-Patient Head Count at midnight' THEN value ELSE 0 END), 0) AS total_ipd_midnight_census,
    ROUND(AVG(CASE WHEN indicator = 'In-Patient Head Count at midnight' THEN value ELSE 0 END), 0) AS avg_annual_ipd_census,
    DENSE_RANK() OVER (ORDER BY SUM(CASE WHEN indicator = 'In-Patient Head Count at midnight' THEN value ELSE 0 END) DESC) AS ipd_rank
FROM healthcare_records
WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
GROUP BY district
ORDER BY total_ipd_midnight_census DESC;


-- ------------------------------------------------------------------------------
-- 5. INDICATOR COMPLETENESS & REPORTING INTEGRITY ACROSS ALL DISTRICTS
-- Audits which clinical metrics have 100% submission vs partial reporting
-- ------------------------------------------------------------------------------
SELECT 
    indicator,
    indicator_head,
    COUNT(*) AS total_scheduled_entries,
    SUM(is_reported) AS actual_reported_entries,
    ROUND(SUM(is_reported) * 100.0 / COUNT(*), 2) AS reporting_completeness_pct,
    COUNT(DISTINCT district) AS districts_reporting,
    COUNT(DISTINCT fiscal_year) AS years_reporting
FROM healthcare_records
WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
GROUP BY indicator, indicator_head
ORDER BY reporting_completeness_pct DESC, indicator ASC;
