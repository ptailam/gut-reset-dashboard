# Prompt log

## Prompt 1

**Summary:** Set up the project files and virtual environment. Built `data_loader.py`
(loads all CSVs, works out the current week and phase, looks up a food's final code and
weekly cap) and `app.py` (header, four metric cards and sidebar pages; only Overview has content).

**Prompt:**

```text
I'm building a Streamlit app called "Gut Reset Dashboard" for a course project
(Week 1: data analysis with vibe coding). All data is in the data/ folder as CSV
files about a FICTIONAL person, Arjun Rao. data/README.md explains each file.

Step 1 only: set up the project and the data layer.

1. Create requirements.txt (streamlit, pandas, plotly), a .gitignore (Python,
   .venv, .DS_Store, and a folder named private/), and a short README.md.
2. Create data_loader.py that:
   - loads every CSV in data/ into pandas DataFrames (use st.cache_data) and parses dates
   - works out the current program week and phase from settings.csv
     (Phase 1 = weeks 1-2, Phase 2 = weeks 3-10, Phase 3 = week 11 on;
     use Phase 1 rules before the start date)
   - has a helper that returns a food's FINAL code for a given phase
     (food_rules.csv columns "FINAL P1", "FINAL P2", "FINAL P3") and its
     weekly cap from freq_codes.csv
3. Create app.py with:
   - a header: name, age, plan start date, current phase and week, and the
     daily protein target ("Daily protein target (g)" in profile.csv)
   - 4 metric cards: latest weight vs starting weight (lab_log.csv, Test =
     "Body weight"), days logged, average daily score for the last 7 logged
     days (daily_log.csv "Score (0-7)"), and the number of flagged blood
     results (blood_results.csv Status is HIGH, Low, Insufficient, Borderline,
     High-normal, Low-normal, Slightly high, Trace or Slightly abnormal)
   - a sidebar with pages: Overview, Labs, Gut, Food Rules, Meals, Tracking.
     Only Overview has content for now; the others say "Coming soon".
4. Create a virtual environment, install the requirements, and tell me the
   exact command to run the app.
5. Create PROMPTS.md and log this prompt in it as "Prompt 1" with a 2-3 line
   summary of what you built.

Keep the code simple and well commented. I'm new to Python.
```
