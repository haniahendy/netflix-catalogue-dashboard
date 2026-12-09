"""Inline the data and Plotly into one self-contained HTML file.

    python src/build_dashboard.py

Reads dashboard/template.html and dashboard/data.json, writes
dashboard/index.html. No server, no CDN: the file works offline.
"""

from __future__ import annotations

import json
from pathlib import Path

import plotly.offline as poff

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "dashboard" / "template.html"
DATA = ROOT / "dashboard" / "data.json"
OUT = ROOT / "dashboard" / "index.html"


def main():
    template = TEMPLATE.read_text(encoding="utf-8")
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    plotly_js = poff.get_plotlyjs()

    if template.count("/*__DATA__*/") != 1 or template.count("/*__PLOTLY__*/") != 1:
        raise SystemExit("template placeholders missing or duplicated")

    html = template.replace("/*__DATA__*/", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("/*__PLOTLY__*/", plotly_js)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
