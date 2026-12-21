#!/usr/bin/env python3
"""Collect CS2 finished match map results from the public BO3.gg API with provenance."""
import argparse, csv, json, statistics, time
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE="https://api.bo3.gg/api/v1/matches"
FIELDS=["match_id","match_slug","match_start_date","game","match_status","best_of_raw","best_of","tier_raw","tournament_id","tournament_name","stage","map_number","map_start_date","map_name","winner_team_id","winner_team_name","loser_team_id","loser_team_name","winner_rounds","loser_rounds","total_rounds","source_url"]
def fetch_page(offset,limit,start_date,end_date,retries=5):
    params={"scope":"widget-matches","page[offset]":offset,"page[limit]":limit,"sort":"tier_rank,-start_date","filter[matches.status][in]":"finished","filter[matches.discipline_id][eq]":1,"with":"teams,tournament,ai_predictions,games,streams","filter[matches.start_date][gt]":start_date,"filter[matches.start_date][lt]":end_date}
    url=BASE+"?"+urlencode(params)
    for attempt in range(retries):
        req=Request(url,headers={"User-Agent":"esports-bo3-research/1.0"})
        try:
            with urlopen(req,timeout=30) as resp: return json.loads(resp.read().decode("utf-8"))
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==retries-1: raise
            time.sleep(min(60,2**attempt*2))
        except (URLError,TimeoutError):
            if attempt==retries-1: raise
            time.sleep(min(30,2**attempt))
