#!/usr/bin/env python3
"""First-pass Dota 2 series/map analysis. Candidate status is not proof of BO3."""
import argparse, csv, json, statistics
from collections import defaultdict, Counter
from pathlib import Path
FIELDS = ["series_id","match_id","date_utc","game_number","series_games","series_type","series_status","radiant_name","dire_name","league_name","radiant_score","dire_score","total_kills","duration","version","source_url"]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--out-dir",required=True)
    a=ap.parse_args(); out=Path(a.out_dir); out.mkdir(parents=True,exist_ok=True)
    rows=[]; seen=set(); bad=0
    with open(a.input,encoding="utf-8") as f:
        for line in f:
            try: r=json.loads(line)
            except Exception: bad+=1; continue
            mid=r.get("match_id")
            if not mid or mid in seen: bad+=1; continue
            seen.add(mid)
            try:
                r["_start"]=int(r.get("start_time") or 0)
                r["_series"]=str(r.get("series_id") or "")
                r["_kills"]=int(r.get("radiant_score",0))+int(r.get("dire_score",0))
            except Exception: bad+=1; continue
            if r["_series"]: rows.append(r)
    groups=defaultdict(list)
    for r in rows: groups[r["_series"]].append(r)
    detail=[]; candidates=[]; sizes=Counter(); types=Counter()
    for sid,games in groups.items():
        games.sort(key=lambda x:(x["_start"],x.get("match_id",0)))
        n=len(games); st=games[0].get("series_type")
        sizes[n]+=1; types[str(st)]+=1
        status="BO3_CANDIDATE" if st==1 and n in (2,3) else "REVIEW_REQUIRED"
        if status=="BO3_CANDIDATE": candidates.append((sid,games))
        for i,g in enumerate(games,1):
            detail.append({"series_id":sid,"match_id":g.get("match_id"),"date_utc":g.get("date_utc"),"game_number":i,"series_games":n,"series_type":st,"series_status":status,"radiant_name":g.get("radiant_name"),"dire_name":g.get("dire_name"),"league_name":g.get("league_name"),"radiant_score":g.get("radiant_score"),"dire_score":g.get("dire_score"),"total_kills":g["_kills"],"duration":g.get("duration"),"version":g.get("version"),"source_url":g.get("source_url")})
    detail.sort(key=lambda x:(x["date_utc"] or "",str(x["series_id"]),x["game_number"]))
    with open(out/"dota2_series_map_detail_provisional.csv","w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(detail)
    summary=[]
    for no in (1,2,3):
        vals=[g["_kills"] for _,games in candidates for i,g in enumerate(games,1) if i==no]
        if vals: summary.append({"game_number":no,"observations":len(vals),"mean_total_kills":round(statistics.mean(vals),3),"median_total_kills":statistics.median(vals),"min_total_kills":min(vals),"max_total_kills":max(vals)})
    with open(out/"dota2_provisional_map_summary.csv","w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["game_number","observations","mean_total_kills","median_total_kills","min_total_kills","max_total_kills"]); w.writeheader(); w.writerows(summary)
    dates=[r.get("date_utc") for r in rows if r.get("date_utc")]
    report=["# Dota 2 OpenDota archive — provisional structural audit","",f"- Unique match rows parsed: **{len(rows):,}**",f"- Duplicate/malformed rows skipped: **{bad:,}**",f"- Series groups: **{len(groups):,}**",f"- Series with 2 games: **{sizes[2]:,}**; 3 games: **{sizes[3]:,}**",f"- series_type distribution: **{dict(types)}**",f"- Candidate series (series_type=1 and exactly 2 or 3 games): **{len(candidates):,}**",f"- Candidate map rows: **{sum(len(g) for _,g in candidates):,}**",f"- Date range present: **{min(dates) if dates else 'n/a'} — {max(dates) if dates else 'n/a'}**","","## Important limitation","","Candidate status is a structural filter, not independent proof of BO3. A two-game series may be a BO2 or a BO3 sweep. Validate format against tournament/series metadata before treating these observations as confirmed BO3 or publishing inferential conclusions.","","## Provisional total-kill summary","","| Game | Observations | Mean kills | Median kills | Min | Max |","|---:|---:|---:|---:|---:|---:|"]
    for s in summary: report.append(f"| {s['game_number']} | {s['observations']} | {s['mean_total_kills']} | {s['median_total_kills']} | {s['min_total_kills']} | {s['max_total_kills']} |")
    (out/"dota2_provisional_audit.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("\n".join(report))
if __name__=="__main__": main()
