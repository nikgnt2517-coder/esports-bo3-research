#!/usr/bin/env python3
"""Archive OpenDota professional match summaries for later BO3 reconstruction.

series_type=1 combines BO2 and BO3; BO3 classification requires separate validation.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.opendota.com/api/proMatches"
FIELDS = (
    "match_id", "duration", "start_time", "radiant_team_id", "radiant_name",
    "dire_team_id", "dire_name", "leagueid", "league_name", "series_id",
    "series_type", "radiant_score", "dire_score", "radiant_win", "version",
)


def iso_date(unix_seconds: int) -> str:
    return datetime.fromtimestamp(unix_seconds, tz=timezone.utc).date().isoformat()


def retry_delay(error: HTTPError, attempt: int) -> float:
    header = error.headers.get("Retry-After") if error.headers else None
    if header:
        try:
            return max(1.0, float(header))
        except ValueError:
            try:
                dt = parsedate_to_datetime(header)
                return max(1.0, (dt - datetime.now(timezone.utc)).total_seconds())
            except Exception:
                pass
    return min(300.0, 30.0 * (2 ** attempt))


def fetch_page(url: str, retries: int = 8) -> list[dict]:
    for attempt in range(retries + 1):
        request = Request(url, headers={"User-Agent": "esports-bo3-research/1.0"})
        try:
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code == 429 or 500 <= exc.code < 600:
                if attempt >= retries:
                    raise
                delay = retry_delay(exc, attempt)
                print(f"OpenDota HTTP {exc.code}; retry {attempt + 1}/{retries} in {delay:.0f}s", flush=True)
                time.sleep(delay)
                continue
            raise
        except (URLError, TimeoutError):
            if attempt >= retries:
                raise
            delay = min(120.0, 15.0 * (2 ** attempt))
            print(f"Network error; retry {attempt + 1}/{retries} in {delay:.0f}s", flush=True)
            time.sleep(delay)
    raise RuntimeError("OpenDota request retries exhausted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-date", default="2020-01-01")
    parser.add_argument("--to-date", default="2026-12-31")
    parser.add_argument("--out", default="data/raw/opendota_pro_matches_2020_2026.jsonl")
    parser.add_argument("--sleep", type=float, default=3.0)
    args = parser.parse_args()

    start = datetime.strptime(args.from_date, "%Y-%m-%d").date()
    end = datetime.strptime(args.to_date, "%Y-%m-%d").date()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    cursor = None
    seen: set[int] = set()
    written = 0
    pages = 0

    with out.open("a", encoding="utf-8") as fh:
        while True:
            params = {"less_than_match_id": cursor} if cursor else {}
            url = API + (("?" + urlencode(params)) if params else "")
            batch = fetch_page(url)
            if not batch:
                break

            pages += 1
            oldest_id = min(int(row["match_id"]) for row in batch)
            stop = False
            for row in batch:
                match_id = int(row["match_id"])
                if match_id in seen:
                    continue
                seen.add(match_id)
                day = datetime.fromtimestamp(int(row["start_time"]), tz=timezone.utc).date()
                if day < start:
                    stop = True
                    continue
                if day > end:
                    continue
                record = {field: row.get(field) for field in FIELDS}
                record["date_utc"] = iso_date(int(row["start_time"]))
                record["source_url"] = f"https://www.opendota.com/matches/{match_id}"
                record["provider"] = "OpenDota"
                fh.write(json.dumps(record, ensure_ascii=False) + "\\n")
                written += 1

            fh.flush()
            if pages % 25 == 0:
                print(f"Pages: {pages}; rows saved this run: {written}; oldest match_id: {oldest_id}", flush=True)
            if stop:
                break
            if oldest_id == cursor:
                raise RuntimeError("Pagination cursor did not advance; stopping to avoid an infinite loop")
            cursor = oldest_id
            time.sleep(args.sleep)

    print(f"Saved {written} OpenDota pro-match rows to {out}")
    print("Important: series_type=1 is BO2 or BO3; do not treat it as BO3 without validation.")


if __ (name__ == "__main__"):
    main()
