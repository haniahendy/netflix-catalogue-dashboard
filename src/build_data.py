"""Clean the Netflix titles table and write the dashboard's data file.

The raw CSV is the Kaggle "Netflix Movies and TV Shows" table (shivamb/
netflix-shows, CC0). Run:

    python src/build_data.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "netflix_titles.csv"
CLEAN = ROOT / "data" / "netflix_clean.csv"
DATA_JSON = ROOT / "dashboard" / "data.json"

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
}

MIN_YEAR = 2008
MAX_YEAR = 2021


def parse_date_added(value):
    """'August 14, 2020' -> (2020, 8). Missing or unparseable -> (None, None)."""
    if not isinstance(value, str) or not value.strip():
        return None, None
    match = re.match(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", value.strip())
    if not match:
        return None, None
    month_name, _day, year = match.groups()
    month = MONTHS.get(month_name.lower())
    if month is None:
        return None, None
    return int(year), month


def split_list(value):
    """'Dramas, Comedies' -> ['Dramas', 'Comedies']."""
    if not isinstance(value, str) or not value.strip():
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def primary_country(value):
    """First country listed, which is the production country in this table."""
    countries = split_list(value)
    return countries[0] if countries else "Not stated"


def runtime_minutes(value, kind):
    """Movie duration in minutes; None for TV shows."""
    if kind != "Movie":
        return None
    match = re.match(r"(\d+)\s*min", str(value))
    return int(match.group(1)) if match else None


def season_count(value, kind):
    """Number of seasons for TV shows; None for movies."""
    if kind != "TV Show":
        return None
    match = re.match(r"(\d+)", str(value))
    return int(match.group(1)) if match else None


def clean_frame(df):
    out = pd.DataFrame(
        {
            "show_id": df["show_id"],
            "title": df["title"].fillna(""),
            "type": df["type"],
            "release_year": pd.to_numeric(df["release_year"], errors="coerce"),
            "rating": df["rating"].fillna("Not rated"),
            "country": df["country"].map(primary_country),
            "genres": df["listed_in"].map(split_list),
        }
    )
    parsed = df["date_added"].map(parse_date_added)
    out["added_year"] = [p[0] for p in parsed]
    out["added_month"] = [p[1] for p in parsed]
    out["minutes"] = [runtime_minutes(d, t) for d, t in zip(df["duration"], df["type"])]
    out["seasons"] = [season_count(d, t) for d, t in zip(df["duration"], df["type"])]
    out = out[out["added_year"].notna()].copy()
    out["added_year"] = out["added_year"].astype(int)
    out["added_month"] = out["added_month"].astype(int)
    return out.reset_index(drop=True)


def to_records(clean):
    """Compact records for the dashboard (short keys keep the JSON small)."""
    records = []
    for row in clean.itertuples(index=False):
        records.append(
            {
                "ti": row.title,
                "t": "M" if row.type == "Movie" else "T",
                "y": int(row.added_year),
                "m": int(row.added_month),
                "ry": int(row.release_year) if pd.notna(row.release_year) else None,
                "c": row.country,
                "g": row.genres[:3],
                "r": row.rating,
                "d": int(row.minutes) if pd.notna(row.minutes) else None,
                "s": int(row.seasons) if pd.notna(row.seasons) else None,
            }
        )
    return records


def main():
    raw = pd.read_csv(RAW)
    clean = clean_frame(raw)
    clean.to_csv(CLEAN, index=False)
    DATA_JSON.parent.mkdir(exist_ok=True)
    DATA_JSON.write_text(
        json.dumps(
            {
                "source": "Kaggle: Netflix Movies and TV Shows (shivamb/netflix-shows), CC0",
                "rows": int(len(clean)),
                "years": [int(clean.added_year.min()), int(clean.added_year.max())],
                "records": to_records(clean),
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    print(f"raw rows: {len(raw)}  usable rows: {len(clean)}")
    print(f"added-year range: {clean.added_year.min()}-{clean.added_year.max()}")
    print(clean.type.value_counts().to_dict())
    print("top countries:", clean.country.value_counts().head(5).to_dict())
    print(f"wrote {CLEAN.relative_to(ROOT)} and {DATA_JSON.relative_to(ROOT)} "
          f"({DATA_JSON.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
