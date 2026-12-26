# Spending a second write on one call in four

**State plus request failed the registered test.** On Repeat it
added 13 correct answers over request alone, with a paired interval
of [−9, 37]. More importantly for consistent use, it solved **11
complete families versus 48**. Every method had to choose among
the same four calls. The choice could vary across views of a table.

[Design and commands](../WRITE-BUDGET.md) ·
[Four readers and every allocation](budget1.json) ·
[Panel and grouping d745e63](../../../../sss/suites/ascii_school/reader_budget.py) ·
[Crossed oracle](../../../../sss/suites/ascii_school/reader_crossing.py) ·
[Policy](../../../../sss_integration/reader_budget.py) ·
[Execution b3cb9a8](../../../../sss_integration/reader_budget_run.py) ·
[Audit 9f9ff01](../../../../tools/residual/reader_budget.py) ·
[Tests](../../../../sss_tests/test_reader_budget.py)

## Which calls benefited?

Repeat is the 7311 reader trained with hints on repeated practice.
It located both records on all 1,536 new calls. A write to the
current address alone solved 1,013. Adding the previous address
solved the remaining 523, all on changes of relation. The selector
had 384 reruns. Even with labels, the allocation sets allowed it
to fix at most 341 errors. This left 83 answers of headroom over
the stronger of the two primary controls.

Each strict family requires all 16 answers with stop. Counts in the
last two columns give relation allocations and calls actually
corrected among the 384 choices, relative to one write. There were
no lost answers on Repeat for any correct-address policy.

| Choice | Correct /1,536 | Strict /96 | Relation | Fixed |
|---|---:|---:|---:|---:|
| Request and state | 1,284 | 11 | 384 | 271 |
| Request alone or relation first | 1,271 | 48 | 384 | 258 |
| State swapped between tables | 1,265 | 9 | 384 | 252 |
| State alone | 1,263 | 20 | 383 | 250 |
| Lowest confidence | 1,266 | 23 | 383 | 253 |
| Key first | 1,013 | 0 | 0 | 0 |
| Random | 1,130 | 22 | 176 | 117 |
| Label-based best | 1,354 | 49 | 362 | 341 |
| Label-based worst | 1,013 | 0 | 77 | 0 |

The primary corrected 271/523 beneficial cases and chose 113/1,013
unchanged cases. Its gain over swapped state was 19 [−12, 50].
Both primary contrasts required at least 16 and positive lower
limits. It beat random by 154 [116, 191] and wrong-address writes
by 274 [254, 294]. The latter solved 1,010 answers and zero families.
All intervals use 2,000 paired draws of 48 graph pairs, conditional
on this reader and fit. No adjustment for the broader search.

## Why count whole families?

Request alone always favored relation changes and broke ties once
per graph pair across all views. It assigned every relation rerun
to one of the two graphs, guaranteeing full coverage for half the
graphs. State-dependent choices could split coverage. Even the
label-based best choice maximizes individual answers. Its 49
complete families need not be the maximum possible family score.

| Policy | Key /384 | Relation /384 | Payload /768 | Order /768 | Margin |
|---|---:|---:|---:|---:|---:|
| One write | 384 / 384 | 47 / 179 | 415 / 742 | 492 / 40 | 6.43 |
| Request and state | 384 / 384 | 175 / 316 | 552 / 746 | 609 / 68 | 12.87 |
| Request alone | 384 / 384 | 219 / 295 | 592 / 752 | 629 / 18 | 12.51 |
| Swapped state | 384 / 384 | 174 / 299 | 552 / 750 | 596 / 79 | 12.13 |
| Two writes | 384 / 384 | 384 / 384 | 768 / 768 | 768 / 0 | 18.55 |

Cells give both correct / answer flips. Order should preserve the
answer. The other three changes should flip it. The primary left
252 incorrect answers and produced more order flips than one write.
These totals cannot identify which choices changed across views.

On 768 separate practice calls Repeat scored 527 with one write,
657 with allocation and 768 with two. Mean signed gain on practice
was 0.314. The fitted rule predicted 0.316 across development calls
versus 0.340 observed, and 0.652 on selected calls versus 271/384.
Mean squared gain errors were 0.108 for the primary, 0.110 for
request alone and 0.175 for state alone. The primary had no ties.

## Other readers and costs

| Reader | Practice one / chosen / two | Development one / chosen / two | Strict chosen | Extra wins / losses | Predicted / observed gain | Squared error |
|---|---|---|---:|---|---|---:|
| Row | 763 / 765 / 765 | 1,525 / 1,530 / 1,530 | 93 | 5 / 0 | .0032 / .0033 | .0031 |
| Baseline | 81 / 86 / 74 | 148 / 142 / 133 | 0 | 2 / 8 | −.0089 / −.0098 | .0240 |
| New | 50 / 50 / 50 | 128 / 128 / 128 | 0 | 0 / 0 | 0 / 0 | 0 |

Row (7611 row supervision) recovered all five possible improvements.
Request alone recovered four, leaving inadequate headroom. Baseline
(7611 packet baseline) had 11 beneficial and 26 harmful cases.
New (7311 changing practice) had 384 tied allocation sets and no
change in correctness anywhere. Both failed the ordinary reader
control. Negative controls scored zero and scan solved all 96 on
every reader. The aggregate includes the full edit, gain partition,
paired transition and calibration tables for each policy and reader.

| Reader | Locate | First | Choose | Extra | Budgeted total | Complete experiment |
|---|---:|---:|---:|---:|---:|---:|
| Repeat | 77.26 | 152.04 | .010 | 41.88 | 271.19 | 1,192.98 |
| Row | 77.56 | 149.31 | .010 | 38.39 | 265.26 | 1,148.09 |
| Baseline | 76.66 | 156.00 | .011 | 41.12 | 273.79 | 1,185.55 |
| New | 71.05 | 149.17 | .009 | 39.45 | 259.68 | 1,122.38 |

These are CPU seconds elapsed with two threads per reader and
concurrent jobs. The primary executed one initial write per call,
then two writes for each selected call. That costs six writes per
four calls. Output tokens and logits matched the counterfactual
construction exactly for all four readers. Other allocations are
simulated at that budget. Complete cost includes data checks,
practice, controls, counterfactual generation and analysis.
The selector receives an externally supplied comparison between
requests. Autonomous halting remains open.

```sh
python -BS -m tools.residual.reader_budget docs/residual/reader-transfer/paired/budget1.json
```
