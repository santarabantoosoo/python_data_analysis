# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo>=0.20",
#     "polars>=1.0",
#     "altair>=5.0",
#     "pandas>=2.0",
#     "pyarrow>=14.0",
#     "ipython>=8.0",
# ]
# ///

import marimo

__generated_with = "0.20.4"
app = marimo.App(width="full", app_title="Citi Bike · September 2024")


@app.cell
def _():
    import marimo as mo
    import polars as pl
    import altair as alt
    import io
    import sys
    from datetime import datetime
    from pathlib import Path

    _ = alt.data_transformers.disable_max_rows()
    return Path, alt, datetime, io, mo, pl, sys


@app.cell
def _():
    import math

    def haversine(lat1, lon1, lat2, lon2):
        r = 6371.0
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dp = math.radians(lat2 - lat1)
        dl = math.radians(lon2 - lon1)
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return 2 * r * math.asin(math.sqrt(a))

    return (haversine,)


@app.cell
async def _(Path, haversine, io, pl, sys):
    schema = {"start_station_id": pl.Utf8, "end_station_id": pl.Utf8}
    if sys.platform == "emscripten":
        from pyodide.http import pyfetch

        response = await pyfetch("data/citibike_sample.csv")
        raw = pl.read_csv(io.BytesIO(await response.bytes()), schema_overrides=schema)
    else:
        raw = pl.read_csv(Path(__file__).parent / "data" / "citibike_sample.csv", schema_overrides=schema)
    rides = (
        raw.with_columns(
            pl.col("started_at").str.to_datetime(),
            pl.col("ended_at").str.to_datetime(),
        )
        .with_columns(
            duration_min=(pl.col("ended_at") - pl.col("started_at")).dt.total_seconds() / 60,
            hour=pl.col("started_at").dt.hour(),
            weekday=pl.col("started_at").dt.strftime("%a"),
            weekday_num=pl.col("started_at").dt.weekday(),
            day=pl.col("started_at").dt.day(),
            rider=pl.col("member_casual").str.to_titlecase(),
            bike=pl.col("rideable_type").str.replace("_", " ").str.to_titlecase(),
        )
        .with_columns(
            distance_km=pl.struct(["start_lat", "start_lng", "end_lat", "end_lng"]).map_elements(
                lambda s: haversine(s["start_lat"], s["start_lng"], s["end_lat"], s["end_lng"]),
                return_dtype=pl.Float64,
            ),
        )
        .filter(pl.col("duration_min").is_between(1, 120))
    )
    return (rides,)


@app.cell
def _(mo, rides):
    rider_filter = mo.ui.multiselect(
        options=sorted(rides["rider"].unique().to_list()),
        value=sorted(rides["rider"].unique().to_list()),
        label="Rider type",
    )
    bike_filter = mo.ui.multiselect(
        options=sorted(rides["bike"].unique().to_list()),
        value=sorted(rides["bike"].unique().to_list()),
        label="Bike type",
    )
    duration_filter = mo.ui.range_slider(
        start=1, stop=120, step=1, value=[1, 120], label="Trip length (minutes)"
    )
    return bike_filter, duration_filter, rider_filter


@app.cell
def _(bike_filter, duration_filter, mo, rider_filter):
    mo.hstack(
        [rider_filter, bike_filter, duration_filter],
        justify="start",
        gap=2,
        wrap=True,
    )
    return


@app.cell
def _(bike_filter, duration_filter, pl, rider_filter, rides):
    lo, hi = duration_filter.value
    filtered = rides.filter(
        pl.col("rider").is_in(rider_filter.value),
        pl.col("bike").is_in(bike_filter.value),
        pl.col("duration_min").is_between(lo, hi),
    )
    return (filtered,)


@app.cell
def _(filtered, mo):
    n = filtered.height
    mean_min = round(filtered["duration_min"].mean() or 0, 1)
    med_km = round(filtered["distance_km"].median() or 0, 2)
    member_share = round(
        100 * filtered.filter(filtered["rider"] == "Member").height / max(n, 1), 1
    )
    mo.hstack(
        [
            mo.stat(value=f"{n:,}", label="Rides", caption="after filters"),
            mo.stat(value=f"{mean_min}", label="Avg duration", caption="minutes"),
            mo.stat(value=f"{med_km}", label="Median distance", caption="km, start to end"),
            mo.stat(value=f"{member_share}%", label="Members", caption="share of rides"),
        ],
        justify="start",
        gap=3,
        wrap=True,
    )
    return


@app.cell
def _(mo):
    numeric_var = mo.ui.dropdown(
        options={
            "Trip duration (min)": "duration_min",
            "Distance (km)": "distance_km",
            "Hour of day": "hour",
        },
        value="Trip duration (min)",
        label="Variable",
    )
    bins = mo.ui.slider(5, 60, value=30, label="Bins")
    return bins, numeric_var


