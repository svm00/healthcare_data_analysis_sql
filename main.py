"""
Loads data/patients.csv into MySQL, runs the summary queries and saves
CSVs + charts into reports/.  Needs schema.sql to have been run first.
"""
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # no window, we only save files
import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from matplotlib.ticker import MaxNLocator
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
load_dotenv(ROOT / ".env")

COLUMNS = [
    "visit_id", "patient_id", "age", "gender", "city", "department", "diagnosis",
    "admission_date", "discharge_date", "length_of_stay", "billing_amount", "payment_type",
]

# plain black and white charts
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "black",
    "axes.labelcolor": "black",
    "text.color": "black",
    "xtick.color": "black",
    "ytick.color": "black",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.size": 10,
})


def get_engine():
    url = URL.create(
        "mysql+mysqlconnector",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "healthcare_analytics"),
    )
    return create_engine(url)


def load_data(engine):
    df = pd.read_csv(ROOT / "data" / "patients.csv")
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"patients.csv is missing columns: {sorted(missing)}")
    df = df[COLUMNS]

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE patient_visits"))  # start fresh every run
        df.to_sql("patient_visits", conn, if_exists="append", index=False)
    print(f"Loaded {len(df)} visits ({df['patient_id'].nunique()} patients).")


def run(engine, sql):
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


def save(fig_name):
    plt.tight_layout()
    plt.savefig(REPORTS / fig_name, dpi=150)
    plt.close()


def make_reports(engine):
    REPORTS.mkdir(exist_ok=True)

    queries = {
        "department_summary": """
            SELECT department,
                   COUNT(*) AS visits,
                   ROUND(SUM(billing_amount), 2) AS total_billed,
                   ROUND(AVG(billing_amount), 2) AS avg_bill,
                   ROUND(AVG(length_of_stay), 2) AS avg_stay
            FROM patient_visits
            GROUP BY department
            ORDER BY visits DESC
        """,
        "diagnosis_summary": """
            SELECT diagnosis, COUNT(*) AS cases
            FROM patient_visits
            GROUP BY diagnosis
            ORDER BY cases DESC
        """,
        "monthly_visits": """
            SELECT DATE_FORMAT(admission_date, '%Y-%m') AS month, COUNT(*) AS visits
            FROM patient_visits
            GROUP BY month
            ORDER BY month
        """,
        "payment_summary": """
            SELECT payment_type,
                   COUNT(*) AS visits,
                   ROUND(SUM(billing_amount), 2) AS total_billed
            FROM patient_visits
            GROUP BY payment_type
            ORDER BY total_billed DESC
        """,
        "city_summary": """
            SELECT city, COUNT(*) AS visits
            FROM patient_visits
            GROUP BY city
            ORDER BY visits DESC
        """,
    }

    data = {}
    for name, sql in queries.items():
        data[name] = run(engine, sql)
        data[name].to_csv(REPORTS / f"{name}.csv", index=False)

    # visits by department
    d = data["department_summary"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(d["department"], d["visits"], color="black")
    ax.set_title("Patient visits by department")
    ax.set_xlabel("Department")
    ax.set_ylabel("Visits")
    plt.xticks(rotation=30, ha="right")
    save("visits_by_department.png")

    # monthly trend
    m = data["monthly_visits"]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(m["month"], m["visits"], color="black", marker="o", markersize=4, linewidth=1.5)
    ax.set_title("Monthly patient visits")
    ax.set_xlabel("Admission month")
    ax.set_ylabel("Visits")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xticks(range(0, len(m), 3))                 # every 3rd label, otherwise it's a mess
    ax.set_xticklabels(m["month"][::3], rotation=60)
    save("monthly_visit_trend.png")

    # diagnoses (biggest on top)
    g = data["diagnosis_summary"].sort_values("cases")
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(g["diagnosis"], g["cases"], color="black")
    ax.set_title("Cases by diagnosis")
    ax.set_xlabel("Cases")
    save("diagnosis_distribution.png")

    kpi = run(engine, """
        SELECT COUNT(*) AS total_visits,
               COUNT(DISTINCT patient_id) AS unique_patients,
               ROUND(AVG(age), 1) AS avg_age,
               ROUND(AVG(length_of_stay), 1) AS avg_stay_days,
               ROUND(SUM(billing_amount), 2) AS total_billed_inr
        FROM patient_visits
    """)
    kpi.to_csv(REPORTS / "hospital_kpis.csv", index=False)

    print("\nHospital KPIs")
    print(kpi.to_string(index=False))
    print(f"\nReports saved in {REPORTS}")


def main():
    engine = get_engine()
    load_data(engine)
    make_reports(engine)


if __name__ == "__main__":
    main()
