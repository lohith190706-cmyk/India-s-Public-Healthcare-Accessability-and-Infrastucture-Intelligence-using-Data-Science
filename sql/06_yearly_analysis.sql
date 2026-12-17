-- ==============================================================================
-- 06_yearly_analysis.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Longitudinal Fiscal Year Trends, YoY Growth, and Indicator Schema Evolution
-- ==============================================================================

USE healthcare_intelligence;

-- ------------------------------------------------------------------------------
-- 1. ANNUAL TOTAL SERVICE VOLUME & YEAR-OVER-YEAR (YoY) GROWTH
-- Window function LAG() calculates annual trajectory and percentage change
-- ------------------------------------------------------------------------------
WITH YearlyVolume AS (
    SELECT 
        fiscal_year,
        ROUND(SUM(value), 0) AS total_clinical_volume,
        COUNT(DISTINCT district) AS reporting_districts,
        COUNT(*) AS total_indicator_records
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
      AND is_reported = 1
    GROUP BY fiscal_year
)
SELECT 
    fiscal_year,
    total_clinical_volume,
    LAG(total_clinical_volume, 1) OVER (ORDER BY fiscal_year) AS prev_year_volume,
    ROUND(
        (total_clinical_volume - LAG(total_clinical_volume, 1) OVER (ORDER BY fiscal_year)) 
        / NULLIF(LAG(total_clinical_volume, 1) OVER (ORDER BY fiscal_year), 0) * 100.0, 
        2
    ) AS yoy_growth_pct,
    reporting_districts,
    total_indicator_records
FROM YearlyVolume
ORDER BY fiscal_year ASC;


-- ------------------------------------------------------------------------------
-- 2. HMIS SCHEMA EVOLUTION & REPORTING INTENSITY (PRE-2017 VS POST-2017)
-- Demonstrates the institutional transition in 2017-18 when indicators expanded
-- ------------------------------------------------------------------------------
SELECT 
    fiscal_year,
    CASE 
        WHEN fiscal_year IN ('2015-16', '2016-17') THEN 'Pre-2017 Portal (20 Core Indicators)'
        ELSE 'Post-2017 Expanded Portal (39 Comprehensive Indicators)'
    END AS reporting_era,
    COUNT(DISTINCT indicator) AS active_indicators_count,
    COUNT(*) AS total_rows,
    SUM(is_reported) AS reported_rows,
    ROUND(SUM(is_reported) * 100.0 / COUNT(*), 2) AS reporting_completeness_pct
FROM healthcare_records
GROUP BY fiscal_year
ORDER BY fiscal_year ASC;


-- ------------------------------------------------------------------------------
-- 3. LONGITUDINAL MATERNAL CLINICAL TRAJECTORY (DELIVERIES & C-SECTIONS)
-- Tracks the secular rise in surgical deliveries from 2015-16 to 2021-22
-- ------------------------------------------------------------------------------
WITH YearlyMaternal AS (
    SELECT 
        fiscal_year,
        SUM(CASE WHEN indicator = 'Total number of pregnant women registered for ANC' THEN value ELSE 0 END) AS anc_registrations,
        SUM(CASE WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' THEN value ELSE 0 END) AS early_anc,
        SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END) AS institutional_deliveries,
        SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) AS c_sections
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY fiscal_year
)
SELECT 
    fiscal_year,
    ROUND(anc_registrations, 0) AS anc_registrations,
    ROUND(institutional_deliveries, 0) AS institutional_deliveries,
    ROUND(c_sections, 0) AS c_sections,
    ROUND((c_sections / NULLIF(institutional_deliveries, 0)) * 100.0, 2) AS c_section_rate_pct,
    ROUND((early_anc / NULLIF(anc_registrations, 0)) * 100.0, 2) AS early_anc_rate_pct,
    ROUND((institutional_deliveries / NULLIF(anc_registrations, 0)) * 100.0, 2) AS delivery_capture_rate_pct
FROM YearlyMaternal
ORDER BY fiscal_year ASC;


-- ------------------------------------------------------------------------------
-- 4. LONGITUDINAL NEONATAL & INFANT IMMUNIZATION TRAJECTORY
-- Tracks birth dose coverage (BCG and OPV 0) and low birth weight over time
-- ------------------------------------------------------------------------------
WITH YearlyChild AS (
    SELECT 
        fiscal_year,
        SUM(CASE WHEN indicator = 'Number of newborns weighed at birth' THEN value ELSE 0 END) AS newborns_weighed,
        SUM(CASE WHEN indicator = 'Number of newborns having weight less than 2.5 kg' THEN value ELSE 0 END) AS newborns_lbw,
        SUM(CASE WHEN indicator = 'Child immunisation - BCG' THEN value ELSE 0 END) AS bcg_birth_doses,
        SUM(CASE WHEN indicator = 'Child immunisation - OPV 0 (Birth Dose)' THEN value ELSE 0 END) AS opv0_birth_doses
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY fiscal_year
)
SELECT 
    fiscal_year,
    ROUND(newborns_weighed, 0) AS newborns_weighed,
    ROUND(newborns_lbw, 0) AS newborns_lbw,
    ROUND((newborns_lbw / NULLIF(newborns_weighed, 0)) * 100.0, 2) AS lbw_prevalence_pct,
    ROUND(bcg_birth_doses, 0) AS bcg_birth_doses,
    ROUND(opv0_birth_doses, 0) AS opv0_birth_doses
FROM YearlyChild
ORDER BY fiscal_year ASC;
