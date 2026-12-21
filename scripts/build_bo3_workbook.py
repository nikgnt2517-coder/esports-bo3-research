#!/usr/bin/env python3
"""Build a Russian-language BO3 workbook; primary tabs contain confirmed Tier 1 events only."""
import csv, re, statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

ROOT=Path(".")
OUT=ROOT/"reports"/"esports_bo3_research_workbook.xlsx"
REG=ROOT/"data/reference/tournament_tier1_registry.csv"

def read_csv(path):
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def norm(s):
    return re.sub(r"[^a-z0-9]+"," ",(s or "").lower()).strip()
def year_of(s):
    try: return datetime.fromisoformat((s or "")[:10]).year
    except Exception: return ""
def confirmed_registry():
    rows=read_csv(REG) if REG.exists() else []
    out={}
    for r in rows:
        if r.get("tier","").upper()!="T1" or r.get("verification_status","").lower()!="confirmed": continue
        key=(r.get("game","").lower(),norm(r.get("normalized_name") or r.get("tournament_name")))
        out.setdefault(key,[]).append(r)
    return out
def event_is_t1(game,name,date,reg):
    key=(game,norm(name))
    event_date=(date or "")[:10]
    for r in reg.get(key,[]):
        start=(r.get("valid_from") or "")[:10]
        end=(r.get("valid_to") or "")[:10]
        if event_date and start and event_date<start: continue
        if event_date and end and event_date>end: continue
        return True
    return False

RU={
"match_id":"ID матча","match_slug":"Идентификатор матча в источнике","match_start_date":"Дата и время матча (UTC)","game":"Игра (источник)","match_status":"Статус матча","best_of_raw":"Исходный формат серии","best_of":"Формат BO","tier_raw":"Тир источника","tournament_id":"ID турнира","tournament_name":"Название турнира","stage":"Стадия турнира","map_start_date":"Начало карты (UTC)","map_name":"Карта","winner_team_id":"ID победившей команды","winner_team_name":"Победившая команда","loser_team_id":"ID проигравшей команды","loser_team_name":"Проигравшая команда","winner_rounds":"Раунды победителя","loser_rounds":"Раунды проигравшего","total_rounds":"Всего раундов","source_url":"Ссылка на матч","map_number":"Номер карты","date_utc":"Дата и время (UTC)","event":"Турнир / событие",
"team1":"Команда 1","team2":"Команда 2","team1_series_score":"Счёт серии команды 1","team2_series_score":"Счёт серии команды 2",
"map_name":"Название карты","rounds_played":"Всего раундов","format":"Формат серии","hltv_demo_id":"ID демо HLTV","match_url":"Ссылка на матч","series_maps":"Число сыгранных карт в серии","format_evidence":"Ограничение определения формата",
"source_dataset":"Набор данных","license":"Лицензия","game":"Дисциплина","tournament_name":"Название турнира","normalized_name":"Нормализованное название","tier":"Тир турнира","valid_from":"Действует с","valid_to":"Действует по","source":"Источник классификации","source_url":"Ссылка на источник","verification_status":"Статус проверки","notes":"Примечания",
"series_id":"ID серии","game_number":"Номер игры","series_games":"Карт в серии",
"series_type":"Тип серии (OpenDota)","series_status":"Статус проверки серии","radiant_name":"Команда Radiant","dire_name":"Команда Dire",
"league_name":"Турнир / лига","radiant_score":"Убийства Radiant","dire_score":"Убийства Dire","total_kills":"Всего убийств",
"duration":"Длительность (сек.)","version":"Версия игры","quality_flags":"Флаги качества","eligible_for_kills_summary":"Допуск в предварительную сводку",
"source_url":"Ссылка на источник","games":"Число игр","series_type_values":"Значения типа серии","team_identity_consistent":"Состав команд согласован",
"league_consistent":"Турнир согласован","chronology_consistent":"Хронология согласована","time_gaps_hours":"Интервалы (часы)",
"zero_kill_games":"Игры с нулём убийств","invalid_score_games":"Игры с некорректным счётом","short_duration_games":"Подозрительно короткие игры",
"series_flags":"Флаги серии","observations":"Число наблюдений","mean_rounds":"Среднее число раундов","median_rounds":"Медиана раундов",
"min_rounds":"Минимум раундов","max_rounds":"Максимум раундов","mean_total_kills":"Среднее число убийств","median_total_kills":"Медиана убийств",
"min_total_kills":"Минимум убийств","max_total_kills":"Максимум убийств","paired_series":"Парных серий","mean_difference":"Средняя разница (игра 2 − игра 1)",
"median_difference":"Медианная разница","game2_higher_share":"Доля: игра 2 выше","game2_lower_share":"Доля: игра 2 ниже","equal_share":"Доля равенства",
"bootstrap_95ci_low":"Нижняя граница 95% ДИ","bootstrap_95ci_high":"Верхняя граница 95% ДИ",
}
def translated_rows(rows):
    return [{RU.get(k,k):v for k,v in r.items()} for r in rows]
