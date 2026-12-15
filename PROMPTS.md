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

## Prompt 2

**Summary:** Built the Labs page (`labs_page.py`): colour-group counts, a filterable colour-coded
table, a key-markers chart, details for flagged results, tests still to do, and trend lines with
targets. The status colour scheme lives in `status_colors.py` so every page uses the same one.

**Prompt:**

```text
Prompt 2: build the Labs page.

Use blood_results.csv and lab_log.csv. Value columns can contain text
like "6-7", "Trace" or "Negative", so handle non-numeric values safely.

1. Status colours (use the same scheme everywhere in the app):
   - red: HIGH, Low, Insufficient
   - orange: Borderline, High-normal, Slightly high, Trace, Slightly abnormal
   - yellow: any status starting with "Low-normal"
   - green: any status starting with "Normal"
   - grey: Not tested, Not recorded, TO CONFIRM, or starting with "Baseline"
2. At the top, show counts of results in each colour group as small cards.
3. Filters: Panel (multi-select), a "Flagged only" toggle (red, orange and
   yellow), and a search box for the test name.
4. A colour-coded table: Panel, Test, Value, Unit, lab range (Ref_Low to
   Ref_High), Target, Status, Action.
5. A "Key markers" chart: for TSH, HbA1c, Uric acid, HDL, 25-OH Vitamin D,
   Vitamin B12 and Calcium, a horizontal bar per marker showing where the
   value sits against its lab range and personal target ("Target (number)",
   "Better if" = lower/higher). Use plotly.
6. An expander for each flagged result showing Interpretation, Action and
   Gut_Link.
7. A "Tests still to do" list (Status = Not tested or Not recorded).
8. A trend section: pick any test that has more than one date in
   lab_log.csv (e.g. Body weight, BP systolic) and show a line chart with
   its target as a dashed line.
9. Add Prompt 2 to PROMPTS.md with a 2-3 line summary.

Keep the code in a separate file for this page if that keeps app.py clean.
```

## Prompt 2b (iteration)

**What changed:** Blood pressure and body weight now show their latest `lab_log.csv` value and date
in the main table, coloured green if on target and orange if not. They no longer count as missing.
The body weight target is now "Goal weight (lb)" from `profile.csv` (lower is better).

**Why:** The blood report has no result for these home measurements, so the page listed blood
pressure as still to do even though it had readings, and the weight goal showed as "TO CONFIRM".

**Prompt:**

```text
Prompt 2b (iteration): two fixes on the Labs page.

1. A test should not appear in "Tests still to do" if lab_log.csv already
   has a value for it (e.g. BP systolic, BP diastolic, Body weight). For
   those, show the latest lab_log value and date in the main table and
   colour the status by comparing it to the target.
2. For Body weight, use "Goal weight (lb)" from profile.csv as the target
   (lower is better) instead of "TO CONFIRM".

Log this in PROMPTS.md as "Prompt 2b (iteration)" with what changed and why.
```

## Prompt 3

**Summary:** Built the Gut page (`gut_page.py`): top cards, a per-category score chart with a
dropdown, disease-pattern bars and health indicators, a food-actions list, and a filterable,
colour-coded microbe table with a pathogen watch box. Gut colour rules were added to
`status_colors.py`; chart and table code shared with Labs moved into `charts.py` and `helpers.py`.

**Prompt:**

```text
Prompt 3: build the Gut page.

Use gut_scores.csv and gut_microbes.csv. Some Score values are text
(e.g. "None detected"), so handle non-numeric values safely.

1. Add gut colours to status_colors.py and reuse them:
   gut_scores Status:
   - green: Optimal, Low risk
   - orange: Low, Moderate risk
   - red: Non-ideal, Top flag, High (atypical)
   - grey: Lower
   - EXCEPTION: in Category "Disease pattern similarity (%)", "Low" is grey
   gut_microbes Status:
   - green: Healthy, Safe, Not detected, High optimal, anything starting "Optimal"
   - yellow: High, anything starting "Low optimal"
   - orange: Very low, Very high, anything starting "Absent"
   - red: anything starting "Above average"
2. Top cards: gut health score (Rych Index, out of 100, with status),
   Shannon diversity vs its healthy range, number of scores needing
   attention (orange or red), and number of pathogens to watch.
3. "Scores by category": for each Category except the disease one, a
   chart in the same style as the Labs "Key markers" chart: each marker's
   score as a coloured dot against its healthy band (Ref_Low to Ref_High).
   Let me pick the category from a dropdown.
4. "Health risks": a horizontal bar chart of the disease pattern
   similarity % (highest first, Top flag bars in red), plus the Health
   indicator scores with their status.
5. "What this means for food": a short list of the Action text for every
   orange or red score, with duplicates removed.
6. "Microbes": a filter by Group, a colour-coded table (Group, Species,
   Abundance %, healthy range, Status, Note), a "Pathogens to watch"
   box listing anything red with its note, and a small summary of the
   probiotic statuses (how many Absent, Low optimal, Optimal).
7. Add Prompt 3 to PROMPTS.md with a 2-3 line summary.
```

