# Engineering review · Alumni Bowl 4.1 and the sack study

## Findings and changes

| Finding | Resolution | How to check |
|---|---|---|
| A fourth-down takeaway could fall through to turnover-on-downs logic and reset the new field position and clock. | End scrimmage resolution immediately once a possession change is set. | tests/turnover.cpp checks a return, a fourth-down stop and a conversion. |
| A failed analysis could leave partial files beside successful results. | Each run stages files independently. Only a completed analysis promotes outputs, and a manifest tracks obsolete products. | tests/test_guards.py simulates a failure and a change in output files. |
| Evaluation label protection used an assertion that optimized Python could disable. | inputs.py checks masking, binary training labels and unique plays before fitting. | The guard suite passes intentionally invalid inputs. |
| Importing the optimizer required a play table on disk. | solver.py takes explicit matrices and responses. It does no file I/O. | The solver test uses four synthetic observations and complementary responses. |
| Simulation re-created identical baseline states for four effect sizes. | One worker task now shares the same state and uniform draws across effects for each seed and variance setting. | Compare sim.csv, null.csv and recalibrated.csv with the reference runs. |
| Feature extraction relied on an implicit previous-year global. | year accepts its prior state explicitly. Raw loading and play selection are separate functions. | Rebuild from the original source snapshots and compare decompressed rows. |

## What changed in the results

The updated engine was recalibrated and the policies were retrained. In 6,000 main seasons Alabama won 1,744 titles, Georgia 1,434 and Ohio State 943. The previous counts were 1,642, 1,451 and 945. Changing possession logic also changes later random draws. These differences include sampling variation and policy changes. They are not isolated estimates of the cost of a fourth-down turnover.

The rolling NFL score check yielded a game-win Brier score of 0.2227 versus 0.2516 for the home-advantage baseline. The earlier engine scored 0.2190 on the same historical games. The correction follows the possession rule and does not improve this particular historical metric. The test covers NFL score behavior, not the transfer from player ratings to alumni results.

## Performance and boundaries

For T teams, each season processes T(T−1)/2 regular games plus seven postseason games. The schedule is split into 11 batches. The full field has 231 regular games per season. The engine uses contiguous arrays across the Python/C++ boundary. It validates the 14-input width in Python. Ties use randomized resolution. The engine is still an approximation of football rules.

The model stores the design in compressed sparse row format. A gradient evaluation scales with the number of nonzero entries. The solver caches a transpose and diagonal scaling across fits. The 7,800 optimizations remain the dominant cost. Shared simulation setup reduces 7,800 baseline preparations to 4,200 without reducing the number of fits. No wall-clock speedup is claimed.

Runtime dependencies are NumPy for arrays and random draws, pandas for tables and joins, and SciPy for optimization, sparse matrices and sampling. Python's unittest and ctypes cover testing and the native interface. Ruff and clang-format are development tools only.

## Remaining limitations

Use Linux with Python 3.12 and a C++17 compiler for the tested workflows. Full research simulations use fork-based workers. Internal scripts expect the runner's working directory, and some still read inputs when imported. Avoid concurrent runs of the same study into the same output directory. Output promotion is per file and cannot guarantee recovery from an interrupted filesystem write. Historical checks are tied to the frozen inputs and seeded reference environment. Source redistribution rights still require review before making the data public.
