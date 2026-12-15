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


def tint(group, strength=0.22):
    """A see-through version of a group's colour, so text stays readable on top."""
    hex_color = GROUPS[group]["hex"].lstrip("#")
    red, green, blue = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({red}, {green}, {blue}, {strength})"
