"""Small helpers shared by the Labs and Gut pages."""

import pandas as pd

from status_colors import tint


def to_number(value):
    """Turn a value into a number. Text such as "6-7" or "None detected" gives None."""
    number = pd.to_numeric(value, errors="coerce")  # "coerce" means: no error, just NaN
    return None if pd.isna(number) else float(number)


def to_text(value):
    """Turn a value into text, showing a dash for empty cells."""
    if pd.isna(value) or str(value).strip() == "":
        return "–"
    return str(value)


def range_text(low, high):
    """Describe a range. Either end may be missing."""
    low_known = to_text(low) != "–"
    high_known = to_text(high) != "–"
    if low_known and high_known:
        return f"{low:g} to {high:g}"
    if low_known:
        return f"≥ {low:g}"
    if high_known:
        return f"≤ {high:g}"
    return "–"


def style_rows(table, groups):
    """Give each row of a table the tint of its colour group.

    `groups` is a list with one colour name per row, e.g. ["red", "green", ...].
    """
    # The table's rows are numbered 0, 1, 2... after we reset the index below,
    # so row.name is the position in `groups`.
    table = table.reset_index(drop=True)

    def color_row(row):
        return [f"background-color: {tint(groups[row.name], 0.16)}"] * len(row)

    return table.style.apply(color_row, axis=1)


def find_column(table, keyword):
    """Return the name of the first column whose name contains `keyword` (ignoring capitals).

    This lets a page keep working if a column is renamed a little,
    e.g. "Synthroid on waking (Y/N)" is found with the keyword "on waking".
    """
    for name in table.columns:
        if keyword.lower() in str(name).lower():
            return name
    raise KeyError(f'No column containing "{keyword}". The columns are: {list(table.columns)}')
