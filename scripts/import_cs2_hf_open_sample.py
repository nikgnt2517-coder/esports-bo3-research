#!/usr/bin/env python3
"""Import the openly licensed Hugging Face CS2 demo sample and analyze BO3 map rounds."""
# Source and scope are intentionally limited to the public CC BY 4.0 sample.
import csv, statistics
from pathlib import Path
from collections import defaultdict, Counter

DATASET = "blanchon/opencs2_dataset_demo"

def norm(v):
    return str(v or "").strip().lower().replace("-", "").replace("_", "").replace(" ", "")

def main():
    from datasets import load_dataset
    out = Path("reports/cs2")
    out.mkdir(parents=True, exist_ok=True)
    ds = load_dataset(DATASET, split="train")
    rows, rejected = [], Counter()
    seen = set()
    for r in ds:
        fmt = norm(r.get("format"))
        if fmt not in {"bo3", "bestof3", "3"}:
            rejected["format_not_explicit_bo3"] += 1
            continue
        mid = str(r.get("match_id") or "").strip()
        idx, rounds = r.get("map_index"), r.get("rounds_played")
        if not mid or idx is None or rounds is None:
            rejected["missing_key_or_rounds"] += 1
            continue
        try:
            idx, rounds = int(idx), int(rounds)
        except (TypeError, ValueError):
            rejected["invalid_numeric"] += 1
            continue
        if idx < 1 or idx > 3 or rounds <= 0 or rounds > 100:
            rejected["invalid_map_index_or_rounds"] += 1
            continue
        key = (mid, idx)
        if key in seen:
            rejected["duplicate_match_map"] += 1
            continue
        seen.add(key)
        rows.append({
            "match_id": mid, "map_number": idx,
            "date_utc": str(r.get("match_date") or ""),
            "event": str(r.get("event") or ""),
            "team1": str(r.get("team1") or ""),
            "team2": str(r.get("team2") or ""),
            "team1_series_score": r.get("score1"),
            "team2_series_score": r.get("score2"),
            "map_name": str(r.get("map_name") or ""),
            "rounds_played": rounds, "format": str(r.get("format") or ""),
            "hltv_demo_id": str(r.get("hltv_demo_id") or ""),
            "match_url": str(r.get("match_url") or ""),
            "source_dataset": DATASET, "license": "CC-BY-4.0",
        })
    rows.sort(key=lambda x: (x["date_utc"], x["match_id"], x["map_number"]))
    fields = list(rows[0]) if rows else ["match_id","map_number","date_utc","event","team1","team2","team1_series_score","team2_series_score","map_name","rounds_played","format","hltv_demo_id","match_url","source_dataset","license"]
    with (out / "cs2_hf_open_bo3_map_detail.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    by_map, by_match = defaultdict(list), defaultdict(dict)
    for r in rows:
        by_map[r["map_number"]].append(r["rounds_played"])
        by_match[r["match_id"]][r["map_number"]] = r["rounds_played"]
    summary=[]
    for n, vals in sorted(by_map.items()):
        summary.append({"map_number":n,"observations":len(vals),"mean_rounds":round(statistics.mean(vals),3),"median_rounds":statistics.median(vals),"min_rounds":min(vals),"max_rounds":max(vals)})
    with (out / "cs2_hf_open_bo3_map_summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w=csv.DictWriter(f, fieldnames=["map_number","observations","mean_rounds","median_rounds","min_rounds","max_rounds"]); w.writeheader(); w.writerows(summary)
    pairs=[(v[1],v[2]) for v in by_match.values() if 1 in v and 2 in v]
    diffs=[b-a for a,b in pairs]
    dates=[r["date_utc"] for r in rows if r["date_utc"]]
    report=[
        "# CS2 — open Hugging Face BO3 demo sample","",
        f"- Dataset: https://huggingface.co/datasets/{DATASET}",
        "- License stated by dataset card: CC BY 4.0.",
        "- Only rows explicitly labeled best-of-three are retained; CS:GO is excluded.",
        f"- Retained map rows: **{len(rows):,}**",
        f"- Unique series/match IDs: **{len(by_match):,}**",
        f"- Date range: **{min(dates) if dates else 'n/a'} — {max(dates) if dates else 'n/a'}**",
        f"- Exclusions: **{dict(rejected)}**","","## Rounds by map number","","| Map | Observations | Mean rounds | Median | Min | Max |","|---:|---:|---:|---:|---:|---:|"
    ]
    for s in summary: report.append(f"| {s['map_number']} | {s['observations']} | {s['mean_rounds']} | {s['median_rounds']} | {s['min_rounds']} | {s['max_rounds']} |")
    report += ["","## Paired map 2 vs map 1",""]
    if diffs:
        report += [f"- Complete map 1/map 2 pairs: **{len(diffs):,}**",f"- Mean within-series difference (map 2 − map 1): **{statistics.mean(diffs):+.3f} rounds**",f"- Median within-series difference: **{statistics.median(diffs):+.1f} rounds**",f"- Map 2 higher/equal/lower: **{sum(x>0 for x in diffs)/len(diffs):.1%} / {sum(x==0 for x in diffs)/len(diffs):.1%} / {sum(x<0 for x in diffs)/len(diffs):.1%}**"]
    else: report.append("- No complete map 1/map 2 pairs were available.")
    report += ["","## Limitations","","- This is a small open demo-derived sample (dataset card reports about 1,990 map rows), not a full historical CS2 archive.","- Demo availability can be selective; results are not representative of all professional BO3 matches by default.","- Rows not explicitly marked BO3 are excluded.","- This is a free baseline, not a complete 2023–2026 census."]
    (out / "cs2_hf_open_bo3_audit.md").write_text("\n".join(report)+"\n", encoding="utf-8")
    print("\n".join(report))

if __name__ == "__main__":
    main()
