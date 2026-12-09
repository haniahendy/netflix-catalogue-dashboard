# Netflix catalogue dashboard, 2008-2021

An interactive dashboard over every title in the Netflix catalogue: what was added each year, where it came from, what genre it sits in, and how old it was when it landed.

![The dashboard](screenshots/dashboard.png)

**Live version:** https://haniahendy.github.io/netflix-catalogue-dashboard/

## The question

Netflix's library grew from a few dozen additions a year to more than two thousand. This dashboard answers four questions a content or catalogue analyst would ask of the same table:

1. When did additions peak, and did the movie/TV balance change with them?
2. Which countries supply the catalogue, and did that mix shift as the library grew?
3. Which genres gained and lost share of each year's additions?
4. How much of the catalogue is back catalogue? How old is a title when Netflix adds it?

## What you can do with it

- Filter by **type** (movies, TV shows), by **year added** (two-handle range), by **country** and by **genre**. Every chart and KPI card follows the filters.
- Switch the country chart between **title counts** and **share of the titles in view**.
- **Click a country bar** to filter the whole dashboard to that country.
- Hover any mark for exact counts; the year chart, the genre lines and the age histogram all carry their own hover detail.

## What the data shows

All numbers below come from `python src/build_data.py` and the demo run of this repository, not from any outside summary.

- The table holds **7,777 titles** added between 2008 and 2021: 5,377 movies and 2,400 TV shows.
- Additions rose from **88 in 2015** to a peak of **2,153 in 2019**, then fell to **2,009 in 2020** (-6.7%). 2021 shows only **117** because the snapshot was taken in April 2021.
- The **United States** supplied 64.8% of 2015 additions but 38.6% of 2019 additions, while **India** reached 10.9% of 2019 additions. Over the whole table the US accounts for 37.0% of titles and India 12.3%.
- The TV share of additions does not climb in a straight line: 34.1% in 2015, 41.8% in 2016, 25.5% in 2018, 34.7% in 2020.
- Most titles are recent when added: **36.5%** were added in the same year they were released, the median movie was **1 year** old, and the 90th percentile for movies is **16 years**.
- The median movie runs **98 minutes**; the most common rating is **TV-MA** (2,861 titles).

## Data

- Source: [Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) on Kaggle, **CC0 public domain**.
- Snapshot used: the **7,787-row** copy of that table distributed with [TidyTuesday on 2021-04-20](https://github.com/rfordatascience/tidytuesday/blob/main/data/2021/2021-04-20/readme.md). The Kaggle page carries a newer, larger snapshot; this dashboard was built on the one that could be fetched without a Kaggle account.
- 10 rows have no usable `date_added` value and are dropped, leaving 7,777.
- `country` is the **first** country listed for a title, not every co-producer. 506 titles have no country listed and appear as "Not stated".
- `genre` uses the categories in the `listed_in` column; a title can carry up to three, and the genre chart counts each of them.

## Run it

```bash
pip install -r requirements.txt
python src/build_data.py        # cleans the raw CSV, writes dashboard/data.json
python src/build_dashboard.py   # inlines the data and Plotly into dashboard/index.html
open dashboard/index.html
```

`dashboard/index.html` is self-contained: the data and Plotly are inlined, so it opens offline with no server, no CDN and no account. Rebuilding after a data change is the two commands above.

Tests:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Layout

```
data/netflix_titles.csv     raw table as published
data/netflix_clean.csv      cleaned table (one row per title)
dashboard/template.html     markup, styles and the dashboard logic
dashboard/data.json         compact records the dashboard reads
dashboard/index.html        the built, self-contained dashboard
src/build_data.py           cleaning and validation
src/build_dashboard.py      build step that inlines data and Plotly
tests/                      cleaning tests and payload checks
screenshots/dashboard.png   rendered screenshot
```

## Notes and limits

- This is a 2021 snapshot, so it cannot say anything about the catalogue after April 2021.
- Co-productions are counted under their first-listed country only, which understates countries that usually appear second in the list.
- The genre chart only draws years with at least 30 additions in the current filter, because a single title is 100% of a one-title year and that reads as a trend that is not there.
