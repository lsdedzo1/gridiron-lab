"""Look up simulated regular-season results for two schools."""
import argparse
import csv
from pathlib import Path

with (Path(__file__).parent / "docs/results/matrix.csv").open() as stream:
    rows = {row[""].casefold(): row for row in csv.DictReader(stream)}

parser = argparse.ArgumentParser(description=__doc__, epilog=", ".join(r[""] for r in rows.values()))
parser.add_argument("team", type=str.casefold)
parser.add_argument("opponent", type=str.casefold)
args = parser.parse_args()
if args.team == args.opponent or {args.team, args.opponent} - rows.keys():
    parser.error("Choose two different schools. Run with -h to see the field.")
a, b = rows[args.team], rows[args.opponent]
for team, rival in [(a, b), (b, a)]:
    print(f'{team[""]}  {float(team[rival[""]]):.1%}')
