# Can an input test catch a balanced but wrong system?

A reader can change its answer whenever it should, use both answers equally
often and still be wrong every time. The queue control below does exactly
that. The useful test checks whether **both answers are correct** after
each change. Stable errors also fail.

This is a finite calibration of the [shared whole-answer scorer](../../sss/evidence_controls.py).
It is independent of a trained model and does not modify Level 0. The
[generator](../../tools/residual/cross_domain_controls.py) runs three small
synthetic worlds. The [checks](../../sss_tests/test_cross_domain_controls.py)
include deliberately broken readers and a broken memory transition.

## Run locally

```sh
python -BS -m unittest sss_tests.test_cross_domain_controls
python -BS -m tools.residual.cross_domain_controls
```

The second command compares all 52 aggregate rows with the specified
truth tables before printing JSON. It fails on any mismatch. There is no
download, model call, random draw, train split or blind evaluation.

## One rule across all three worlds

Each family has four views. Cross a required bit with an irrelevant bit.
Changing the required bit flips the correct answer. Changing the other bit
leaves it alone. All answers must contain the bit and its final newline.
A missing output invalidates the measurement. An emitted answer without
the newline counts as a wrong answer.

Each family contributes two relevant and two nuisance pairs. Report a
flip whenever the two outputs differ. Count a pair as correct only if
both whole answers match their respective targets. A complete family
requires all four. The comparisons are paired and exhaustive on these
small worlds. There are no independent samples to bootstrap or external
accuracy claims.

| Observation and reader | Answers | Complete families | Relevant pairs correct | Relevant flips | Nuisance pairs correct | Nuisance flips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Phase, relative sign | 64/64 | 16/16 | 32/32 | 32/32 | 32/32 | 0/32 |
| Phase, inverted decision | 0/64 | 0/16 | 0/32 | 32/32 | 0/32 | 0/32 |
| Phase, energy alone | 32/64 | 0/16 | 0/32 | 0/32 | 16/32 | 0/32 |
| Queue, addressed payload | 32/32 | 8/8 | 16/16 | 16/16 | 16/16 | 0/16 |
| Queue, other address | 0/32 | 0/8 | 0/16 | 16/16 | 0/16 | 0/16 |
| Queue, last service | 16/32 | 0/8 | 8/16 | 16/16 | 0/16 | 16/16 |

### Phase

For each of the 16 positive amplitude pairs with both entries from 1 to
4, start with four ordered samples `[a, b, −a, −b]`. Reverse time around
sample zero to change the decision. Multiply every sample by −1 to keep
the answer unchanged. The two nonzero bins of the unnormalized four-point
Fourier transform each have squared magnitude `4(a² + b²)` in every view.
The reader must identify whether the first two samples have opposite signs.

Energy above 32 selects precisely eight of the sixteen families. This
control outputs zeros and ones as often as the correct reader does. It
cannot distinguish the required change inside any family. These are
synthetic samples, with no claim about a deployed radio.

### Two queues

Select either of two destinations and one to four ticks. Each tick
delivers a zero and a one, serving each destination once. Ask for the
requested destination’s final payload. Swap the two last payloads to change
the answer. Reverse the within-tick service order to test invariance.

The reader which delivers to the wrong address produces the same answer
histogram, service totals and flip counts as the correct reader. All
sixteen relevant pairs are wrong. Reading just the last service is a
different failure. It introduces sixteen unwanted flips.

### Expiring context

The finite Markov state holds a current bit, a pending replacement and a
countdown. At tick H it installs the replacement permanently. For each H
in 1, 2, 4 and 8 observe every tick from zero through H + 1. The reader
always returns the current bit. Score the same four state trajectories
twice, once for the original bit and once for the latest bit. At expiry
the latest-bit task exchanges which input is relevant. The transition
and available state remain identical.

| Objective and time | Answers | Complete families | Relevant pairs correct | Relevant flips | Nuisance pairs correct | Nuisance flips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recall before H | 4/4 | 1/1 | 2/2 | 2/2 | 2/2 | 0/2 |
| Recall from H onward | 2/4 | 0/1 | 0/2 | 0/2 | 0/2 | 2/2 |
| Latest at every tick | 4/4 | 1/1 | 2/2 | 2/2 | 2/2 | 0/2 |

Counts here are per horizon and tick. States that differ only in their
initial bit coincide exactly at H. No state-only decoder can reconstruct
both originals after that merge. The same merger is correct for the
latest-bit task. A detector that penalizes all convergence would fail the
positive control.

## Applying this to a reader

Use complete generated answers with the required stop marker. Keep
changes to required evidence separate from renamings, order changes and
irrelevant edits. Report all-views success alongside both-correct pairs,
flips and individual answer accuracy. A hidden-state distance or an even
distribution of selected rows cannot substitute for this check.

The examples calibrate the scoring rule. Whether a trained packet or
token reader preserves evidence still requires interventions on that
reader. See the [lookup study](dnpa-v1/README.md) and the
[delayed-write study](dnpa-v8/README.md) for model-specific comparisons.
