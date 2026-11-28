# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.20",
#     "plotly>=5.0",
#     "numpy>=1.26",
# ]
# ///

import marimo

__generated_with = "0.20.4"
app = marimo.App(width="full", app_title="Palmer Penguins")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import plotly.graph_objects as go
    import csv
    import io
    import sys
    from datetime import datetime
    from pathlib import Path

    return Path, csv, datetime, go, io, mo, np, sys


@app.cell
async def _(Path, csv, io, mo, sys):
    data_location = mo.notebook_location() / "public" / "penguins.csv"
    if sys.platform == "emscripten":
        from pyodide.http import pyfetch

        response = await pyfetch(str(data_location))
        text = (await response.bytes()).decode("utf-8-sig")
    else:
        text = (Path(__file__).parent / "public" / "penguins.csv").read_text(encoding="utf-8-sig")

    numeric = ("bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g")
    parsed = list(csv.DictReader(io.StringIO(text)))
    rows = [
        {**r, **{k: float(r[k]) for k in numeric}, "year": int(r["year"])}
        for r in parsed
        if r["bill_length_mm"] not in ("", "NA")
    ]
    return (rows,)


@app.cell
def _(mo, rows):
    species_options = sorted({r["species"] for r in rows})
    island_options = sorted({r["island"] for r in rows})
    species_filter = mo.ui.multiselect(
        options=species_options, value=species_options, label="Species"
    )
    island_filter = mo.ui.multiselect(
        options=island_options, value=island_options, label="Island"
    )
    mass_filter = mo.ui.range_slider(
        start=2500, stop=6500, step=50, value=[2500, 6500], label="Body mass (g)"
    )
    return island_filter, mass_filter, species_filter


@app.cell
def _(island_filter, mass_filter, mo, species_filter):
    mo.hstack(
        [species_filter, island_filter, mass_filter],
        justify="start",
        gap=2,
        wrap=True,
    )
    return


@app.cell
def _(island_filter, mass_filter, rows, species_filter):
    lo, hi = mass_filter.value
    kept = [
        r
        for r in rows
        if r["species"] in species_filter.value
        and r["island"] in island_filter.value
        and lo <= r["body_mass_g"] <= hi
    ]
    return (kept,)


@app.cell
def _(kept, mo):
    n = len(kept)
    mean_mass = round(sum(r["body_mass_g"] for r in kept) / n) if n else 0
    mean_flipper = round(sum(r["flipper_length_mm"] for r in kept) / n, 1) if n else 0
    female_share = round(100 * sum(r["sex"] == "female" for r in kept) / n, 1) if n else 0
    mo.hstack(
        [
            mo.stat(value=f"{n:,}", label="Penguins", caption="after filters"),
            mo.stat(value=f"{mean_mass:,} g", label="Avg body mass"),
            mo.stat(value=f"{mean_flipper} mm", label="Avg flipper length"),
            mo.stat(value=f"{female_share}%", label="Female", caption="share of penguins"),
        ],
        justify="start",
        gap=3,
        wrap=True,
    )
    return


@app.cell
def _():
    measures = {
        "Bill length (mm)": "bill_length_mm",
        "Bill depth (mm)": "bill_depth_mm",
        "Flipper length (mm)": "flipper_length_mm",
        "Body mass (g)": "body_mass_g",
    }
    palette = ["#f59e0b", "#38bdf8", "#c084fc"]
    return measures, palette


@app.cell
def _(measures, mo):
    numeric_var = mo.ui.dropdown(options=measures, value="Body mass (g)", label="Variable")
    bins = mo.ui.slider(5, 60, value=25, label="Bins")
    return bins, numeric_var


