StudentDesk | Student Management System | Team 13
PRANYGA MUDALAIPATTI SEKAR (26MCR076)
PRATHEESHA A R (26MCR078)
SIVA SANKARI E (26MCR096)

Extract the ZIP. Open PowerShell inside StudentDesk. Use Python 3.10+.
Start the local demo with
  py app.py
Visit http://127.0.0.1:8080 in Chrome. Leave the terminal open.
Use python in place of py if necessary. Stop BookDesk first if it uses 8080.
Ctrl+C stops the server. Rename demo.db with the server stopped to start
a new demo while preserving the previous data.

Demonstration
1. Check Anu's Database Systems row (1 of 2 sessions, mean mark 86).
2. Add a fictitious student such as 26MCR904, Deepa, 2004-03-14,
   deepa@example.org, today's admission date and MCA.
3. In Enrolments choose Enrol student. Select Deepa and Database Systems.
4. In Attendance mark Deepa present for session 1.
5. In Results add CIA1 with 88. Overview should show 100% and 88.
6. Reusing the same assessment is rejected. No records are replaced.

Oracle XE
Use the nine tables from Team 13's case study. Skip the scripts if these
already exist. For an empty practice schema, open SQL*Plus in this folder
as a regular schema owner and run
  @schema.sql
  @sample.sql
sample.sql commits demonstration data. It is optional if you supply your own
programmes, courses, departments, faculty and offerings through SQL.
Exit SQL*Plus. In PowerShell run
  py -m pip install oracledb
  py app.py --oracle
Enter username, service (default localhost:1521/XEPDB1) and password.
Confirm the header says Oracle. Changes commit directly to this schema.
The demo is separate. Verify a result in SQL*Plus with
  SELECT enrol_id, exam_type, marks FROM exam_results ORDER BY enrol_id;

Local academic prototype for one user. No login or network deployment.
Use fictional data. Maintain reference tables and corrections through SQL.

Windows launch
Run py app.py --open from the extracted folder. Keep the window open.
The Students page lets you correct names and emails. Delete is limited
to students without enrolments. Search by register number on Overview,
then click Print report and choose Save as PDF for an individual report.
Use the same print option on any page to print its filtered table.
The local database stays in this folder. Use fictional records only.
