"""
Builds data/patients.csv - 500 made-up hospital visits.

Nothing here comes from a real hospital. I wrote this so the numbers hang
together a bit better than pure random noise (kids go to Pediatrics, strokes
stay longer than migraines, etc). Run it again and you get the same file,
the seed is fixed.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

N_VISITS = 500
START, END = date(2023, 1, 1), date(2025, 12, 28)
OUT = Path(__file__).resolve().parent / "data" / "patients.csv"

CITIES = {"Mumbai": 22, "Delhi": 20, "Bengaluru": 18, "Hyderabad": 14, "Chennai": 14, "Pune": 12}
DEPT_WEIGHT = {
    "General Medicine": 24, "Cardiology": 17, "Orthopedics": 16,
    "Pediatrics": 15, "Neurology": 15, "Oncology": 13,
}

# diagnosis: (weight, min_stay, max_stay, extra_cost)
DIAGNOSES = {
    "Cardiology": {
        "Hypertension": (35, 2, 4, 0),
        "Heart Failure": (20, 5, 9, 20000),
        "Arrhythmia": (20, 1, 3, 15000),
        "Coronary Artery Disease": (25, 4, 8, 50000),
    },
    "Neurology": {
        "Migraine": (35, 1, 3, 0),
        "Stroke": (30, 6, 12, 40000),
        "Epilepsy": (35, 2, 5, 5000),
    },
    "Orthopedics": {
        "Fracture": (45, 3, 8, 30000),
        "Arthritis": (30, 1, 4, 0),
        "Ligament Injury": (25, 1, 3, 20000),
    },
    "Pediatrics": {
        "Asthma": (30, 2, 4, 0),
        "Pneumonia": (30, 3, 6, 0),
        "Gastroenteritis": (25, 1, 3, 0),
        "Viral Fever": (15, 1, 3, 0),
    },
    "Oncology": {
        "Breast Cancer": (30, 3, 7, 45000),
        "Lung Cancer": (25, 5, 10, 60000),
        "Lymphoma": (20, 4, 9, 50000),
        "Anemia": (25, 1, 4, 0),
    },
    "General Medicine": {
        "Diabetes": (28, 2, 6, 0),
        "Pneumonia": (22, 4, 8, 0),
        "Typhoid": (15, 4, 7, 0),
        "Hypertension": (15, 1, 3, 0),
        "Anemia": (20, 1, 4, 0),
    },
}

# (fixed admission cost, cost per day) in INR
COSTS = {
    "Cardiology": (9000, 9000), "Neurology": (8000, 8000),
    "Orthopedics": (7000, 8500), "Pediatrics": (3000, 5000),
    "Oncology": (12000, 12000), "General Medicine": (3000, 4500),
}

# mean, sd of age at admission for adults
ADULT_AGE = {
    "Cardiology": (64, 12), "Neurology": (52, 17), "Orthopedics": (48, 19),
    "Oncology": (58, 14), "General Medicine": (45, 18),
}

PAYMENT = {"Insurance": 45, "Self-pay": 30, "Government": 25}
YEAR_WEIGHT = {2023: 0.85, 2024: 1.0, 2025: 1.1}
MONTH_WEIGHT = {7: 1.3, 8: 1.3, 9: 1.2, 1: 1.1, 12: 1.05}  # monsoon + winter bump


def pick(weights):
    return random.choices(list(weights), weights=list(weights.values()))[0]


def random_admission_date():
    span = (END - START).days
    while True:
        d = START + timedelta(days=random.randint(0, span))
        w = YEAR_WEIGHT[d.year] * MONTH_WEIGHT.get(d.month, 1.0)
        if random.random() < w / 1.5:
            return d


def age_on(birth, day):
    return day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day))


def new_patient(dept, admitted):
    if dept == "Pediatrics":
        age = int(random.triangular(0, 17.99, 5))
    else:
        mean, sd = ADULT_AGE[dept]
        age = int(min(90, max(18, random.gauss(mean, sd))))
    birth = admitted - timedelta(days=age * 365 + random.randint(0, 364))
    gender = random.choices(["Male", "Female", "Other"], weights=[49, 49, 2])[0]
    return {"birth": birth, "gender": gender, "city": pick(CITIES)}


patients = []   # everyone created so far
visits = []

for _ in range(N_VISITS):
    dept = pick(DEPT_WEIGHT)
    admitted = random_admission_date()

    # about 1 in 5 visits is somebody coming back
    patient = None
    if patients and random.random() < 0.2:
        candidates = [
            p for p in patients
            if (age_on(p["birth"], admitted) < 18) == (dept == "Pediatrics")
            and 0 <= age_on(p["birth"], admitted) <= 95
        ]
        if candidates:
            patient = random.choice(candidates)
    if patient is None:
        patient = new_patient(dept, admitted)
        patients.append(patient)

    diag_table = DIAGNOSES[dept]
    diagnosis = random.choices(list(diag_table), weights=[v[0] for v in diag_table.values()])[0]
    _, lo, hi, extra = diag_table[diagnosis]
    stay = random.randint(lo, hi)
    if random.random() < 0.1:       # the odd complication
        stay += random.randint(1, 4)

    fixed, per_day = COSTS[dept]
    bill = (fixed + per_day * stay + extra) * random.uniform(0.8, 1.3)

    visits.append({
        "patient": patient,
        "age": age_on(patient["birth"], admitted),
        "department": dept,
        "diagnosis": diagnosis,
        "admission_date": admitted,
        "discharge_date": admitted + timedelta(days=stay),
        "length_of_stay": stay,
        "billing_amount": round(bill, 2),
        "payment_type": pick(PAYMENT),
    })

# number things in date order so the ids look natural
visits.sort(key=lambda v: v["admission_date"])
ids = {}
for v in visits:
    ids.setdefault(id(v["patient"]), f"P{len(ids) + 1:04d}")

OUT.parent.mkdir(exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["visit_id", "patient_id", "age", "gender", "city", "department", "diagnosis",
                "admission_date", "discharge_date", "length_of_stay", "billing_amount", "payment_type"])
    for i, v in enumerate(visits, start=1):
        p = v["patient"]
        w.writerow([i, ids[id(p)], v["age"], p["gender"], p["city"], v["department"], v["diagnosis"],
                    v["admission_date"], v["discharge_date"], v["length_of_stay"],
                    v["billing_amount"], v["payment_type"]])

print(f"wrote {len(visits)} visits for {len(ids)} patients -> {OUT}")
