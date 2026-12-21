# Data dictionary

One record represents one **played map** in a BO3 series. Keep provider-native IDs in addition to normalized fields.

## CS2

| Field | Type | Definition / rule |
|---|---|---|
| provider | string | Source/provider name |
| provider_match_id | string | Stable series or match identifier from provider |
| provider_map_id | string | Stable map identifier if supplied |
| date_utc | date | Map/series date in UTC |
| game | string | Must be CS2; exclude CS:GO |
| tournament | string | Tournament/event name as supplied |
| tier | string | Source tier or normalized tier; use unknown when unavailable |
| format | string | Must identify BO3 |
| team_a | string | First team in source |
| team_b | string | Second team in source |
| map_number | integer | 1, 2, or 3 |
| map_name | string | Played map |
| team_a_rounds | integer | Final rounds won by team A |
| team_b_rounds | integer | Final rounds won by team B |
| total_rounds | integer | team_a_rounds + team_b_rounds |
| overtime | boolean | True when map went beyond regulation |
| winner | string | Winning team name |
| source_url | string | Direct source page/API URL |
| collected_at_utc | datetime | Collection timestamp |
| notes | string | Caveats, corrections, or parsing notes |

Validation: rounds must be non-negative integers; total_rounds must equal the sum of both teams' rounds; winner must agree with the score; map_number must be 1–3. Overtime must not be inferred solely from a high total if regulation rules are unknown.

## Dota 2

| Field | Type | Definition / rule |
|---|---|---|
| provider | string | Source/provider name |
| series_id | string | Stable series identifier if available |
| match_id | string | Unique map/game identifier |
| date_utc | date | Match date in UTC |
| tournament | string | Tournament/event name |
| tier | string | Source tier or normalized tier; use unknown when unavailable |
| format | string | Must identify BO3 |
| team_radiant | string | Radiant team |
| team_dire | string | Dire team |
| map_number | integer | 1, 2, or 3 |
| patch | string | Dota 2 patch/version if available |
| duration_seconds | integer | Game duration in seconds |
| radiant_kills | integer | Final Radiant kills |
| dire_kills | integer | Final Dire kills |
| total_kills | integer | radiant_kills + dire_kills |
| winner | string | Winning team name |
| source_url | string | Direct source page/API URL |
| collected_at_utc | datetime | Collection timestamp |
| notes | string | Caveats, corrections, or parsing notes |

Validation: kills and duration must be non-negative; total_kills must equal radiant_kills + dire_kills; map_number must be 1–3. Do not use series score as a substitute for map-level kills.

## Missing values and provenance
- Use empty/null for unknown values, never zero.
- Keep raw provider values in raw extracts; normalized values belong in processed tables.
- Every processed row must retain a provider ID and source URL.
- If series-to-map ordering cannot be established reliably, exclude the row from map-number analyses and report it separately.