## Prompt 4

**Summary:** Built the Food Rules page (`food_rules_page.py`): a phase selector that starts on the
current phase, count cards with each code's meaning and weekly cap, "Eat daily" and "Avoid" lists,
filters (including search by everyday names from `synonyms.csv`), a colour-coded table with a
"Changed from the report" view, and a stacked bar chart of codes per category. Food-code colours
were added to `status_colors.py`.

**Prompt:**

```text
Prompt 4: build the Food Rules page.

Use food_rules.csv, freq_codes.csv and synonyms.csv.

1. Add food-code colours to status_colors.py and reuse them:
   NEVER red, WEEKLY orange, E3D yellow, EOD light green,
   DAILY dark green, FREE grey.
2. A phase selector (Phase 1 / 2 / 3), defaulting to the current phase.
   Everything below uses the "FINAL" column for the selected phase.
3. Small coloured cards counting foods per code for that phase, with
   the meaning and weekly cap from freq_codes.csv.
4. Two side-by-side lists: "Eat daily" (DAILY foods) and "Avoid"
   (NEVER foods) for that phase.
5. Filters: Category (multi-select), Code (multi-select), Flags
   (multi-select, e.g. THYROID_SPACING, HIGH_PURINE), and a search box.
   The search should also use synonyms.csv, so typing "dal" finds
   Lentils and "curd" finds Yogurt / curd.
6. A colour-coded table: Food, Category, code for the phase, max per
   week, what the gut report said for that phase, Override reason,
   Personal note, Flags.
7. A "Changed from the report" toggle that shows only foods with an
   Override reason, with the report's wording next to the final code.
8. A stacked bar chart: number of foods per Category, split by code,
   for the selected phase (plotly, using the food-code colours).
9. Add Prompt 4 to PROMPTS.md with a 2-3 line summary.
```

## Prompt 5

**Summary:** Built the Meals page (`meals_page.py`). Every dish is checked live against the final food
codes for its own phase (Conflict / Weekly-cap item / OK), with filters, count cards, a colour-coded
table, a dish picker that shows each ingredient as a coloured code chip with the reason and
adaptation, and a stacked chart of High / Medium / Low protein dishes per slot.

**Prompt:**

```text
Prompt 5: build the Meals page.

Use report_meals.csv, dish_ingredients.csv, food_rules.csv and
freq_codes.csv.

1. Live rule check: for each dish, look up every ingredient in
   dish_ingredients.csv against food_rules.csv, using the FINAL code
   for the dish's own phase. A dish is "Conflict" if any ingredient is
   NEVER, "Weekly-cap item" if any is WEEKLY, otherwise "OK". Keep the
   list of ingredients that caused it. Colour: Conflict red,
   Weekly-cap orange, OK green.
2. Filters: Phase (default = current phase), Your slot, Protein level,
   Rule check result.
3. Top cards: number of dishes shown, and how many are OK / Weekly-cap /
   Conflict.
4. A colour-coded table: Your slot, Dish, Protein (est.), Rule check,
   Your adaptation, Notes.
5. Under the table, let me pick a dish and see its details: each
   ingredient as a coloured chip with its food code, the reason for the
   rule check, and the suggested adaptation.
6. A chart showing how many dishes are High / Medium / Low protein per
   slot, to make the point that most dishes need a protein boost.
7. Add Prompt 5 to PROMPTS.md with a 2-3 line summary.
```

## Prompt 6

**Summary:** Built the Tracking page (`tracking_page.py`): streak, 7-day score comparison, weight change
and zero-sugar cards; a coloured daily score chart with a rolling average; a weight trend with
start and goal lines and a weeks-to-goal estimate; habit percentages with a weekly heatmap; water,
protein and blood pressure charts with dashed targets; and a table of days with notes. Columns are
found by keyword (`find_column` in `helpers.py`) so small renames do not break the page.

**Prompt:**

