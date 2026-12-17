-- ==============================================================================
-- 01_create_database.sql
-- India's Public Healthcare Accessibility & Infrastructure Intelligence
-- Database Creation & Configuration Script
-- ==============================================================================

-- 1. Create Database if it does not already exist
-- Character Set: utf8mb4 supports full Unicode text (special characters in clinical indicators)
-- Collation: utf8mb4_unicode_ci provides linguistically accurate, case-insensitive comparison
CREATE DATABASE IF NOT EXISTS healthcare_intelligence
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- 2. Select Database Context
USE healthcare_intelligence;

-- 3. Database Metadata & Performance Tuning Directives
-- Display current database character set and collation
SELECT 
    SCHEMA_NAME AS database_name,
    DEFAULT_CHARACTER_SET_NAME AS character_set,
    DEFAULT_COLLATION_NAME AS collation_name
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'healthcare_intelligence';

-- Optional: Enable local infile for data import if executing in MySQL session
-- Note: Requires SUPER or SYSTEM_VARIABLES_ADMIN privilege on MySQL 8.0+
-- SET GLOBAL local_infile = 1;
