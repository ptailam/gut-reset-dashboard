"""All the descriptive text in the app, in plain English, one entry per page.

Edit the wording here. You do not need to touch any other file.
The text can use Markdown: **bold**, *italics* and emoji.
"""

PAGE_TEXT = {
    # The Overview page has an "About this app" section instead of a short info box.
    "Overview": {
        "fictional": (
            "**Gutsy Gautam Fibrewala is a fictional person.** All the names, lab values, gut scores and daily logs "
            "in this app are made up for a course project. Nothing here is real health data."
        ),
        "name_note": (
            "**About the name:** \"Gutsy\" for the guts it takes to give up sugar, \"Gautam\" because it starts with \"gut\", and \"Fibrewala\" because fibre is the family business on this plan."
        ),
        # Short name and message pieces for the friendly line at the top of the page.
        "short_name": "Gutsy Gautam",
        "message": {
            "not_started": "{name}'s plan starts on {date}. Time to stock up on fibre!",
            "weight_down": "{name} is {amount} lb down",
            "weight_up": "{name} is {amount} lb up",
            "weight_flat": "{name} is holding steady",
            "weight_none": "{name} is getting on with the plan",
            "streak": " and on a {days}-day streak",
            "cheer_good": "Keep the fibre coming!",
            "cheer_ok": "Keep going. One more fibre-rich day will help.",
            "cheer_low": "Every logged day counts. Tomorrow is a fresh start.",
        },
        "card_legend": "Card colours: 🟢 going well, 🟠 keep an eye on it, 🔴 needs attention.",
        "timeline_caption": "The 12-week plan in three phases. The diamond marks the current week.",
        "problem": (
            "Gautam is following a 12-week \"gut reset\" plan, in three phases: Restore (weeks 1-2), "
            "Rebuild (weeks 3-10) and Maintain (weeks 11-12). To do it properly he has to combine four things: "
            "a gut microbiome report (a lab analysis of the bacteria in his gut), blood work, the timing of his "
            "medication (his thyroid pill must be taken on an empty stomach, away from many foods and supplements) "
            "and a nutritionist's advice. Then he has to keep track of whether he is actually sticking to it, "
            "every day."
        ),
        "solution": (
            "This app brings all of that into one dashboard. It turns the reports into food rules for each phase, "
            "checks the suggested meals against those rules, and tracks his daily progress so he can see what is "
            "working."
        ),
        "data_flow": [
            (
                "Gut report + blood work",
                "The gut report says how often each food suits him. The blood work shows what needs attention, "
                "such as thyroid, blood sugar and vitamin D.",
            ),
            (
                "Food rules (with blood-work overrides)",
                "Every food gets a rule for each phase, such as \"never\", \"once a week\" or \"every other day\". "
                "Where the blood work or his goals call for it (for example, sugar-dense fruit when blood sugar is "
                "borderline), the report's rule is changed.",
            ),
            (
                "Meal checks",
                "Every dish from the report's meal plans is checked against the food rules for its phase and "
                "marked OK, Weekly-cap item or Conflict.",
            ),
            (
                "Daily tracking",
                "Each day he logs his habits, water, protein, weight and blood pressure, so his progress towards "
                "the plan's targets is visible.",
            ),
        ],
        "page_guide": {
            "Overview": "A friendly summary: the plan timeline, progress cards, trend lines and a shortcut to every other page.",
            "Labs": "His blood and urine results, colour-coded, with key markers and trends over time.",
            "Gut": "His gut microbiome scores, disease patterns and the individual bacteria found.",
            "Food Rules": "How often he may eat each food in each phase of the plan.",
            "Meals": "The report's dishes, checked against the food rules.",
            "Tracking": "Daily habits, weight, water, protein and blood pressure against his targets.",
        },
    },
    "Labs": {
        "what": "His latest blood and urine lab results, plus his home readings of weight and blood pressure.",
        "how": (
            "Colours: 🔴 out of range, 🟠 borderline, 🟡 low end of normal, 🟢 normal, ⚪ no result yet. "
            "In the Key markers chart, the dot is his result, the green band is the lab's normal range and the "
            "dashed line is his personal target."
        ),
        "why": (
            "These results explain several of his rules. For example, a high thyroid hormone (TSH) is why his "
            "thyroid pill must be taken every day, and a borderline blood sugar (HbA1c) is why refined sugar is out."
        ),
    },
    "Gut": {
        "what": (
            "His gut microbiome test: an overall gut health score, scores for what his gut bacteria do (such as "
            "making vitamins), how closely his gut resembles patterns seen in some diseases, and the individual "
            "bacteria found."
        ),
        "how": (
            "The colours match the Labs page: 🟢 good, 🟠 needs attention, 🔴 biggest concern, ⚪ not a concern. "
            "A dot is his score and the band is the healthy range. The disease bars show similarity to a pattern, "
            "which is not a diagnosis."
        ),
        "why": (
            "The results show what to eat more of (such as varied fibre and fermented foods) and what to cut "
            "(such as red meat). That advice feeds into the food rules and the meal checks."
        ),
    },
    "Food Rules": {
        "what": "How often Gautam may eat each of about 275 foods, for the phase of the plan you pick.",
        "how": (
            "Each food has a code: NEVER (red) avoid, WEEKLY (orange) up to once a week, E3D (yellow) once every "
            "3 days, EOD (light green) every other day, DAILY (dark green) every day, FREE (grey) no limit. "
            "\"Changed from the report\" shows foods whose rule differs from the gut report."
        ),
        "why": (
            "These are the rules he follows when shopping and cooking. They combine the gut report with his blood "
            "work and goals, and the Meals page checks every dish against them."
        ),
    },
    "Meals": {
        "what": "The dishes from the gut report's meal plans, each checked against the food rules for its phase.",
        "how": (
            "🟢 OK: every ingredient is allowed. 🟠 Weekly-cap item: contains a food limited to once a week. "
            "🔴 Conflict: contains a food he must never eat in that phase. Pick a dish to see each ingredient "
            "with its food code."
        ),
        "why": (
            "The meal plans come from the gut report, not from his blood work, so each dish needs checking against "
            "his final rules. Most dishes are also low in protein, so they need an extra protein boost to reach "
            "his daily target."
        ),
    },
    "Tracking": {
        "what": "How well Gautam is sticking to the plan, day by day: score, weight, habits, water, protein and blood pressure.",
        "how": (
            "The daily score is out of 7 (higher is better): bars are green for 6-7, yellow for 4-5 and red for "
            "0-3. Dashed lines are targets. In the habits heatmap, a darker square means the habit was done more "
            "often that week."
        ),
        "why": (
            "The plan only works if it is followed. This page shows whether the habits are sticking, and whether "
            "his weight, water, protein and blood pressure are moving towards their targets."
        ),
    },
}

FOOTER = "Fictional data for a course project. Not medical advice."
