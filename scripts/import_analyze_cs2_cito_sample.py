#!/usr/bin/env python3
"""Import and audit Cito-GG public 30-day CS2 sample. CS:GO is excluded by source scope."""
import csv, io, json, statistics, urllib.request
from pathlib import Path
from collections import Counter, defaultdict

BASE="https://raw.githubusercontent.com/Cito-GG/cs2-dataset/main/"
FILES={"matches":"cs2_matches_30d.csv","maps":"cs2_maps_30d.csv"}
def get_csv(name):
    req=urllib.request.Request(BASE+name,headers={"User-Agent":"esports-bo3-research/1.0"})
    with urllib.request.urlopen(req,timeout=60) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))
def integer(v):
    try: return int(v)
    except (TypeError,ValueError): return None
def main():
    raw=Path("data/raw/cs2_cito_30d"); raw.mkdir(parents=True,exist_ok=True)
    proc=Path("data/processed"); proc.mkdir(parents=True,exist_ok=True)
    downloaded={}
    for key,name in FILES.items():
        req=urllib.request.Request(BASE+name,headers={"User-Agent":"esports-bo3-research/1.0"})
        with urllib.request.urlopen(req,timeout=60) as r: payload=r.read()
        (raw/name).write_bytes(payload)
        downloaded[key]=list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    matches={m["match_id"]:m for m in downloaded["matches"]}
    maps_by_match=defaultdict(list)
    for m in downloaded["maps"]: maps_by_match[m["match_id"]].append(m)
    rows=[]; excluded=Counter(); formats=Counter(); map_status=Counter()
    for mid,match in matches.items():
        if integer(match.get("best_of"))!=3:
            excluded["not_best_of_3_or_unknown"]+=1; continue
        if match.get("status")!="completed":
            excluded["series_not_completed"]+=1; continue
        for mp in sorted(maps_by_match.get(mid,[]),key=lambda x:integer(x.get("map_number")) or 0):
            no=integer(mp.get("map_number")); status=mp.get("status","")
            map_status[status]+=1
            if no not in (1,2): continue
            s1=integer(mp.get("team1_score")); s2=integer(mp.get("team2_score"))
            if status!="completed" or s1 is None or s2 is None:
                excluded["map_missing_final_score_or_not_completed"]+=1; continue
            total=s1+s2
            if total<=0 or s1<0 or s2<0:
                excluded["invalid_round_total"]+=1; continue
            rows.append({"match_id":mid,"match_date":match.get("starts_at") or match.get("match_date"),"event_name":match.get("event_name"),"stage_name":match.get("stage_name"),"best_of":3,"team1":match.get("team1_name"),"team2":match.get("team2_name"),"map_number":no,"map_name":mp.get("map_name"),"team1_rounds":s1,"team2_rounds":s2,"total_rounds":total,"map_status":status,"quality_flags":mp.get("quality_flags","")})
    rows.sort(key=lambda x:(x["match_date"] or "",x["match_id"],x["map_number"]))
    out=proc/"cs2_cito_30d_bo3_maps.csv"
    with out.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ["match_id"]); w.writeheader(); w.writerows(rows)
    stats=[]
    for no in (1,2):
        vals=[r["total_rounds"] for r in rows if r["map_number"]==no]
        if vals: stats.append({"map_number":no,"observations":len(vals),"mean_total_rounds":round(statistics.mean(vals),3),"median_total_rounds":statistics.median(vals),"min_total_rounds":min(vals),"max_total_rounds":max(vals)})
    with (proc/"cs2_cito_30d_summary.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["map_number","observations","mean_total_rounds","median_total_rounds","min_total_rounds","max_total_rounds"]); w.writeheader(); w.writerows(stats)
    # Paired series difference, only series with both maps observed.
    pair=defaultdict(dict)
    for r in rows: pair[r["match_id"]][r["map_number"]]=r["total_rounds"]
    diffs=[v[2]-v[1] for v in pair.values() if 1 in v and 2 in v]
    paired={"paired_series":len(diffs),"mean_map2_minus_map1":round(statistics.mean(diffs),3),"median_difference":statistics.median(diffs),"map2_higher_share":round(sum(x>0 for x in diffs)/len(diffs),4),"map2_lower_share":round(sum(x<0 for x in diffs)/len(diffs),4),"equal_share":round(sum(x==0 for x in diffs)/len(diffs),4)} if diffs else {}
    (proc/"cs2_cito_30d_paired.json").write_text(json.dumps(paired,indent=2),encoding="utf-8")
    report=["# CS2 Cito-GG 30-day sample audit","","- Source: Cito-GG public 30-day rolling sample (CC BY 4.0, attribution required).","- Scope: CS2 only; series filtered to completed BO3; CS:GO is not included.","- Sample period stated by source: 2026-10-29 to 2026-11-28.",f"- Series rows downloaded: **{len(matches):,}**",f"- Map rows downloaded: **{len(downloaded['maps']):,}**",f"- Valid completed BO3 map 1/2 rows: **{len(rows):,}**",f"- Exclusions: **{dict(excluded)}**",f"- Map status counts: **{dict(map_status)}**","","## Total rounds by map number","","| Map | Observations | Mean rounds | Median | Min | Max |","|---:|---:|---:|---:|---:|---:|"]
    for s in stats: report.append(f"| {s['map_number']} | {s['observations']} | {s['mean_total_rounds']} | {s['median_total_rounds']} | {s['min_total_rounds']} | {s['max_total_rounds']} |")
    if paired: report += ["","## Paired map 2 vs map 1",f"- Paired BO3 series: **{paired['paired_series']:,}**",f"- Mean within-series difference: **{paired['mean_map2_minus_map1']:+.3f} rounds**",f"- Median difference: **{paired['median_difference']:+.1f}**",f"- Map 2 higher / lower / equal: **{paired['map2_higher_share']:.1%} / {paired['map2_lower_share']:.1%} / {paired['equal_share']:.1%}**"]
    report += ["","## Limitations","","This is a 30-day sample only, not a historical CS2 archive. It is suitable for validating ingestion and the map-2 analysis pipeline, not for drawing conclusions about 2023-2026. A full historical dataset requires a separately licensed archive or API access.",""]
    Path("reports/cs2_sample_quality_check_2026-12-21.md").write_text("\n".join(report),encoding="utf-8")
    print("\n".join(report))
if __name__=="__main__": main()

# Pipeline trigger: refresh the public rolling sample on repository changes.

# Trigger a fresh import after enabling safe rebased commits.
