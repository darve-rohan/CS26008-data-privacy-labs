# CS26008 - Data Privacy Labs

**Student:** Rohan Darve | **Roll No:** 26CSM2S08 | **Course:** CS26008 (Data Privacy)

Lab assignments for the Data Privacy course (CS26008), maintained as a running record of each lab's question, solution script, screenshots of results, and final document.

**Tools used:** PostgreSQL 17, psql / pgAdmin 4, VS Code.

## Lab index

| Lab | Topic | Status |
|-----|-------|--------|
| [lab-00](lab-00/) | Healthcare database: managing patient records, classifying privacy-sensitive attributes, and role-based access control (views + stored procedure) | ✅ Done |

## Lab 00 - how to reproduce

1. Start the `postgresql-x64-17` service (or connect to `localhost:5432` as `postgres`).
2. Create the database and load the dataset:

   ```sql
   CREATE DATABASE healthcare_lab;
   \c healthcare_lab
   \copy healthcare_records FROM 'healthcare_synthetic_100.csv' WITH (FORMAT csv, HEADER true);
   ```

   (Create the `healthcare_records` table from `lab-00/lab0_postgresql.sql` first.)
3. Run `lab-00/lab0_postgresql.sql` to create the table, classification query, roles (`doctor`, `researcher`), views (`v_doctor`, `v_researcher`) and the `sp_apply_access_control()` procedure.
4. Verify: `SELECT COUNT(*) FROM healthcare_records;` → `100`. Results are in `lab-00/result/`; the written document is `lab-00/Lab00_Healthcare_Database.docx`.
