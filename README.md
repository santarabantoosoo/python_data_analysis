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

`python_5_baneen/` holds an intro Python lesson for beginners: a Colab notebook
plus a slide deck served from the same Pages site.

- Notebook: https://colab.research.google.com/github/santarabantoosoo/python_data_analysis/blob/main/python_5_baneen/Python_First_Steps.ipynb
- Slides: https://santarabantoosoo.github.io/python_data_analysis/python_5_baneen/
