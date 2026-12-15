"""The Overview page: a friendly summary with the plan timeline, progress cards, trends and shortcuts."""

import html
from datetime import date

import plotly.graph_objects as go
import streamlit as st

from data_loader import get_phase_weeks, get_program_status
from gut_page import clean_gut_scores
from meals_page import check_dishes
from page_text import PAGE_TEXT
from status_colors import GROUPS, color_group, soften, tint
from tracking_page import LINE_COLOR, current_streak, get_readings, prepare_daily_log

TEXT = PAGE_TEXT["Overview"]

# The three phases of the plan and their soft colours (yellow, light green, dark green).
PHASE_NAMES = ["Restore", "Rebuild", "Maintain"]
PHASE_COLORS = ["yellow", "EOD", "DAILY"]
DARK_TEXT = "#31333f"  # used on the pale phase colours, which are always light


# --- How each card or tile is coloured ---
# Each rule turns a number into a colour group: green = going well, orange = watch, red = needs attention.

def rate_weight(change):
    """Weight change since the start, in lb (negative means weight lost)."""
    if change is None:
        return "grey"
    if change <= -1:
        return "green"
    return "orange" if change < 1 else "red"


def rate_logging(days_logged, days_elapsed):
    """Share of the days since the start that were logged."""
    if days_elapsed <= 0:
        return "grey"
    share = days_logged / days_elapsed
    return "green" if share >= 0.8 else ("orange" if share >= 0.5 else "red")


def rate_score(average):
    """Average daily score out of 7. The same bands as the Tracking page."""
    if average is None:
        return "grey"
    return "green" if average >= 6 else ("orange" if average >= 4 else "red")


def rate_blood(red_count, flagged_count):
    """Any out-of-range result needs attention; borderline or low-normal ones are worth watching."""
    if red_count > 0:
        return "red"
    return "orange" if flagged_count > 0 else "green"


def rate_streak(days):
    return "green" if days >= 5 else ("orange" if days >= 1 else "red")


def rate_share(good, total):
    """Share of something that is fine, such as OK dishes."""
    if total == 0:
        return "grey"
    share = good / total
    return "green" if share >= 0.8 else ("orange" if share >= 0.5 else "red")


# --- Collecting the numbers ---

def gather(data):
    """Work out every number the page needs, once."""
    status = get_program_status(data["settings"])
    phase_weeks = get_phase_weeks(data["settings"])
    log = prepare_daily_log(data["daily_log"])
    weights = get_readings(data["lab_log"], "body weight")

    # Weight: the first weigh-in is the starting weight.
    start_weight = weights["Value"].iloc[0] if not weights.empty else None
    latest_weight = weights["Value"].iloc[-1] if not weights.empty else None
    weight_change = None if weights.empty else latest_weight - start_weight

    # Daily score: last 7 logged days, and the 7 before that.
    average = log["Score"].tail(7).mean() if len(log) else None
    previous = log["Score"].iloc[-14:-7]
    previous_average = previous.mean() if len(previous) == 7 else None

    # Days since the plan started (day 1 is the start date), capped at the length of the plan.
    days_elapsed = max(0, min((date.today() - status["start_date"]).days + 1, sum(phase_weeks) * 7))

    # Blood results: how many are out of range (red) and how many are flagged in all.
    blood_groups = data["blood_results"]["Status"].apply(color_group)
    red_count = int((blood_groups == "red").sum())
    flagged_count = int(blood_groups.isin(["red", "orange", "yellow"]).sum())

    # Gut score (the Rych Index), food rules and meals for the current phase.
    scores = clean_gut_scores(data["gut_scores"])
    rych = scores[scores["Marker"].str.startswith("Rych Index")].iloc[0]
    phase = status["phase"]
    avoid_count = int((data["food_rules"][f"FINAL P{phase}"] == "NEVER").sum())
    dishes = check_dishes(data["report_meals"], data["dish_ingredients"], data["food_rules"], data["freq_codes"])
    dishes = dishes[dishes["Phase"] == phase]

    return {
        "status": status, "phase": phase, "phase_weeks": phase_weeks, "log": log, "weights": weights,
        "start_weight": start_weight, "latest_weight": latest_weight, "weight_change": weight_change,
        "average": average, "previous_average": previous_average,
        "streak": current_streak(log), "days_logged": len(log), "days_elapsed": days_elapsed,
        "red_count": red_count, "flagged_count": flagged_count,
        "gut_score": float(rych["Score"]), "gut_status": rych["Status"], "gut_group": rych["Group"],
        "avoid_count": avoid_count,
        "ok_dishes": int((dishes["Rule check"] == "OK").sum()), "dish_total": len(dishes),
    }


# --- The friendly message ---

