USE healthcare_analytics;

-- All amounts are billed amounts in INR.

-- 1. overall numbers
SELECT COUNT(*)                          AS total_visits,
       COUNT(DISTINCT patient_id)        AS unique_patients,
       ROUND(AVG(age), 1)                AS avg_age,
       ROUND(AVG(length_of_stay), 1)     AS avg_stay_days,
       ROUND(SUM(billing_amount), 2)     AS total_billed
FROM patient_visits;

-- 2. visits, billing and stay by department
SELECT department,
       COUNT(*)                       AS visits,
       ROUND(SUM(billing_amount), 2)  AS total_billed,
       ROUND(AVG(billing_amount), 2)  AS avg_bill,
       ROUND(AVG(length_of_stay), 1)  AS avg_stay
FROM patient_visits
GROUP BY department
ORDER BY visits DESC;

-- 3. most common diagnoses
SELECT diagnosis, COUNT(*) AS cases
FROM patient_visits
GROUP BY diagnosis
ORDER BY cases DESC;

-- 4. visits per month
SELECT DATE_FORMAT(admission_date, '%Y-%m') AS admission_month,
       COUNT(*) AS visits
FROM patient_visits
GROUP BY DATE_FORMAT(admission_date, '%Y-%m')
ORDER BY admission_month;

-- 5. payment type: number of visits and how much was billed
SELECT payment_type,
       COUNT(*)                       AS visits,
       ROUND(SUM(billing_amount), 2)  AS total_billed
FROM patient_visits
GROUP BY payment_type
ORDER BY total_billed DESC;

-- 6. age groups
SELECT CASE
         WHEN age < 18 THEN '0-17'
         WHEN age < 36 THEN '18-35'
         WHEN age < 61 THEN '36-60'
         ELSE '61+'
       END AS age_group,
       COUNT(*) AS visits
FROM patient_visits
GROUP BY age_group
ORDER BY MIN(age);

-- 7. which department has the highest average bill
SELECT department, ROUND(AVG(billing_amount), 2) AS avg_bill
FROM patient_visits
GROUP BY department
ORDER BY avg_bill DESC
LIMIT 1;

-- 8. visits by city
SELECT city, COUNT(*) AS visits
FROM patient_visits
GROUP BY city
ORDER BY visits DESC;

-- 9. patients who came back (more than one visit)
SELECT visits_per_patient, COUNT(*) AS patients
FROM (
    SELECT patient_id, COUNT(*) AS visits_per_patient
    FROM patient_visits
    GROUP BY patient_id
) t
GROUP BY visits_per_patient
ORDER BY visits_per_patient;

-- 10. longest average stays by diagnosis (at least 10 cases so one odd case doesn't skew it)
SELECT diagnosis,
       COUNT(*)                      AS cases,
       ROUND(AVG(length_of_stay), 1) AS avg_stay_days
FROM patient_visits
GROUP BY diagnosis
HAVING COUNT(*) >= 10
ORDER BY avg_stay_days DESC;
