# Palmer Penguins Dashboard

An interactive [marimo](https://marimo.io) dashboard for exploring the Palmer
Penguins dataset: 344 penguins from three species (Adélie, Chinstrap, Gentoo)
on three islands in the Palmer Archipelago, Antarctica.

**Live site:** https://santarabantoosoo.github.io/python_data_analysis/

## Tabs

- **Univariate:** distribution of one measurement (bill length, bill depth,
  flipper length, or body mass) by species, with a box plot and counts by
  species and sex.
- **Bivariate:** scatter plot of any two measurements, colored by species,
  island, or sex, with an overall trend line.
- **Multivariate:** correlation heatmap across all four measurements, and a
  scatter of flipper vs bill length, sized by body mass, split by sex.

Filters for species, island, and body mass apply to every tab.

## Run it

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv run marimo run penguins_dashboard.py   # app view
uv run marimo edit penguins_dashboard.py  # edit mode
```

## Data

`data/penguins.csv` is the Palmer Penguins dataset from
[allisonhorst/palmerpenguins](https://github.com/allisonhorst/palmerpenguins).
Rows with missing measurements are dropped.

## Deployment

Pushes to `main` run `.github/workflows/pages.yml`, which exports the notebook
to a WebAssembly app with `marimo export html-wasm` and publishes it to GitHub
Pages.

## Python 5 Baneen

`python_5_baneen/` holds the Colab versions of the marimo lessons: an intro
lesson plus L4, L5, L6, the AI challenge, incomplete apps, student projects,
and the marimo UI reference, in the same order as the source notebooks.
`python_5_baneen/l7/` is the Plotly & Dash DataCamp track: eight chapter
notebooks (plus a start-here index) with bundled datasets and unsolved
exercises.

- Notebook index: [python_5_baneen/README.md](python_5_baneen/README.md)
- First lesson: https://colab.research.google.com/github/santarabantoosoo/python_data_analysis/blob/main/python_5_baneen/Python_First_Steps.ipynb
- Browsable index: https://santarabantoosoo.github.io/python_data_analysis/python_5_baneen/

To refresh a notebook from Drive and keep the repo copy output-free, run:

```bash
python scripts/strip_notebook_outputs.py --all
```

## Robot Mascot

`robot_mascot/` holds seven ordered Colab lessons: print, variables, functions,
pandas import + clean, plotly_express, user input, and an end-to-end app.

- Lesson index: [robot_mascot/README.md](robot_mascot/README.md)
- First lesson: https://colab.research.google.com/github/santarabantoosoo/python_data_analysis/blob/main/robot_mascot/01_print.ipynb
- Browsable index: https://santarabantoosoo.github.io/python_data_analysis/robot_mascot/

## Coddy Tech

`coddy_tech/` holds the class leaderboard: Budzy, Yazeed, Ammar and Hamza,
lesson progress out of 37 with best overall and best session.

- Leaderboard: https://santarabantoosoo.github.io/python_data_analysis/coddy_tech/

## Competitions

`competitions/` lists the Scratch, Python and data-science competitions worth
entering, with deadlines, age groups, cost and home-schooling rules. The table
sorts and filters in the browser; the data lives in one array at the top of the
inline script.

- Competition board: https://santarabantoosoo.github.io/python_data_analysis/competitions/
