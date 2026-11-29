#!/usr/bin/env python3
"""Record a compact per-ISO-week snapshot of data/catalog.json.

Each run overwrites the file for the catalog's ISO week (data/weekly/YYYY-Www.json),
so the last run of a week holds that week's closing state. The website compares
consecutive snapshots to publish week-over-week Movers reports and an RSS feed.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


def iso_week(generated_at: str) -> str:
    dt = datetime.strptime(generated_at, "%Y-%m-%dT%H:%M:%SZ")
    year, week, _ = dt.isocalendar()
    return f"{year}-W{week:02d}"


def build_snapshot(catalog: dict) -> dict:
    generated_at = catalog["generated_at"]
    entries = {}
    for e in catalog.get("entries", []):
        gh = e.get("github") or {}
        entries[e["id"]] = {
            "name": e["name"],
            "category": e["category"],
            "stars": gh.get("stars") if isinstance(gh.get("stars"), int) else None,
            "archived": bool(gh.get("archived")),
        }
    return {
        "schema_version": 1,
        "week": iso_week(generated_at),
        "generated_at": generated_at,
        "entries": dict(sorted(entries.items())),
    }


def write_index(weekly_dir: Path) -> list[str]:
    weeks = sorted(p.stem for p in weekly_dir.glob("[0-9][0-9][0-9][0-9]-W[0-9][0-9].json"))
    (weekly_dir / "index.json").write_text(
        json.dumps({"schema_version": 1, "weeks": weeks}, indent=2) + "\n", encoding="utf-8"
    )
    return weeks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalog", type=Path, default=Path("data/catalog.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/weekly"))
    args = parser.parse_args()

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    snapshot = build_snapshot(catalog)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    out = args.output_dir / f"{snapshot['week']}.json"
    out.write_text(json.dumps(snapshot, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    weeks = write_index(args.output_dir)
    print(f"Wrote {out} ({len(snapshot['entries'])} entries); {len(weeks)} weekly snapshot(s) indexed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
