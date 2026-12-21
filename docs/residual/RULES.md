# How much does one example tell us?

A CPU reference for categories 23, 24, 25 and 30. All rules are supplied to the symbolic predictor in advance. This isolates how examples disambiguate a known family. It makes no claim about neural rule discovery.

Use every triple of slope 1–4, intercept 0–3 and bend 0–2. The candidate formula is `slope * x + intercept + bend * choose(x, 3)`. The oracle instead advances a sequence with constant third difference. Each of the 48 episodes starts with observations at x = 0 and 1. The third is either redundant (x = 2), distinguishing (x = 3) or contradictory (x = 3 with seven added to its answer). Score x = 5 through 12 without updating. Every treatment has the same number of observations. No benchmark bank, validation examples, models or blind data are read.

| Third observation | Possible rules per episode | Exact with forced guess / 384 | Revisions | Abstentions | Posterior bits per answer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Redundant | 3 | 128 | 0 | 0 | 1.585 |
| Distinguishing | 1 | 384 | 256 | 0 | 0 |
| Contradictory | 0 | 0 | 0 | 384 | Undefined |

The posterior is uniform over surviving rules and exact ties favor the smallest answer. Abstention contributes no correct predictions. A memorized lookup table has no entry for these inputs. A character trigram trained only on the same observations (decimal output plus newline, add-one smoothing, maximum five characters, stable alphabet order) has 0, 0 and 1 exact answers respectively. The model with the correct rules has a large prior advantage. A perfect score under those conditions is a positive control. The 384 queries are clustered in 48 episodes.

## Costs and checks

For each condition the eager search performs 13,824 counted prefix and bend evaluations. Stopping on the first inconsistency and sharing the linear prefix requires 4,032. Both produce identical survivors in every episode. The counts exclude lookup, control flow and construction. Actual elapsed speed may differ.

A canonical JSON list of surviving triples for the 48 episodes takes 1,200 bytes in the redundant condition and 432 in the distinguishing condition. The corresponding example tables take 918 and 938 bytes. Decoder cost, exception handling, traffic and the search procedure are excluded. An empty survivor set is an error signal. Revision with exceptions, recovered branches, context trees and matched neural competitors remain open.

Run the self-contained reference and the independent checks with Python 3.12 from the repository root. The offline explorer runs the identical reference at build time and exports the aggregate rows under Fast screens, Rule evidence.

```bash
python -m sss.suites.ascii_school.rule_evidence
python -m unittest sss_tests.test_ascii_rule_evidence
```

## Category 35 · When interpolation hides a shortcut

Run `python -BS -m tools.residual.mechanism` for [paired development episodes](fixture-v1/mechanism.csv). With observations at 0, 1 and 3, a linear shortcut that stores the observations verbatim reproduces and interpolates at 2 in 48/48 cases. It passes each remaining check in only 16/48 cases, exactly the linear subset. The supplied family passes 48/48 at each level.

Checks cover extrapolation through 12, constant third differences, changing the slope with paired predictions, exact rule identification, applying the function twice starting at 3 and a verified 13-state finite difference explanation. The independent recurrence supplies the answers. These synthetic controls validate the scoring distinction. The archived [neural lookup interventions](binding/README.md) lack comparable rule traces and cannot receive a rule recovery score.