```text
Prompt 6: build the Tracking page.

Use daily_log.csv, lab_log.csv, daily_targets.csv and profile.csv.
Find columns by keyword rather than exact name where sensible (e.g. the
medication column is the one containing "on waking"), so the page still
works if column names change slightly.

1. Top cards: current streak of days with score >= 6, average score for
   the last 7 logged days vs the 7 before (show the change), weight change
   since the start, and % of days with zero sugar.
2. Daily score chart: a bar per day coloured by score (6-7 green,
   4-5 yellow, 0-3 red) with a 7-day rolling average line on top.
3. Weight trend: Body weight from lab_log.csv as a line, the starting
   weight and "Goal weight (lb)" from profile.csv as dashed lines, and a
   simple estimate of how many weeks to the goal at the current rate.
4. Habits: % of days "Y" for each Y/N habit (medication on waking, zero
   sugar, fermented food, strength) and % of days with NO "never" food,
   as a bar chart. Also a heatmap of week number x habit showing the
   weekly %, so improvement over time is visible.
5. Water and protein: daily lines with their targets from
   daily_targets.csv as dashed lines (protein per day, water).
6. Blood pressure: systolic and diastolic from lab_log.csv with their
   targets (120 and 80) as dashed lines.
7. A small table of days that have notes.
8. Add Prompt 6 to PROMPTS.md with a 2-3 line summary.
```

## Prompt 7 (iteration)

**Summary:** Added plain-English context for reviewers. All wording lives in the new `page_text.py`.
The Overview page gets an "About this app" section (problem, what the app does, a fictional-data
warning, how the data flows, a guide to each page). Every other page gets a short "what / how to read /
why it matters" box, and every page gets a footer. No calculations or charts were changed.

**Why:** Added after reviewing the app from a first-time viewer's point of view: with nobody there to
explain it, the colours, codes and purpose of each page were not obvious.

**Prompt:**

```text
Prompt 7 (iteration): add context for reviewers on every page.

Reviewers and instructors will look at this app without me there to
explain it. Add clear descriptions, written in plain English for a
non-technical reader.

1. Put all descriptive text in one new file, page_text.py (one entry per
   page), so I can edit wording later without touching page logic.
2. On the Overview page, add an "About this app" section at the top:
   - The problem: someone following a 12-week gut-reset plan has to
     combine a gut microbiome report, blood work, medication timing and
     a nutritionist's advice, and track whether they're sticking to it.
   - What the app does: turns those reports into one dashboard with food
     rules by phase, meal checks and progress tracking.
   - A clear note that Arjun Rao is a fictional person and all data is
     made up for this course project.
   - How the data flows: gut report + blood work -> food rules (with
     blood-work overrides) -> meal checks -> daily tracking.
   - A one-line guide to each page in the sidebar.
3. At the top of every other page (Labs, Gut, Food Rules, Meals,
   Tracking), add a short info box with three parts:
   - What this page shows
   - How to read it (what the colours, bands, dashed lines and codes mean)
   - Why it matters for Arjun's plan
   Keep each box to 4-6 lines. Use st.info or an expander that is open
   by default.
4. Add a small footer on every page: "Fictional data for a course
   project. Not medical advice."
5. Don't change any calculations or charts.
6. Add Prompt 7 to PROMPTS.md, noting it was added after reviewing the
   app from a first-time viewer's point of view.
```

## Prompt 8

**Summary:** Renamed the fictional persona to "Gutsy Gautam Fibrewala" throughout the data, text and docs, and added a one-line explanation of the name.

## Prompt 9 (iteration)

**Summary:** Made the Overview page more engaging (`overview_page.py`): a friendly one-line message that
changes with the data, a 12-week plan timeline with a current-week marker, four colour-coded progress
cards, two sparklines (daily score and weight), and an "At a glance" tile with an "Open" button for
each other page. "About this app" and the fictional-data note moved below the visuals.

**Prompt:**

```text
Prompt 9 (iteration): make the Overview page more engaging, without
overdoing it. Reuse the colours in status_colors.py.

1. Program timeline: a horizontal 12-week bar split into Phase 1
   (weeks 1-2), Phase 2 (weeks 3-10) and Phase 3 (weeks 11-12), each in
   its own soft colour, with a marker for the current week and a label
   like "Week 5 of 12".
2. Make the 4 metric cards colourful: give each a soft coloured border
   or background based on how it's going (green = good, orange = watch,
   red = needs attention) and a small icon.
3. Add two small sparklines under the cards: daily score (last 14 days)
   and weight (all weigh-ins), so the trend is visible at a glance.
4. "At a glance" row: one small coloured tile per page, each with one
   headline and a button that opens that page:
   - Labs: number of out-of-range results
   - Gut: gut score out of 100
   - Food Rules: number of foods to avoid in the current phase
   - Meals: number of OK dishes this phase
   - Tracking: current streak of 6+ days
5. A friendly one-line message at the top that changes with the data,
   e.g. "Gutsy Gautam is 7.1 lb down and on a 5-day streak. Keep the
   fibre coming!" Keep it light, not cheesy.
6. Keep the "About this app" section and the fictional-data note, but
   move "About this app" below the new content so the page opens with
   the visuals.
7. Update the Overview description in page_text.py if needed, and add
   Prompt 9 to PROMPTS.md.
```
