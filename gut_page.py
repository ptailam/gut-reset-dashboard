"""The Gut page: gut microbiome scores, health risks and microbes."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from charts import strip_chart
from helpers import range_text, style_rows, to_number, to_text
from status_colors import GROUPS, gut_score_group, microbe_group, tint

DISEASE_CATEGORY = "Disease pattern similarity (%)"

# A note for categories where the band does not mean "healthy range".
CATEGORY_NOTES = {
    "Health indicator": "The shaded band is the moderate-risk range, not a healthy range. A dot left of it means low risk.",
    "Intolerance management": "The band starts at the optimal threshold. Further right is better.",
    "Endurance": "The band starts at the optimal threshold. Further right is better.",
}


def clean_gut_scores(scores):
    """Fix rows where the status is blank.

    In gut_scores.csv the Rych Index row has an empty Status, and its text sits one column to
    the left ("Non-ideal" is in Meaning). This moves it back, in a copy of the data.
    """
    scores = scores.copy()
    shifted = scores["Status"].isna() & scores["Meaning"].notna()
    scores.loc[shifted, ["Status", "Meaning", "Action"]] = scores.loc[shifted, ["Meaning", "Action", "Status"]].values
    scores["Group"] = [gut_score_group(s, c) for s, c in zip(scores["Status"], scores["Category"])]
    return scores


# --- Sections of the page ---

def show_top_cards(scores, microbes):
    """Four cards: gut score, diversity, scores needing attention, pathogens to watch."""
    rych = scores[scores["Marker"].str.startswith("Rych Index")].iloc[0]
    shannon = scores[scores["Marker"] == "Shannon diversity"].iloc[0]
    attention = scores["Group"].isin(["orange", "red"]).sum()
    pathogens = microbes[microbes["Group"].str.startswith("Pathogen") & (microbes["Color"] == "red")]

    card1, card2, card3, card4 = st.columns(4)
    card1.metric(f"{GROUPS[rych['Group']]['dot']} Gut health score", f"{to_number(rych['Score']):g} / 100", border=True)
    card1.caption(f"Rych Index: {rych['Status']}")
    card2.metric(f"{GROUPS[shannon['Group']]['dot']} Shannon diversity", f"{to_number(shannon['Score']):g}", border=True)
    card2.caption(f"Healthy range {range_text(shannon['Ref_Low'], shannon['Ref_High'])}")
    card3.metric("🟠 Scores needing attention", int(attention), border=True)
    card3.caption(f"Orange or red, out of {len(scores)} scores")
    card4.metric("🔴 Pathogens to watch", len(pathogens), border=True)
    card4.caption("Red in the microbe table below")


def show_scores_by_category(scores):
    st.subheader("Scores by category")
    categories = [c for c in scores["Category"].unique() if c != DISEASE_CATEGORY]
    category = st.selectbox("Category", categories)
    rows = scores[scores["Category"] == category]

    items = []
    not_charted = []
    for _, row in rows.iterrows():
        value = to_number(row["Score"])
        if value is None:
            not_charted.append(f"{row['Marker']}: {row['Score']} ({row['Status']})")
            continue  # text results cannot be drawn as a dot
        low, high = to_number(row["Ref_Low"]), to_number(row["Ref_High"])
        # Health indicator bands are the moderate-risk range, so they are tinted orange.
        band_group = "orange" if category == "Health indicator" else "green"
        band_text = range_text(row["Ref_Low"], row["Ref_High"])
        # The Rych Index has no band. It is a score out of 100, so draw it on a 0-100 axis.
        is_out_of_100 = row["Marker"].startswith("Rych Index")
        items.append(
            {
                "title": f"<b>{row['Marker']}</b>: {value:g}  {GROUPS[row['Group']]['dot']} {row['Status']}"
                         + (f"  |  band {band_text}" if band_text != "–" else "  |  out of 100"),
                "value": value,
                "low": low,
                "high": high,
                "target": None,
                "dot_color": GROUPS[row["Group"]]["hex"],
                "band_color": tint(band_group, 0.35),
                "axis": (0, 100) if is_out_of_100 else None,
                "hover": f"{row['Marker']}: {value:g}<br>{row['Status']}",
            }
        )

    st.caption(CATEGORY_NOTES.get(category, "Dot = your score (in its status colour). Green band = healthy range."))
    if items:
        strip_chart(items)
    for text in not_charted:
        st.markdown(f"**Not charted (text result):** {text}")


def show_health_risks(scores):
    st.subheader("Health risks")
    st.markdown("**Disease pattern similarity (%)**")
    st.caption("How much the gut microbiome resembles the pattern seen in each disease. This is not a diagnosis.")

    disease = scores[scores["Category"] == DISEASE_CATEGORY].copy()
    disease["Number"] = disease["Score"].apply(to_number)
    disease = disease.dropna(subset=["Number"]).sort_values("Number", ascending=False)

    figure = go.Figure(
        go.Bar(
            x=disease["Number"],
            y=disease["Marker"],
            orientation="h",
            marker_color=[GROUPS[g]["hex"] for g in disease["Group"]],
            text=[f"{n:.1f}%" for n in disease["Number"]],
            textposition="outside",
            cliponaxis=False,
            customdata=disease["Status"],
            hovertemplate="%{y}: %{x:.1f}%<br>%{customdata}<extra></extra>",
        )
    )
    figure.update_yaxes(autorange="reversed")  # highest at the top
    figure.update_xaxes(title="Similarity (%)", range=[0, disease["Number"].max() * 1.15])
    figure.update_layout(height=40 * len(disease) + 80, margin=dict(l=10, r=10, t=10, b=10), bargap=0.4)
    st.plotly_chart(figure, config={"displayModeBar": False})
    st.caption("🔴 Top flag   ⚪ Lower or low")

    st.markdown("**Health indicators**")
    indicators = scores[scores["Category"] == "Health indicator"]
    table = pd.DataFrame(
        {
            "Indicator": indicators["Marker"],
            "Score": indicators["Score"].apply(to_text),
            "Moderate-risk band": [range_text(a, b) for a, b in zip(indicators["Ref_Low"], indicators["Ref_High"])],
            "Status": [f"{GROUPS[g]['dot']} {s}" for g, s in zip(indicators["Group"], indicators["Status"])],
            # Most rows just repeat "Range shown = moderate-risk band", so hide that.
            "Meaning": [to_text(m) if not str(m).startswith("Range shown") else "–" for m in indicators["Meaning"]],
        }
    )
    st.dataframe(style_rows(table, list(indicators["Group"])), hide_index=True, width="stretch")


def show_food_actions(scores):
    st.subheader("What this means for food")
    flagged = scores[scores["Group"].isin(["orange", "red"])].dropna(subset=["Action"])

    # Collect each distinct Action once, with the markers it came from.
    actions = {}
    for _, row in flagged.iterrows():
        key = row["Action"].strip().lower()  # so "No red meat" and "no red meat" count as the same
        entry = actions.setdefault(key, {"text": row["Action"].strip(), "markers": []})
        entry["markers"].append(row["Marker"])

    for entry in actions.values():
        st.markdown(f"- {entry['text']} *({', '.join(entry['markers'])})*")


def show_microbes(microbes):
    st.subheader("Microbes")
    groups = st.multiselect("Group", list(microbes["Group"].unique()), placeholder="All groups")
    rows = microbes[microbes["Group"].isin(groups)] if groups else microbes

    table = pd.DataFrame(
        {
            "Group": rows["Group"],
            "Species": rows["Species"],
            "Abundance %": rows["Abundance_pct"],
            "Healthy range": [range_text(a, b) for a, b in zip(rows["Healthy_Low"], rows["Healthy_High"])],
            "Status": [f"{GROUPS[g]['dot']} {s}" for g, s in zip(rows["Color"], rows["Status"])],
            "Note": rows["Note"].apply(to_text),
        }
    )
    st.dataframe(
        style_rows(table, list(rows["Color"])),
        hide_index=True,
        width="stretch",
        column_config={
            "Abundance %": st.column_config.NumberColumn(format="%.3f"),
            "Species": st.column_config.TextColumn(width="medium"),
            "Note": st.column_config.TextColumn(width="large"),
        },
    )
    st.caption(f"Showing {len(rows)} of {len(microbes)} microbes. Probiotic strains have no abundance value.")

    # Pathogens to watch: anything red.
    with st.container(border=True):
        st.markdown("**🔴 Pathogens to watch**")
        watch = microbes[microbes["Color"] == "red"]
        if watch.empty:
            st.write("None. Every pathogen is in its safe range.")
        for _, row in watch.iterrows():
            st.markdown(f"**{row['Species']}** ({row['Status']}): {to_text(row['Note'])}")

    # Probiotic summary. "High optimal" is shown too, so the four counts add up to every strain.
    st.markdown("**Probiotic strains**")
    status = microbes[microbes["Group"] == "Probiotic"]["Status"]
    counts = {
        "🟠 Absent": status.str.startswith("Absent").sum(),
        "🟡 Low optimal": status.str.startswith("Low optimal").sum(),
        "🟢 Optimal": status.str.startswith("Optimal").sum(),
        "🟢 High optimal": (status == "High optimal").sum(),
    }
    for column, (label, count) in zip(st.columns(len(counts)), counts.items()):
        column.metric(label, int(count), border=True)
    st.caption(f"{len(status)} strains in total.")


def show_gut(data):
    """Draw the whole Gut page, top to bottom."""
    scores = clean_gut_scores(data["gut_scores"])
    microbes = data["gut_microbes"].copy()
    microbes["Color"] = microbes["Status"].apply(microbe_group)

    show_top_cards(scores, microbes)
    show_scores_by_category(scores)
    show_health_risks(scores)
    show_food_actions(scores)
    show_microbes(microbes)
