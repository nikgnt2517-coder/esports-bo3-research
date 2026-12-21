# CS2 Cito-GG 30-day sample audit

- Source: Cito-GG public 30-day rolling sample (CC BY 4.0, attribution required).
- Scope: CS2 only; series filtered to completed BO3; CS:GO is not included.
- Sample period stated by source: 2026-10-29 to 2026-11-28.
- Series rows downloaded: **820**
- Map rows downloaded: **2,402**
- Valid completed BO3 map 1/2 rows: **1,361**
- Exclusions: **{'map_missing_final_score_or_not_completed': 173, 'not_best_of_3_or_unknown': 53}**
- Map status counts: **{'completed': 1659, 'map_not_played': 551, 'forfeit': 91}**

## Total rounds by map number

| Map | Observations | Mean rounds | Median | Min | Max |
|---:|---:|---:|---:|---:|---:|
| 1 | 682 | 21.842 | 21.0 | 13 | 65 |
| 2 | 679 | 21.626 | 21 | 13 | 54 |

## Paired map 2 vs map 1
- Paired BO3 series: **676**
- Mean within-series difference: **-0.182 rounds**
- Median difference: **+0.0**
- Map 2 higher / lower / equal: **46.3% / 46.6% / 7.1%**

## Limitations

This is a 30-day sample only, not a historical CS2 archive. It is suitable for validating ingestion and the map-2 analysis pipeline, not for drawing conclusions about 2023-2026. A full historical dataset requires a separately licensed archive or API access.
