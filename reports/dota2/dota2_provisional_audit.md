# Dota 2 OpenDota archive — provisional structural audit

- Unique match rows parsed: **163,648**
- Duplicate/malformed rows skipped: **7**
- Series groups: **83,400**
- Series with 2 games: **36,634**; 3 games: **20,329**
- series_type distribution: **{'1': 67231, '0': 12833, '2': 1442, '3': 1894}**
- Candidate series (series_type=1 and exactly 2 or 3 games): **55,193**
- Candidate map rows: **130,322**
- Date range present: **2020-01-01 — 2026-12-21**

## Important limitation

Candidate status is a structural filter, not independent proof of BO3. A two-game series may be a BO2 or a BO3 sweep. Validate format against tournament/series metadata before treating these observations as confirmed BO3 or publishing inferential conclusions.

## Provisional total-kill summary

| Game | Observations | Mean kills | Median kills | Min | Max |
|---:|---:|---:|---:|---:|---:|
| 1 | 55193 | 57.146 | 55 | 0 | 166 |
| 2 | 55193 | 58.92 | 57 | 0 | 151 |
| 3 | 19936 | 59.269 | 57.0 | 0 | 152 |
