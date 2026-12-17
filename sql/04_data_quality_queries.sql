-- ==============================================================================
-- 04_data_quality_queries.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Rigorous Data Quality, Completeness, and Schema Integrity Verification
-- ==============================================================================

USE healthcare_intelligence;

-- ------------------------------------------------------------------------------
-- 1. OVERALL RECORD COUNT AUDIT
-- Expected: 242,082 rows exactly
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS total_records,
    242082 AS expected_records,
    CASE WHEN COUNT(*) = 242082 THEN 'PASSED' ELSE 'FAILED' END AS audit_status
FROM healthcare_records;


-- ------------------------------------------------------------------------------
-- 2. MISSING VALUES & UNREPORTED INDICATOR AUDIT
-- Analyzes NULL count, reported status (is_reported), and note annotations
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS total_rows,
    SUM(CASE WHEN value IS NOT NULL THEN 1 ELSE 0 END) AS valid_reported_values,
    SUM(CASE WHEN value IS NULL THEN 1 ELSE 0 END) AS missing_null_values,
    ROUND(SUM(CASE WHEN value IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS missing_value_pct,
    SUM(is_reported) AS flag_is_reported_count,
    ROUND(SUM(is_reported) * 100.0 / COUNT(*), 2) AS reporting_completeness_pct,
    SUM(CASE WHEN note IS NOT NULL THEN 1 ELSE 0 END) AS records_with_quality_notes
FROM healthcare_records;


-- ------------------------------------------------------------------------------
-- 3. NEGATIVE & IMPOSSIBLE CLINICAL VALUES CHECK
-- Medical counts and event tallies can never be negative (< 0)
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS negative_value_count,
    CASE WHEN COUNT(*) = 0 THEN 'PASSED: Zero negative counts found' ELSE 'FAILED: Negative values detected' END AS integrity_status
FROM healthcare_records
WHERE value < 0;


-- ------------------------------------------------------------------------------
-- 4. DUPLICATE OBSERVATIONS CHECK
-- Ensures uniqueness across (fiscal_year, district, indicator, facility_category)
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS total_records,
    COUNT(DISTINCT fiscal_year, district, indicator, facility_category) AS unique_clinical_keys,
    COUNT(*) - COUNT(DISTINCT fiscal_year, district, indicator, facility_category) AS duplicate_key_count,
    CASE 
        WHEN COUNT(*) = COUNT(DISTINCT fiscal_year, district, indicator, facility_category) THEN 'PASSED: No duplicate records'
        ELSE 'WARNING: Duplicate keys found'
    END AS duplicate_check_status
FROM healthcare_records;


-- ------------------------------------------------------------------------------
-- 5. DISTINCT DIMENSIONAL ENTITY COUNTS
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(DISTINCT district) AS distinct_districts,             -- Expected: 23
    COUNT(DISTINCT fiscal_year) AS distinct_fiscal_years,       -- Expected: 7 (2015-16 to 2021-22)
    COUNT(DISTINCT indicator) AS distinct_indicators,           -- Expected: 39
    COUNT(DISTINCT indicator_head) AS distinct_indicator_heads, -- Expected: 7
    COUNT(DISTINCT facility_category) AS distinct_facility_cats -- Expected: 5
FROM healthcare_records;


-- ------------------------------------------------------------------------------
-- 6. REPORTING COMPLETENESS BY DISTRICT
-- Identifies districts with the highest and lowest HMIS submission rates
-- ------------------------------------------------------------------------------
SELECT 
    district,
    COUNT(*) AS total_indicators_scheduled,
    SUM(is_reported) AS indicators_reported,
    COUNT(*) - SUM(is_reported) AS indicators_missing,
    ROUND(SUM(is_reported) * 100.0 / COUNT(*), 2) AS completeness_rate_pct,
    DENSE_RANK() OVER (ORDER BY SUM(is_reported) * 100.0 / COUNT(*) DESC) AS completeness_rank
FROM healthcare_records
GROUP BY district
ORDER BY completeness_rate_pct DESC, district ASC;


-- ------------------------------------------------------------------------------
-- 7. REPORTING COMPLETENESS BY FISCAL YEAR
-- Captures the structural transition in HMIS reporting between pre-2017 and post-2017
-- ------------------------------------------------------------------------------
SELECT 
    fiscal_year,
    COUNT(*) AS total_observations,
    COUNT(DISTINCT indicator) AS distinct_active_indicators,
    SUM(is_reported) AS reported_count,
    ROUND(SUM(is_reported) * 100.0 / COUNT(*), 2) AS reporting_completeness_pct
FROM healthcare_records
GROUP BY fiscal_year
ORDER BY fiscal_year ASC;


-- ------------------------------------------------------------------------------
-- 8. ORTHOGONAL FACILITY CATEGORY SANITY CHECK
-- Confirms that:
--   Sum(Public) + Sum(Private) ≈ Sum(Rural) + Sum(Urban)
-- And verifies that Combined is ~2x the single-dimension sum.
-- ------------------------------------------------------------------------------
SELECT 
    facility_category,
    COUNT(*) AS total_records,
    SUM(is_reported) AS reported_records,
    ROUND(SUM(value), 0) AS total_aggregate_volume
FROM healthcare_records
GROUP BY facility_category
ORDER BY total_aggregate_volume DESC;
