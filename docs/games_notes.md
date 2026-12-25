# NFL scores for model calibration and testing

Collected December 25, 2026 from the structured NFL schedule feed in OpenAI web search. The sports schedule requests used league nfl, num_games 80 and the inclusive windows below. Only completed regular-season games are included. The last game was December 21, 2026. Week 16 was deliberately excluded. The [NFL schedule](https://www.nfl.com/schedules/2026/by-week/week-15) offers a public cross-check by season and week.

Each row records the scheduled home and away clubs, including designated hosts at neutral venues. Final points include all scoring phases and overtime. The data cannot isolate offensive points, special teams, defensive scores, injuries, play types, or drives. Weeks start on Wednesday in the feed's Pacific time zone. The Week 1 anchors were September 4, 2024, September 3, 2025, and September 9, 2026. LA becomes LAR and JAC becomes JAX. The dated file uses away-first columns while games.csv uses home-first columns.

|Season|Weeks|Games|Games per team|Ties|Mean points per team-game|
|---|---|---:|---:|---:|---:|
|2024|1–18|272|17|0|22.91|
|2025|1–18|272|17|1|23.01|
|2026|1–15|224|14|2|23.11|

All 768 rows are unique. All 32 teams appear in every season, with no duplicate team-week entries. A holdout of real NFL games can test whether simulated scores are plausible. It cannot validate the relative strength of hypothetical university teams.

## Retrieval windows

- 2024-09-05 to 2024-10-01
- 2024-10-02 to 2024-10-29
- 2024-10-30 to 2024-11-26
- 2024-11-27 to 2024-12-24
- 2024-12-25 to 2025-01-07
- 2025-09-04 to 2025-09-30
- 2025-10-01 to 2025-10-28
- 2025-10-29 to 2025-11-25
- 2025-11-26 to 2025-12-23
- 2025-12-24 to 2026-01-06
- 2026-09-09 to 2026-10-06
- 2026-10-07 to 2026-11-03
- 2026-11-04 to 2026-12-01
- 2026-12-02 to 2026-12-22