@app.cell
def _(bins, go, kept, mo, numeric_var, palette):
    col = numeric_var.value
    species_list = sorted({r["species"] for r in kept})
    hist = go.Figure()
    for _i, _sp in enumerate(species_list):
        hist.add_trace(
            go.Histogram(
                x=[r[col] for r in kept if r["species"] == _sp],
                name=_sp,
                nbinsx=bins.value,
                opacity=0.75,
                marker_color=palette[_i % len(palette)],
            )
        )
    hist.update_layout(
        barmode="overlay",
        template="plotly_dark",
        height=360,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title=numeric_var.selected_key,
        yaxis_title="Penguins",
    )

    box = go.Figure()
    for _i, _sp in enumerate(species_list):
        box.add_trace(
            go.Box(
                x=[r[col] for r in kept if r["species"] == _sp],
                name=_sp,
                marker_color=palette[_i % len(palette)],
                boxpoints="all",
                jitter=0.4,
            )
        )
    box.update_layout(
        template="plotly_dark",
        height=360,
        showlegend=False,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title=numeric_var.selected_key,
    )

    sexes = ["female", "male"]
    counts = go.Figure()
    for _i, _sx in enumerate(sexes):
        counts.add_trace(
            go.Bar(
                x=species_list,
                y=[sum(1 for r in kept if r["species"] == _sp and r["sex"] == _sx) for _sp in species_list],
                name=_sx.title(),
                marker_color=["#94a3b8", "#f472b6"][_i],
            )
        )
    counts.update_layout(
        barmode="group",
        template="plotly_dark",
        height=320,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis_title="Penguins",
    )

    univariate_view = mo.vstack(
        [
            mo.md("### Distribution of one measurement"),
            mo.hstack([numeric_var, bins], justify="start", gap=2, wrap=True),
            mo.hstack([mo.as_html(hist), mo.as_html(box)], justify="start", gap=2, wrap=True),
            mo.md("### Count by species and sex"),
            mo.as_html(counts),
        ],
        gap=1.5,
    )
    return (univariate_view,)


@app.cell
def _(measures, mo):
    x_var = mo.ui.dropdown(options=measures, value="Flipper length (mm)", label="X axis")
    y_var = mo.ui.dropdown(options=measures, value="Body mass (g)", label="Y axis")
    color_by = mo.ui.dropdown(
        options={"Species": "species", "Island": "island", "Sex": "sex"},
        value="Species",
        label="Color by",
    )
    return color_by, x_var, y_var


@app.cell
def _(color_by, go, kept, mo, np, palette, x_var, y_var):
    groups = sorted({r[color_by.value] for r in kept})
    scatter = go.Figure()
    for _i, _g in enumerate(groups):
        _subset = [r for r in kept if r[color_by.value] == _g]
        scatter.add_trace(
            go.Scatter(
                x=[r[x_var.value] for r in _subset],
                y=[r[y_var.value] for r in _subset],
                mode="markers",
                name=str(_g),
                marker=dict(color=palette[_i % len(palette)], size=9, opacity=0.8),
                hovertemplate=f"{_g}<br>%{{x}}, %{{y}}<extra></extra>",
            )
        )
    fit_x = np.array([r[x_var.value] for r in kept])
    fit_y = np.array([r[y_var.value] for r in kept])
    slope, intercept = np.polyfit(fit_x, fit_y, 1)
    x_line = np.array([fit_x.min(), fit_x.max()])
    scatter.add_trace(
        go.Scatter(
            x=x_line,
            y=slope * x_line + intercept,
            mode="lines",
            line=dict(color="#f8fafc", width=2, dash="dot"),
            name="Overall trend",
        )
    )
    scatter.update_layout(
        template="plotly_dark",
        height=420,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title=x_var.selected_key,
        yaxis_title=y_var.selected_key,
    )

    bivariate_view = mo.vstack(
        [
            mo.md("### Relationship between two measurements"),
            mo.hstack([x_var, y_var, color_by], justify="start", gap=2, wrap=True),
            mo.as_html(scatter),
        ],
        gap=1.5,
    )
    return (bivariate_view,)


