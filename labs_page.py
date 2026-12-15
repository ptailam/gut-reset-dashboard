"""The Labs page: blood and urine results, key markers and trends."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from data_loader import LAB_LOG_TEST_COLUMN, get_profile_value
from status_colors import GROUPS, color_group, is_flagged, tint

# The markers shown in the "Key markers" chart, in this order.
KEY_MARKERS = ["TSH", "HbA1c", "Uric acid", "HDL", "25-OH Vitamin D", "Vitamin B12", "Calcium"]


# --- Small helpers ---

def to_number(value):
    """Turn a value into a number. Text such as "6-7" or "Trace" gives None."""
    number = pd.to_numeric(value, errors="coerce")  # "coerce" means: no error, just NaN
    return None if pd.isna(number) else float(number)


def to_text(value):
    """Turn a value into text, showing a dash for empty cells."""
    if pd.isna(value) or str(value).strip() == "":
        return "–"
    return str(value)


def range_text(low, high):
    """Describe a lab range. Either end may be missing."""
    low_known = to_text(low) != "–"
    high_known = to_text(high) != "–"
    if low_known and high_known:
        return f"{low:g} to {high:g}"
    if low_known:
        return f"≥ {low:g}"
    if high_known:
        return f"≤ {high:g}"
    return "–"


def value_column(blood):
    """The value column has the test date in its name: "Value (22 Sep 2026)"."""
    return [name for name in blood.columns if name.startswith("Value")][0]


# --- Home readings ---

def add_home_readings(blood, lab_log, profile):
    """Fill in results that are missing from the blood report but are in lab_log.csv.

    Blood pressure and body weight are measured at home. For each one, this takes the
    latest reading and date, and sets the status by comparing it with the target.
    Returns a changed copy; the original data is left alone.
    """
    blood = blood.copy()
    values = value_column(blood)
    # The report's date is in the column name. Home readings get their own date below.
    blood["Date"] = values[values.find("(") + 1 : -1]
    blood.loc[blood[values].isna(), "Date"] = "–"  # no value means no date

    # Body weight: the goal is in profile.csv (lower is better).
    goal = to_number(get_profile_value(profile, "Goal weight (lb)"))
    is_weight = blood["Test"] == "Body weight"
    blood.loc[is_weight, "Target"] = f"≤ {goal:g}"
    blood.loc[is_weight, "Target (number)"] = goal
    blood.loc[is_weight, "Better if"] = "lower"
    blood.loc[is_weight, "Action"] = blood.loc[is_weight, "Action"].str.replace("TO CONFIRM", f"{goal:g} lb")

    for index, row in blood.iterrows():
        # Only fill in rows that have no result on the report.
        if color_group(row["Status"]) != "grey":
            continue
        readings = lab_log[lab_log[LAB_LOG_TEST_COLUMN] == row["Test"]].dropna(subset=["Value"])
        if readings.empty:
            continue

        latest = readings.sort_values("Date").iloc[-1]
        number = to_number(latest["Value"])
        # :g turns 129.0 into 129. Text results are kept as they are.
        blood.loc[index, values] = str(latest["Value"]) if number is None else f"{number:g}"
        blood.loc[index, "Date"] = f"{latest['Date']:%d %b %Y}"

        target = to_number(row["Target (number)"])
        if number is None or target is None:
            blood.loc[index, "Status"] = "Recorded (no target)"  # nothing to compare with
        else:
            blood.loc[index, "Status"] = compare_with_target(number, target, row["Better if"], row["Target"])

    return blood


def compare_with_target(number, target, better_if, target_text):
    """Return a status text that says whether a reading meets its target."""
    if better_if == "higher":
        return "Normal (on target)" if number >= target else "Below target"
    # "< 120" means 120 itself does not count. A goal such as "≤ 190" does include 190.
    if str(target_text).startswith("<"):
        met = number < target
    else:
        met = number <= target
    return "Normal (on target)" if met else "Above target"


# --- Sections of the page ---

def show_status_counts(blood):
    """One small card per colour group."""
    groups = blood["Status"].apply(color_group)
    columns = st.columns(len(GROUPS))
    for column, (group, style) in zip(columns, GROUPS.items()):
        column.metric(f"{style['dot']} {style['label']}", int((groups == group).sum()), border=True)


def show_results_table(blood):
    """Filters, then the colour-coded table."""
    st.subheader("All results")
    values = value_column(blood)
    st.caption("Blood and urine results come from the lab report. Blood pressure and weight are the latest home readings.")

    filter1, filter2, filter3 = st.columns([3, 1, 2])
    panels = filter1.multiselect("Panel", list(blood["Panel"].unique()), placeholder="All panels")
    flagged_only = filter2.toggle("Flagged only", help="Red, orange and yellow results")
    search = filter3.text_input("Search test name", placeholder="e.g. vitamin")

    rows = blood
    if panels:
        rows = rows[rows["Panel"].isin(panels)]
    if flagged_only:
        rows = rows[rows["Status"].apply(is_flagged)]
    if search.strip():
        # regex=False: treat brackets and other symbols as ordinary characters.
        rows = rows[rows["Test"].str.contains(search.strip(), case=False, regex=False)]

    if rows.empty:
        st.info("No results match these filters.")
        return

    table = pd.DataFrame(
        {
            "Panel": rows["Panel"],
            "Test": rows["Test"],
            "Value": rows[values].apply(to_text),
            "Date": rows["Date"],
            "Unit": rows["Unit"].apply(to_text),
            "Lab range": [range_text(low, high) for low, high in zip(rows["Ref_Low"], rows["Ref_High"])],
            "Target": rows["Target"].apply(to_text),
            "Status": [f"{GROUPS[color_group(s)]['dot']} {s}" for s in rows["Status"]],
            "Action": rows["Action"].apply(to_text),
        }
    )

    def color_row(row):
        """Give every cell in a row the tint of its status colour."""
        group = color_group(blood.loc[row.name, "Status"])
        return [f"background-color: {tint(group, 0.16)}"] * len(row)

    st.dataframe(
        table.style.apply(color_row, axis=1),
        hide_index=True,
        width="stretch",
        column_config={
            "Test": st.column_config.TextColumn(width="medium"),
            "Target": st.column_config.TextColumn(width="medium"),
            "Action": st.column_config.TextColumn(width="large"),
        },
    )
    st.caption(f"Showing {len(table)} of {len(blood)} results. Double-click a cell to read long text.")


def marker_chart(blood):
    """One horizontal strip per key marker: lab range, personal target and value."""
    rows = []
    for marker in KEY_MARKERS:
        match = blood[blood["Test"] == marker]
        # Skip a marker that is missing or has no numeric value to plot.
        if not match.empty and to_number(match.iloc[0][value_column(blood)]) is not None:
            rows.append(match.iloc[0])

    if not rows:
        st.info("No numeric values to chart.")
        return

    titles = []
    for row in rows:
        style = GROUPS[color_group(row["Status"])]
        title = (
            f"<b>{row['Test']}</b>: {row[value_column(blood)]} {row['Unit']}  {style['dot']} {row['Status']}"
            f"  |  lab {range_text(row['Ref_Low'], row['Ref_High'])}"
        )
        target = to_number(row["Target (number)"])
        if target is None:
            title += "  |  no personal target"
        else:
            sign = "≤" if row["Better if"] == "lower" else "≥"
            title += f"  |  target {sign} {target:g}"
        titles.append(title)

    # Each marker has its own units, so each gets its own x-axis.
    figure = make_subplots(rows=len(rows), cols=1, subplot_titles=titles, vertical_spacing=0.55 / len(rows))

    for number, row in enumerate(rows, start=1):
        value = to_number(row[value_column(blood)])
        low = to_number(row["Ref_Low"])
        high = to_number(row["Ref_High"])
        target = to_number(row["Target (number)"])

        # Choose where the axis starts and ends, with some space on both sides.
        known = [n for n in (value, low, high, target) if n is not None]
        padding = max((max(known) - min(known)) * 0.25, max(known) * 0.1)
        start = max(0, min(known) - padding)
        end = max(known) + padding

        # Grey track (the whole axis), then the green lab range on top of it.
        band_start = start if low is None else low  # no lower limit: begin at the axis start
        band_end = end if high is None else high
        for x0, x1, color in [(start, end, tint("grey", 0.18)), (band_start, band_end, tint("green", 0.35))]:
            figure.add_shape(type="rect", x0=x0, x1=x1, y0=-0.5, y1=0.5, fillcolor=color,
                             line_width=0, layer="below", row=number, col=1)

        if target is not None:
            figure.add_shape(type="line", x0=target, x1=target, y0=-0.85, y1=0.85,
                             line=dict(color="#898781", width=3, dash="dash"), row=number, col=1)

        # The value itself, as a dot in its status colour.
        figure.add_trace(
            go.Scatter(
                x=[value],
                y=[0],
                mode="markers",
                marker=dict(size=18, color=GROUPS[color_group(row["Status"])]["hex"],
                            line=dict(color="white", width=2)),
                hovertemplate=f"{row['Test']}: {value:g} {row['Unit']}<br>{row['Status']}<extra></extra>",
            ),
            row=number,
            col=1,
        )
        figure.update_xaxes(range=[start, end], showgrid=False, zeroline=False, row=number, col=1)
        figure.update_yaxes(range=[-1, 1], visible=False, fixedrange=True, row=number, col=1)

    # Left-align the row titles.
    figure.update_annotations(x=0, xanchor="left", font_size=13)
    figure.update_layout(height=125 * len(rows), showlegend=False, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(figure, config={"displayModeBar": False})


def show_key_markers(blood):
    st.subheader("Key markers")
    st.caption("Dot = your result (in its status colour). Green band = lab range. Dashed line = personal target.")
    marker_chart(blood)


def show_flagged_details(blood):
    """One expander for each flagged result, red ones first."""
    st.subheader("Flagged results in detail")
    flagged = blood[blood["Status"].apply(is_flagged)]
    order = list(GROUPS)  # ["red", "orange", "yellow", ...]
    flagged = flagged.sort_values("Status", key=lambda s: s.map(lambda x: order.index(color_group(x))), kind="stable")

    for _, row in flagged.iterrows():
        dot = GROUPS[color_group(row["Status"])]["dot"]
        label = f"{dot} {row['Test']}: {to_text(row[value_column(blood)])} {to_text(row['Unit'])} ({row['Status']})"
        with st.expander(label.replace(" – ", " ")):  # drop the dash when there is no unit
            st.markdown(f"**Interpretation:** {to_text(row['Interpretation'])}")
            st.markdown(f"**Action:** {to_text(row['Action'])}")
            st.markdown(f"**Gut link:** {to_text(row['Gut_Link'])}")


def show_tests_to_do(blood, lab_log):
    """Tests with no result on the report and no reading in lab_log.csv."""
    st.subheader("Tests still to do")
    already_logged = lab_log.dropna(subset=["Value"])[LAB_LOG_TEST_COLUMN]
    to_do = blood[blood["Status"].isin(["Not tested", "Not recorded"]) & ~blood["Test"].isin(already_logged)]

    if to_do.empty:
        st.success("Every test has a result.")
        return

    table = pd.DataFrame(
        {
            "Panel": to_do["Panel"],
            "Test": to_do["Test"],
            "Status": to_do["Status"],
            "Target": to_do["Target"].apply(to_text),
            "Action": to_do["Action"].apply(to_text),
        }
    )
    st.dataframe(table, hide_index=True, width="stretch")


def get_trend_target(test, blood):
    """Return the target number for a test, or None if there is none."""
    match = blood[blood["Test"] == test]
    return None if match.empty else to_number(match.iloc[0]["Target (number)"])


def show_trends(blood, lab_log):
    """Line chart over time for any test measured on more than one date."""
    st.subheader("Trends")

    readings = lab_log.copy()
    readings["Number"] = readings["Value"].apply(to_number)
    readings = readings.dropna(subset=["Number"])  # text results cannot be plotted

    date_counts = readings.groupby(LAB_LOG_TEST_COLUMN)["Date"].nunique()
    choices = list(date_counts[date_counts > 1].index)
    if not choices:
        st.info("No test has readings on more than one date yet.")
        return

    default = choices.index("Body weight") if "Body weight" in choices else 0
    test = st.selectbox("Test", choices, index=default)
    points = readings[readings[LAB_LOG_TEST_COLUMN] == test].sort_values("Date")
    unit = to_text(points["Unit"].iloc[-1])
    target = get_trend_target(test, blood)

    figure = go.Figure(
        go.Scatter(
            x=points["Date"],
            y=points["Number"],
            mode="lines+markers",
            line=dict(color="#2a78d6", width=2),
            marker=dict(size=9),
            hovertemplate="%{x|%d %b %Y}: %{y:g} " + unit + "<extra></extra>",
        )
    )

    lowest, highest = points["Number"].min(), points["Number"].max()
    if target is not None:
        figure.add_hline(y=target, line=dict(color="#898781", width=2, dash="dash"),
                         annotation_text=f"Target {target:g} {unit}", annotation_position="top left")
        lowest, highest = min(lowest, target), max(highest, target)

    # Set the y-axis so the target line is always on screen.
    padding = (highest - lowest) * 0.15 or 1
    figure.update_yaxes(title=unit, range=[lowest - padding, highest + padding])
    figure.update_xaxes(tickformat="%d %b")
    figure.update_layout(height=380, showlegend=False, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(figure, config={"displayModeBar": False})

    if target is None:
        st.caption("No numeric target is set for this test.")


def show_labs(data):
    """Draw the whole Labs page, top to bottom."""
    lab_log = data["lab_log"]
    blood = add_home_readings(data["blood_results"], lab_log, data["profile"])

    show_status_counts(blood)
    show_results_table(blood)
    show_key_markers(blood)
    show_flagged_details(blood)
    show_tests_to_do(blood, lab_log)
    show_trends(blood, lab_log)
