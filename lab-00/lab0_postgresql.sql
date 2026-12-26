-- Lab 0 - Healthcare database (PostgreSQL)
-- Run from psql:  psql -U postgres -h localhost -f lab0_postgresql.sql
-- (Database creation and CSV load commands are listed at the bottom for psql meta-commands.)

-- ============================================================
-- Part 1: Manage healthcare information - create table
-- ============================================================
CREATE TABLE healthcare_records (
    patient_id         INT PRIMARY KEY,
    patient_name       VARCHAR(100),
    age                INT,
    gender             VARCHAR(20),
    pin_code           VARCHAR(10),
    email              VARCHAR(150),
    assigned_clinician VARCHAR(50),
    record_id          INT,
    diagnosis          VARCHAR(100),
    treatment          VARCHAR(100),
    bill_amount        NUMERIC(10,2),
    visit_date         DATE
);

-- ============================================================
-- Part 2: Identify and classify privacy-sensitive attributes
-- ============================================================
SELECT column_name,
       CASE
         WHEN column_name IN ('patient_name', 'email', 'pin_code') THEN 'PII'
         WHEN column_name IN ('diagnosis', 'treatment', 'assigned_clinician') THEN 'Medical/PHI'
         WHEN column_name = 'bill_amount' THEN 'Billing'
         ELSE 'General'
       END AS sensitivity_class
FROM information_schema.columns
WHERE table_name = 'healthcare_records'
ORDER BY ordinal_position;

-- ============================================================
-- Part 3: Access control (DBA = postgres, plus doctor & researcher)
-- ============================================================
CREATE ROLE doctor LOGIN PASSWORD 'doctor123';
CREATE ROLE researcher LOGIN PASSWORD 'researcher123';

REVOKE ALL ON healthcare_records FROM PUBLIC;

CREATE VIEW v_doctor AS
  SELECT patient_id, patient_name, age, gender, assigned_clinician,
         diagnosis, treatment, visit_date
  FROM healthcare_records;

CREATE VIEW v_researcher AS
  SELECT patient_id, age, gender, diagnosis, treatment, visit_date
  FROM healthcare_records;

CREATE PROCEDURE sp_apply_access_control()
LANGUAGE plpgsql AS $$
BEGIN
  GRANT SELECT ON v_doctor TO doctor;
  GRANT SELECT ON v_researcher TO researcher;
END $$;

CALL sp_apply_access_control();

-- ============================================================
-- psql meta-commands (run in psql, not via -f on some clients):
--   CREATE DATABASE healthcare_lab;
--   \c healthcare_lab
--   \copy healthcare_records FROM 'C:\Users\thetaof1\Documents\Assignments\CS26008-data-privacy-labs\lab-00\healthcare_synthetic_100.csv' WITH (FORMAT csv, HEADER true);
--   SELECT COUNT(*) FROM healthcare_records;
-- ============================================================