def add_sheet(wb,name,rows,headers=None):
    ws=wb.create_sheet(name)
    if rows:
        keys=list(rows[0].keys())
        ws.append([RU.get(k,k) for k in keys])
        for r in rows: ws.append([r.get(k,"") for k in keys])
    elif headers:
        ws.append(headers)
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    return ws

cs2_hf=read_csv(ROOT/"reports/cs2/cs2_hf_open_bo3_map_detail.csv")
cs2sum=read_csv(ROOT/"reports/cs2/cs2_hf_open_bo3_map_summary.csv")
bo3gg_raw=read_csv(ROOT/"data/raw/bo3gg_cs2_maps_2023_2026.csv") if (ROOT/"data/raw/bo3gg_cs2_maps_2023_2026.csv").exists() else []
# BO3.gg list export has useful map rows but blank game/best_of/tier fields.
# Keep an auditable CS2 S-Tier candidate sample; do NOT claim exact BO3 format from map count alone.
registry=confirmed_registry()
grouped={}
for r in bo3gg_raw:
    mid=str(r.get("match_id") or "").strip()
    if not mid: continue
    event=(r.get("tournament_name") or "").strip()
    match_date=r.get("match_start_date") or ""
    if not event_is_t1("cs2",event,match_date,registry): continue
    item=grouped.setdefault(mid,{"match_id":mid,"date_utc":match_date,"event":event,
        "tournament_id":r.get("tournament_id",""),"source_url":r.get("source_url",""),"maps":{}})
    try: number=int(r.get("map_number") or 0); rounds=int(r.get("total_rounds") or 0)
    except (ValueError,TypeError): continue
    if number in item["maps"]: continue
    item["maps"][number]={"map_number":number,"map_name":r.get("map_name",""),"rounds_played":rounds}
cs2=[]
for item in grouped.values():
    nums=sorted(item["maps"])
    if len(nums) not in (2,3) or nums!=list(range(1,len(nums)+1)): continue
    if any(not (13 <= item["maps"][n]["rounds_played"] <= 80) for n in nums): continue
    evidence=("2 сыгранные карты: BO3 2:0 и BO2 неразличимы по выгрузке" if len(nums)==2
              else "3 сыгранные карты: BO3 2:1 и BO5 3:0 неразличимы по выгрузке")
    for n in nums:
        m=item["maps"][n]
        cs2.append({"match_id":item["match_id"],"map_number":n,"date_utc":item["date_utc"],
            "event":item["event"],"team1":"","team2":"","rounds_played":m["rounds_played"],
            "format":"Кандидат BO3; формат не подтверждён","series_maps":len(nums),
            "format_evidence":evidence,"match_url":item["source_url"],"source_dataset":"BO3.gg API",
            "map_name":m["map_name"],"tournament_id":item["tournament_id"],"tier_raw":""})
cs2_hf=read_csv(ROOT/"reports/cs2/cs2_hf_open_bo3_map_detail.csv")
cs2sum=read_csv(ROOT/"reports/cs2/cs2_hf_open_bo3_map_summary.csv")
dota=read_csv(ROOT/"reports/dota2/dota2_series_map_detail_provisional.csv")
dotasum=read_csv(ROOT/"reports/dota2/dota2_provisional_map_summary.csv")
audit=read_csv(ROOT/"reports/dota2/dota2_series_quality_audit.csv")
paired=read_csv(ROOT/"reports/dota2/dota2_strict_three_game_paired_comparison.csv")
registry=confirmed_registry()

cs2_t1=cs2\ncs2_three_map=[r for r in cs2_t1 if str(r.get("series_maps"))=="3"]
dota_t1=[r for r in dota if event_is_t1("dota2",r.get("league_name"),r.get("date_utc"),registry) and r.get("series_status")=="BO3_CONFIRMED_BY_3_GAMES" and str(r.get("series_games"))=="3" and str(r.get("eligible_for_kills_summary","")).lower()=="true"]
cs2_review=Counter((r.get("event","").strip(),year_of(r.get("date_utc"))) for r in cs2 if r.get("event","").strip() and not event_is_t1("cs2",r.get("event"),r.get("date_utc"),registry))
dota_review=Counter((r.get("league_name","").strip(),year_of(r.get("date_utc"))) for r in dota if r.get("league_name","").strip() and not event_is_t1("dota2",r.get("league_name"),r.get("date_utc"),registry))
review=[]
for game,counts in [("CS2",cs2_review),("Dota 2",dota_review)]:
    for (name,year),n in sorted(counts.items(),key=lambda x:(x[0][1],x[0][0])):
        review.append({"Дисциплина":game,"Год":year,"Турнир / лига":name,"Карт-кандидатов":n,"Статус":"Ожидает подтверждения Tier 1"})
