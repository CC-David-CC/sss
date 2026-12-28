# How to measure whether a handoff lasts

The [registered comparison](SUBSTEPS-INTERLEAVED-EXTENSION.md) has six
readers and two continued blocks per reader. Both packet and sequence
models train on single values, fields and composition throughout.
The scorer checks the [continuation](../../../tools/residual/reader_interleaved.py)
back to each reader’s own history, and compares the practice streams
across the two architectures. It needs all twelve checked aggregates.
A missing reading cannot count as zero.

## Reproduce locally

Run the [arithmetic and control tests](../../../sss_tests/test_reader_call_persistence.py)
and [plot tests](../../../sss_tests/test_reader_call_persistence_plot.py)
without training a model.

```sh
python3 -BS -m unittest sss_tests.test_reader_call_persistence sss_tests.test_reader_call_persistence_plot
```

With the full aggregate set in
[the comparison directory](paired/substeps/), verify the seven tables
with the [scorer](../../../tools/residual/reader_call_persistence.py)
and rebuild either [chart](../../../tools/residual/reader_call_persistence_plot.py).
The first export into a new tree uses `--write` on the scorer. That
option refuses to replace any table.

```sh
D=docs/residual/reader-transfer/paired/substeps
python3 -BS -m tools.residual.reader_call_persistence
for panel in fresh validation
do
  python3 -BS -m tools.residual.reader_call_persistence_plot "$D/interleaved-retention.csv" "$panel" |
    cmp - "$D/interleaved-$panel.svg"
done
```

## What the seven tables count

Read the label after the `interleaved-` prefix. Every row describes
one architecture and seed or an explicit difference between a pair.

* **outcomes** follows originals and complete six-view groups. The
  model gets one request under `native`. For `26_free`, a caller turns
  a stopped value into the next key. For `30_free`, the caller uses
  the returned key as is. Both first and final responses must pass
  for a path success. A correct final answer with a failed first
  response counts in `final_only`. The two controls shift the returned
  key or reuse the starting key. That last control can make the second
  call even if the first symbol is invalid.
* **components** asks how often B succeeds, how often A would succeed
  at the true key, and how often those successes coincide. For the
  original starts, B maps the twelve starting keys onto all twelve
  possible inputs to A. This makes the single-call census sufficient
  to separate the two failures. The free caller receives no true key.
  First and second row ranks on the one-request task are separate
  diagnostics.
* **controls** checks the solver and three negative controls for
  standalone fields and unassisted composition. Blind input here
  means withholding evidence in a development probe. Protected
  evaluation examples stay sealed.
* **values** follows the standalone value probe every 3,072 updates.
  Each transition starts at the immediately preceding reading.
* **retention** uses 12,288-update intervals for its endpoint probes.
  Anchor, middle and end mean 49,152, 61,440 and 73,728. A start is
  retained only when it passes every view at both ends of the same
  interval. The first and last intervals share the middle reading.
  Each retained set is a subset of its successes. The smallest possible
  overlap is their sum minus the middle score, floored at zero. The
  largest is the smaller retained count. The tests enumerate every
  four-start history to check these bounds. The earlier 36,864 reading
  separates gains at the anchor from previously correct groups.
* **comparisons** gives caller minus one-request retention on BA.
  Each sign must agree on both development panels of a reader.
  To claim a common direction for an architecture, require all three
  readers. A tie prevents that claim. For mastery on BA the threshold
  is 519 of 576 on each panel. Two adjacent passes alone do not prove
  the same 519 succeeded at all three readings.
* **paired** gives packet minus sequence counts at equal budgets. Check
  familiar instructions alongside the withheld order. Gaining on BA
  at the cost of earlier instructions is a trade-off.

The caller chooses when and what to ask. Two successful calls show that
the reader can provide and use an intermediate symbol under that
procedure. Inferring the sequence of operations from one request
remains a separate skill.
