"""Data layer: loads the CSV files and answers simple questions about them.

app.py handles what is shown on screen. This file handles the data behind it.
"""

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

# The data/ folder that sits next to this file.
DATA_FOLDER = Path(__file__).parent / "data"

# The column in lab_log.csv that holds the test name.
LAB_LOG_TEST_COLUMN = "Test (must match Blood_Results)"

# Columns that hold dates, for each file that has them.
DATE_COLUMNS = {
    "daily_log": ["Date"],
    "lab_log": ["Date"],
}


@st.cache_data  # Streamlit remembers the result, so files are not re-read on every click.
def load_data():
    """Load every CSV in data/ into a dictionary of DataFrames.

    The key is the file name without ".csv", so data["lab_log"] is lab_log.csv.
    """
    data = {}
    for csv_path in sorted(DATA_FOLDER.glob("*.csv")):
        name = csv_path.stem  # "lab_log.csv" -> "lab_log"
        # .get(name, []) means "no date columns" for files not listed above.
        data[name] = pd.read_csv(csv_path, parse_dates=DATE_COLUMNS.get(name, []))
    return data


def get_profile_value(profile, field):
    """Return the value for one field in profile.csv, as text."""
    matches = profile.loc[profile["field"] == field, "value"]
    if matches.empty:
        raise ValueError(f"'{field}' was not found in profile.csv")
    return matches.iloc[0]


def get_program_status(settings, today=None):
    """Work out the plan start date, current week and current phase.

    Before the start date, the week is 0 and Phase 1 rules apply.
    Pass a date as `today` to see the result for a different day.
    """
    if today is None:
        today = date.today()

    # Turn the key/value table into a dictionary: {"phase1_weeks": "2", ...}
    values = dict(zip(settings["key"], settings["value"]))
    start_date = pd.to_datetime(values["plan_start_date"]).date()
    phase1_end = int(values["phase1_weeks"])               # week 2
    phase2_end = phase1_end + int(values["phase2_weeks"])  # week 10

    days_since_start = (today - start_date).days
    if days_since_start < 0:
        week = 0  # The plan has not started yet.
    else:
        week = days_since_start // 7 + 1  # Days 0-6 are week 1, days 7-13 are week 2...

    if week <= phase1_end:
        phase = 1
    elif week <= phase2_end:
        phase = 2
    else:
        phase = 3

    return {"start_date": start_date, "week": week, "phase": phase}


def get_phase_weeks(settings):
    """Return the length of each phase in weeks, e.g. [2, 8, 2]."""
    values = dict(zip(settings["key"], settings["value"]))
    return [int(values["phase1_weeks"]), int(values["phase2_weeks"]), int(values["phase3_weeks"])]


def get_code_caps(freq_codes):
    """Return {"NEVER": 0, "WEEKLY": 1, ... "FREE": None}: the weekly cap for each code.

    freq_codes.csv stores 99 for FREE, but it really means "no cap", so FREE gives None.
    """
    caps = {}
    for code, cap in zip(freq_codes["Code"], freq_codes["Max servings / week"]):
        caps[code] = None if code == "FREE" else int(cap)
    return caps


def get_food_rule(food_rules, freq_codes, food, phase):
    """Return a food's FINAL code and weekly cap for a phase (1, 2 or 3).

    Example result: {"code": "E3D", "weekly_cap": 2}
    weekly_cap is None when there is no limit (code FREE).
    Returns None if the food is not in food_rules.csv.
    """
    # Compare in lower case so "oats" and "Oats" both work.
    is_match = food_rules["Food"].str.lower() == food.strip().lower()
    matches = food_rules[is_match]
    if matches.empty:
        return None

    code = matches.iloc[0][f"FINAL P{phase}"]

    return {"code": code, "weekly_cap": get_code_caps(freq_codes)[code]}
