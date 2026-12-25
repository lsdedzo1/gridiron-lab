# Do familiar offensive lines allow fewer sacks?
**Development study • December 25, 2026 • Exploratory**

## What the data support

The direction is consistent with a protective association. Its magnitude depends heavily on one year and its predictive benefit is small. Keep the evaluation outcomes masked until the primary analysis is fixed. There is no basis here for assigning a chemistry bonus to an alumni team.

Across 225 games in Weeks 3–5 of 2017–21, 1,086 of 17,247 eligible dropbacks ended in sacks (6.30%). Holding the other fitted terms fixed and increasing the shared-experience score by one development standard deviation (0.236 on the 0–1 scale) gave a mean modeled reduction of **0.56 percentage points**. This is a hypothetical shift in a regression, including possible extrapolation at high familiarity. Individual player ability, play calling and selection into stable lineups remain potential explanations.

| Development fit | Sack odds ratio per within-sample SD | Approximate 95% interval |
|---|---:|---:|
| Main | 0.904 | 0.819–0.999 |
| Less pooling of random effects | 0.907 | 0.803–1.023 |
| More pooling | 0.902 | 0.827–0.985 |
| Six or more observable pairs | 0.917 | 0.826–1.017 |
| All ten observable pairs | 0.908 | 0.788–1.046 |
| Include missing-down plays | 0.906 | 0.820–1.0005 |

The main interval barely excludes equal odds, and reasonable variations include equal odds. These intervals use local curvature with fixed penalty scales, without correction for exploratory model selection. They should not be presented as confirmatory evidence.

**Season dependence.** Dropping 2019 changes the log-odds estimate from −0.101 to −0.032, roughly 69% smaller in magnitude. Excluding other single years gives −0.103 to −0.138. The standardization is recomputed per subset. See omit.csv and influence.csv.

**Prediction.** Train on preceding years, then score the next year's observed dropbacks. The baseline excludes the explicit familiarity variable while retaining player and lineup effects. Unseen random effects default to zero. These are conditional play-level comparisons using observed personnel and game state, not pregame forecasts.

| Development test | Brier without familiarity | With familiarity | Lower error |
|---|---:|---:|---|
| 2019 | 0.062406 | 0.062251 | With |
| 2020 | 0.056892 | 0.056967 | Without |
| 2021 | 0.054412 | 0.054455 | Without |
| Pooled by play count | 0.057850 | 0.057839 | Essentially tied |

## Model and sample

The previous play audit identified 17,337 development and 13,865 evaluation dropbacks with exactly five identified offensive linemen and at least one measurable prior pair. The main fit requires a recorded down of 1–4. This excludes 90 development and 63 evaluation plays. Missing-down plays had zero recorded development sacks and were largely goal-line situations. We examined their inclusion during development. There are 436 distinct five-man combinations in the main development fit.

The response is a sack on a recorded dropback, excluding kneels and spikes. For each pair with prior history, divide shared offensive run/pass plays by plays involving either player during the preceding regular season. Average observed pair scores. Include known pair count, count without prior history and mean log prior workload to distinguish low overlap from missing history. The variable called rookies counts absent histories, including non-rookies.

The hierarchical logistic fit uses a sparse joint maximum a posteriori estimate. There are independent zero-centered Gaussian intercepts for quarterback, offense-season, defense-season, exact lineup, game, drive and each blocker. All five blocker terms enter each play. Assumed log-odds standard deviations are 0.26, 0.15, 0.21, 0.14, 0.10, 0.12 and 0.085. They were set for regularization, not learned from data. Sensitivity fits multiply them by 0.6 and 1.6. This is a penalized model with a local Gaussian approximation, not full posterior sampling. The effects can absorb some ability differences but cannot identify pure player talent. QB assignment requires one roster-listed QB on the field. Ambiguities share an unknown category. Context controls include down, distance, field position, shotgun, no-huddle, margin, final two minutes of either half, red zone, venue designation, week and season. Team labels use historical aliases normalized for joins. Annual position classification may depend on later roster information. No pressure or post-snap performance metric enters the predictors.

## Simulation design

The 2022–25 sample contains 13,802 eligible rows with blank sack outcomes. The simulations condition on observed exposure, down and distance, personnel, game context and schedule. The context can itself reflect previous game outcomes. This is a retrospective design exercise. Some NFL scores were also used in earlier projects. No real 2022–25 sack indicators entered the extraction or fitting.

The simulator transfers development slopes to the standardized evaluation design and zeros historical season effects. It draws group intercepts, centers the baseline rate on 6.30% and calibrates an exposure coefficient to give the specified mean probability change for a one-SD shift from zero. It then simulates Bernoulli outcomes and refits the same hierarchical model with its original penalty scales. The stress setting multiplies generating random-effect SDs by 1.5. Both settings assume random effects independent of familiarity. Neither simulates unobserved talent correlated with familiarity.

For each setting, 300 null simulations determine the 95th percentile of the absolute fitted coefficient. Another 300 replicate seeds check false alarms and power at each effect, reusing random draws across effects. The archive includes 4,800 fits, including calibration-seed alternatives excluded from reported detection rates. Wilson intervals quantify simulation precision conditional on the estimated cutoffs. Cutoff uncertainty adds error. This tests a simulation-calibrated decision rule under the stated assumptions. It does not validate the curvature intervals above or determine the probability that a real association exists.

## Within-team check

An exploratory decomposition separates each team's season-average familiarity across analyzed plays from the deviation on each play. All estimates here use one full-sample SD. The within-team-season odds ratio is **0.950 (0.768–1.174)**. The within component has only one-third of the overall standard deviation. Holding the team-season average fixed leaves far less variation. There is no clear evidence that the same offense allows fewer sacks on plays with a more familiar group. A separate within-QB version gives 0.896 (0.802–1.002). These use full development-period group means, so they are retrospective diagnostics only. They cannot control for all reasons a line changes, such as an injury or a tactical substitution.

## Recalibration and decision

The initial 300-draw calibration produced 9.0% and 7.7% false positive rates on separate 300-draw null sets. The approximately 5% target was missed. After observing the discrepancy, we added 1,500 fresh null draws per setting, leaving the previously generated 600 draws per effect for assessment. The original small-batch results remain in simulation_summary.csv. This is a disclosed post hoc planning refinement. There are 7,800 fits across both runs.

| Generating SD multiplier | Imposed decrease in percentage points | Detection rate | Conditional 95% simulation interval |
|---|---:|---:|---:|
| 1.0 | 0.00 | 6.0% | 4.4%–8.2% |
| 1.0 | 0.50 | 40.7% | 36.8%–44.6% |
| 1.0 | 0.75 | 71.7% | 67.9%–75.1% |
| 1.0 | 1.00 | 91.8% | 89.4%–93.8% |
| 1.5 | 0.00 | 6.0% | 4.4%–8.2% |
| 1.5 | 0.50 | 31.7% | 28.1%–35.5% |
| 1.5 | 0.75 | 57.5% | 53.5%–61.4% |
| 1.5 | 1.00 | 81.7% | 78.4%–84.6% |

The zero rows estimate false positives. Evaluate sensitivity at 0.50 and 0.75 points before interpreting the exploratory 0.56-point change. The development coefficient is not a known simulation input. A null evaluation could still be consistent with a practically relevant association.

**Decision.** Treat this as a pilot. Do not claim an independent familiarity effect from these results. Before unmasking, register the outcome, game and player inclusion rules, random-effect treatment, quality covariates and validation metric. Compare against a model permitting quality to correlate with familiarity. Include 2019 as a prespecified influence check, without dropping it selectively. Report any later prospective evaluation separately.

