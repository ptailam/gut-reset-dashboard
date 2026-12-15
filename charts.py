"""Charts shared by the Labs and Gut pages."""

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots


def strip_chart(items):
    """Draw one horizontal strip per item: a band, an optional target and the value as a dot.

    Each item is a dictionary with these keys:
        title       text shown above the strip
        value       the number to plot
        low, high   the band (either may be None, meaning the band runs to the edge)
        target      a number for a dashed line, or None
        dot_color   hex colour of the dot
        band_color  colour of the band
        hover       text shown when hovering the dot
        axis        optional (start, end) to fix the x-axis, e.g. (0, 100)
    """
    # Each item has its own units, so each gets its own x-axis.
    figure = make_subplots(rows=len(items), cols=1, subplot_titles=[i["title"] for i in items],
                           vertical_spacing=0.55 / len(items))

    for number, item in enumerate(items, start=1):
        value, low, high, target = item["value"], item["low"], item["high"], item["target"]

        # Choose where the axis starts and ends, with some space on both sides.
        known = [n for n in (value, low, high, target) if n is not None]
        padding = max((max(known) - min(known)) * 0.25, max(known) * 0.1)
        start = max(0, min(known) - padding)
        end = max(known) + padding
        if item.get("axis"):
            start, end = item["axis"]

        # Grey track (the whole axis), then the band on top of it.
        band_start = start if low is None else low  # no lower limit: begin at the axis start
        band_end = end if high is None else high
        if low is not None or high is not None:
            figure.add_shape(type="rect", x0=start, x1=end, y0=-0.5, y1=0.5, fillcolor="rgba(137, 135, 129, 0.18)",
                             line_width=0, layer="below", row=number, col=1)
            figure.add_shape(type="rect", x0=band_start, x1=band_end, y0=-0.5, y1=0.5,
                             fillcolor=item["band_color"], line_width=0, layer="below", row=number, col=1)
        else:
            # No band at all: just the grey track.
            figure.add_shape(type="rect", x0=start, x1=end, y0=-0.5, y1=0.5, fillcolor="rgba(137, 135, 129, 0.18)",
                             line_width=0, layer="below", row=number, col=1)

        if target is not None:
            figure.add_shape(type="line", x0=target, x1=target, y0=-0.85, y1=0.85,
                             line=dict(color="#898781", width=3, dash="dash"), row=number, col=1)

        # The value itself, as a dot.
        figure.add_trace(
            go.Scatter(
                x=[value],
                y=[0],
                mode="markers",
                marker=dict(size=18, color=item["dot_color"], line=dict(color="white", width=2)),
                hovertemplate=item["hover"] + "<extra></extra>",
            ),
            row=number,
            col=1,
        )
        figure.update_xaxes(range=[start, end], showgrid=False, zeroline=False, row=number, col=1)
        figure.update_yaxes(range=[-1, 1], visible=False, fixedrange=True, row=number, col=1)

    # Left-align the row titles.
    figure.update_annotations(x=0, xanchor="left", font_size=13)
    figure.update_layout(height=125 * len(items), showlegend=False, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(figure, config={"displayModeBar": False})
