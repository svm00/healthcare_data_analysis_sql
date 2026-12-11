CREATE DATABASE IF NOT EXISTS healthcare_analytics;
USE healthcare_analytics;

DROP TABLE IF EXISTS patient_visits;

-- one row per hospital visit. a patient can show up more than once.
CREATE TABLE patient_visits (
    visit_id        INT PRIMARY KEY,
    patient_id      VARCHAR(10) NOT NULL,
    age             TINYINT UNSIGNED NOT NULL,
    gender          VARCHAR(10) NOT NULL,
    city            VARCHAR(40) NOT NULL,
    department      VARCHAR(60) NOT NULL,
    diagnosis       VARCHAR(60) NOT NULL,
    admission_date  DATE NOT NULL,
    discharge_date  DATE NOT NULL,
    length_of_stay  INT NOT NULL,           -- days
    billing_amount  DECIMAL(12,2) NOT NULL, -- INR, amount billed (not necessarily collected)
    payment_type    VARCHAR(30) NOT NULL,
    CHECK (age <= 120),
    CHECK (length_of_stay >= 0),
    CHECK (billing_amount >= 0),
    CHECK (discharge_date >= admission_date)
);

CREATE INDEX idx_patient_id     ON patient_visits(patient_id);
CREATE INDEX idx_admission_date ON patient_visits(admission_date);
CREATE INDEX idx_department     ON patient_visits(department);
CREATE INDEX idx_diagnosis      ON patient_visits(diagnosis);
