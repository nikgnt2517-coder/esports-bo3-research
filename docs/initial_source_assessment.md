# Initial source assessment

Checked: 2026-12-21

## CS2 candidates

### Cito-GG / Cito API public sample
- Public GitHub dataset repository: https://github.com/Cito-GG/cs2-dataset
- Dataset landing page: https://citoapi.com/cs2-dataset/
- Search-indexed documentation describes CSV and Parquet tables for completed series and individual maps, with map_number, map_name, and per-map round scores.
- The free sample is rolling and limited to approximately 30 days. The provider describes a much larger historical archive as paid/API access.
- Decision: useful for schema testing and recent-sample validation, not a free full-history solution.

### Owls Insight historical data
- Dataset documentation: https://owlsinsight.com/historical-data/datasets
- Search-indexed documentation describes monthly CS2 match and map files from Jan 2024 to Dec 2026, with map_number, map_name, and team round scores.
- Decision: promising for bulk CS2 coverage; must verify actual download access, row-level series format, licensing, and the 2023 gap before ingestion.

## Dota 2 candidates

### OpenDota / professional match data
- Publicly documented pro-match fields include match_id, series_id, series_type, radiant_score, dire_score, league metadata, and match timestamp.
- A public API/data description identifies series_type value 1 as Best of 2 or 3, so series_type alone is not sufficient to distinguish BO3 from BO2. Need series score or independent series metadata.
- Decision: likely core source for map-level kills, but BO3 series reconstruction and map ordering must be audited.

### Kaggle Dota 2 Pro League Matches 2018–2023
- Public dataset discussion: https://www.kaggle.com/discussions/general/419800
- Described by its author as a professional match dataset collected using OpenDota, with coverage advertised from 2018 through 2023.
- Decision: candidate for historical supplementation; download availability, license, map-level schema, series linkage, and duplicate overlap with OpenDota need verification.

### Zenodo professional Dota dataset (2023–2026)
- https://zenodo.org/records/23166182
- Search-indexed record describes 90,530 professional matches from 2023-02-04 to 2026-03-18, but the dataset is designed around live feature snapshots rather than a clean BO3 series/map-order table.
- Decision: not a direct primary source for our target metric; potentially useful for cross-checks only if match IDs and end-of-game kills are present.

## Important limits
- A source describing large archive counts does not prove that the full raw archive is freely downloadable.
- No historical sample has yet passed row-level validation for BO3 identification and map numbering.
- No descriptive statistics or claims about map 2 are published at this stage.
- Next: obtain public downloadable map-level data, test BO3 reconstruction, document license/coverage, and validate a sample against independent match pages.
