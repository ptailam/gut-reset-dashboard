"""One status colour scheme, shared by every page of the app."""

# For each colour group: the hex colour, a dot to show next to text, and a plain label.
GROUPS = {
    "red": {"hex": "#d03b3b", "dot": "🔴", "label": "Out of range"},
    "orange": {"hex": "#ec835a", "dot": "🟠", "label": "Borderline"},
    "yellow": {"hex": "#fab219", "dot": "🟡", "label": "Low-normal"},
    "green": {"hex": "#0ca30c", "dot": "🟢", "label": "Normal"},
    "grey": {"hex": "#898781", "dot": "⚪", "label": "No result"},
}

# These three groups count as "flagged".
FLAGGED_GROUPS = ["red", "orange", "yellow"]

RED_STATUSES = ["HIGH", "Low", "Insufficient"]
ORANGE_STATUSES = ["Borderline", "High-normal", "Slightly high", "Trace", "Slightly abnormal",
                   "Above target", "Below target"]  # home readings that miss their target


def color_group(status):
    """Return "red", "orange", "yellow", "green" or "grey" for a status text."""
    status = str(status).strip()
    if status in RED_STATUSES:
        return "red"
    if status in ORANGE_STATUSES:
        return "orange"
    if status.startswith("Low-normal"):
        return "yellow"
    if status.startswith("Normal"):
        return "green"
    # Not tested, Not recorded, TO CONFIRM, Baseline... and anything unexpected.
    return "grey"


def is_flagged(status):
    """True if the status is red, orange or yellow."""
    return color_group(status) in FLAGGED_GROUPS


def hex_of(name):
    """The hex colour for a colour group ("red") or a food code ("EOD")."""
    if name in GROUPS:
        return GROUPS[name]["hex"]
    return FOOD_CODES[name]["hex"]


def soften(name, amount=0.6):
    """A pale, solid version of a colour: the colour mixed with white (0 = the colour, 1 = white).

    Unlike tint(), the result is not see-through, so dark text on top of it is always readable.
    """
    hex_color = hex_of(name).lstrip("#")
    mixed = [round(int(hex_color[i : i + 2], 16) * (1 - amount) + 255 * amount) for i in (0, 2, 4)]
    return "#{:02x}{:02x}{:02x}".format(*mixed)


def tint(group, strength=0.22):
    """A see-through version of a colour, so text stays readable on top.

    `group` can be a colour group ("red") or a food code ("EOD").
    """
    hex_color = hex_of(group).lstrip("#")
    red, green, blue = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({red}, {green}, {blue}, {strength})"


# --- Gut colours (they reuse the same five colour groups) ---

def gut_score_group(status, category=""):
    """Colour group for a gut_scores.csv status."""
    status = str(status).strip()
    # Exception: in the disease table a "Low" similarity is good news, so it is not coloured.
    if category == "Disease pattern similarity (%)" and status == "Low":
        return "grey"
    if status in ["Optimal", "Low risk"]:
        return "green"
    if status in ["Low", "Moderate risk"]:
        return "orange"
    if status in ["Non-ideal", "Top flag", "High (atypical)"]:
        return "red"
    return "grey"  # "Lower" and anything unexpected


def microbe_group(status):
    """Colour group for a gut_microbes.csv status."""
    status = str(status).strip()
    if status in ["Healthy", "Safe", "Not detected", "High optimal"] or status.startswith("Optimal"):
        return "green"
    if status == "High" or status.startswith("Low optimal"):
        return "yellow"
    if status in ["Very low", "Very high"] or status.startswith("Absent"):
        return "orange"
    if status.startswith("Above average"):
        return "red"
    return "grey"


# --- Food-code colours (they reuse red, orange, yellow and grey from above) ---

# In the order they are shown: strictest first.
FOOD_CODES = {
    "NEVER": {"hex": GROUPS["red"]["hex"]},
    "WEEKLY": {"hex": GROUPS["orange"]["hex"]},
    "E3D": {"hex": GROUPS["yellow"]["hex"]},
    "EOD": {"hex": "#8fd16a"},  # light green
    "DAILY": {"hex": "#0b7a2e"},  # dark green
    "FREE": {"hex": GROUPS["grey"]["hex"]},
}
