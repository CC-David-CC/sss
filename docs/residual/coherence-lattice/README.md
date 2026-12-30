# Coherence Lattice · what makes a memory hard to correct?

**An unused answer can become so weak that it takes a long time to learn it.**
In a two-link simulation, giving the faded alternative a fresh start cut the time
to half strength from **76.82 to 12.82**. Weakening the old answer alone left
that time at 76.82. This suggests testing whether a packet reader can reopen an
unused route when fresh evidence contradicts its memory.

These are CPU simulations on synthetic associations. We used a fixed reader,
supplied the operation order and evaluated no trained checkpoint. Times are in
units of ηt. They do not correspond to optimizer steps or seconds.

[Methods and controls](METHOD.md) · [Primary results](results.json) ·
[Correction experiment](switch.json) · [Interactive report](index.html)

For the interactive version, open the report on GitHub, choose **Download raw file**
and open it locally in a browser. It works offline. Change the amount of prior
practice, switch between writers, vary the corrective signal or compare read times.

## The first correct answer can hide a weak memory

We taught one link for 64 time units while its alternative received zero
agreement. Then we switched the evidence. The new answer took first place
after **39.01** units, when both links had a strength of only **0.000193**.
It took **76.82** units for the new link to reach half its steady strength
of 3.326. A moving average with the same decay rate and full-agreement
equilibrium reached both milestones in **2.77** units.

![The adaptive rule took longer to change its answer and regain strength after longer prior practice. At four units the times were 3.99 and 16.82. At 64 they were 39.01 and 76.82.](reversal.svg)

To separate the two effects of practice we ran an [exploratory control](switch.json).
We reset selected **link strengths** to 0.1 just before the switch. In the original
test the old link had reached 3.3257 and the unused link had fallen to 0.0000000113.

| Link reset after 64 units | Time to lead | Time to half strength |
|---|---:|---:|
| Neither | 39.01 | 76.82 |
| Old only | 32.00 | 76.82 |
| Unused only | 7.09 | 12.82 |
| Both | 0.00, tied at switch | 12.82 |

The links evolve independently under imposed evidence. Weakening the old link
changes who leads, but it cannot accelerate the new link's growth in this setup.
Starting the unused link at exactly zero prevents any growth under this rule.
The reset experiment assumes we already know which link will matter.
A learned system would have to discover it and protect unrelated memories.

## What the six tests establish

Both public development panels have 48 tables with 12 keys and two operations.
Below, **fresh** is the historical SSS panel name. These tables have been inspected
before. The [results](results.json) report validation and fresh separately.
Questions on one table share the same written memory.

| Test | Observation on fresh tables or the scalar test | Interpretation |
|---|---|---|
| CL-01 · Retention | Under zero agreement, the adaptive link followed ordinary exponential decay exactly. | Holding every phase equal produces maximum agreement. Freeze writing during a phase reset if the intent is to preserve weights. |
| CL-02 · State reset | After resetting the phases, retained links answered 1,152/1,152. Blank links abstained on every query. Shifting output addresses gave 0/1,152. | The couplings carry the mapping. A simple moving average also got all 1,152. |
| CL-03 · Reversal | Longer practice delayed correction at every tested age. | Record the first lead and the strength behind it separately. Half strength is a diagnostic threshold. |
| CL-04 · Composition | With a supplied order, both writers completed 4,608/4,608 three-step paths. Shifting the first returned key broke every final answer. | The next operation used the actual previous key. Software provided the sequence and stopping rule. |
| CL-05 · Interference | Stable A and B addresses scored 1,152/1,152. Pooling them scored 573. Alternating the addresses on every pulse scored 506 with the same two banks. | Stable operation identity mattered at fixed capacity. |
| CL-06 · Transfer control | Across different internal key labels, direct copying scored 100/1,152. A known remapping scored 1,152 and a mismatched one 99. | A correct interface preserves the mapping. Transfer between independently trained checkpoints remains open. |

## Two ways to overstate a result

**Read timing changes the comparison.** With 0.10 radians of noise after an
eight-unit delay, the adaptive rule scored 1,090/1,152 and a moving average
scored 621. A simple count that subtracts chance agreement scored 1,089.
After choosing read times on validation at this delay, the adaptive rule and
the count both scored **1,150/1,152**. The count is a strong control for a
fixed mapping. This test does not show how quickly it can revise one.
See [all durations](durations.json) and [additional noise draws](followup.json).

**Old memory can influence its own evidence.** In a separate simulation, we
let an existing connection pull the receiver while the new cue was trying
to change it. With a cue strength of 0.5 the new link never led in 96 units.
Removing the pull during writing let it lead at 42.17. This effect depends
on the [extra phase equation](METHOD.md#when-a-link-can-influence-its-own-evidence).
It suggests a way to test whether a memory keeps reinforcing a stale belief.

## Why this matters for the 30M packet reader

In a [separate trained-reader experiment](../reader-transfer/paired/substeps/INTERLEAVED-73728.md),
packet seed 7613 at 73,728 updates passed **576/576** fresh groups when a caller
carried the first result into a second request. The same reader passed **1/576**
in a single request. The pilot gives us controls for studying that gap. It
does not explain the trained reader's failure.

**Next test.** Freeze the same 30M reader for each comparison. Let it choose
the next operation and use its own emitted key. Keep a supplied-order run as
the positive control. Compare an adaptive writer, a moving average and a
centered count. Reverse a subset of mappings and separately test blocking
the old memory's influence while writing and restoring weak candidates.
Score first correct use, sustained correct use under noise, full paths,
unchanged facts and computation cost. Include blank memory, wrong addresses
and shifted keys as negative controls.

## Reproduce locally

Use Python 3.11 or newer from the repository root. The pilot uses the standard
library and the existing SSS table generator. It needs no downloads or GPU.

```sh
python3 -BS -m unittest sss_tests.test_coherence_lattice sss_tests.test_search_30m
python3 -BS -m tools.residual.coherence_lattice --check --fine
python3 -BS -m tools.residual.coherence_figures
python3 -BS -m tools.residual.search_30m coherence
```

[Rule and reader](../../../sss/suites/ascii_school/coherence_lattice.py) ·
[Scoring](../../../tools/residual/coherence_lattice.py) ·
[Figures](../../../tools/residual/coherence_figures.py) ·
[Tests](../../../sss_tests/test_coherence_lattice.py) ·
[30M evidence map](../study-30m/README.md)