@app.cell
def _(alt, bins, filtered, mo, numeric_var):
    col = numeric_var.value
    hist = (
        alt.Chart(filtered)
        .mark_bar(color="#7dd3fc", opacity=0.85)
        .encode(
            alt.X(f"{col}:Q", bin=alt.Bin(maxbins=bins.value), title=numeric_var.selected_key),
            alt.Y("count()", title="Rides"),
            tooltip=[alt.Tooltip("count()", title="Rides")],
        )
        .properties(height=280)
    )
    box = (
        alt.Chart(filtered)
        .mark_boxplot(color="#fbbf24", extent="min-max", size=40)
        .encode(x=alt.X(f"{col}:Q", title=numeric_var.selected_key))
        .properties(height=90)
    )
    cat_bar = (
        alt.Chart(filtered)
        .mark_bar(color="#a78bfa")
        .encode(
            x=alt.X("weekday:N", sort=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], title="Weekday"),
            y=alt.Y("count()", title="Rides"),
        )
        .properties(height=220)
    )
    univariate_view = mo.vstack(
        [
            mo.md("### Distribution of one variable"),
            numeric_var,
            bins,
            mo.hstack([hist, box], justify="start", gap=2, wrap=True),
            mo.md("### Rides by weekday"),
            cat_bar,
        ],
        gap=1.5,
    )
    return (univariate_view,)


@app.cell
def _(alt, filtered, mo):
    x_var = mo.ui.dropdown(
        options={"Trip duration (min)": "duration_min", "Distance (km)": "distance_km", "Hour of day": "hour"},
        value="Distance (km)",
        label="X axis",
    )
    y_var = mo.ui.dropdown(
        options={"Trip duration (min)": "duration_min", "Distance (km)": "distance_km", "Hour of day": "hour"},
        value="Trip duration (min)",
        label="Y axis",
    )
    color_by = mo.ui.dropdown(
        options={"Rider type": "rider", "Bike type": "bike", "Weekday": "weekday"},
        value="Rider type",
        label="Color by",
    )
    return color_by, x_var, y_var


@app.cell
def _(alt, color_by, filtered, mo, x_var, y_var):
    scatter = (
        alt.Chart(filtered.sample(n=min(filtered.height, 2500), seed=7))
        .mark_circle(size=40, opacity=0.5)
        .encode(
            x=alt.X(f"{x_var.value}:Q", title=x_var.selected_key),
            y=alt.Y(f"{y_var.value}:Q", title=y_var.selected_key),
            color=alt.Color(f"{color_by.value}:N", scale=alt.Scale(scheme="tableau10")),
            tooltip=[color_by.value, x_var.value, y_var.value],
        )
        .properties(height=380)
    )
    trend = scatter.transform_regression(x_var.value, y_var.value).mark_line(color="#f8fafc", strokeWidth=2)
    grouped = (
        alt.Chart(filtered)
        .mark_boxplot(extent="min-max")
        .encode(
            x=alt.X(f"{color_by.value}:N", title=color_by.selected_key),
            y=alt.Y("duration_min:Q", title="Trip duration (min)"),
            color=alt.Color(f"{color_by.value}:N", legend=None, scale=alt.Scale(scheme="tableau10")),
        )
        .properties(height=380)
    )
    bivariate_view = mo.vstack(
        [
            mo.md("### Relationship between two variables"),
            mo.hstack([x_var, y_var, color_by], justify="start", gap=2, wrap=True),
            mo.hstack([scatter + trend, grouped], justify="start", gap=2, wrap=True),
        ],
        gap=1.5,
    )
    return (bivariate_view,)


@app.cell
def _(alt, filtered, mo):
    heat_cols = ["duration_min", "distance_km", "hour", "weekday_num"]
    corr_df = filtered.select(heat_cols).to_pandas().corr().reset_index().melt(
        id_vars="index", var_name="col", value_name="r"
    )
    heat = (
        alt.Chart(corr_df)
        .mark_rect()
        .encode(
            x=alt.X("index:N", title=None),
            y=alt.Y("col:N", title=None),
            color=alt.Color("r:Q", scale=alt.Scale(scheme="redblue", domain=[-1, 1]), title="Pearson r"),
            tooltip=["index", "col", alt.Tooltip("r:Q", format=".2f")],
        )
        .properties(height=280, width=280)
    )
    heat_labels = heat.mark_text(fontSize=12).encode(
        text=alt.Text("r:Q", format=".2f"),
        color=alt.value("#0f172a"),
    )
    bubble = (
        alt.Chart(filtered.sample(n=min(filtered.height, 2000), seed=3))
        .mark_circle(opacity=0.45)
        .encode(
            x=alt.X("hour:O", title="Start hour"),
            y=alt.Y("weekday:N", sort=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], title=None),
            size=alt.Size("mean(duration_min):Q", title="Avg minutes", scale=alt.Scale(range=[20, 600])),
            color=alt.Color("rider:N", scale=alt.Scale(scheme="tableau10")),
            tooltip=["rider", "weekday", "hour"],
        )
        .properties(height=280, width=560)
    )
    multivariate_view = mo.vstack(
        [
            mo.md("### Several variables at once"),
            mo.hstack(
                [
                    mo.vstack([mo.md("**Correlations**"), heat + heat_labels]),
                    mo.vstack([mo.md("**Hour × weekday × rider**"), bubble]),
                ],
                justify="start",
                gap=3,
                wrap=True,
            ),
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
def _(author_box, comment_box, datetime, get_comments, mo, post, set_comments):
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
