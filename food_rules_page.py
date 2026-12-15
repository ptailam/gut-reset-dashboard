"""The Food Rules page: what Gautam may eat, and how often, in each phase."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_loader import get_code_caps, get_program_status
from helpers import style_rows, to_text
from status_colors import FOOD_CODES, hex_of

# The column that holds what the gut report said, for each phase.
REPORT_COLUMNS = {1: "Report P1 (wk 1-2)", 2: "Report P2 (wk 3-10)", 3: "Report P3 (wk 11+)"}


# --- Preparing the data ---

def prepare_foods(food_rules, freq_codes, phase):
    """Build a table with just the columns this page needs, for one phase."""
    caps = get_code_caps(freq_codes)
    code = food_rules[f"FINAL P{phase}"]
    return pd.DataFrame(
        {
            "Food": food_rules["Food"],
            "Category": food_rules["Category"],
            "Code": code,
            "Max per week": [("No cap" if caps[c] is None else str(caps[c])) for c in code],
            "Report said": food_rules[REPORT_COLUMNS[phase]],
            "Override reason": food_rules["Override reason"],
            "Personal note": food_rules["Personal note"],
            # A food can have several flags, written like "HIGH_PURINE; TMAO".
            "Flags": food_rules["Flags"].fillna("").apply(split_flags),
        }
    )


def split_flags(text):
    """Turn "HIGH_PURINE; TMAO" into ["HIGH_PURINE", "TMAO"]."""
    return [flag.strip() for flag in text.split(";") if flag.strip()]


def find_synonym_matches(query, synonyms):
    """Return {food name: everyday word} for foods whose everyday names contain the query.

    synonyms.csv looks like: "dal / daal / toor dal", "Lentils". Typing "dal" matches Lentils.
    """
    query = query.strip().lower()
    matches = {}
    # Columns are used by position because the first column's name is long.
    for phrases, food in zip(synonyms.iloc[:, 0], synonyms.iloc[:, 1]):
        for phrase in phrases.split("/"):
            phrase = phrase.strip()
            if query in phrase.lower():
                matches.setdefault(food, phrase)
    return matches


# --- Sections of the page ---

def choose_phase(data):
    """The Phase 1 / 2 / 3 selector, set to the current phase to begin with."""
    current = get_program_status(data["settings"])["phase"]
    choice = st.radio("Phase", ["Phase 1", "Phase 2", "Phase 3"], index=current - 1, horizontal=True)
    phase = int(choice[-1])
    st.caption(f"Current phase: {current}. Everything below uses the final codes for Phase {phase}.")
    return phase


def show_code_cards(foods, freq_codes):
    """One card per code: how many foods have it, what it means and its weekly cap."""
    caps = get_code_caps(freq_codes)
    meanings = dict(zip(freq_codes["Code"], freq_codes["Meaning"]))
    counts = foods["Code"].value_counts()

    for column, code in zip(st.columns(len(FOOD_CODES)), FOOD_CODES):
        with column.container(border=True, height=235):  # fixed height so all six cards match
            st.markdown(f'<span style="color:{hex_of(code)}; font-size:1.4em">●</span> **{code}**', unsafe_allow_html=True)
            st.metric("Foods", int(counts.get(code, 0)), label_visibility="collapsed")
            cap_text = "" if caps[code] is None else f" Max {caps[code]} a week."
            st.caption(f"{meanings[code]}.{cap_text}")


def show_daily_and_avoid(foods, phase):
    """Two lists side by side: foods to eat every day, and foods to avoid."""
    daily_column, avoid_column = st.columns(2)
    for column, code, title in [(daily_column, "DAILY", "Eat daily"), (avoid_column, "NEVER", "Avoid")]:
        rows = foods[foods["Code"] == code].sort_values("Food")
        with column:
            st.markdown(f"**{title}** ({len(rows)})")
            with st.container(border=True, height=300):
                if rows.empty:
                    st.write(f"No {code} foods in Phase {phase}.")
                for _, row in rows.iterrows():
                    st.markdown(f"- {row['Food']} *({row['Category']})*")


def show_filters(foods, synonyms):
    """The filter widgets. Returns the foods that pass every filter."""
    all_flags = sorted({flag for flags in foods["Flags"] for flag in flags})

    filter1, filter2, filter3 = st.columns(3)
    categories = filter1.multiselect("Category", sorted(foods["Category"].unique()), placeholder="All categories")
    codes = filter2.multiselect("Code", list(FOOD_CODES), placeholder="All codes")
    flags = filter3.multiselect("Flags", all_flags, placeholder="Any flags", help="Shows foods with any of the chosen flags")

    search_column, toggle_column = st.columns([3, 1], vertical_alignment="bottom")
    search = search_column.text_input("Search", placeholder="Food name or everyday word, e.g. dal, curd")
    changed_only = toggle_column.toggle("Changed from the report", help="Only foods with an override reason")

    rows = foods
    if categories:
        rows = rows[rows["Category"].isin(categories)]
    if codes:
        rows = rows[rows["Code"].isin(codes)]
    if flags:
        rows = rows[rows["Flags"].apply(lambda food_flags: any(flag in food_flags for flag in flags))]
    if changed_only:
        rows = rows[rows["Override reason"].notna()]

    if search.strip():
        query = search.strip().lower()
        by_synonym = find_synonym_matches(query, synonyms)
        in_name = rows["Food"].str.lower().str.contains(query, regex=False)
        in_synonyms = rows["Food"].isin(by_synonym)
        # Tell the user when a food was found through an everyday word.
        found_by_word = [f"{food} (\"{by_synonym[food]}\")" for food in rows[in_synonyms & ~in_name]["Food"]]
        rows = rows[in_name | in_synonyms]
        if found_by_word:
            st.caption("Also found by everyday name: " + ", ".join(found_by_word))

    return rows, changed_only


def show_table(rows, changed_only, phase):
    if rows.empty:
        st.info("No foods match these filters.")
        return

    table = pd.DataFrame(
        {
            "Food": rows["Food"],
            "Category": rows["Category"],
            "Code": rows["Code"],
            "Max per week": rows["Max per week"],
            f"Report said (P{phase})": rows["Report said"],
            "Override reason": rows["Override reason"].apply(to_text),
            "Personal note": rows["Personal note"].apply(to_text),
            "Flags": [", ".join(flags) if flags else "–" for flags in rows["Flags"]],
        }
    )
    if changed_only:
        # Show the change at a glance: the report's wording, then the final code.
        table.insert(1, "Change", [f"{report} → {code}" for report, code in zip(rows["Report said"], rows["Code"])])

    st.dataframe(
        style_rows(table, list(rows["Code"])),
        hide_index=True,
        width="stretch",
        column_config={
            "Override reason": st.column_config.TextColumn(width="large"),
            "Personal note": st.column_config.TextColumn(width="medium"),
        },
    )
    st.caption(f"Showing {len(rows)} foods.")


def show_category_chart(foods):
    """Stacked bars: how many foods of each code there are in each category."""
    st.subheader("Foods per category")
    counts = foods.groupby(["Category", "Code"]).size().unstack(fill_value=0)
    counts = counts.reindex(columns=list(FOOD_CODES), fill_value=0)
    counts = counts.loc[counts.sum(axis=1).sort_values().index]  # biggest category ends up at the top

    # Stack from the most allowed (daily) to the least (never).
    figure = go.Figure()
    for code in ["DAILY", "EOD", "E3D", "WEEKLY", "NEVER", "FREE"]:
        figure.add_trace(
            go.Bar(
                y=counts.index,
                x=counts[code],
                name=code,
                orientation="h",
                marker=dict(color=hex_of(code), line=dict(color="white", width=2)),  # white gap between segments
                hovertemplate="%{y}<br>" + code + ": %{x} foods<extra></extra>",
            )
        )
    figure.update_layout(
        barmode="stack",
        height=40 * len(counts) + 120,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=1.08, x=0, traceorder="normal"),  # keep legend in stacking order
        xaxis_title="Number of foods",
    )
    st.plotly_chart(figure, config={"displayModeBar": False})


def show_food_rules(data):
    """Draw the whole Food Rules page, top to bottom."""
    phase = choose_phase(data)
    foods = prepare_foods(data["food_rules"], data["freq_codes"], phase)

    show_code_cards(foods, data["freq_codes"])
    show_daily_and_avoid(foods, phase)

    st.subheader("All foods")
    rows, changed_only = show_filters(foods, data["synonyms"])
    show_table(rows, changed_only, phase)

    show_category_chart(foods)
