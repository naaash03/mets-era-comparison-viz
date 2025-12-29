# NYM Season Comparison (Final Project)

This project answers one question: **what separates the Mets’ best seasons (1969 + 1986) from “almost” years (1988 + 2015) and a clear bad year (1993)?**

## What’s included
- **Notebook:** `mets_final.ipynb` (wrangling + exports the six visuals PDF)
- **Dashboard app:** `streamlit_app.py` (interactive Streamlit dashboard)
- **Outputs (already generated):**
  - `output/visuals/NYM_six_visuals.pdf` (six visuals PDF)
  - `output/dashboard/NYM_Dashboard.pdf` (dashboard PDF export)
  - `output/briefing/Dashboard Briefing (NYM).pdf`
  - `output/briefing/Buisness Insights Summary.pdf`
- **Data (before/after):**
  - BEFORE: `output/cleaned/NYM_before_raw_master.csv`
  - AFTER:  `output/cleaned/NYM_after_cleaned_master.csv`

## How to run
Install requirements:

```bash
pip install -r requirements.txt

Run the dashboard:

streamlit run streamlit_app.py


Open the notebook:

mets_final.ipynb