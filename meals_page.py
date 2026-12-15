"""The Meals page: the report's dishes, checked live against the food rules."""

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_loader import get_code_caps, get_program_status
from helpers import style_rows, to_text
from status_colors import FOOD_CODES, GROUPS, hex_of, tint

INGREDIENT_COLUMN = "Food (exact Food_Rules name)"

# The three possible rule-check results and the colour group of each.
RESULT_GROUPS = {"Conflict": "red", "Weekly-cap item": "orange", "OK": "green"}

# The order the slots appear in the filter and the chart.
SLOT_ORDER = ["Meal 1", "Meal 1 or Meal 2", "Meal 2", "Snack", "Snack (fruit)"]
PROTEIN_LEVELS = ["High", "Medium", "Low"]
# One blue, light to dark. It is not a status colour, so it does not look like "good" or "bad".
PROTEIN_COLORS = {"Low": "#a9c7f0", "Medium": "#5b9be0", "High": "#1f5fb4"}


# --- The rule check ---

def check_dishes(meals, ingredients, food_rules, freq_codes):
    """Check every dish against the food rules and return a copy of `meals` with extra columns.

    Each ingredient is looked up with the FINAL code for the dish's own phase.
    Result: "Conflict" if any ingredient is NEVER, "Weekly-cap item" if any is WEEKLY, else "OK".

    Added columns:
        Rule check    the result
        Causes        the ingredients that caused it (NEVER ones for a conflict, WEEKLY ones otherwise)
        Reason        a sentence explaining the result
        Codes         {ingredient: code} for every ingredient of the dish
    """
    # {phase: {food name: final code}}, so each lookup below is quick.
    codes_by_phase = {
        phase: dict(zip(food_rules["Food"], food_rules[f"FINAL P{phase}"])) for phase in (1, 2, 3)
    }
    weekly_cap = get_code_caps(freq_codes)["WEEKLY"]
    ingredients_by_dish = ingredients.groupby("Dish_ID")[INGREDIENT_COLUMN].apply(list)

    results, causes, reasons, all_codes = [], [], [], []
    for _, dish in meals.iterrows():
        phase = int(dish["Phase"])
        names = ingredients_by_dish.get(dish["Dish_ID"], [])
        # A food missing from food_rules.csv gets None (no code) instead of crashing.
        codes = {name: codes_by_phase[phase].get(name) for name in names}
        never = [name for name, code in codes.items() if code == "NEVER"]
        weekly = [name for name, code in codes.items() if code == "WEEKLY"]

        if never:
            result = "Conflict"
            cause = never
            reason = f"{', '.join(never)} {'is' if len(never) == 1 else 'are'} NEVER allowed in Phase {phase}."
            if weekly:
                reason += f" Also weekly-cap: {', '.join(weekly)}."
        elif weekly:
            result = "Weekly-cap item"
            cause = weekly
            reason = f"{', '.join(weekly)} {'is' if len(weekly) == 1 else 'are'} limited to {weekly_cap} a week in Phase {phase}."
        else:
            result = "OK"
            cause = []
            reason = f"Every ingredient is allowed in Phase {phase}."

        results.append(result)
        causes.append(cause)
        reasons.append(reason)
        all_codes.append(codes)

    checked = meals.copy()
    checked["Rule check"] = results
    checked["Causes"] = causes
    checked["Reason"] = reasons
    checked["Codes"] = all_codes
    checked["Protein level"] = checked["Protein (est.)"].str.split().str[0]  # "High (~25 g+)" -> "High"
    return checked


# --- Sections of the page ---

def choose_filters(checked, current_phase):
    """The four filters. Returns the dishes that pass them, and the chosen phase."""
    filter1, filter2, filter3, filter4 = st.columns(4)
    phase_choice = filter1.selectbox("Phase", ["Phase 1", "Phase 2", "Phase 3"], index=current_phase - 1)
    phase = int(phase_choice[-1])
    slots = filter2.multiselect("Your slot", SLOT_ORDER, placeholder="All slots")
    levels = filter3.multiselect("Protein level", PROTEIN_LEVELS, placeholder="All levels")
    results = filter4.multiselect("Rule check", list(RESULT_GROUPS), placeholder="All results")

    in_phase = checked[checked["Phase"] == phase]
    rows = in_phase
    if slots:
        rows = rows[rows["Your slot"].isin(slots)]
    if levels:
        rows = rows[rows["Protein level"].isin(levels)]
    if results:
        rows = rows[rows["Rule check"].isin(results)]
    return rows, in_phase, phase


def show_cards(rows):
    """Dishes shown, and how many are OK, weekly-cap and conflict."""
    counts = rows["Rule check"].value_counts()
    card1, card2, card3, card4 = st.columns(4)
    card1.metric("Dishes shown", len(rows), border=True)
    for column, result in zip([card2, card3, card4], RESULT_GROUPS):
        column.metric(f"{GROUPS[RESULT_GROUPS[result]]['dot']} {result}", int(counts.get(result, 0)), border=True)


