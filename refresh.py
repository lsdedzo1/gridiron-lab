"""Compare current active alumni with their latest completed regular week."""
from collections import Counter
from pathlib import Path


def summarize(rosters, games, stats):
    active = [p for p in rosters if p["status"] == "ACT"]
    teams = Counter(p["team"] for p in active)
    ids = {p["gsis_id"] for p in active}
    if len(teams) != 32 or min(teams.values()) < 40 or len(ids) != len(active) or not all(ids):
        raise ValueError("Incomplete or duplicate active roster")
    schedule = {}
    for game in games:
        if game["game_type"] == "REG":
            schedule.setdefault(game["week"], {})[game["game_id"]] = game["result"]
    week = max(w for w, group in schedule.items() if all(x is not None for x in group.values()))
    samples = [s for s in stats if s["season_type"] == "REG" and s["week"] == week]
    usage = {s["player_id"]: s for s in samples}
    if len(samples) != len(usage) or {s["game_id"] for s in samples} != set(schedule[week]):
        raise ValueError("Duplicate players or missing game statistics")
    if len(ids & usage.keys()) < 500:
        raise ValueError("Insufficient player ID matches")
    counts = Counter(p["college"] for p in active if p["college"])
    if sum(counts.values()) < .95 * len(active):
        raise ValueError("College coverage below 95%")
    rows = []
    for school, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        if count >= 22:
            group = [usage[p["gsis_id"]] for p in active
                     if p["college"] == school and p["gsis_id"] in usage]
            totals = [sum(p[field] or 0 for p in group) for field in ("attempts", "carries", "targets")]
            rows.append([school, count, len(group), *totals])
    return week, len(active), len(active) - sum(counts.values()), rows


def main():
    import nflreadpy as nfl
    season = nfl.get_current_season()
    tables = [loader(season) for loader in
              (nfl.load_rosters, nfl.load_schedules, nfl.load_player_stats)]
    week, size, missing, rows = summarize(*(t.to_dicts() for t in tables))
    lines = [f"# Alumni watch · {season} · Week {week}", "",
             f"{size} active players across 32 teams. {missing} without a college excluded.", "",
             "Current ACT rosters, grouped by nflverse college label. Workload covers the last complete regular-season week for those players. Byes and roster changes affect totals. Matched counts players with a weekly stat row. These totals do not change the Alumni Bowl odds.", "",
             "| School | Active | Matched | Pass attempts | Carries | Targets |",
             "|---|---:|---:|---:|---:|---:|"]
    lines.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
    lines.extend(["", "Aggregated from [nflverse](https://github.com/nflverse/nflverse-data) via nflreadpy · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)."])
    Path("weekly.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
