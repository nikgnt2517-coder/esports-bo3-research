# Methodology

## 1. Inclusion criteria

### CS2
- Counter-Strike 2 only; exclude all CS:GO records.
- Include series explicitly identified as BO3.
- Require a reliable series identifier, map ordering, and final map score.
- Primary outcome: total rounds on map 2.

### Dota 2
- Include BO3 series from 2020 through 2026.
- Require a reliable series identifier, map ordering, and map-level team kills.
- Primary outcome: total kills on map 2.

Include all tournament tiers when source coverage permits. Do not silently label an event tier if the source does not provide a defensible classification.

## 2. Source hierarchy
Prefer official tournament/game records and established match-data providers with stable IDs and map-level detail. Use community datasets only after checking provenance, date coverage, schema, duplicates, and redistribution terms. Cross-check a sample against an independent source.

Potential source families to evaluate:
- CS2: HLTV match/map pages and public community datasets; tournament data providers where licensing permits.
- Dota 2: OpenDota match/series endpoints and professional match archives; tournament records for cross-checking.

This is a candidate-source list, not a statement that complete coverage has already been obtained.

## 3. Collection and normalization
1. Inventory source endpoints/datasets and record their date coverage and terms.
2. Download or query raw data without altering it.
3. Store source snapshot metadata (URL, retrieval time, file hash, provider).
4. Resolve series-to-map order using provider IDs and explicit game numbers.
5. Normalize team names while retaining original names.
6. Deduplicate within provider by native IDs; cross-provider deduplication uses series metadata plus map identity and is manually audited when ambiguous.
7. Validate scores, dates, map numbers, BO3 format, and winner.
8. Keep exclusions in a separate log with reason codes.
9. Do not publish raw data where provider terms prohibit redistribution; publish scripts, manifests, and derived aggregates instead.

## 4. Descriptive analysis
For map 1 and map 2 separately, report:
- sample size, mean, median, standard deviation, interquartile range;
- quantiles and histograms/distributions;
- missingness and coverage by year, tier, tournament, and source.

Compare map 2 with map 1 using paired series where both maps are observed. Report the mean/median difference and uncertainty intervals. Use bootstrap resampling clustered by series or tournament where appropriate, rather than treating every map as fully independent.

## 5. Stratification and sensitivity
- CS2: year, tournament tier (Tier 1 only in the primary sample), team tiers as descriptive metadata, map name, overtime status, and source.
- Dota 2: year, patch, tournament tier (Tier 1 only in the primary sample), team tiers as descriptive metadata, and source; optionally stratify by game duration.
- Repeat analyses excluding uncertain tier labels and low-coverage sources.
- Check whether conclusions change when restricting to tournaments with complete map-order information.

## 6. Reporting
Every report must state:
- collection date and dataset version;
- number of series and maps by year/source/tier;
- inclusion/exclusion counts and reasons;
- missing fields and known source gaps;
- exact definitions and statistical methods;
- uncertainty intervals and sensitivity results.

No causal interpretation should be made from descriptive map-to-map differences alone. This research is not betting advice.
