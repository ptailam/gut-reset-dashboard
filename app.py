"""Gut Reset Dashboard: the page the user sees."""

import streamlit as st

from data_loader import get_profile_value, get_program_status, load_data
from food_rules_page import show_food_rules
from gut_page import show_gut
from labs_page import show_labs
from meals_page import show_meals
from overview_page import show_overview
from page_text import FOOTER, PAGE_TEXT
from tracking_page import show_tracking

PAGES = ["Overview", "Labs", "Gut", "Food Rules", "Meals", "Tracking"]


def show_header(data):
    """Show who the plan is for and where they are in it."""
    profile = data["profile"]
    status = get_program_status(data["settings"])

    name = get_profile_value(profile, "Name")
    age = get_profile_value(profile, "Age / Sex").split("/")[0].strip()  # "51 / Male" -> "51"
    protein = get_profile_value(profile, "Daily protein target (g)")
    start_date = status["start_date"].strftime("%d %b %Y")

    if status["week"] == 0:
        week_text = "Not started yet"
    else:
        week_text = f"Week {status['week']}"

    st.title("Gut Reset Dashboard")
    st.subheader(f"{name}, age {age}")
    st.markdown(
        f"**Plan start:** {start_date} &nbsp;|&nbsp; "
        f"**Now:** Phase {status['phase']}, {week_text} &nbsp;|&nbsp; "
        f"**Daily protein target:** {protein} g"
    )


def show_about():
    """The "About this app" section at the top of the Overview page."""
    text = PAGE_TEXT["Overview"]
    st.warning(text["fictional"])  # always visible, outside the expander

    with st.expander("About this app", expanded=True):  # open by default
        st.write(text["name_note"])
        st.markdown("**The problem**")
        st.write(text["problem"])
        st.markdown("**What the app does**")
        st.write(text["solution"])

        st.markdown("**How the data flows**")
        st.markdown(" → ".join(f"**{step}**" for step, _ in text["data_flow"]))
        for step, explanation in text["data_flow"]:
            st.markdown(f"- **{step}:** {explanation}")

        st.markdown("**What is on each page**")
        for page_name, description in text["page_guide"].items():
            st.markdown(f"- **{page_name}:** {description}")


def show_page_intro(page_name):
    """A short info box at the top of a page: what it shows, how to read it, why it matters."""
    text = PAGE_TEXT[page_name]
    st.info(
        f"**What this page shows:** {text['what']}\n\n"
        f"**How to read it:** {text['how']}\n\n"
        f"**Why it matters for Gautam's plan:** {text['why']}"
    )


def show_footer():
    """A small note at the bottom of every page."""
    st.divider()
    st.caption(FOOTER)


# --- The app starts here. Streamlit runs this file from top to bottom on every click. ---

st.set_page_config(page_title="Gut Reset Dashboard", layout="wide")

data = load_data()
page = st.sidebar.radio("Pages", PAGES, key="page")  # the key lets the Overview buttons switch pages

show_header(data)
st.divider()
st.header(page)

if page == "Overview":
    show_overview(data)
    show_about()  # below the visuals, so the page opens with the summary
else:
    show_page_intro(page)
    if page == "Labs":
        show_labs(data)
    elif page == "Gut":
        show_gut(data)
    elif page == "Food Rules":
        show_food_rules(data)
    elif page == "Meals":
        show_meals(data)
    elif page == "Tracking":
        show_tracking(data)

show_footer()