def build_message(n):
    """One light sentence that changes with the data. The wording is in page_text.py."""
    pieces = TEXT["message"]
    name = TEXT["short_name"]
    status = n["status"]
    if status["week"] == 0:
        return pieces["not_started"].format(name=name, date=f"{status['start_date']:%d %b %Y}")

    change = n["weight_change"]
    if change is None:
        sentence = pieces["weight_none"].format(name=name)
    elif change <= -0.5:
        sentence = pieces["weight_down"].format(name=name, amount=f"{abs(change):.1f}")
    elif change >= 0.5:
        sentence = pieces["weight_up"].format(name=name, amount=f"{change:.1f}")
    else:
        sentence = pieces["weight_flat"].format(name=name)
    if n["streak"] >= 2:
        sentence += pieces["streak"].format(days=n["streak"])

    average = n["average"]
    if average is None or average >= 6:
        cheer = pieces["cheer_good"]
    elif average >= 4:
        cheer = pieces["cheer_ok"]
    else:
        cheer = pieces["cheer_low"]
    return f"{sentence}. {cheer}"


# --- The plan timeline ---

def show_timeline(n):
    status, phase_weeks = n["status"], n["phase_weeks"]
    total = sum(phase_weeks)
    week = status["week"]

    figure = go.Figure()
    first_week = 1
    for number, (weeks, name, color) in enumerate(zip(phase_weeks, PHASE_NAMES, PHASE_COLORS), start=1):
        last_week = first_week + weeks - 1
        figure.add_trace(
            go.Bar(
                x=[weeks], y=[""], base=first_week - 1, orientation="h",
                marker=dict(color=soften(color, 0.6), line=dict(color="white", width=3)),
                text=f"<b>Phase {number}: {name}</b><br>weeks {first_week}-{last_week}",
                textposition="inside", insidetextanchor="middle", textfont=dict(color=DARK_TEXT),
                hovertemplate=f"Phase {number}: {name}<br>weeks {first_week}-{last_week}<extra></extra>",
            )
        )
        first_week = last_week + 1

    if week >= 1:
        position = min(week, total) - 0.5  # the middle of the current week
        figure.add_trace(
            go.Scatter(
                x=[position], y=[""], mode="markers", hoverinfo="skip",
                marker=dict(symbol="diamond", size=20, color=DARK_TEXT, line=dict(color="white", width=2)),
            )
        )
        label = f"Week {week} of {total}" if week <= total else "Plan complete"
        figure.add_annotation(
            x=position, xref="x", y=1, yref="paper", yshift=16, text=f"<b>{label}</b>", showarrow=False, font=dict(size=16),
            xanchor="right" if position > total - 1.5 else "center",  # keep the label inside the chart
        )

    figure.update_layout(
        barmode="overlay", height=150, showlegend=False, margin=dict(l=10, r=10, t=35, b=10),
        xaxis=dict(range=[0, total], tickvals=[i + 0.5 for i in range(total)], ticktext=[str(i + 1) for i in range(total)],
                   title="Week", showgrid=False, zeroline=False),
        yaxis=dict(visible=False),
    )
    st.plotly_chart(figure, config={"displayModeBar": False})
    if week == 0:
        st.caption(f"The plan starts on {status['start_date']:%d %b %Y}.")
    else:
        st.caption(TEXT["timeline_caption"])


# --- The four progress cards ---

def card_html(icon, label, value, detail, group, tooltip):
    """A soft coloured card, as HTML. `group` picks the colour ("green", "orange", "red" or "grey")."""
    color = GROUPS[group]["hex"]
    return (
        f'<div title="{html.escape(tooltip, quote=True)}" style="border:1.5px solid {color}; '
        f'background:{tint(group, 0.12)}; border-radius:12px; padding:14px 16px; min-height:125px">'
        f'<div style="font-size:0.85em; opacity:0.8">{icon} {html.escape(label)}</div>'
        f'<div style="font-size:2em; font-weight:600; line-height:1.25">{html.escape(value)}</div>'
        f'<div style="font-size:0.85em; opacity:0.85">{html.escape(detail)}</div></div>'
    )


def show_cards(n):
    if n["weight_change"] is None:
        weight = ("–", "No weigh-ins yet")
    else:
        weight = (f"{n['latest_weight']:g} lb", f"{n['weight_change']:+.1f} lb since the start ({n['start_weight']:g} lb)")

    if n["average"] is None:
        score = ("–", "No days logged yet")
    elif n["previous_average"] is None:
        score = (f"{n['average']:.1f} / 7", "Last 7 logged days")
    else:
        score = (f"{n['average']:.1f} / 7", f"{n['average'] - n['previous_average']:+.1f} vs the 7 days before")

    cards = [
        ("⚖️", "Latest weight", *weight, rate_weight(n["weight_change"]),
         "Green: down 1 lb or more. Orange: about the same. Red: up 1 lb or more."),
        ("📅", "Days logged", str(n["days_logged"]), f"of {n['days_elapsed']} days since the start",
         rate_logging(n["days_logged"], n["days_elapsed"]),
         "Green: 80% or more of the days logged. Orange: 50% or more. Red: less."),
        ("⭐", "Average daily score", *score, rate_score(n["average"]),
         "Last 7 logged days. Green: 6 or more. Orange: 4 or more. Red: below 4."),
        ("🩸", "Flagged blood results", str(n["flagged_count"]),
         f"{n['red_count']} out of range, {n['flagged_count'] - n['red_count']} to watch",
         rate_blood(n["red_count"], n["flagged_count"]),
         "Red: any result out of range. Orange: only borderline or low-normal results. Green: none flagged."),
    ]
    for column, card in zip(st.columns(4), cards):
        column.markdown(card_html(*card), unsafe_allow_html=True)
    st.caption(TEXT["card_legend"])


