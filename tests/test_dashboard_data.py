"""Checks on the generated dashboard payload, when it exists."""

import json
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "dashboard" / "data.json"


@pytest.mark.skipif(not DATA.exists(), reason="run src/build_data.py first")
def test_payload_shape():
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    assert payload["rows"] == len(payload["records"])
    assert payload["years"] == [2008, 2021]
    assert payload["rows"] > 5000


@pytest.mark.skipif(not DATA.exists(), reason="run src/build_data.py first")
def test_records_are_well_formed():
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    years = set(range(payload["years"][0], payload["years"][1] + 1))
    for r in payload["records"]:
        assert r["t"] in {"M", "T"}
        assert r["y"] in years
        assert 1 <= r["m"] <= 12
        assert isinstance(r["c"], str) and r["c"]
        assert isinstance(r["g"], list) and len(r["g"]) <= 3
        if r["t"] == "M":
            assert r["d"] is None or r["d"] > 0
        else:
            assert r["s"] is None or r["s"] > 0
