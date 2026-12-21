# Dota 2 OpenDota archive — expanded quality audit

- Parsed unique match rows with series ID: **163,652**
- Malformed rows: **0**; duplicate match IDs: **0**; rows without series ID: **8,425**
- Series groups: **83,404**
- Series sizes: **{1: 25565, 2: 36634, 3: 20329, 4: 567, 5: 293, 6: 13, 7: 3}**
- series_type values present: **{'0': 12833, '1': 67257, '2': 1453, '3': 1899}**
- Structurally consistent candidates (type=1, 2/3 games, stable teams/league/chronology): **54,820**
- Candidate map rows: **129,461**
- Eligible map rows after obvious quality exclusions: **129,214**
- Date range: **2020-01-01 — 2026-12-21**

## Quality flags (map rows)

| Flag | Rows |
|---|---:|
| INVALID_SCORE | 4 |
| SERIES_STRUCTURE_REVIEW | 34,191 |
| SHORT_DURATION_LT10M | 144 |
| ZERO_KILLS | 978 |

## Provisional total kills — eligible rows only

Eligibility excludes invalid scores, zero-kill results, and durations under 10 minutes or missing/non-positive duration. This is a conservative screening rule, not a proof that a match is valid or that the series was BO3.

| Game | Observations | Mean kills | Median | Min | Max |
|---:|---:|---:|---:|---:|---:|
| 1 | 54806 | 57.137 | 55.0 | 1 | 166 |
| 2 | 54603 | 59.137 | 57 | 1 | 151 |
| 3 | 19805 | 59.296 | 57 | 1 | 152 |

## Strict three-game series subset

The stricter subset uses structurally consistent `series_type=1` groups with exactly three recorded games. Since OpenDota documents type 1 as BO2 or BO3, a three-game group cannot be a BO2, assuming the series_id grouping is correct. This still does not replace independent tournament-page verification.

| Game | Eligible observations | Mean kills | Median |
|---:|---:|---:|---:|
| 1 | 19,818 | 58.223 | 57 |
| 2 | 19,637 | 59.600 | 58 |
| 3 | 19,805 | 59.296 | 57 |

Paired map 2 vs map 1: **19,635 series**; mean within-series difference **+1.364 kills**; 95% cluster-bootstrap interval **[+1.062, +1.651]**; map 2 had more kills in **52.14%** of pairs, fewer in **45.82%**, and equal kills in **2.04%**.

The strict three-game subset excludes 2:0 BO3 sweeps by design. It therefore is not representative of all BO3 series and should be treated as a robustness subset, not the final answer to the original question.

## Interpretation limits

- OpenDota `series_type=1` plus 2 or 3 games is not independent confirmation of BO3: two-game groups can be BO2 or a BO3 sweep.
- Team identity, league consistency and chronology checks improve structural quality but cannot verify tournament format.
- The 10-minute duration rule is a transparent screening choice; short games remain in the detailed CSV with flags and should be reviewed before final analysis.
- These outputs are an audit/candidate dataset, not a certified BO3 research sample.
