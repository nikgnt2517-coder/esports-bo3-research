# Source inventory (initial)

Status: candidate sources identified; coverage and licensing still require verification before ingestion.

## CS2
- HLTV match pages: candidate source for BO3 series, map order, map names, and final scores. Access, automation constraints, and terms must be reviewed before use.
- Public CS2 datasets: candidate source family for bulk historical map data. Each dataset must be checked for CS2-only coverage, date range, duplicate handling, map order, and license.
- Commercial esports APIs: potentially useful for broader coverage, but do not assume access or redistribution rights.

## Dota 2
- OpenDota: candidate source for map-level match records and professional match metadata. Series linkage and map number must be established separately and validated.
- Public professional-match archives: candidate source for bulk history. Verify coverage, provenance, match IDs, and license before use.
- Tournament records: use for cross-checking series format and game order.

## Required source register fields
provider, dataset_or_endpoint, url, access_method, date_coverage_start, date_coverage_end, last_checked_utc, license_or_terms, map_order_available, series_id_available, known_gaps, decision.

## Current decision
No source is yet certified as complete for the full requested period. Do not treat source marketing counts or partial snapshots as a verified population. Record actual downloaded row counts and coverage after ingestion.
