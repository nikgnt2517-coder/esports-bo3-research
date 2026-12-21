# BO3.gg CS2 historical map audit

- Source API: https://api.bo3.gg/api/v1/matches
- Scope: completed Counter-Strike matches, date filter 2023-09-27 to 2026-12-22; only records explicitly tagged game=cs2 enter statistics.
- Match rows fetched: **48326**; map rows: **95991**; pages: **485**
- Game values: **{'None': 95991}**
- Raw best_of values: **{'None': 48326}**
- Raw tier values: **{'None': 48326}**
- Match statuses: **{'finished': 48326}**
- Valid BO3 map 1/2 observations: **0**

## Map rounds by number

| Map | Observations | Mean rounds | Median | Min | Max |
|---:|---:|---:|---:|---:|---:|

## Data handling notes

- Only records explicitly tagged game=cs2 and parsed best_of=3 enter BO3 summary; CS:GO and unknown game labels remain in raw export but are excluded.
- Map order is reconstructed by map begin_at timestamp, preserving source list order for ties or missing timestamps.
- The source repository's collector uses this endpoint and the same pagination/date filters; this import is independently implemented for reproducibility.
- Tier filtering is applied downstream against the historical S-Tier registry; team tier is never used as a filter.
