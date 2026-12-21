# CS2 — open Hugging Face BO3 demo sample

- Dataset: https://huggingface.co/datasets/blanchon/opencs2_dataset_demo
- License stated by dataset card: CC BY 4.0.
- Only rows explicitly labeled best-of-three are retained; CS:GO is excluded.
- Retained map rows: **1,978**
- Unique series/match IDs: **859**
- Date range: **2026-03-23 18:04:09+00:00 — 2026-04-20 21:02:59+00:00**
- Exclusions: **{'invalid_map_index_or_rounds': 10}**

## Rounds by map number

| Map | Observations | Mean rounds | Median | Min | Max |
|---:|---:|---:|---:|---:|---:|
| 1 | 837 | 21.025 | 21 | 13 | 54 |
| 2 | 820 | 21.027 | 21.0 | 3 | 52 |
| 3 | 321 | 21.548 | 21 | 13 | 42 |

## Paired map 2 vs map 1

- Complete map 1/map 2 pairs: **812**
- Mean within-series difference (map 2 − map 1): **+0.063 rounds**
- Median within-series difference: **+0.0 rounds**
- Map 2 higher/equal/lower: **45.3% / 9.4% / 45.3%**

## Limitations

- This is a small open demo-derived sample (dataset card reports about 1,990 map rows), not a full historical CS2 archive.
- Demo availability can be selective; results are not representative of all professional BO3 matches by default.
- Rows not explicitly marked BO3 are excluded.
- This is a free baseline, not a complete 2023–2026 census.
