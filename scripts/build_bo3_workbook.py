#!/usr/bin/env python3
"""Build a transparent, provisional BO3 research workbook from committed CSV outputs."""
import csv, statistics
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

ROOT=Path(".")
OUT=ROOT/"reports"/"esports_bo3_research_workbook.xlsx"
def read_csv(path):
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
cs2=read_csv(ROOT/"reports/cs2/cs2_hf_open_bo3_map_detail.csv")
cs2sum=read_csv(ROOT/"reports/cs2/cs2_hf_open_bo3_map_summary.csv")
dota=read_csv(ROOT/"reports/dota2/dota2_series_map_detail_provisional.csv")
dotasum=read_csv(ROOT/"reports/dota2/dota2_provisional_map_summary.csv")
audit=read_csv(ROOT/"reports/dota2/dota2_series_quality_audit.csv")
paired=read_csv(ROOT/"reports/dota2/dota2_strict_three_game_paired_comparison.csv")
wb=Workbook(); intro=wb.active; intro.title="Read me"
intro.append(["BO3 esports research — working workbook"])
intro.append(["Generated from free/open datasets committed in this repository."])
intro.append(["Important: this is a provisional research workbook, not a certified census of all BO3 matches from 2020–2026."])
intro.append(["CS2 source","blanchon/opencs2_dataset_demo (CC BY 4.0); only explicitly BO3 rows; demo-derived sample; dates shown in source file."])
intro.append(["Dota 2 source","OpenDota pro-match archive; series_type=1 with 2 or 3 games is only a candidate, not independent BO3 confirmation."])
intro.append(["CS2 metric","Total rounds played on each map; map 2 vs map 1 is the primary comparison."])
intro.append(["Dota 2 metric","Total kills per map (radiant_score + dire_score); primary comparison is game 2 vs game 1."])
intro.append(["Dota 2 eligibility","Only structurally consistent candidate groups and maps passing score/duration checks are marked eligible; 2-game series may still be BO2 or a BO3 sweep."])
intro.append(["Strict Dota subset","Exactly-three-game series avoids BO2 ambiguity but excludes 2:0 BO3 sweeps; interpret as robustness subset only."])
intro.append(["Do not pool CS2 and Dota 2 metrics; units and source coverage differ."])
intro.append(["Source-level reports","See reports/cs2/cs2_hf_open_bo3_audit.md and reports/dota2/dota2_provisional_audit.md."])
def sheet(name, rows):
    ws=wb.create_sheet(name)
    if not rows: return ws
    headers=list(rows[0].keys()); ws.append(headers)
    for r in rows: ws.append([r.get(h,"") for h in headers])
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    return ws
cs2ws=sheet("CS2 map detail",cs2)
cs2s=sheet("CS2 summary",cs2sum)
dws=sheet("Dota map detail",dota)
ds=sheet("Dota summary",dotasum)
qa=sheet("Dota series audit",audit)
ps=sheet("Dota strict paired",paired)
# Add a compact comparison table with only the primary map 1 / map 2 rows.
comp=wb.create_sheet("Primary comparison")
comp.append(["Game","Map 1 / Game 1 N","Map 1 mean","Map 1 median","Map 2 / Game 2 N","Map 2 mean","Map 2 median","Difference in means"])
for label,rows,keyn,keymean,keymed in [
 ("CS2 rounds",cs2sum,"observations","mean_rounds","median_rounds"),
 ("Dota 2 kills",dotasum,"observations","mean_total_kills","median_total_kills")]:
    lookup={int(x["map_number"] if "map_number" in x else x["game_number"]):x for x in rows}
    a,b=lookup.get(1,{}),lookup.get(2,{})
    n1=int(a.get(keyn,0) or 0); n2=int(b.get(keyn,0) or 0)
    m1=float(a.get(keymean,0) or 0); m2=float(b.get(keymean,0) or 0)
    comp.append([label,n1,m1,a.get(keymed,""),n2,m2,b.get(keymed,""),round(m2-m1,3)])
# Attach paired Dota strict estimate as a clearly distinct robustness result.
if paired:
    p=paired[0]
    comp.append(["Dota 2 strict 3-game paired",p.get("paired_series"),"", "", "", "", "",p.get("mean_difference")])
    comp.append(["Strict paired 95% bootstrap CI","","","","","","",f'{p.get("bootstrap_95ci_low")} to {p.get("bootstrap_95ci_high")}'])
chart=BarChart(); chart.type="col"; chart.style=10; chart.title="Mean value by map/game number"; chart.y_axis.title="Rounds (CS2) / kills (Dota 2)"; chart.x_axis.title="Map/game number"
# Separate charts preserve different units.
for ws,title,col,rows in [(cs2s,"CS2 mean rounds by map",3,cs2sum),(ds,"Dota 2 mean kills by game",3,dotasum)]:
    ch=BarChart(); ch.type="col"; ch.style=10; ch.title=title; ch.y_axis.title="Mean"; ch.x_axis.title="Map/game"
    ch.add_data(Reference(ws,min_col=col,min_row=1,max_row=ws.max_row),titles_from_data=True)
    ch.set_categories(Reference(ws,min_col=1,min_row=2,max_row=ws.max_row))
    ch.height=7; ch.width=13
    ws.add_chart(ch,"H2")
# Styling and widths.
for ws in wb.worksheets:
    ws.sheet_view.showGridLines=False
    for cell in ws[1]:
        cell.font=Font(bold=True,color="FFFFFF")
        cell.fill=PatternFill("solid",fgColor="244062")
        cell.alignment=Alignment(wrap_text=True,vertical="center")
    ws.row_dimensions[1].height=30
    for col in ws.columns:
        letter=get_column_letter(col[0].column)
        maxlen=max((len(str(c.value or "")) for c in col[:250]),default=10)
        ws.column_dimensions[letter].width=min(max(maxlen+2,12),42)
    if ws.title in ("Read me",):
        ws.column_dimensions["A"].width=24; ws.column_dimensions["B"].width=110
        for row in ws.iter_rows():
            for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
        ws.freeze_panes="A2"
OUT.parent.mkdir(parents=True,exist_ok=True)
wb.save(OUT)
print(f"Workbook written: {OUT} ({OUT.stat().st_size} bytes)")
