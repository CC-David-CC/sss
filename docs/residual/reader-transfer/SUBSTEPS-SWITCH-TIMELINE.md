# Reading the first 3,072 composition updates

The [sampling plan](SUBSTEPS-SWITCH-EARLY.md) fixes eight observations
on the same original starts for each of three packet readers. The
[replay](../../../sss_integration/reader_switch_early.py) compares the
initial and final states with the earlier run. Use the
[verifier](../../../tools/residual/reader_switch_early.py) before
interpreting any intermediate score. Both endpoints were known before
this study. A replay adds observations along a trajectory. It does
not add a new independent training run.

## Where a key can fail

For every request the free decoder chooses its highest scoring symbol
among 32. The other decoder chooses among the twelve legal keys from
those same scores. Each generates a stop from its own chosen symbol.
When the first choice is already a key, it must be the same key under
restriction, even on a tie. The [probe](../../../sss_integration/reader_switch_probe.py)
requires identical stops on those cases.

That constraint lets the [scorer](../../../tools/residual/reader_switch_timeline.py)
partition the 96 original starts into six disjoint outcomes from
aggregate counts. The first three are legal free responses. The last
three are responses outside the key alphabet.

| Column | Which starts it counts |
| --- | --- |
| returned | Free choice is correct and stops |
| legal_missing_stop | Free choice is correct and fails to stop |
| legal_wrong | Free choice is a different key |
| recovered | Restriction gives the correct key and its own stop |
| outside_missing_stop | Restriction gives the correct key but fails to stop |
| outside_wrong | The best scoring legal key is wrong |

For example, the recovered count equals the restricted stopped successes
minus the free stopped successes. The first decoder's stop on an illegal
symbol tells us nothing about the stop for a different symbol. Even a
positive recovered count needs comparison with the fixed guess, the
flipped label and actual use in a second call.

## What changes when the reader is called twice?

A caller always chooses which question to ask next. For B followed by A,
the value of B determines the correct key for A. Each B table maps the
twelve starting keys onto the twelve possible next keys once each.
A standalone census therefore measures how often A would succeed at
the correct key. When B itself is correct and stops, this is exactly
the A call the controlled procedure uses.

The two-call path requires both responses and both stops. A correct
final response after an incorrect handoff earns no path credit.
For a complete group, both calls must succeed on the original and all
five edits. Supplied true and swapped keys test the second reader
separately. Their first decisions are fixed controls.

## Reproduction

Run the [accounting tests](../../../sss_tests/test_reader_switch_timeline.py)
and [chart checks](../../../sss_tests/test_reader_switch_timeline_plot.py)
locally. They use synthetic counts. On three starts the tests enumerate
every feasible pair of counts across both decoders and also reject
incompatible pairs of individually feasible counts.

```sh
python3 -BS -m unittest sss_tests.test_reader_switch_timeline sss_tests.test_reader_switch_timeline_plot
```

With the three verified reports `switch-early-{seed}.json` in the
[comparison directory](paired/substeps/), check the six tables and both
[figures](../../../tools/residual/reader_switch_timeline_plot.py).
Use `--write` on the first command only to create tables in a fresh
tree. It refuses to replace any existing table.

```sh
python3 -BS -m tools.residual.reader_switch_timeline
D=docs/residual/reader-transfer/paired/substeps
for panel in fresh validation
do
  python3 -BS -m tools.residual.reader_switch_timeline_plot "$D/switch-early-series.csv" "$panel" |
    cmp - "$D/switch-early-$panel.svg"
done
```

The tables have prefix `switch-early-`.

* **series** supplies the 48 readings in the two charts. An offset
  is the number of updates after 49,152. Spacing between observations
  varies. The count of 96 comes from eight tables with twelve starts.
* **decoding** splits key outcomes and records margins and controls
  for both A and B. Each comparator has its own signed difference.
* **paths** gives both calls and their overlap on all four instruction
  orders. The last six columns count retained, lost and gained original
  paths and complete groups relative to the previous reading.
  The first reading has no transition.
* **drops** gives the last observation before the first sampled decline
  from offset zero and the observation showing the decline. A later
  increase and a return to at least the original count are separate
  events. A blank means the event was never observed.
* **deltas** records each adjacent change and each change from the
  first count. Positive means an increase in that count, including
  for the wrong-key control.
* **signs** tests directional agreement across all six combinations of
  reader and panel. A tie or reversal rules out a shared direction.
  The panels are repeatedly inspected. These are descriptive results.

A sampled decline can localize a change to an interval. It cannot
date the first failure between observations, rule out earlier temporary
changes or predict what will happen under continued practice.
