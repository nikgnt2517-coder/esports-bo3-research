#!/usr/bin/env python3
"""Archive OpenDota professional match summaries for later BO3 reconstruction.

This script deliberately stores source rows without declaring series_type=1 to be BO3:
OpenDota's series_type=1 combines Best-of-2 and Best-of-3. BO3 classification must
be resolved using tournament/series metadata in a separate audited step.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

API = "https://api.opendota.com/api/proMatches"
FIELDS = (
    "match_id", "duration", "start_time", "radiant_team_id", "radiant_name",
    "dire_team_id", "dire_name", "leagueid", "league_name", "series_id",
    "series_type", "radiant_score", "dire_score", "radiant_win", "version",
)


def iso_date(unix_seconds: int) -> str:
    return datetime.fromtimestamp(unix_seconds, tz=timezone.utc).date().isoformat()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-date", default="2020-01-01")
    parser.add_argument("--to-date", default="2026-12-31")
    parser.add_argument("--out", default="data/raw/opendota_pro_matches_2020_2026.jsonl")
    parser.add_argument("--sleep", type=float, default=1.2)
    args = parser.parse_args()

    start = datetime.strptime(args.from_date, "%Y-%m-%d").date()
    end = datetime.strptime(args.to_date, "%Y-%m-%d").date()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    cursor = None
    seen: set[int] = set()
    written = 0

    with out.open("a", encoding="utf-8") as fh:
        while True:
            params = {"less_than_match_id": cursor} if cursor else {}
            response = session.get(API, params=params, timeout=45)
            response.raise_for_status()
            batch = response.json()
            if not batch:
                break

            oldest_id = min(int(row["match_id"]) for row in batch)
            page_dates = []
            stop = False
            for row in batch:
                match_id = int(row["match_id"])
                if match_id in seen:
                    continue
                seen.add(match_id)
                day = datetime.fromtimestamp(
                    int(row["start_time"]), tz=timezone.utc
                ).date()
                if day < start:
                    stop = True
                    continue
                if day > end:
                    continue
                record = {field: row.get(field) for field in FIELDS}
                record["date_utc"] = iso_date(int(row["start_time"]))
                record["source_url"] = f"https://www.opendota.com/matches/{match_id}"
                record["provider"] = "OpenDota"
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                written += 1

            fh.flush()
            if stop:
                break
            cursor = oldest_id
            time.sleep(args.sleep)

    print(f"Saved {written} OpenDota pro-match rows to {out}")
    print("Important: series_type=1 is BO2 or BO3; do not treat it as BO3 without validation.")


if __name__ == "__main__":
    main()
