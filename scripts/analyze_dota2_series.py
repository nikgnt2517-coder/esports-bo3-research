#!/usr/bin/env python3
"""Dota 2 structural/quality audit. Exactly three games in a consistent series_type=1 group confirms a played BO3."""
import argparse, csv, json, statistics, random
from collections import defaultdict, Counter
from pathlib import Path
from datetime import datetime, timezone

DETAIL_FIELDS = ["series_id","match_id","date_utc","game_number","series_games","series_type","series_status","radiant_name","dire_name","league_name","radiant_score","dire_score","total_kills","duration","version","quality_flags","eligible_for_kills_summary","source_url"]
SERIES_FIELDS = ["series_id","games","series_type_values","series_status","team_identity_consistent","league_consistent","chronology_consistent","time_gaps_hours","zero_kill_games","invalid_score_games","short_duration_games","series_flags"]

def as_int(v):
    try:
        if v is None or v == "": return None
        return int(v)
    except (TypeError, ValueError): return None

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--out-dir",required=True)
    a=ap.parse_args(); out=Path(a.out_dir); out.mkdir(parents=True,exist_ok=True)
    rows=[]; seen=set(); malformed=0; duplicate=0; no_series=0
    with open(a.input,encoding="utf-8") as f:
        for line in f:
            try: r=json.loads(line)
            except Exception: malformed+=1; continue
            mid=as_int(r.get("match_id"))
            if mid is None: malformed+=1; continue
            if mid in seen: duplicate+=1; continue
            seen.add(mid)
            sid=str(r.get("series_id") or "").strip()
            if not sid: no_series+=1; continue
            start=as_int(r.get("start_time")) or 0
            rad=as_int(r.get("radiant_score")); dire=as_int(r.get("dire_score"))
            duration=as_int(r.get("duration"))
            flags=[]
            if rad is None or dire is None or rad < 0 or dire < 0: flags.append("INVALID_SCORE")
            kills=(rad+dire) if rad is not None and dire is not None and rad >= 0 and dire >= 0 else None
            if kills == 0: flags.append("ZERO_KILLS")
            if duration is None or duration <= 0: flags.append("INVALID_DURATION")
            elif duration < 600: flags.append("SHORT_DURATION_LT10M")
            rows.append({**r,"_sid":sid,"_start":start,"_rad":rad,"_dire":dire,"_duration":duration,"_kills":kills,"_flags":flags})
    groups=defaultdict(list)
    for r in rows: groups[r["_sid"]].append(r)
    detail=[]; series_audit=[]; candidate_ids=set(); sizes=Counter(); type_counts=Counter()
    for sid,games in groups.items():
        games.sort(key=lambda x:(x["_start"],x.get("match_id",0)))
        n=len(games); types=sorted({str(g.get("series_type")) for g in games})
        sizes[n]+=1
        for t in types: type_counts[t]+=1
        teamsets=[]
        for g in games:
            a1=str(g.get("radiant_name") or "").strip().casefold()
            a2=str(g.get("dire_name") or "").strip().casefold()
            teamsets.append(tuple(sorted([a1,a2])))
        teams_ok=len(set(teamsets))==1 and all(teamsets[0])
        leagues={str(g.get("leagueid") or g.get("league_name") or "") for g in games}
        league_ok=len(leagues)==1
        starts=[g["_start"] for g in games]
        gaps=[(starts[i]-starts[i-1])/3600 for i in range(1,len(starts))]
        chronology_ok=all(x>0 for x in starts) and all(x>=0 for x in gaps)
        type_ok=(len(types)==1 and types[0]=="1")
        structural=type_ok and n in (2,3) and teams_ok and league_ok and chronology_ok
        status=("BO3_CONFIRMED_BY_3_GAMES" if n==3 else "BO3_CANDIDATE_REVIEW") if structural else "REVIEW_REQUIRED"
        if structural: candidate_ids.add(sid)
        zero=sum(g["_kills"]==0 for g in games)
        invalid=sum("INVALID_SCORE" in g["_flags"] for g in games)
        short=sum(any(f.startswith("SHORT_DURATION") or f=="INVALID_DURATION" for f in g["_flags"]) for g in games)
        sf=[]
        if not type_ok: sf.append("SERIES_TYPE_INCONSISTENT_OR_NOT_1")
        if n not in (2,3): sf.append("GAME_COUNT_NOT_2_OR_3")
        if not teams_ok: sf.append("TEAM_IDENTITY_MISMATCH")
        if not league_ok: sf.append("LEAGUE_MISMATCH")
        if not chronology_ok: sf.append("CHRONOLOGY_INVALID")
        if zero: sf.append("ZERO_KILL_GAME")
        if invalid: sf.append("INVALID_SCORE_GAME")
        if short: sf.append("SHORT_OR_INVALID_DURATION")
        series_audit.append({"series_id":sid,"games":n,"series_type_values":";".join(types),"series_status":status,"team_identity_consistent":teams_ok,"league_consistent":league_ok,"chronology_consistent":chronology_ok,"time_gaps_hours":";".join(f"{x:.2f}" for x in gaps),"zero_kill_games":zero,"invalid_score_games":invalid,"short_duration_games":short,"series_flags":";".join(sf)})
        for i,g in enumerate(games,1):
            flags=list(g["_flags"])
            if not structural: flags.append("SERIES_STRUCTURE_REVIEW")
            eligible=structural and g["_kills"] is not None and g["_kills"]>0 and not any(x in flags for x in ("INVALID_DURATION","SHORT_DURATION_LT10M"))
            detail.append({"series_id":sid,"match_id":g.get("match_id"),"date_utc":g.get("date_utc"),"game_number":i,"series_games":n,"series_type":g.get("series_type"),"series_status":status,"radiant_name":g.get("radiant_name"),"dire_name":g.get("dire_name"),"league_name":g.get("league_name"),"radiant_score":g.get("radiant_score"),"dire_score":g.get("dire_score"),"total_kills":g["_kills"],"duration":g.get("duration"),"version":g.get("version"),"quality_flags":";".join(flags),"eligible_for_kills_summary":eligible,"source_url":g.get("source_url")})
    detail.sort(key=lambda x:(str(x["date_utc"] or ""),str(x["series_id"]),x["game_number"]))
    def write(name,fields,data):
        with open(out/name,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data)
    write("dota2_series_map_detail_provisional.csv",DETAIL_FIELDS,detail)
    write("dota2_series_quality_audit.csv",SERIES_FIELDS,series_audit)
    summary=[]
    for no in (1,2,3):
        vals=[r["total_kills"] for r in detail if r["game_number"]==no and r["eligible_for_kills_summary"]]
        if vals: summary.append({"game_number":no,"observations":len(vals),"mean_total_kills":round(statistics.mean(vals),3),"median_total_kills":statistics.median(vals),"min_total_kills":min(vals),"max_total_kills":max(vals)})
    write("dota2_provisional_map_summary.csv",["game_number","observations","mean_total_kills","median_total_kills","min_total_kills","max_total_kills"],summary)
    # Confirmed played BO3 subset: series_type=1 allows BO2/BO3, but exactly three sequential games with stable teams/league proves the series reached game 3 and therefore was BO3.
    strict=[r for r in detail if r["series_status"]=="BO3_CONFIRMED_BY_3_GAMES" and r["series_games"]==3 and r["eligible_for_kills_summary"]]
    strict_summary=[]
    for no in (1,2,3):
        vals=[r["total_kills"] for r in strict if r["game_number"]==no]
        if vals:
            strict_summary.append({"game_number":no,"observations":len(vals),"mean_total_kills":round(statistics.mean(vals),3),"median_total_kills":statistics.median(vals),"min_total_kills":min(vals),"max_total_kills":max(vals)})
    write("dota2_strict_three_game_series_summary.csv",["game_number","observations","mean_total_kills","median_total_kills","min_total_kills","max_total_kills"],strict_summary)
    strict_pairs=defaultdict(dict)
    for r in strict:
        if r["game_number"] in (1,2):
            strict_pairs[r["series_id"]][r["game_number"]]=r["total_kills"]
    diffs=[v[2]-v[1] for v in strict_pairs.values() if 1 in v and 2 in v]
    paired_result=[]
    if diffs:
        rng=random.Random(20261221)
        boot=[]
        for _ in range(2000):
            boot.append(statistics.mean(diffs[rng.randrange(len(diffs))] for __ in range(len(diffs))))
        boot.sort()
        lo=boot[int(0.025*(len(boot)-1))]
        hi=boot[int(0.975*(len(boot)-1))]
        paired_result=[{"paired_series":len(diffs),"mean_difference":round(statistics.mean(diffs),4),"median_difference":statistics.median(diffs),"game2_higher_share":round(sum(x>0 for x in diffs)/len(diffs),4),"game2_lower_share":round(sum(x<0 for x in diffs)/len(diffs),4),"equal_share":round(sum(x==0 for x in diffs)/len(diffs),4),"bootstrap_95ci_low":round(lo,4),"bootstrap_95ci_high":round(hi,4)}]
    write("dota2_strict_three_game_paired_comparison.csv",["paired_series","mean_difference","median_difference","game2_higher_share","game2_lower_share","equal_share","bootstrap_95ci_low","bootstrap_95ci_high"],paired_result)
    year_rows=defaultdict(list)
    for r in detail:
        year=str(r.get("date_utc") or "")[:4]
        if r["eligible_for_kills_summary"] and year.isdigit(): year_rows[(year,r["game_number"])].append(r["total_kills"])
    yearly=[]
    for (year,no),vals in sorted(year_rows.items()):
        yearly.append({"year":year,"game_number":no,"observations":len(vals),"mean_total_kills":round(statistics.mean(vals),3),"median_total_kills":statistics.median(vals)})
    write("dota2_provisional_year_summary.csv",["year","game_number","observations","mean_total_kills","median_total_kills"],yearly)
    datevals=[str(r.get("date_utc")) for r in rows if r.get("date_utc")]
    flags=Counter(flag for r in detail for flag in r["quality_flags"].split(";") if flag)
    eligible=Counter(r["game_number"] for r in detail if r["eligible_for_kills_summary"])
    report=["# Dota 2 OpenDota archive — expanded quality audit","",f"- Parsed unique match rows with series ID: **{len(rows):,}**",f"- Malformed rows: **{malformed:,}**; duplicate match IDs: **{duplicate:,}**; rows without series ID: **{no_series:,}**",f"- Series groups: **{len(groups):,}**",f"- Series sizes: **{dict(sorted(sizes.items()))}**",f"- series_type values present: **{dict(sorted(type_counts.items()))}**",f"- Structurally consistent series (type=1, 2/3 games, stable teams/league/chronology): **{len(candidate_ids):,}**",f"- Confirmed played BO3 groups (type=1, exactly 3 games): **{sum(1 for r in series_audit if r['series_status']=='BO3_CONFIRMED_BY_3_GAMES'):,}**",f"- Two-game ambiguous groups retained as candidates: **{sum(1 for r in series_audit if r['series_status']=='BO3_CANDIDATE_REVIEW'):,}**",f"- Candidate map rows: **{sum(1 for r in detail if r['series_id'] in candidate_ids):,}**",f"- Eligible map rows after obvious quality exclusions: **{sum(eligible.values()):,}**",f"- Date range: **{min(datevals) if datevals else 'n/a'} — {max(datevals) if datevals else 'n/a'}**","","## Quality flags (map rows)", "", "| Flag | Rows |","|---|---:|"]
    for k,v in sorted(flags.items()): report.append(f"| {k} | {v:,} |")
    report += ["","## Provisional total kills — eligible rows only","","Eligibility excludes invalid scores, zero-kill results, and durations under 10 minutes or missing/non-positive duration. This is a conservative screening rule, not a proof that a match is valid or that the series was BO3.","","| Game | Observations | Mean kills | Median | Min | Max |","|---:|---:|---:|---:|---:|---:|"]
    for s in summary: report.append(f"| {s['game_number']} | {s['observations']} | {s['mean_total_kills']} | {s['median_total_kills']} | {s['min_total_kills']} | {s['max_total_kills']} |")
    report += ["","## Подтверждение формата серии","","- В OpenDota `series_type=1` объединяет форматы BO2 и BO3; поэтому серия из двух игр остаётся неоднозначной и помечается BO3_CANDIDATE_REVIEW.","- Серия с `series_type=1`, ровно тремя последовательными играми, одинаковыми двумя командами, одной лигой и корректной хронологией подтверждается как фактически сыгранная BO3: BO2 не может содержать третью игру.","- Серии с четырьмя и более играми, непоследовательными/неполными данными, несовпадением команд или лиги остаются на проверке.","- Это структурное подтверждение фактически сыгранной серии, а не внешняя ручная верификация турнирной сетки.","- Правило длительности менее 10 минут — отдельный фильтр качества; такие игры остаются в исходном CSV с флагами."]
    (out/"dota2_provisional_audit.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("\n".join(report))
if __name__=="__main__": main()

# BO3 verification rule: exactly three sequential games in a consistent type=1 series confirms a played BO3.