# --- Sparklines ---

def sparkline(x, y, y_range, unit):
    """A small line with no axes. The first and last values are written on it."""
    labels = [""] * len(y)
    labels[0], labels[-1] = f"{y.iloc[0]:g}", f"{y.iloc[-1]:g}"
    figure = go.Figure(
        go.Scatter(
            x=x, y=y, mode="lines+markers+text", text=labels, textposition="top center", cliponaxis=False,
            line=dict(color=LINE_COLOR, width=2), marker=dict(size=6),
            hovertemplate="%{x|%d %b}: %{y:g} " + unit + "<extra></extra>",
        )
    )
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False, range=y_range)
    figure.update_layout(height=130, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
    return figure


def show_sparklines(n):
    score_column, weight_column = st.columns(2)

    last_14 = n["log"].tail(14)
    with score_column:
        st.markdown("**Daily score, last 14 days**")
        if last_14.empty:
            st.caption("No days logged yet.")
        else:
            st.plotly_chart(sparkline(last_14["Date"], last_14["Score"], [0, 8.5], "score"),
                            config={"displayModeBar": False})

    weights = n["weights"]
    with weight_column:
        st.markdown("**Weight, all weigh-ins**")
        if weights.empty:
            st.caption("No weigh-ins yet.")
        else:
            low, high = weights["Value"].min(), weights["Value"].max()
            pad = (high - low) * 0.3 or 1
            st.plotly_chart(sparkline(weights["Date"], weights["Value"], [low - pad * 0.3, high + pad], "lb"),
                            config={"displayModeBar": False})


# --- "At a glance" tiles ---

def open_page(page_name):
    """Switch the sidebar to another page. Runs when a tile's button is clicked."""
    st.session_state["page"] = page_name


def tile_html(icon, page_name, headline, detail, group):
    color = GROUPS[group]["hex"]
    return (
        f'<div style="border:1.5px solid {color}; background:{tint(group, 0.14)}; border-radius:12px; '
        f'padding:12px 14px; min-height:125px">'
        f'<div style="font-size:0.85em; opacity:0.8">{icon} {html.escape(page_name)}</div>'
        f'<div style="font-size:1.3em; font-weight:600; line-height:1.25; margin:4px 0">{html.escape(headline)}</div>'
        f'<div style="font-size:0.82em; opacity:0.85">{html.escape(detail)}</div></div>'
    )


def show_tiles(n):
    phase = n["phase"]
    tiles = [
        ("🧪", "Labs", f"{n['red_count']} out of range", f"and {n['flagged_count'] - n['red_count']} more to watch",
         rate_blood(n["red_count"], n["flagged_count"])),
        ("🦠", "Gut", f"{n['gut_score']:g} / 100", f"Gut health score: {n['gut_status']}", n["gut_group"]),
        # Foods to avoid is information, not a score, so this tile is always orange ("keep in mind").
        ("🥗", "Food Rules", f"{n['avoid_count']} foods to avoid", f"in Phase {phase}", "orange"),
        ("🍽️", "Meals", f"{n['ok_dishes']} OK dishes", f"out of {n['dish_total']} in Phase {phase}",
         rate_share(n["ok_dishes"], n["dish_total"])),
        ("📈", "Tracking", f"{n['streak']}-day streak", "of days scoring 6 or more", rate_streak(n["streak"])),
    ]
    for column, (icon, page_name, headline, detail, group) in zip(st.columns(5), tiles):
        column.markdown(tile_html(icon, page_name, headline, detail, group), unsafe_allow_html=True)
        column.button(f"Open {page_name}", key=f"open_{page_name}", on_click=open_page, args=(page_name,), width="stretch")


def show_overview(data):
    """Draw the Overview page: message, timeline, cards, sparklines and tiles."""
    n = gather(data)
    st.markdown(f"#### {build_message(n)}")

    st.subheader("Program timeline")
    show_timeline(n)

    st.subheader("How it's going")
    show_cards(n)
    show_sparklines(n)

    st.subheader("At a glance")
    show_tiles(n)
