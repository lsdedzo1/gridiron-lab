# Inputs and limitations

This distribution starts at the modeling boundary. The original project also included data acquisition and earlier simulation versions. This snapshot omits historical development artifacts, raw season downloads and generated binaries. All inputs here are third-party observations or derived features. Verify source terms before redistributing them publicly. No publication permission is implied.

## Alumni simulation

The two player tables each contain the same 744 alumni in identical order, with and without external grades and honors. V4 blends these ratings 60/40 and re-estimates quarterbacks. The reduced stats.csv retains only eight metrics used by quarterback and kicker calculations. The original full extraction is described in [production notes](stats_notes.md). The original [roster](roster_notes.md) and [score](games_notes.md) notes refer to upstream files, some excluded here. The V3 comparison table supplies the prior title odds.

Ratings combine position-specific production, prior-year evidence, [Football Stat Lab](https://footballstatlab.com/players/war) grades, [offensive](https://nfllines.com/offensive-line-ratings/players/) and [defensive](https://nfllines.com/defensive-line-ratings/players/) line rankings and NFL Pro Bowl selections. The tournament uses judgment-based parameters. NFL score validation tests score behavior only. The positional weight fit uses same-season data and should be interpreted descriptively.

## Sack model

[Weekly rosters](https://nflreadr.nflverse.com/reference/load_rosters_weekly.html), [participation](https://nflreadr.nflverse.com/reference/load_participation.html) and play-by-play records come from [nflverse](https://github.com/nflverse/nflverse-data/releases). Source releases and identifiers can change. The extraction uses 2016–25, only the prior regular season to measure overlap, and Weeks 3–5 in 2017–25 for the analysis design. The outcome column is available only through 2021. The model report describes the remaining eligibility rules.

The optional prepare.py script rebuilds the play table given original files named roster_weekly_YEAR.csv, play_by_play_YEAR.csv and pbp_participation_YEAR.csv (or gzip equivalents). From data/sacks, run python ../../sacks/prepare.py /path/to/raw only on a scratch copy, as it writes plays.csv.gz. The bundled expanded.csv is its eligibility list. The default runner does not download or reconstruct the raw sources.