def show_table(rows):
    if rows.empty:
        st.info("No dishes match these filters.")
        return

    # "Conflict (Ash gourd)" : the result, then the ingredients that caused it.
    rule_check = [
        f"{GROUPS[RESULT_GROUPS[r]]['dot']} {r}" + (f" ({', '.join(c)})" if c else "")
        for r, c in zip(rows["Rule check"], rows["Causes"])
    ]
    table = pd.DataFrame(
        {
            "Your slot": rows["Your slot"],
            "Dish": rows["Dish"],
            "Protein (est.)": rows["Protein (est.)"],
            "Rule check": rule_check,
            "Your adaptation": rows["Your adaptation (protein / portion)"].apply(to_text),
            "Notes": rows["Notes"].apply(to_text),
        }
    )
    st.dataframe(
        style_rows(table, [RESULT_GROUPS[r] for r in rows["Rule check"]]),
        hide_index=True,
        width="stretch",
        column_config={
            "Dish": st.column_config.TextColumn(width="medium"),
            "Rule check": st.column_config.TextColumn(width="medium"),
            "Your adaptation": st.column_config.TextColumn(width="large"),
        },
    )


def chip(food, code):
    """A small coloured label for one ingredient and its food code, as HTML."""
    color = hex_of(code) if code in FOOD_CODES else GROUPS["grey"]["hex"]
    background = tint(code, 0.25) if code in FOOD_CODES else tint("grey", 0.25)
    label = f"{html.escape(food)} · {code if code else 'not in food rules'}"
    return (
        f'<span style="display:inline-block; margin:3px 6px 3px 0; padding:3px 12px; border-radius:14px; '
        f'border:1.5px solid {color}; background:{background}; font-size:0.9em">{label}</span>'
    )


def show_dish_details(rows):
    st.subheader("Dish details")
    if rows.empty:
        st.info("Nothing to show: no dishes match the filters above.")
        return

    labels = {row["Dish_ID"]: f"{row['Your slot']}: {row['Dish']}" for _, row in rows.iterrows()}
    dish_id = st.selectbox("Pick a dish", list(labels), format_func=lambda i: labels[i])
    dish = rows[rows["Dish_ID"] == dish_id].iloc[0]

    st.markdown(f"**{dish['Dish']}**")
    st.caption(f"{dish['Your slot']} · {dish['Protein (est.)']} · {dish['Dish_ID']}")

    st.markdown("**Ingredients**")
    st.markdown("".join(chip(food, code) for food, code in dish["Codes"].items()), unsafe_allow_html=True)

    group = RESULT_GROUPS[dish["Rule check"]]
    message = f"**{dish['Rule check']}.** {dish['Reason']}"
    {"red": st.error, "orange": st.warning, "green": st.success}[group](message)

    st.markdown(f"**Suggested adaptation:** {to_text(dish['Your adaptation (protein / portion)'])}")
    if to_text(dish["Notes"]) != "–":
        st.markdown(f"**Notes:** {dish['Notes']}")


def show_protein_chart(in_phase, phase):
    """Stacked bars: how many High / Medium / Low protein dishes there are in each slot."""
    st.subheader("Protein level by slot")
    counts = in_phase.groupby(["Your slot", "Protein level"]).size().unstack(fill_value=0)
    counts = counts.reindex(index=[s for s in SLOT_ORDER if s in counts.index], columns=PROTEIN_LEVELS, fill_value=0)

    figure = go.Figure()
    for level in PROTEIN_LEVELS:
        figure.add_trace(
            go.Bar(
                x=counts.index,
                y=counts[level],
                name=level,
                marker=dict(color=PROTEIN_COLORS[level], line=dict(color="white", width=2)),  # white gap between segments
                text=[str(n) if n else "" for n in counts[level]],  # no "0" labels on empty segments
                textposition="inside",
                hovertemplate="%{x}<br>" + level + " protein: %{y} dishes<extra></extra>",
            )
        )
    figure.update_layout(
        barmode="stack",
        height=380,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=1.1, x=0, traceorder="normal"),
        yaxis_title="Number of dishes",
    )
    st.plotly_chart(figure, config={"displayModeBar": False})

    # The point of the chart, in numbers.
    total = len(in_phase)
    needs_boost = int((in_phase["Protein level"] != "High").sum())
    st.caption(
        f"In Phase {phase}, {needs_boost} of {total} dishes ({needs_boost / total:.0%}) are Low or Medium protein "
        "and need a protein boost. This chart always shows every dish in the chosen phase."
    )


def show_meals(data):
    """Draw the whole Meals page, top to bottom."""
    checked = check_dishes(data["report_meals"], data["dish_ingredients"], data["food_rules"], data["freq_codes"])
    current_phase = get_program_status(data["settings"])["phase"]

    rows, in_phase, phase = choose_filters(checked, current_phase)
    show_cards(rows)
    show_table(rows)
    show_dish_details(rows)
    show_protein_chart(in_phase, phase)
