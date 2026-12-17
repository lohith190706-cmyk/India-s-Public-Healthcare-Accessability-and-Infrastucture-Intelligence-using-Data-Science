-- ==============================================================================
-- 09_create_views.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Production Views Optimized for Power BI Desktop & Analytical Dashboards
-- ==============================================================================

USE healthcare_intelligence;

-- ------------------------------------------------------------------------------
-- 1. VIEW: vw_district_kpi_summary
-- District-level scorecard consolidating key performance indicators
-- ------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_district_kpi_summary AS
WITH CoreMetrics AS (
    SELECT 
        district,
        SUM(CASE WHEN indicator = 'Total number of pregnant women registered for ANC' THEN value ELSE 0 END) AS anc_total,
        SUM(CASE WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' THEN value ELSE 0 END) AS anc_early,
        SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END) AS inst_deliveries,
        SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) AS c_sections,
        SUM(CASE WHEN indicator = 'Number of newborns weighed at birth' THEN value ELSE 0 END) AS newborns_weighed,
        SUM(CASE WHEN indicator = 'Number of newborns having weight less than 2.5 kg' THEN value ELSE 0 END) AS newborns_lbw,
        SUM(CASE WHEN indicator = 'Child immunisation - BCG' THEN value ELSE 0 END) AS bcg_doses,
        SUM(CASE WHEN indicator = 'Child immunisation - OPV 0 (Birth Dose)' THEN value ELSE 0 END) AS opv0_doses,
        SUM(CASE WHEN indicator = 'In-Patient Head Count at midnight' THEN value ELSE 0 END) AS ipd_census,
        ROUND(SUM(value), 0) AS total_aggregate_volume
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY district
),
FacilityTiers AS (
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
    c.district,
    ROUND(c.inst_deliveries, 0) AS institutional_deliveries,
    ROUND(c.c_sections, 0) AS c_sections,
    ROUND((c.c_sections / NULLIF(c.inst_deliveries, 0)) * 100.0, 2) AS c_section_rate_pct,
    ROUND(c.anc_total, 0) AS anc_registrations_total,
    ROUND(c.anc_early, 0) AS early_anc_registrations,
    ROUND((c.anc_early / NULLIF(c.anc_total, 0)) * 100.0, 2) AS early_anc_rate_pct,
    ROUND((c.inst_deliveries / NULLIF(c.anc_total, 0)) * 100.0, 2) AS delivery_capture_rate_pct,
    ROUND(c.newborns_weighed, 0) AS newborns_weighed,
    ROUND(c.newborns_lbw, 0) AS newborns_lbw,
    ROUND((c.newborns_lbw / NULLIF(c.newborns_weighed, 0)) * 100.0, 2) AS lbw_rate_pct,
    ROUND(c.bcg_doses, 0) AS bcg_doses,
    ROUND(c.opv0_doses, 0) AS opv0_doses,
    ROUND(c.ipd_census, 0) AS total_ipd_census,
    ROUND(f.public_vol, 0) AS public_volume,
    ROUND(f.private_vol, 0) AS private_volume,
    ROUND((f.public_vol / NULLIF(f.public_vol + f.private_vol, 0)) * 100.0, 2) AS public_facility_share_pct,
    ROUND(f.rural_vol, 0) AS rural_volume,
    ROUND(f.urban_vol, 0) AS urban_volume,
    ROUND((f.rural_vol / NULLIF(f.rural_vol + f.urban_vol, 0)) * 100.0, 2) AS rural_facility_share_pct,
    c.total_aggregate_volume
FROM CoreMetrics c
JOIN FacilityTiers f ON c.district = f.district;


-- ------------------------------------------------------------------------------
-- 2. VIEW: vw_yearly_kpi_trends
-- Annual healthcare delivery trajectory for longitudinal Power BI visuals
-- ------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_yearly_kpi_trends AS
WITH YearlyBase AS (
    SELECT 
        fiscal_year,
        SUM(CASE WHEN indicator = 'Total number of pregnant women registered for ANC' THEN value ELSE 0 END) AS anc_total,
        SUM(CASE WHEN indicator = 'Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)' THEN value ELSE 0 END) AS anc_early,
        SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END) AS inst_deliveries,
        SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) AS c_sections,
        SUM(CASE WHEN indicator = 'Number of newborns weighed at birth' THEN value ELSE 0 END) AS newborns_weighed,
        SUM(CASE WHEN indicator = 'Number of newborns having weight less than 2.5 kg' THEN value ELSE 0 END) AS newborns_lbw,
        SUM(CASE WHEN indicator = 'Child immunisation - BCG' THEN value ELSE 0 END) AS bcg_doses,
        SUM(CASE WHEN indicator = 'Child immunisation - OPV 0 (Birth Dose)' THEN value ELSE 0 END) AS opv0_doses,
        ROUND(SUM(value), 0) AS total_clinical_volume,
        COUNT(*) AS total_records,
        SUM(is_reported) AS reported_records
    FROM healthcare_records
    WHERE facility_category = 'Public and Private Facilities OR Rural and Urban Facilities'
    GROUP BY fiscal_year
)
SELECT 
    fiscal_year,
    ROUND(inst_deliveries, 0) AS institutional_deliveries,
    ROUND(c_sections, 0) AS c_sections,
    ROUND((c_sections / NULLIF(inst_deliveries, 0)) * 100.0, 2) AS c_section_rate_pct,
    ROUND(anc_total, 0) AS anc_registrations_total,
    ROUND(anc_early, 0) AS early_anc_registrations,
    ROUND((anc_early / NULLIF(anc_total, 0)) * 100.0, 2) AS early_anc_rate_pct,
    ROUND(newborns_weighed, 0) AS newborns_weighed,
    ROUND(newborns_lbw, 0) AS newborns_lbw,
    ROUND((newborns_lbw / NULLIF(newborns_weighed, 0)) * 100.0, 2) AS lbw_rate_pct,
    ROUND(bcg_doses, 0) AS bcg_doses,
    ROUND(opv0_doses, 0) AS opv0_doses,
    total_clinical_volume,
    LAG(total_clinical_volume, 1) OVER (ORDER BY fiscal_year) AS prev_year_volume,
    ROUND(
        (total_clinical_volume - LAG(total_clinical_volume, 1) OVER (ORDER BY fiscal_year)) 
        / NULLIF(LAG(total_clinical_volume, 1) OVER (ORDER BY fiscal_year), 0) * 100.0, 
        2
    ) AS yoy_volume_growth_pct,
    ROUND(reported_records * 100.0 / total_records, 2) AS reporting_completeness_pct
