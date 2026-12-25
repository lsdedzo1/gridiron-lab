# What if the NFL went back to college?

**The Alumni Bowl • 744 NFL players • 22 universities • One trophy**

Joe Burrow looks left and sees Ja’Marr Chase. He looks right and sees Justin Jefferson.

For a second, it’s 2019 in Baton Rouge again.

Then he looks straight ahead. Georgia has Jalen Carter.

That’s where my argument about which school produces the best receivers got a little out of hand. I wanted to know if LSU could win the whole thing once everybody else got their guys back, too.

## Who are you taking?

**LSU** gets the reunion. **Ohio State** can line up Garrett Wilson and Jaxon Smith-Njigba on the same play. **Alabama** can give Derrick Henry a breather and send in Jahmyr Gibbs. And if you like **Georgia**, you probably want to know how long Burrow has to throw.

There’s one catch. You have to bring the whole school.

I took a [snapshot of NFL rosters](docs/roster_notes.md). Each player goes to one school, even if he transferred. Every school with 22 or more players gets in. If you have six receivers and no quarterback, you get a replacement quarterback. You still have six receivers.

Everybody plays everybody once. Eight teams make the playoffs. Lose there and you’re done.

**Pick your champion before opening the results.**

<details>
<summary><strong>First, does LSU get past Georgia?</strong></summary>

Only about one time in three. Georgia won **65.0%** of their regular-season meetings. LSU still reached the playoffs in 77.3% of seasons.

Here’s the part that would drive me crazy as an LSU fan. Even if you get past Georgia, there’s another team that beat LSU even more often.

</details>

<details>
<summary><strong>Open the trophy case</strong></summary>

Alabama beat LSU in **67.8%** of their meetings. Against Georgia, that edge narrowed to **55.4%**. Play that game once on a Saturday night and I’m staying up for the fourth quarter.

| School | Titles in 6,000 simulated seasons | Share |
|---|---:|---:|
| Alabama | 1,744 | 29.1% |
| Georgia | 1,434 | 23.9% |
| Ohio State | 943 | 15.7% |
| LSU | 445 | 7.4% |
| Other 18 schools | 1,434 | 23.9% |

Georgia alone won exactly as many championships as the bottom 18 schools combined. And LSU still got 445 parades in Baton Rouge.

</details>

<details>
<summary><strong>Could a different set of rules change the favorite?</strong></summary>

I ran 6,000 more seasons under alternative assumptions. When I limited the field to schools that could fill every starting slot Alabama and Georgia finished at 30.6% and 27.4%. In the reference scenario they finished at 33.9% and 23.7%. Same order, very different gaps. These are model estimates. Ratings, replacement players and tactics all shape the result.

[Compare the scenarios](docs/results/standings.csv) · [Read the engineering review](docs/Engineering.md)

</details>

## Settle your own rivalry

From the project folder, run this with Python 3. No packages needed.

```bash
python matchup.py "Ohio State" Michigan
```

Pick any two [schools in the field](docs/results/matrix.csv). The tool reads their 6,000 simulated regular-season meetings. Each row in the matrix gives the team's win share against the opponent in each column.

## Inside Gridiron Lab

[Python builds the seasons](alumni/seasons.py), [teams search for tactics](alumni/tactics.py) and a [C++ engine](alumni/engine.cpp) handles downs, possession and the clock.

One thing I left out was a bonus for former teammates. I studied a narrower question using 17,247 NFL dropbacks. Did familiarity among offensive linemen help predict sacks? It helped in only one of three test years. [Read the study](docs/Model_Report.md).

This public edition includes source code and aggregate results. The [third-party inputs](docs/Data.md) and player-level dashboard are excluded pending redistribution review. Full simulation runs require those inputs. You can test fourth-down possession changes independently with a C++17 compiler.

```bash
g++ -std=c++17 tests/turnover.cpp -o /tmp/gridiron-turnover && /tmp/gridiron-turnover
```

Developed with AI assistance for research, code, testing and writing.

## Alumni watch

[First live snapshot](weekly.md) · [Refresh history](https://github.com/lsdedzo1/gridiron-lab/actions/workflows/alumni.yml)

The separate weekly report uses nflverse roster, schedule and player data. Run `python -m pip install nflreadpy==0.2.0` and `python refresh.py` to rebuild weekly.md locally. After merge, Thursday runs at 14:17 UTC deliver updated summaries and artifacts in Actions. The committed snapshot stays fixed. A new regular season needs one completed week before the report can run.
