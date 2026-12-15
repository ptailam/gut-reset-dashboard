# Gut Reset Dashboard

A Streamlit dashboard that tracks a 12-week gut reset plan: labs, gut scores,
food rules, meals and daily habits.

All data describes **Gutsy Gautam Fibrewala, a fictional person**. See [data/README.md](data/README.md)
for what each CSV file holds.

About the name: "Gutsy" for the guts it takes to give up sugar, "Gautam" because it starts with "gut", and "Fibrewala" because fibre is the family business on this plan.

## Set up (once)

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Run

```bash
.venv/bin/python -m streamlit run app.py
```

The app opens at http://localhost:8501. Press Ctrl+C in the terminal to stop it.

## Files

| File | What it does |
|---|---|
| `app.py` | The page the user sees |
| `overview_page.py` | The Overview page: timeline, progress cards, trends and shortcuts |
| `labs_page.py` | The Labs page |
| `gut_page.py` | The Gut page |
| `food_rules_page.py` | The Food Rules page |
| `meals_page.py` | The Meals page, with the live rule check |
| `tracking_page.py` | The Tracking page |
| `charts.py`, `helpers.py` | Chart and table code shared by the Labs and Gut pages |
| `status_colors.py` | The status colour scheme used across the app |
| `page_text.py` | All the descriptive wording for reviewers (edit text here) |
| `data_loader.py` | Loads the CSV files and works out the phase, week and food codes |
| `data/` | The sample data |
| `PROMPTS.md` | Log of the prompts used to build the app |

## Status

Every page now has content.
