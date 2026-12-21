# BO3.gg CS2 historical map audit

- Source API: https://api.bo3.gg/api/v1/matches
- Scope: completed CS discipline matches, date filter 2023-09-26 to 2026-12-22.
- Match rows fetched: **48211**; map rows: **95814**; pages: **969**
- Raw best_of values: **{'None': 48211}**
- Raw tier values: **{'None': 48211}**
- Match statuses: **{'None': 48211}**
- Valid BO3 map 1/2 observations: **0**

## Map rounds by number

| Map | Observations | Mean rounds | Median | Min | Max |
|---:|---:|---:|---:|---:|---:|

## Data handling notes

- Only records with parsed best_of=3 enter BO3 summary; unrecognized formats remain in the raw export.
- Map order is reconstructed by map begin_at timestamp, preserving source list order for ties or missing timestamps.
- The source repository's collector uses this endpoint and the same pagination/date filters; this import is independently implemented for reproducibility.
- bo3.gg's site terms allow reproduction of site materials only with an active hyperlink; raw data redistribution should be reviewed before external publication. This repository is a private research working copy only if repository visibility is changed accordingly.
