# BO3 Esports Research

Reproducible historical study of best-of-three (BO3) esports series.

## Scope
- **CS2:** Counter-Strike 2 only (exclude CS:GO), from the CS2 release era onward; analyze total rounds on map 2.
- **Dota 2:** professional and semi-professional BO3 series, 2020–2026; analyze total kills on map 2.
- Include only Tier 1 tournaments. Do not exclude teams based on team tier: T1 tournaments may contain T1, T2, T3, and lower-tier teams.
- Keep map 1 as a comparison group; the primary outcome is map 2.

## Research principles
1. Store one row per played map, not one row per series.
2. Preserve source identifiers and source URLs for auditability.
3. Deduplicate using provider match IDs; retain cross-provider IDs where available.
4. Distinguish missing, unknown, forfeited, and unplayed maps. Never convert missing values to zero.
5. Record overtime separately for CS2; use the actual final round count.
6. For Dota 2, sum team kills from the completed map record; do not infer kills from series score.
7. Keep raw source extracts immutable and document every transformation.
8. Report coverage, exclusions, missingness, and source limitations alongside all statistics.
9. Do not interpret descriptive differences as causal effects without evidence.
10. This is historical statistical research, not a recommendation to place bets.

## Repository layout
- docs/data_dictionary.md — field definitions and validation rules.
- docs/methodology.md — collection, cleaning, and analysis protocol.
- data/raw/ — source snapshots (only after licensing/redistribution terms are checked).
- data/processed/ — normalized map-level tables.
- scripts/ — reproducible ingestion and analysis code.
- reports/ — dated summaries and coverage reports.

## Current status
Project structure and research protocol initialized. No historical match dataset has yet been certified. The first milestone is source inventory and a reproducible ingestion pipeline; statistical conclusions will only be published after validation.

## Primary outputs
- CS2 map-level CSV/XLSX: one row per map, with map number and total rounds.
- Dota 2 map-level CSV/XLSX: one row per map, with map number and total kills.
- Coverage report: years, Tier 1 tournaments, participating teams of all tiers, series, maps, and missing fields.
- Statistical report: map 1 vs map 2, overall and stratified analyses, uncertainty intervals, and sensitivity checks.