wb=Workbook(); intro=wb.active; intro.title="Описание"
intro_rows=[
["ИССЛЕДОВАНИЕ BO3 — РАБОЧАЯ КНИГА"],
["Главный критерий: в основную выборку попадают только турниры Tier 1, подтверждённые в реестре."],
["Тир команды не фильтруется: команды любого уровня допускаются, если турнир подтверждён как Tier 1."],
["Историческая классификация должна соответствовать дате события. Совпадение названия турнира проверяется по нормализованному названию."],
["Реестр турниров содержит исторические S-Tier события CS2 (S-Tier используется как эквивалент высшего T1) и подтверждённые Tier 1 события Dota 2."],
["Неопознанные и не подтверждённые турниры остаются в листе проверки; не включать их в основную выборку."],
["CS2: показатель — суммарное число раундов на карте; CS:GO исключается. BO3.gg list feed не заполняет game/best_of/tier; поэтому расширенная выборка — кандидаты, сопоставленные с подтверждённым S-Tier реестром по названию и дате. Серии из 2 карт могут быть BO3 2:0 или BO2; серии из 3 карт могут быть BO3 2:1 или BO5 3:0. Точный формат не подтверждён."],
["Dota 2: показатель — сумма убийств обеих команд за игру. В основной расчёт попадают только подтверждённые Tier 1 события и структурно полные серии ровно из трёх игр, прошедшие флаг качества; двухкарточные серии исключены из-за неоднозначности BO2 / 2:0 BO3."],
["Сопоставление турниров выполняется по точному нормализованному названию. Неизвестные/неподтверждённые события помещаются в лист «Турниры на проверке»."],
["Перед публикацией результатов нужно заполнить реестр ссылками и подтверждениями. Не вносить классификацию предположительно."],
["CS2-кандидаты не следует трактовать как подтверждённые BO3; прежняя открытая выборка и исходная выгрузка сохранены для аудита."],
["Dota 2: series_type=1 неоднозначен для двух игр; только согласованные серии с ровно тремя сыгранными играми получают статус BO3_CONFIRMED_BY_3_GAMES. Двухигровые серии не входят в строгую выборку."],
]
for row in intro_rows:intro.append(row)
intro.column_dimensions["A"].width=125
for row in intro.iter_rows():
    for c in row:c.alignment=Alignment(wrap_text=True,vertical="top")
intro.freeze_panes="A2"
add_sheet(wb,"CS2 — BO3.gg сырьё",translated_rows(bo3gg_raw),["ID матча","Дата","Игра","BO","Турнир","Карта","Раунды"])
add_sheet(wb,"CS2 — открытая выборка",translated_rows(cs2_hf))
add_sheet(wb,"CS2 — BO3 кандидаты",translated_rows(cs2))
add_sheet(wb,"Dota 2 — все серии",translated_rows(dota))
add_sheet(wb,"CS2 — кандидаты Tier 1",translated_rows(cs2_t1),["ID матча","Номер карты","Дата и время (UTC)","Турнир / событие","Команда 1","Команда 2","Всего раундов"])
add_sheet(wb,"CS2 — 3 карты (кандидаты)",translated_rows(cs2_three_map))\nadd_sheet(wb,"Dota 2 — Tier 1",translated_rows(dota_t1),["ID серии","ID матча","Дата (UTC)","Номер игры","Турнир / лига","Команда Radiant","Команда Dire","Всего убийств"])
add_sheet(wb,"Турниры на проверке",review,["Дисциплина","Год","Турнир / лига","Карт-кандидатов","Статус"])
reg_rows=read_csv(REG) if REG.exists() else []
add_sheet(wb,"Реестр турниров",translated_rows(reg_rows),["Дисциплина","Название турнира","Нормализованное название","Тир","Действует с","Действует по","Источник","Ссылка","Статус проверки","Примечания"])
add_sheet(wb,"Dota 2 — аудит серий",translated_rows(audit))
add_sheet(wb,"Dota 2 — пара по всему архиву",translated_rows(paired))
# Summary statistics are computed ONLY from rows matched to confirmed T1 registry entries.
def summary(rows,number_key,value_key):
    out=[]
    for n in (1,2,3):
        vals=[]
        for r in rows:
            try:
                if int(r.get(number_key,0))==n and r.get(value_key) not in ("",None): vals.append(float(r[value_key]))
            except (ValueError,TypeError): pass
        out.append({"Номер карты / игры":n,"Наблюдений":len(vals),"Среднее":round(statistics.mean(vals),3) if vals else "",
                    "Медиана":round(statistics.median(vals),3) if vals else ""})
    return out