@app.cell
def _(kept, measures, mo, np, go):
    cols = list(measures.values())
    labels = list(measures.keys())
    data = np.array([[r[c] for c in cols] for r in kept])
    matrix = np.corrcoef(data, rowvar=False)

    heat = go.Figure(
        go.Heatmap(
            z=matrix,
            x=labels,
            y=labels,
            zmin=-1,
            zmax=1,
            colorscale="RdBu",
            reversescale=True,
            text=[[f"{v:.2f}" for v in row] for row in matrix],
            texttemplate="%{text}",
            colorbar=dict(title="Pearson r"),
        )
    )
    heat.update_layout(
        template="plotly_dark",
        height=420,
        margin=dict(l=10, r=10, t=30, b=10),
    )

    bubble = go.Figure()
    for _sp in sorted({r["species"] for r in kept}):
        for _sx, _symbol in (("female", "circle"), ("male", "diamond")):
            _subset = [r for r in kept if r["species"] == _sp and r["sex"] == _sx]
            bubble.add_trace(
                go.Scatter(
                    x=[r["flipper_length_mm"] for r in _subset],
                    y=[r["bill_length_mm"] for r in _subset],
                    mode="markers",
                    name=f"{_sp} · {_sx}",
                    marker=dict(
                        size=[r["body_mass_g"] / 300 for r in _subset],
                        symbol=_symbol,
                        opacity=0.7,
                    ),
                    text=[f"{r['island']}, {r['year']}" for r in _subset],
                    hovertemplate="%{text}<br>Flipper %{x} mm, Bill %{y} mm<extra></extra>",
                )
            )
    bubble.update_layout(
        template="plotly_dark",
        height=420,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title="Flipper length (mm)",
        yaxis_title="Bill length (mm)",
    )

    multivariate_view = mo.vstack(
        [
            mo.md("### Several measurements at once"),
            mo.md("**Correlations between all four measurements**"),
            mo.as_html(heat),
            mo.md("**Flipper vs bill length, sized by body mass, by species and sex**"),
            mo.as_html(bubble),
        ],
        gap=1.5,
    )
    return (multivariate_view,)


@app.cell
def _(bivariate_view, multivariate_view, mo, univariate_view):
    tabs = mo.ui.tabs(
        {
            "Univariate": univariate_view,
            "Bivariate": bivariate_view,
            "Multivariate": multivariate_view,
        },
    )
    tabs
    return


@app.cell
def _(mo):
    comment_box = mo.ui.text_area(
        placeholder="Share an observation about the data…",
        label="Add a comment",
        full_width=True,
    )
    author_box = mo.ui.text(placeholder="Your name", label="Name")
    post = mo.ui.button(label="Post comment", kind="success")
    return author_box, comment_box, post


@app.cell
def _(author_box, comment_box, mo, post):
    mo.vstack(
        [
            mo.md("## Comments"),
            mo.hstack([author_box, post], justify="start", gap=2, align="end"),
            comment_box,
        ],
        gap=1,
    )
    return


@app.cell
def _(mo):
    get_comments, set_comments = mo.state([])
    return get_comments, set_comments


@app.cell
def _(author_box, comment_box, datetime, get_comments, post, set_comments):
    if post.value and comment_box.value.strip():
        set_comments(
            get_comments()
            + [
                {
                    "author": author_box.value.strip() or "Anonymous",
                    "text": comment_box.value.strip(),
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
            ]
        )
    return


@app.cell
def _(get_comments, mo):
    items = get_comments()
    if not items:
        listing = mo.md("_No comments yet. Be the first to share an observation._")
    else:
        listing = mo.vstack(
            [
                mo.callout(
                    mo.md(f"**{c['author']}** · {c['time']}\n\n{c['text']}"),
                    kind="neutral",
                )
                for c in reversed(items)
            ],
            gap=0.75,
        )
    listing
    return


if __name__ == "__main__":
    app.run()
