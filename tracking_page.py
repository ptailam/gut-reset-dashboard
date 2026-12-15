"""The Tracking page: daily habits, weight, water, protein and blood pressure over time."""

from datetime import timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_loader import get_program_status
from helpers import find_column, to_number, to_text
from status_colors import GROUPS

LINE_COLOR = "#2a78d6"  # blue, used for single lines
SECOND_LINE_COLOR = "#17a398"  # teal, for a second line
TARGET_COLOR = "#898781"  # grey, for dashed target lines
SCORE_LEVELS = [  # (label, lowest score, highest score, colour group)
    ("Score 6-7", 6, 7, "green"),
    ("Score 4-5", 4, 5, "yellow"),
    ("Score 0-3", 0, 3, "red"),
]


# --- Preparing the data ---

def prepare_daily_log(daily_log):
    """Find the columns we need by keyword and return a clean, sorted table.

    The result has these columns: Date, Score, Water, Protein, Notes, Energy, and one True/False
    column for each habit: Medication, Zero sugar, Fermented, Strength, No NEVER food.
    """
    def yes(keyword):
        """True where the column holding `keyword` says "Y"."""
        return daily_log[find_column(daily_log, keyword)].astype(str).str.strip().str.upper() == "Y"

    log = pd.DataFrame(
        {
            "Date": pd.to_datetime(daily_log[find_column(daily_log, "date")]),
            "Score": pd.to_numeric(daily_log[find_column(daily_log, "score")], errors="coerce"),
            "Water": pd.to_numeric(daily_log[find_column(daily_log, "water")], errors="coerce"),
            "Protein": pd.to_numeric(daily_log[find_column(daily_log, "protein")], errors="coerce"),
            "Energy": pd.to_numeric(daily_log[find_column(daily_log, "energy")], errors="coerce"),
            "Notes": daily_log[find_column(daily_log, "notes")],
            "Synthroid on waking": yes("on waking"),
            "Zero sugar": yes("sugar"),
            "Fermented food": yes("ferment"),
            "Strength training": yes("strength"),
            # The column asks "Any NEVER food?", so the habit is doing well when the answer is N.
            "No NEVER food": ~yes("never"),
        }
    )
    return log.sort_values("Date").reset_index(drop=True)


HABITS = ["Synthroid on waking", "Zero sugar", "Fermented food", "Strength training", "No NEVER food"]


def get_readings(lab_log, test_keyword):
    """Return the numeric readings (Date, Value) of one test from lab_log.csv, oldest first."""
    test_column = find_column(lab_log, "test")
    value_column = find_column(lab_log, "value")
    date_column = find_column(lab_log, "date")
    rows = lab_log[lab_log[test_column].astype(str).str.lower().str.contains(test_keyword.lower(), regex=False)]
    readings = pd.DataFrame(
        {"Date": pd.to_datetime(rows[date_column]), "Value": rows[value_column].apply(to_number)}
    )
    return readings.dropna().sort_values("Date").reset_index(drop=True)


def find_target(table, label_column_keyword, row_keyword, value_column_keyword="target"):
    """Find a numeric target by keyword, e.g. the row mentioning "water" in daily_targets.csv.

    Rows whose target is text (like "Yes") are skipped. Returns None if nothing is found.
    """
    label_column = find_column(table, label_column_keyword)
    value_column = find_column(table, value_column_keyword)
    for label, value in zip(table[label_column], table[value_column]):
        if row_keyword.lower() in str(label).lower() and to_number(value) is not None:
            return to_number(value)
    return None


def find_profile_number(profile, *keywords):
    """Find a number in profile.csv whose field name contains all the keywords."""
    field_column = find_column(profile, "field")
    value_column = find_column(profile, "value")
    for field, value in zip(profile[field_column], profile[value_column]):
        if all(word.lower() in str(field).lower() for word in keywords) and to_number(value) is not None:
            return to_number(value)
    return None


