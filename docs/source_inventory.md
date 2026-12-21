# Source inventory (initial)

Status: candidate sources identified; coverage and licensing still require verification before ingestion.

## CS2
- **Cito-GG public sample** — https://github.com/Cito-GG/cs2-dataset. Verified relational CSVs for matches and maps; 30-day sample covers 2026-10-29 to 2026-11-28. Includes `best_of`, `map_number`, map scores and completed status. Sample README states CC BY 4.0. Imported into `data/raw/cs2_cito_30d/`; usable for pipeline validation, not long-range inference.
- **Cito API full archive** — https://citoapi.com/cs2-dataset/. Provider README advertises 34,337+ pro series and 93,503+ maps since October 2017; full archive/API is commercial and requires access credentials. Coverage claim is provider-reported, not independently audited.
- **Owls Insight CS2 map results** — https://owlsinsight.com/historical-data/datasets. Dataset documentation lists monthly CS2 matches/maps Jan 2024–Dec 2026, with map_number and both teams' round scores; full files are paid downloads. Free sample available. Provider documents a second-source change from 2025-12-22 and flags it.
- HLTV match pages remain a possible independent cross-check for BO3 format and map order; automation/access terms require review.

## Dota 2
- **OpenDota proMatches archive** — https://www.opendota.com/api/proMatches. Imported 172,077 raw rows in the current archive, spanning 2020-01-01 to 2026-12-21. 8,425 records lack series_id; series_type=1 combines BO2 and BO3, so series format is not independently confirmed by this endpoint alone.
- OpenDota field mapping reference: https://github-wiki-see.page/m/daltonhahn/eecs731-final_dota/wiki/pro-match-API. Documents series_type 0=BO1, 1=BO2 or BO3, 2=BO5; use as schema context, not primary authority.
- Tournament records: use for cross-checking series format and game order.
- Public professional-match archives: candidate source for bulk history. Verify coverage, provenance, match IDs, and license before use.
- Tournament records: use for cross-checking series format and game order.

## Required source register fields
provider, dataset_or_endpoint, url, access_method, date_coverage_start, date_coverage_end, last_checked_utc, license_or_terms, map_order_available, series_id_available, known_gaps, decision.

## Current decision
No source is yet certified as complete for the full requested period. Do not treat source marketing counts or partial snapshots as a verified population. Record actual downloaded row counts and coverage after ingestion.
