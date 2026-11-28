# Citi Bike Dashboard · September 2024

An interactive [marimo](https://marimo.io) dashboard for exploring a sample of
Citi Bike trips from New York City, September 2024.

## Tabs

- **Univariate:** distribution of trip duration, distance, or start hour, with a
  box plot and rides per weekday.
- **Bivariate:** scatter plot with a regression line for any two numeric
  variables, colored by rider or bike type, and a box plot grouped by category.
- **Multivariate:** correlation heatmap across numeric variables, and a bubble
  chart of hour × weekday × rider, sized by average trip duration.

A filter bar (rider type, bike type, trip length) drives every chart, and a
comments section at the bottom lets you leave notes on the data.

## Run it

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv run marimo run citibike_dashboard.py   # app view
uv run marimo edit citibike_dashboard.py  # edit mode
```

## Data

`data/citibike_sample.csv` is a sample of about 7,900 rides drawn from the
public Citi Bike trip data for September 2024 (source: `s3.amazonaws.com/tripdata`).
The sample was taken from several points in the monthly file so the dates and
stations are spread across the month. Rides with missing coordinates were dropped.
Trips longer than 120 minutes are excluded from the dashboard.