def current_streak(log, threshold=6):
    """Count the days in a row, up to the latest logged day, with a score of `threshold` or more."""
    streak = 0
    previous_date = None
    # Go through the days from newest to oldest.
    for date, score in zip(log["Date"].iloc[::-1], log["Score"].iloc[::-1]):
        if not score >= threshold:  # also stops on a missing score
            break
        if previous_date is not None and (previous_date - date).days != 1:
            break  # a day was skipped
        streak += 1
        previous_date = date
    return streak


def estimate_weeks_to_goal(weights, goal):
    """Estimate weeks to reach the goal weight at the average rate since the first weigh-in.

    Returns (weeks, pounds_per_week, message). `weeks` is None when no estimate is possible.
    """
    if goal is None or len(weights) < 2:
        return None, None, "Not enough weigh-ins to estimate."
    first, last = weights.iloc[0], weights.iloc[-1]
    days = (last["Date"] - first["Date"]).days
    if days <= 0:
        return None, None, "Not enough weigh-ins to estimate."

    lost_per_week = (first["Value"] - last["Value"]) / days * 7
    if last["Value"] <= goal:
        return 0, lost_per_week, "Goal weight reached."
    if lost_per_week <= 0:
        return None, lost_per_week, "Weight is not going down at the moment, so there is no estimate."
    weeks = (last["Value"] - goal) / lost_per_week
    return weeks, lost_per_week, ""


# --- Sections of the page ---

def show_cards(log, weights, start_weight):
    streak = current_streak(log)
    last_seven = log["Score"].tail(7).mean()
    previous_seven = log["Score"].iloc[-14:-7]  # empty if there are fewer than 14 days
    zero_sugar_days = int(log["Zero sugar"].sum())

    card1, card2, card3, card4 = st.columns(4)

    card1.metric("Current streak", f"{streak} days", border=True)
    card1.caption(f"Days in a row with score 6 or more, up to {log['Date'].iloc[-1]:%d %b}")

    if len(previous_seven) == 7:
        card2.metric("Average score, last 7 days", f"{last_seven:.1f} / 7",
                     delta=f"{last_seven - previous_seven.mean():+.1f} vs the 7 days before", border=True)
    else:
        card2.metric("Average score, last 7 days", f"{last_seven:.1f} / 7", border=True)
    card2.caption("Last 7 logged days")

    if not weights.empty and start_weight is not None:
        latest = weights["Value"].iloc[-1]
        card3.metric("Weight change", f"{latest - start_weight:+.1f} lb", border=True)
        card3.caption(f"{latest:g} lb now, from {start_weight:g} lb")
    else:
        card3.metric("Weight change", "–", border=True)

    card4.metric("Days with zero sugar", f"{zero_sugar_days / len(log):.0%}", border=True)
    card4.caption(f"{zero_sugar_days} of {len(log)} logged days")


def show_score_chart(log):
    st.subheader("Daily score")
    figure = go.Figure()
    # One trace per colour so the legend explains the colours.
    for label, lowest, highest, group in SCORE_LEVELS:
        rows = log[(log["Score"] >= lowest) & (log["Score"] <= highest)]
        figure.add_trace(
            go.Bar(x=rows["Date"], y=rows["Score"], name=label, marker_color=GROUPS[group]["hex"],
                   hovertemplate="%{x|%d %b}: score %{y}<extra></extra>")
        )

    # The average only starts once there are 7 days to average.
    rolling = log["Score"].rolling(7).mean()
    figure.add_trace(
        go.Scatter(x=log["Date"], y=rolling, name="7-day average", mode="lines",
                   line=dict(color=LINE_COLOR, width=3),
                   hovertemplate="%{x|%d %b}: 7-day average %{y:.1f}<extra></extra>")
    )
    figure.update_layout(barmode="overlay", height=380, margin=dict(l=10, r=10, t=10, b=10),
                         legend=dict(orientation="h", y=1.12, x=0), bargap=0.25)
    figure.update_yaxes(range=[0, 7.3], title="Score (0-7)")
    figure.update_xaxes(tickformat="%d %b")
    st.plotly_chart(figure, config={"displayModeBar": False})
    st.caption("The average line starts on day 7, when there are 7 days to average.")