FROM YearlyBase;


-- ------------------------------------------------------------------------------
-- 3. VIEW: vw_facility_ownership_comparison
-- Public vs Private sector maternal delivery and surgical intervention comparison
-- ------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_facility_ownership_comparison AS
SELECT 
    district,
    fiscal_year,
    facility_category,
    SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END) AS institutional_deliveries,
    SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) AS c_sections,
    ROUND(
        SUM(CASE WHEN indicator = 'Total C -Section deliveries performed' THEN value ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN indicator = 'Number of Institutional Deliveries conducted (Including C-Sections)' THEN value ELSE 0 END), 0),
        2
    ) AS c_section_rate_pct
FROM healthcare_records
WHERE facility_category IN ('Public', 'Private')
GROUP BY district, fiscal_year, facility_category;


-- ------------------------------------------------------------------------------
-- 4. VIEW: vw_district_cluster_insights
-- Combined analytical view merging district KPIs with Phase 2 ML cluster results
-- ------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_district_cluster_insights AS
SELECT 
    k.district,
    d.district_lgd_code,
    c.kmeans_cluster,
    c.kmeans_cluster_name,
    c.kmeans_cluster_desc,
    c.agg_cluster,
    k.institutional_deliveries,
    k.c_section_rate_pct,
    k.lbw_rate_pct,
    k.early_anc_rate_pct,
    k.delivery_capture_rate_pct,
    k.public_facility_share_pct,
    k.rural_facility_share_pct,
    k.total_ipd_census,
    k.total_aggregate_volume
FROM vw_district_kpi_summary k
JOIN dim_district d ON k.district = d.district
LEFT JOIN district_cluster_assignments c ON k.district = c.district;
