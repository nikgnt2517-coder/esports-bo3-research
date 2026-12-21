# CS2 sample quality check

Checked 2026-12-21 against the Cito-GG public 30-day sample (2026-10-29 through 2026-11-28). This is a recent professional sample, not the full historical population.

- Source series rows: 820
- Completed BO3 series rows: 767
- Completed map rows in those BO3 series: 1659
- Map rows with both final team scores present (retained): 1654
- Map 1 valid observations: 682
- Map 2 valid observations: 679

## Descriptive check (rounds per map)

| Map | n | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| 1 | 682 | 21.842 | 21 | 13 | 65 |
| 2 | 679 | 21.626 | 21 | 13 | 54 |

## Caveats
- The source dataset is a rolling 30-day professional sample; it does not establish all-tier historical coverage.
- Forfeits, unplayed maps, and rows without both final team scores were excluded.
- Map 2 observations are fewer than BO3 series because some second maps were not completed/available.
- These figures are a pipeline smoke test only. Do not generalize them to all CS2 history or interpret them as a betting edge.
- Raw source files are retained under data/raw with source attribution. The source repository states the 30-day sample is CC BY 4.0; retain attribution and check the upstream license.