def show_weight(weights, start_weight, goal):
    st.subheader("Weight trend")
    if weights.empty:
        st.info("No body weight readings yet.")
        return

    weeks, per_week, message = estimate_weeks_to_goal(weights, goal)
    if weeks is None:
        st.info(message)
    elif weeks == 0:
        st.success(message)
    else:
        arrival = weights["Date"].iloc[-1] + timedelta(weeks=weeks)
        st.info(
            f"**About {weeks:.1f} weeks to the goal** of {goal:g} lb, around {arrival:%d %b %Y}, "
            f"at the average of {per_week:.1f} lb a week since the first weigh-in. "
            "Weight loss usually slows down, so treat this as a best case."
        )

    figure = go.Figure(
        go.Scatter(x=weights["Date"], y=weights["Value"], mode="lines+markers", name="Body weight",
                   line=dict(color=LINE_COLOR, width=2), marker=dict(size=9),
                   hovertemplate="%{x|%d %b}: %{y:g} lb<extra></extra>")
    )
    shown = list(weights["Value"])
    for value, label in [(start_weight, "Start"), (goal, "Goal")]:
        if value is not None:
            figure.add_hline(y=value, line=dict(color=TARGET_COLOR, width=2, dash="dash"),
                             annotation_text=f"{label} {value:g} lb", annotation_position="top left")
            shown.append(value)
    padding = (max(shown) - min(shown)) * 0.1
    figure.update_yaxes(title="lb", range=[min(shown) - padding, max(shown) + padding])
    figure.update_xaxes(tickformat="%d %b")
    figure.update_layout(height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(figure, config={"displayModeBar": False})


def show_habits(log, plan_start):
    st.subheader("Habits")
    percent = {habit: log[habit].mean() * 100 for habit in HABITS}

    st.markdown("**Share of days each habit was done**")
    bars = go.Figure(
        go.Bar(
            x=list(percent.values()), y=list(percent), orientation="h", marker_color=LINE_COLOR,
            text=[f"{value:.0f}%" for value in percent.values()], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{x:.0f}% of days<extra></extra>",
        )
    )
    bars.update_yaxes(autorange="reversed")  # first habit at the top
    bars.update_xaxes(range=[0, 110], title="% of logged days")
    bars.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), bargap=0.4)
    st.plotly_chart(bars, config={"displayModeBar": False})

    # Weekly percentages: one row per habit, one column per plan week.
    week = (log["Date"] - pd.Timestamp(plan_start)).dt.days // 7 + 1
    in_plan = week >= 1  # skip any days before the plan started
    weekly = log[in_plan].groupby(week[in_plan])[HABITS].mean().T * 100
    days_in_week = log[in_plan].groupby(week[in_plan]).size()

    st.markdown("**Weekly % by habit**")
    heatmap = go.Figure(
        go.Heatmap(
            z=weekly.values, x=[f"Week {w}" for w in weekly.columns], y=list(weekly.index),
            zmin=0, zmax=100, colorscale=[[0, "#e6eefa"], [1, "#1f5fb4"]],  # one blue, light to dark
            text=[[f"{v:.0f}%" for v in row] for row in weekly.values], texttemplate="%{text}",
            customdata=[[days_in_week[w] for w in weekly.columns]] * len(weekly),
            hovertemplate="%{y}, %{x}: %{z:.0f}% (%{customdata} days logged)<extra></extra>",
            xgap=2, ygap=2, colorbar=dict(title="%"),
        )
    )
    heatmap.update_yaxes(autorange="reversed")
    heatmap.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(heatmap, config={"displayModeBar": False})
    st.caption("Darker is better. Weeks with fewer than 7 logged days are partial weeks (see the hover text).")


