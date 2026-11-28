# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.20",
#     "plotly>=5.0",
#     "numpy>=1.26",
# ]
#
# [tool.marimo.display]
# theme = "dark"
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
def _(mo):
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
      --marimo-heading-font: 'Space Grotesk', 'Inter', sans-serif;
      --marimo-text-font: 'Inter', sans-serif;
    }

    html, body { background: #0a1122; }

    .pg-hero { padding: 0.1rem 0 0.4rem; }
    .pg-hero h1 {
      font-family: 'Space Grotesk', sans-serif;
      font-size: 2.1rem;
      font-weight: 600;
      letter-spacing: -0.02em;
      color: #f2f7ff;
      margin: 0 0 0.2rem;
    }
    .pg-hero .pg-sub { color: #8ea0bf; font-size: 0.95rem; margin: 0; }

    .pg-metrics {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 0.7rem;
      margin: 0.4rem 0 0.2rem;
    }
    .pg-metric {
      background: #111a30;
      border: 1px solid rgba(148,163,184,0.16);
      border-left: 3px solid var(--accent, #38bdf8);
      border-radius: 0.6rem;
      padding: 0.85rem 1rem;
    }
    .pg-metric .pg-value {
      font-family: 'Space Grotesk', sans-serif;
      font-size: 1.6rem;
      font-weight: 600;
      color: #f2f7ff;
      line-height: 1.1;
    }
    .pg-metric .pg-label { color: #8ea0bf; font-size: 0.8rem; margin-top: 0.2rem; }
    .pg-metric .pg-cap { color: #64748b; font-size: 0.72rem; margin-top: 0.1rem; }

    .pg-side-title {
      font-family: 'Space Grotesk', sans-serif;
      font-weight: 600;
      font-size: 0.95rem;
      color: #cbd5e1;
      margin-bottom: 0.4rem;
    }
    </style>
    """
    mo.Html(css)
    return


@app.cell
def _(mo):
    hero = mo.Html(
        """
        <div class="pg-hero">
          <h1>Palmer Penguins</h1>
          <p class="pg-sub">344 penguins from three species on three islands in the Palmer Archipelago, Antarctica.</p>
        </div>
        """
    )
    return (hero,)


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
    sidebar = mo.vstack(
        [
            mo.Html('<div class="pg-side-title">Filters</div>'),
            species_filter,
            island_filter,
            mass_filter,
        ],
        gap=0.6,
    )
    return island_filter, mass_filter, sidebar, species_filter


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

    def metric(value, label, caption, accent):
        cap_html = f'<div class="pg-cap">{caption}</div>' if caption else ""
        return (
            f'<div class="pg-metric" style="--accent:{accent}">'
            f'<div class="pg-value">{value}</div>'
            f'<div class="pg-label">{label}</div>'
            f"{cap_html}</div>"
        )

    metrics = mo.Html(
        '<div class="pg-metrics">'
        + metric(f"{n:,}", "Penguins", "after filters", "#38bdf8")
        + metric(f"{mean_mass:,} g", "Avg body mass", "", "#f59e0b")
        + metric(f"{mean_flipper} mm", "Avg flipper length", "", "#c084fc")
        + metric(f"{female_share}%", "Female", "share of penguins", "#94a3b8")
        + "</div>"
    )
    return (metrics,)


@app.cell
def _(go, palette):
    def make_histogram(kept, col, label, species_list, nbins):
        fig = go.Figure()
        for idx, sp in enumerate(species_list):
            fig.add_trace(
                go.Histogram(
                    x=[r[col] for r in kept if r["species"] == sp],
                    name=sp,
                    nbinsx=nbins,
                    opacity=0.75,
                    marker_color=palette[idx % len(palette)],
                )
            )
        fig.update_layout(
            barmode="overlay",
            template="plotly_dark",
            height=340,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title=label,
            yaxis_title="Penguins",
            legend_title="Species",
        )
        return fig

    def make_box(kept, col, label, species_list):
        fig = go.Figure()
        for idx, sp in enumerate(species_list):
            fig.add_trace(
                go.Box(
                    x=[r[col] for r in kept if r["species"] == sp],
                    name=sp,
                    marker_color=palette[idx % len(palette)],
                    boxpoints="all",
                    jitter=0.4,
                )
            )
        fig.update_layout(
            template="plotly_dark",
            height=340,
            showlegend=False,
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis_title=label,
        )
        return fig

    def make_counts(kept, species_list):
        fig = go.Figure()
        for idx, sex in enumerate(("female", "male")):
            fig.add_trace(
                go.Bar(
                    x=species_list,
                    y=[sum(1 for r in kept if r["species"] == sp and r["sex"] == sex) for sp in species_list],
                    name=sex.title(),
                    marker_color=["#94a3b8", "#f472b6"][idx],
                )
            )
        fig.update_layout(
            barmode="group",
            template="plotly_dark",
            height=320,
            margin=dict(l=10, r=10, t=30, b=10),
            yaxis_title="Penguins",
        )
        return fig

    return make_box, make_counts, make_histogram


@app.cell
def _(mo):
    numeric_var = mo.ui.dropdown(
        options={
            "Bill length (mm)": "bill_length_mm",
            "Bill depth (mm)": "bill_depth_mm",
            "Flipper length (mm)": "flipper_length_mm",
            "Body mass (g)": "body_mass_g",
        },
        value="Body mass (g)",
        label="Variable",
    )
    bins = mo.ui.slider(5, 60, value=25, label="Bins")
    return bins, numeric_var


@app.cell
def _(bins, kept, make_box, make_counts, make_histogram, mo, numeric_var):
    col = numeric_var.value
    species_list = sorted({r["species"] for r in kept})
    hist = make_histogram(kept, col, numeric_var.selected_key, species_list, bins.value)
    box = make_box(kept, col, numeric_var.selected_key, species_list)
    counts = make_counts(kept, species_list)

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
def _(mo):
    x_var = mo.ui.dropdown(
        options={
            "Bill length (mm)": "bill_length_mm",
            "Bill depth (mm)": "bill_depth_mm",
            "Flipper length (mm)": "flipper_length_mm",
            "Body mass (g)": "body_mass_g",
        },
        value="Flipper length (mm)",
        label="X axis",
    )
    y_var = mo.ui.dropdown(
        options={
            "Bill length (mm)": "bill_length_mm",
            "Bill depth (mm)": "bill_depth_mm",
            "Flipper length (mm)": "flipper_length_mm",
            "Body mass (g)": "body_mass_g",
        },
        value="Body mass (g)",
        label="Y axis",
    )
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
    for idx, group in enumerate(groups):
        scatter_points = [r for r in kept if r[color_by.value] == group]
        scatter.add_trace(
            go.Scatter(
                x=[r[x_var.value] for r in scatter_points],
                y=[r[y_var.value] for r in scatter_points],
                mode="markers",
                name=str(group),
                marker=dict(color=palette[idx % len(palette)], size=9, opacity=0.8),
                hovertemplate=f"{group}<br>%{{x}}, %{{y}}<extra></extra>",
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
        height=460,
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
def _(go, kept, measures, mo, np):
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
    for sp in sorted({r["species"] for r in kept}):
        for sex, symbol in (("female", "circle"), ("male", "diamond")):
            bubble_points = [r for r in kept if r["species"] == sp and r["sex"] == sex]
            bubble.add_trace(
                go.Scatter(
                    x=[r["flipper_length_mm"] for r in bubble_points],
                    y=[r["bill_length_mm"] for r in bubble_points],
                    mode="markers",
                    name=f"{sp} · {sex}",
                    marker=dict(
                        size=[r["body_mass_g"] / 300 for r in bubble_points],
                        symbol=symbol,
                        opacity=0.7,
                    ),
                    text=[f"{r['island']}, {r['year']}" for r in bubble_points],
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
    return (tabs,)


@app.cell
def _(hero, metrics, mo, sidebar, tabs):
    main = mo.vstack([hero, metrics, tabs], gap=0.5)
    mo.hstack([sidebar, main], widths=[1, 3], gap=1, align="start")
    return


@app.cell
def _(mo):
    comment_box = mo.ui.text_area(
        placeholder="Share an observation about the data…",
        label="Add a comment",
        full_width=True,
    )
    author_box = mo.ui.text(placeholder="Your name", label="Name")
    return author_box, comment_box


@app.cell
def _(mo):
    get_comments, set_comments = mo.state([])
    return get_comments, set_comments


@app.cell
def _(author_box, comment_box, datetime, mo, set_comments):
    def add_comment(_):
        if comment_box.value.strip():
            set_comments(
                lambda comments: comments
                + [
                    {
                        "author": author_box.value.strip() or "Anonymous",
                        "text": comment_box.value.strip(),
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    }
                ]
            )

    post = mo.ui.button(label="Post comment", kind="success", on_click=add_comment)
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
