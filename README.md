# Healthcare Data Analysis with SQL and Python

A small project where I store hospital visit records in MySQL, answer some basic questions with SQL, and use Python (pandas + matplotlib) to export the results and draw a few charts.

The data is **made up**. `generate_data.py` creates 500 fake visits (about 400 patients, Jan 2023 to Dec 2025) so there is nothing real or identifiable in here. Don't use it for anything clinical.

## What it looks at

- How many visits and patients are there, and what is the average age and length of stay?
- Which departments are busiest, and which ones bill the most?
- Which diagnoses show up most often?
- How do visits change month to month?
- How does billing split across insurance, government and self-pay?
- Which cities do patients come from?
- How many patients come back for a second visit?

## Files

```
data/patients.csv        the fake visit data
generate_data.py         script that created the csv (fixed seed, same output every time)
schema.sql               creates the database and the patient_visits table
analysis_queries.sql     10 queries you can run by hand in Workbench
main.py                  loads the csv, runs the queries, writes reports/
reports/                 sample output from my last run (csvs + 3 charts)
```

## Running it

You need Python 3.10+ and MySQL 8.

1. Run `schema.sql` in MySQL Workbench (or `mysql -u root -p < schema.sql`).
2. Install the packages:
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # Mac/Linux
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and put in your MySQL user and password. `.env` is in `.gitignore`, so it won't get committed.
4. `python main.py`

`main.py` empties the table every time it runs and reloads the csv, so you can run it as often as you like without getting duplicate rows.

If you only care about the SQL, skip steps 2-4 and run `analysis_queries.sql` after loading the data.

## What came out

From the sample run in `reports/`:

- 500 visits from 407 patients, so about 93 visits were repeat patients. Average age 43.5, average stay 4.3 days.
- General Medicine is the busiest department (130 visits). Oncology has by far the highest average bill (about 118,900 INR per visit).
- Pneumonia is the most common diagnosis (52 cases), followed by diabetes and hypertension.
- Insurance accounts for the most billing (about 11.9M INR of 27.0M total), then self-pay, then government.
- Visits are a bit higher in the monsoon months and grew from 2023 to 2024. That is partly baked into the fake data, so don't read much into it.

## Notes

- All amounts are in INR and are what was *billed*, not what was actually collected, so I call them "total billed" rather than revenue.
- Age groups are 0-17, 18-35, 36-60 and 61+.
- The data is built so kids go to Pediatrics and adults don't. Earlier I had random ages in every department, which gave 80-year-olds in Pediatrics.
- I tested the SQL and the script against MariaDB. It should behave the same on MySQL 8, but I haven't run it on MySQL itself.

## Ideas for later

- A simple dashboard with department and date filters
- Some tests for the loading step
- Views or stored procedures for the queries I run most