add_sheet(wb,"CS2 — сводка кандидатов",summary(cs2_t1,"map_number","rounds_played"))
add_sheet(wb,"Dota 2 — сводка BO3",summary(dota_t1,"game_number","total_kills"))

# Yearly summaries are calculated from the same confirmed Tier 1 rows as the main sheets.
def yearly_summary(rows,number_key,value_key):
    buckets=defaultdict(list)
    for r in rows:
        year=str(r.get("date_utc") or "")[:4]
        try:
            number=int(r.get(number_key,0)); value=float(r.get(value_key))
        except (ValueError,TypeError):
            continue
        if year.isdigit() and number in (1,2): buckets[(year,number)].append(value)
    out=[]
    for (year,number),values in sorted(buckets.items()):
        out.append({"Год":year,"Номер карты / игры":number,"Наблюдений":len(values),
                    "Среднее":round(statistics.mean(values),3),"Медиана":round(statistics.median(values),3)})
    return out
cs2_year_rows=[]
for r in cs2_t1:
    r2={**r,"date_utc":r.get("date_utc") or r.get("match_start_date")}
    cs2_year_rows.append(r2)
add_sheet(wb,"CS2 — по годам кандидаты",yearly_summary(cs2_year_rows,"map_number","rounds_played"))
add_sheet(wb,"Dota 2 — по годам BO3",yearly_summary(dota_t1,"game_number","total_kills"))
comp=wb.create_sheet("Сравнение Tier 1")
comp.append(["Дисциплина","Карт 1: наблюдений","Карт 1: среднее","Карт 2: наблюдений","Карт 2: среднее","Парных серий","Средняя разница (2−1)","Медианная разница","Карта 2 выше","Карта 2 ниже","Равенство"])
def paired_metrics(rows,id_key,num_key,value_key):
    grouped={}
    for r in rows:
        sid=r.get(id_key,"")
        try:
            n=int(r.get(num_key,0)); v=float(r.get(value_key))
        except (ValueError,TypeError):
            continue
        if sid and n in (1,2): grouped.setdefault(sid,{})[n]=v
    diffs=[v[2]-v[1] for v in grouped.values() if 1 in v and 2 in v]
    return diffs
for game,rows,idkey,nkey,vkey in [("CS2 — кандидаты раундов",cs2_t1,"match_id","map_number","rounds_played"),("Dota 2 — сыгранные BO3 (убийства)",dota_t1,"series_id","game_number","total_kills")]:
    a=[float(r[vkey]) for r in rows if str(r.get(nkey))=="1" and r.get(vkey) not in ("",None)]
    b=[float(r[vkey]) for r in rows if str(r.get(nkey))=="2" and r.get(vkey) not in ("",None)]
    diffs=paired_metrics(rows,idkey,nkey,vkey)
    comp.append([game,len(a),round(statistics.mean(a),3) if a else "",len(b),round(statistics.mean(b),3) if b else "",
                 len(diffs),round(statistics.mean(diffs),3) if diffs else "",round(statistics.median(diffs),3) if diffs else "",
                 sum(x>0 for x in diffs),sum(x<0 for x in diffs),sum(x==0 for x in diffs)])
# Simple comparison charts for the two disciplines.
for sheet_name,title_text,y_title in [
    ("CS2 — сводка кандидатов","Среднее число раундов по номеру карты — кандидаты","Раунды"),
    ("Dota 2 — сводка BO3","Среднее число убийств по номеру игры","Убийства")
]:
    ws=wb[sheet_name]
    chart=BarChart()
    chart.type="col"; chart.style=10; chart.title=title_text
    chart.y_axis.title=y_title; chart.x_axis.title="Номер карты / игры"
    chart.add_data(Reference(ws,min_col=3,min_row=1,max_row=3),titles_from_data=True)
    chart.set_categories(Reference(ws,min_col=1,min_row=2,max_row=3))
    chart.height=7; chart.width=13
    ws.add_chart(chart,"F2")

for ws in wb.worksheets:
    ws.sheet_view.showGridLines=False
    for cell in ws[1]:
        cell.font=Font(bold=True,color="FFFFFF");cell.fill=PatternFill("solid",fgColor="244062")
        cell.alignment=Alignment(wrap_text=True,vertical="center")
    ws.row_dimensions[1].height=34
    for col in ws.columns:
        letter=get_column_letter(col[0].column)
        maxlen=max((len(str(c.value or "")) for c in col[:250]),default=10)
        ws.column_dimensions[letter].width=min(max(maxlen+2,12),48)
OUT.parent.mkdir(parents=True,exist_ok=True);wb.save(OUT)
print(f"Workbook written: {OUT}; CS2 Tier1 candidate maps={len(cs2_t1)}; Dota2 Tier1 maps={len(dota_t1)}; unclassified tournament-year pairs={len(review)}")
