# CS2 sample quality check

Checked 2026-12-21 against the Cito-GG public 30-day sample (2026-10-29 through 2026-11-28). This is a recent professional sample, not the full historical population.

- Source series rows: 820
- Completed BO3 series rows: 767
- Completed map rows in those BO3 series: 1363
- Map 1 completed observations: 683
- Map 2 completed observations: 680

## Descriptive check (rounds per map)

| Map | n | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| 1 | 683 | 21.81 | 21 | 0 | 65 |
| 2 | 680 | 21.596 | 21 | 1 | 54 |

## Caveats
- The source dataset advertises a rolling 30-day sample and professional series; it does not establish all-tier historical coverage.
- Some map rows are forfeits or not played; these were excluded from completed-map totals.
- Map 2 observations are fewer than BO3 series because some second maps were not completed/available in the map table.
- These figures are a pipeline smoke test only. Do not generalize them to all CS2 history or interpret them as a betting edge.
- Raw source files are retained under data/raw with source attribution. The source repository states the 30-day sample is CC BY 4.0; see its license and dataset notes.
