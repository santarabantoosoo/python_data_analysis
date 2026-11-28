import csv
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Palmer Penguins", page_icon="🐧", layout="wide")

DATA = Path(__file__).parent / "public" / "penguins.csv"

MEASURES = {
    "Bill length (mm)": "bill_length_mm",
    "Bill depth (mm)": "bill_depth_mm",
    "Flipper length (mm)": "flipper_length_mm",
    "Body mass (g)": "body_mass_g",
}
NUMERIC = list(MEASURES.values())
PALETTE = ["#f59e0b", "#38bdf8", "#c084fc"]


@st.cache_data
def load_penguins() -> pd.DataFrame:
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    df = pd.DataFrame(rows)
    df = df[df["bill_length_mm"].notna() & (df["bill_length_mm"] != "") & (df["bill_length_mm"] != "NA")]
    for col in NUMERIC:
        df[col] = df[col].astype(float)
    df["year"] = df["year"].astype(int)
    return df.reset_index(drop=True)


penguins = load_penguins()

st.title("Palmer Penguins")
st.caption(
    "344 penguins from three species on three islands in the Palmer Archipelago, Antarctica."
)

with st.sidebar:
    st.header("Filters")
    species = st.multiselect(
        "Species", sorted(penguins["species"].unique()), default=sorted(penguins["species"].unique())
    )
    islands = st.multiselect(
        "Island", sorted(penguins["island"].unique()), default=sorted(penguins["island"].unique())
    )
    lo, hi = st.slider(
        "Body mass (g)",
        min_value=2500,
        max_value=6500,
        value=(2500, 6500),
        step=50,
    )

df = penguins[
    penguins["species"].isin(species)
    & penguins["island"].isin(islands)
    & penguins["body_mass_g"].between(lo, hi)
]

n = len(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Penguins", f"{n:,}")
c2.metric("Avg body mass", f"{df['body_mass_g'].mean():,.0f} g" if n else "—")
c3.metric("Avg flipper length", f"{df['flipper_length_mm'].mean():.1f} mm" if n else "—")
c4.metric("Female", f"{(df['sex'] == 'female').mean():.0%}" if n else "—")

if n == 0:
    st.warning("No penguins match these filters. Widen the species, island, or body mass range.")
    st.stop()

uni_tab, bi_tab, multi_tab = st.tabs(["Univariate", "Bivariate", "Multivariate"])

with uni_tab:
    st.subheader("Distribution of one measurement")
    col_a, col_b = st.columns([2, 1])
    measure_label = col_a.selectbox("Variable", list(MEASURES.keys()), index=3)
    bins = col_b.slider("Bins", 5, 60, 25)
    col = MEASURES[measure_label]

    left, right = st.columns(2)
    hist = px.histogram(
        df,
        x=col,
        color="species",
        nbins=bins,
        barmode="overlay",
        opacity=0.75,
        labels={col: measure_label},
        template="plotly_dark",
        color_discrete_sequence=PALETTE,
    )
    hist.update_layout(height=360, margin=dict(l=10, r=10, t=30, b=10))
    left.plotly_chart(hist, use_container_width=True)

    box = px.box(
        df,
        x=col,
        y="species",
        color="species",
        points="all",
        labels={col: measure_label, "species": ""},
        template="plotly_dark",
        color_discrete_sequence=PALETTE,
    )
    box.update_layout(height=360, margin=dict(l=10, r=10, t=30, b=10), showlegend=False)
    right.plotly_chart(box, use_container_width=True)

    st.subheader("Count by species and sex")
    counts = px.histogram(
        df,
        x="species",
        color="sex",
        barmode="group",
        labels={"species": "", "count": "Penguins"},
        template="plotly_dark",
        color_discrete_sequence=["#94a3b8", "#f472b6"],
    )
    counts.update_layout(height=320, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(counts, use_container_width=True)

with bi_tab:
    st.subheader("Relationship between two measurements")
    c_x, c_y, c_color = st.columns(3)
    x_label = c_x.selectbox("X axis", list(MEASURES.keys()), index=2)
    y_label = c_y.selectbox("Y axis", list(MEASURES.keys()), index=3)
    color_by = c_color.selectbox("Color by", ["species", "island", "sex"], index=0)
    x, y = MEASURES[x_label], MEASURES[y_label]

    scatter = px.scatter(
        df,
        x=x,
        y=y,
        color=color_by,
        hover_data=["species", "island", "sex"],
        labels={x: x_label, y: y_label},
        template="plotly_dark",
        color_discrete_sequence=PALETTE,
    )
    slope, intercept = np.polyfit(df[x], df[y], 1)
    x_line = np.array([df[x].min(), df[x].max()])
    scatter.add_scatter(
        x=x_line,
        y=slope * x_line + intercept,
        mode="lines",
        line=dict(color="#f8fafc", width=2, dash="dot"),
        name="Overall trend",
    )
    scatter.update_layout(height=460, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(scatter, use_container_width=True)

with multi_tab:
    st.subheader("Several measurements at once")
    st.markdown("**Correlations between all four measurements**")
    corr = df[NUMERIC].corr()
    labels = list(MEASURES.keys())
    corr.index = labels
    corr.columns = labels
    heat = px.imshow(
        corr,
        text_auto=".2f",
        zmin=-1,
        zmax=1,
        color_continuous_scale="RdBu_r",
        template="plotly_dark",
        labels={"color": "Pearson r"},
    )
    heat.update_layout(height=440, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(heat, use_container_width=True)

    st.markdown("**Flipper vs bill length, sized by body mass, by species and sex**")
    bubble = px.scatter(
        df,
        x="flipper_length_mm",
        y="bill_length_mm",
        size="body_mass_g",
        color="species",
        symbol="sex",
        facet_col="island",
        hover_data=["sex", "year"],
        labels={
            "flipper_length_mm": "Flipper length (mm)",
            "bill_length_mm": "Bill length (mm)",
            "body_mass_g": "Body mass (g)",
        },
        template="plotly_dark",
        color_discrete_sequence=PALETTE,
    )
    bubble.update_layout(height=460, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(bubble, use_container_width=True)

st.divider()
st.subheader("Comments")

if "comments" not in st.session_state:
    st.session_state.comments = []

with st.form("comment_form", clear_on_submit=True):
    author = st.text_input("Name", placeholder="Your name")
    text = st.text_area("Add a comment", placeholder="Share an observation about the data…")
    submitted = st.form_submit_button("Post comment", type="primary")
    if submitted and text.strip():
        st.session_state.comments.append(
            {
                "author": author.strip() or "Anonymous",
                "text": text.strip(),
                "time": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
            }
        )

if not st.session_state.comments:
    st.caption("No comments yet. Be the first to share an observation.")
for c in reversed(st.session_state.comments):
    with st.container(border=True):
        st.markdown(f"**{c['author']}** · {c['time']}")
        st.write(c["text"])
