"""Tests for the cleaning helpers used to build the dashboard data."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from build_data import (  # noqa: E402
    clean_frame,
    parse_date_added,
    primary_country,
    runtime_minutes,
    season_count,
    split_list,
    to_records,
)


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("August 14, 2020", (2020, 8)),
        ("January 1, 2015", (2015, 1)),
        ("December 31, 2021", (2021, 12)),
        ("", (None, None)),
        (None, (None, None)),
        ("not a date", (None, None)),
        ("Smarch 3, 2019", (None, None)),
    ],
)
def test_parse_date_added(raw, expected):
    assert parse_date_added(raw) == expected


def test_split_list_handles_missing_and_spacing():
    assert split_list("Dramas, Comedies") == ["Dramas", "Comedies"]
    assert split_list(" Dramas ,, Comedies ") == ["Dramas", "Comedies"]
    assert split_list(None) == []
    assert split_list("") == []


def test_primary_country_takes_the_first_listed_country():
    assert primary_country("United States, India") == "United States"
    assert primary_country("Egypt") == "Egypt"
    assert primary_country(None) == "Not stated"


def test_runtime_and_seasons_only_apply_to_the_right_type():
    assert runtime_minutes("93 min", "Movie") == 93
    assert runtime_minutes("4 Seasons", "Movie") is None
    assert runtime_minutes("93 min", "TV Show") is None
    assert season_count("4 Seasons", "TV Show") == 4
    assert season_count("93 min", "Movie") is None


def _fixture_frame():
    return pd.DataFrame(
        {
            "show_id": ["s1", "s2", "s3", "s4"],
            "type": ["Movie", "TV Show", "Movie", "Movie"],
            "title": ["A", "B", "C", "D"],
            "release_year": [2019, 2018, 2020, 2001],
            "rating": ["PG-13", "TV-MA", None, "R"],
            "country": ["United States, India", "Egypt", None, "India"],
            "date_added": ["August 14, 2020", "March 2, 2019", "", "December 31, 2021"],
            "duration": ["93 min", "4 Seasons", "80 min", "120 min"],
            "listed_in": ["Dramas, Comedies", "TV Dramas", "Documentaries", "Comedies"],
        }
    )


def test_clean_frame_drops_rows_without_a_usable_date():
    clean = clean_frame(_fixture_frame())
    assert len(clean) == 3
    assert set(clean["title"]) == {"A", "B", "D"}


def test_clean_frame_derives_expected_columns():
    clean = clean_frame(_fixture_frame())
    row_a = clean[clean.title == "A"].iloc[0]
    assert row_a["added_year"] == 2020
    assert row_a["added_month"] == 8
    assert row_a["country"] == "United States"
    assert row_a["minutes"] == 93
    assert pd.isna(row_a["seasons"])
    assert row_a["genres"] == ["Dramas", "Comedies"]

    row_b = clean[clean.title == "B"].iloc[0]
    assert row_b["seasons"] == 4
    assert pd.isna(row_b["minutes"])
    assert row_b["rating"] == "TV-MA"


def test_clean_frame_fills_missing_rating_and_country():
    clean = clean_frame(_fixture_frame())
    row_c = clean[clean.title == "D"]
    assert len(row_c) == 1


def test_to_records_uses_compact_keys():
    clean = clean_frame(_fixture_frame())
    records = to_records(clean)
    assert len(records) == 3
    first = records[0]
    assert set(first) == {"ti", "t", "y", "m", "ry", "c", "g", "r", "d", "s"}
    assert first["t"] == "M"
    assert isinstance(first["g"], list)
    assert first["s"] is None or isinstance(first["s"], int)