def line_with_target(log, column, title, unit, target):
    """A daily line chart with an optional dashed target line."""
    figure = go.Figure(
        go.Scatter(x=log["Date"], y=log[column], mode="lines+markers", line=dict(color=LINE_COLOR, width=2),
                   marker=dict(size=6), hovertemplate="%{x|%d %b}: %{y:g} " + unit + "<extra></extra>")
    )
    values = list(log[column].dropna())
    if target is not None:
        figure.add_hline(y=target, line=dict(color=TARGET_COLOR, width=2, dash="dash"),
                         annotation_text=f"Target {target:g} {unit}", annotation_position="top left")
        values.append(target)
    padding = (max(values) - min(values)) * 0.1 or 1
    figure.update_yaxes(title=unit, range=[min(values) - padding, max(values) + padding])
    figure.update_xaxes(tickformat="%d %b")
    figure.update_layout(height=320, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
    return figure


def show_water_and_protein(log, targets):
    st.subheader("Water and protein")
    water_column, protein_column = st.columns(2)  # two charts, because the units differ
    with water_column:
        st.markdown("**Water (litres a day)**")
        st.plotly_chart(line_with_target(log, "Water", "Water", "L", find_target(targets, "habit", "water")),
                        config={"displayModeBar": False})
    with protein_column:
        st.markdown("**Protein (grams a day)**")
        st.plotly_chart(line_with_target(log, "Protein", "Protein", "g", find_target(targets, "habit", "protein")),
                        config={"displayModeBar": False})


def show_blood_pressure(lab_log, blood_results):
    st.subheader("Blood pressure")
    systolic = get_readings(lab_log, "systolic")
    diastolic = get_readings(lab_log, "diastolic")
    if systolic.empty and diastolic.empty:
        st.info("No blood pressure readings yet.")
        return

    # The targets come from blood_results.csv; 120 and 80 are used if they are not there.
    sys_target = find_target(blood_results, "test", "systolic", "number") or 120
    dia_target = find_target(blood_results, "test", "diastolic", "number") or 80

    figure = go.Figure()
    for readings, name, color, target in [(systolic, "Systolic", LINE_COLOR, sys_target),
                                          (diastolic, "Diastolic", SECOND_LINE_COLOR, dia_target)]:
        figure.add_trace(
            go.Scatter(x=readings["Date"], y=readings["Value"], name=name, mode="lines+markers",
                       line=dict(color=color, width=2), marker=dict(size=9),
                       hovertemplate=f"{name}: " + "%{y:g} mmHg on %{x|%d %b}<extra></extra>")
        )
        figure.add_hline(y=target, line=dict(color=color, width=2, dash="dash"),
                         annotation_text=f"{name} target {target:g}", annotation_position="top left")
    figure.update_yaxes(title="mmHg", range=[60, max(systolic["Value"].max(), sys_target) + 8])
    figure.update_xaxes(tickformat="%d %b")
    figure.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.1, x=0))
    st.plotly_chart(figure, config={"displayModeBar": False})


def show_notes(log):
    st.subheader("Days with notes")
    noted = log[log["Notes"].notna() & (log["Notes"].astype(str).str.strip() != "")]
    if noted.empty:
        st.info("No notes yet.")
        return
    table = pd.DataFrame(
        {
            "Date": noted["Date"].dt.strftime("%d %b %Y"),
            "Score": noted["Score"].apply(to_text),
            "Energy (1-5)": noted["Energy"].apply(to_text),
            "Notes": noted["Notes"],
        }
    )
    st.dataframe(table, hide_index=True, width="stretch")


def show_tracking(data):
    """Draw the whole Tracking page, top to bottom."""
    try:
        log = prepare_daily_log(data["daily_log"])
        weights = get_readings(data["lab_log"], "body weight")
    except KeyError as problem:
        st.error(f"Could not find a column in the data. {problem}")
        return

    profile = data["profile"]
    start_weight = find_profile_number(profile, "starting weight", "lb")
    if start_weight is None and not weights.empty:
        start_weight = weights["Value"].iloc[0]  # fall back to the first weigh-in
    goal = find_profile_number(profile, "goal weight")
    plan_start = get_program_status(data["settings"])["start_date"]

    show_cards(log, weights, start_weight)
    show_score_chart(log)
    show_weight(weights, start_weight, goal)
    show_habits(log, plan_start)
    show_water_and_protein(log, data["daily_targets"])
    show_blood_pressure(data["lab_log"], data["blood_results"])
    show_notes(log)