def norm_bo(v):
    if v is None: return None
    t=str(v).lower().replace("bestof","").replace("bo","").strip()
    try: return int(t)
    except ValueError: return None
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start-date",default="2023-09-27")
    ap.add_argument("--end-date",default="2026-12-22")
    ap.add_argument("--limit",type=int,default=100)
    ap.add_argument("--sleep",type=float,default=0.2)
    ap.add_argument("--out",default="data/raw/bo3gg_cs2_maps_2023_2026.csv")
    args=ap.parse_args()
    date.fromisoformat(args.start_date); date.fromisoformat(args.end_date)
    rows=[]; seen=set(); offset=0; pages=0; match_count=0; format_counts=Counter(); tier_counts=Counter(); status_counts=Counter(); seen_s_tier=False; stop_after_s_tier=False
    while True:
        payload=fetch_page(offset,args.limit,args.start_date,args.end_date)
        matches=payload.get("results",[])
        if not matches: break
        pages+=1
        for m in matches:
            mid=m.get("id")
            if mid is None or str(mid) in seen: continue
            tournament=m.get("tournament") or {}
            tier_raw=(tournament.get("tier") if isinstance(tournament,dict) else None) or m.get("tier")
            tier_value=str(tier_raw or "").strip().lower()
            if tier_value=="s": seen_s_tier=True
            elif seen_s_tier and tier_value in {"a","b","c","d"}:
                stop_after_s_tier=True
                break
            seen.add(str(mid)); match_count+=1
            bo_raw=m.get("best_of"); bo=norm_bo(bo_raw)
            format_counts[str(bo_raw)]+=1; tier_counts[str(tier_raw)]+=1; status_counts[str(m.get("status"))]+=1
            team_names={}
            for t in (m.get("teams") or []):
                if isinstance(t,dict): team_names[str(t.get("id"))]=t.get("name") or (t.get("team") or {}).get("name") or ""
            games=list(m.get("games") or [])
            indexed=list(enumerate(games))
            indexed.sort(key=lambda z:(str((z[1] or {}).get("begin_at") or ""),z[0]))
            for map_no,(orig,g) in enumerate(indexed,1):
                g=g or {}
                w=g.get("winner_clan_score",g.get("winner_score")); l=g.get("loser_clan_score",g.get("loser_score"))
                try: total=int(w)+int(l) if w is not None and l is not None else None
                except (TypeError,ValueError): total=None
                wc=g.get("winner_team_clan") or {}; lc=g.get("loser_team_clan") or {}
                wt=wc.get("team") or {}; lt=lc.get("team") or {}
                tournament=m.get("tournament") or {}
                if isinstance(tournament,dict):
                    tid=tournament.get("id"); tname=tournament.get("name"); tier_raw=tournament.get("tier") or m.get("tier")
                else:
                    tid=tournament; tname=m.get("tournament_name"); tier_raw=m.get("tier")
                rows.append({"match_id":mid,"match_slug":m.get("slug"),"match_start_date":m.get("start_date"),"game":m.get("game"),"match_status":m.get("status"),"best_of_raw":bo_raw,"best_of":bo,"tier_raw":tier_raw,"tournament_id":tid,"tournament_name":tname,"stage":m.get("stage"),"map_number":g.get("number") or g.get("map_number") or map_no,"map_start_date":g.get("begin_at") or m.get("start_date"),"map_name":g.get("map_name") or g.get("map"),"winner_team_id":wt.get("id"),"winner_team_name":team_names.get(str(wt.get("id")),""),"loser_team_id":lt.get("id"),"loser_team_name":team_names.get(str(lt.get("id")),""),"winner_rounds":w,"loser_rounds":l,"total_rounds":total,"source_url":"https://bo3.gg/matches/"+str(m.get("slug") or mid)})
        print(f"page={pages} offset={offset} matches={len(matches)} unique={match_count} seen_s_tier={seen_s_tier} stop={stop_after_s_tier}",flush=True)
        if stop_after_s_tier: break
        total_pages=((payload.get("total") or {}).get("pages"))
        if total_pages is not None and pages>=int(total_pages): break
        if len(matches)<args.limit: break
        offset+=args.limit; time.sleep(args.sleep)
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    game_counts=Counter(str(r.get("game")) for r in rows)
    candidates=[r for r in rows if r.get("game")=="cs2" and r["best_of"]==3 and r["map_number"] in (1,2) and r["total_rounds"] is not None and r["total_rounds"]>0]
    by=defaultdict(dict)
    for r in candidates: by[r["match_id"]][r["map_number"]]=r["total_rounds"]
    summaries=[]
    for no in (1,2):
        vals=[r["total_rounds"] for r in candidates if r["map_number"]==no]
        if vals: summaries.append({"map_number":no,"observations":len(vals),"mean_total_rounds":round(statistics.mean(vals),3),"median_total_rounds":statistics.median(vals),"min_total_rounds":min(vals),"max_total_rounds":max(vals)})
    diffs=[v[2]-v[1] for v in by.values() if 1 in v and 2 in v]
    report=["# BO3.gg CS2 historical map audit","","- Source API: https://api.bo3.gg/api/v1/matches","- Scope: completed Counter-Strike matches, date filter 2023-09-27 to 2026-12-22; only records explicitly tagged game=cs2 enter statistics.","- Match rows fetched: **"+str(match_count)+"**; map rows: **"+str(len(rows))+"**; pages: **"+str(pages)+"**","- Game values: **"+str(dict(game_counts))+"**","- Raw best_of values: **"+str(dict(format_counts))+"**","- Raw tier values: **"+str(dict(tier_counts))+"**","- Match statuses: **"+str(dict(status_counts))+"**","- Valid BO3 map 1/2 observations: **"+str(len(candidates))+"**","","## Map rounds by number","","| Map | Observations | Mean rounds | Median | Min | Max |","|---:|---:|---:|---:|---:|---:|"]
    for x in summaries: report.append(f"| {x['map_number']} | {x['observations']} | {x['mean_total_rounds']} | {x['median_total_rounds']} | {x['min_total_rounds']} | {x['max_total_rounds']} |")
    if diffs: report += ["","## Paired map 2 vs map 1",f"- Paired series: **{len(diffs)}**",f"- Mean within-series difference: **{statistics.mean(diffs):+.3f} rounds**",f"- Median difference: **{statistics.median(diffs):+.1f}**",f"- Map 2 higher / lower / equal: **{sum(x>0 for x in diffs)/len(diffs):.1%} / {sum(x<0 for x in diffs)/len(diffs):.1%} / {sum(x==0 for x in diffs)/len(diffs):.1%}**"]
    report += ["","## Data handling notes","","- Only records explicitly tagged game=cs2 and parsed best_of=3 enter BO3 summary; CS:GO and unknown game labels remain in raw export but are excluded.","- Map order is reconstructed by map begin_at timestamp, preserving source list order for ties or missing timestamps.","- The source repository's collector uses this endpoint and the same pagination/date filters; this import is independently implemented for reproducibility.","- The source feed is sorted by tournament tier; collection stops after the first lower-tier event following S-tier records. Historical S-Tier registry matching is still applied downstream; team tier is never used as a filter.",""]
    Path("reports/cs2_bo3gg_historical_audit.md").write_text("\n".join(report),encoding="utf-8")
    print("\n".join(report))
if __name__=="__main__": main()

# Research scope: include all team tiers; tournament tier is applied separately downstream.

# CS2 only: game=cs2 and best_of=3; tournament S-Tier is applied downstream.
