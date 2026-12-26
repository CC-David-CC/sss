# The same four-call substitutions on 48 new tables

The two mixed pairs solved **6,840 and 6,864 of 6,912 complete groups**.
Each required four generated answers with stops on eight views. All
four candidates passed the [predeclared criteria](../FANOUT-FRESH.md)
again. All 32 substitutions involving an earlier failure scored zero.
The readers transferred to new content with a supplied rule for routing
the generated symbols. Whether they can learn that rule remains open.

[First panel](FANOUT.md) · [Wiring, balance and thresholds](../FANOUT.md) · [Generator](../../../../sss/suites/ascii_school/reader_fanout_fresh.py) · [Frozen inference](../../../../sss_integration/reader_fanout_fresh.py) · [36 pairs and controls](fresh-fanout.json) · [Audit](../../../../tools/residual/reader_fanout_fresh.py) · [Tests](../../../../sss_tests/test_reader_fanout_fresh.py)

## What repeated?

Repeat is the 7311 packet reader taught on repeated practice. Row
is the 7611 packet reader taught which row to attend to. Both have
30,451,712 parameters. On each quartet the source answers two
requests. Each symbol supplies one downstream key and determines
the other downstream relation by parity. The receiver answers both
new requests. Original counts all four on the unedited input.
Independent uses the separate task with fixed relations and no cross
dependencies. Strict requires every view. Change from the first
panel is an unpaired difference in strict counts. All denominators
are 6,912.

| Source | Receiver | Original | Strict | Change | Independent strict |
|---|---|---:|---:|---:|---:|
| Repeat | Repeat | 6,912 | 6,912 | +48 | 6,912 |
| Repeat | Row | 6,888 | 6,840 | +120 | 6,816 |
| Row | Repeat | 6,888 | 6,864 | +72 | 6,864 |
| Row | Row | 6,864 | 6,792 | +144 | 6,768 |

Holding the source fixed, substituting Row for Repeat lost 72
[−216, 0] with Repeat upstream. Substituting Repeat for Row gained
72 [0, 216] with Row upstream. Neither lower limit crosses −5
percentage points on this panel. The first panel's wider interval
still stands. These paired intervals use 2,000 resamples of the 12
quartets. Reusing the same six endpoints tests content variation
only. It gives no estimate across initializations.

## Why the edges matter

Fixing either cross relation or both reduced strict to zero for
every candidate. Inversion also gave zero. With Repeat then Row,
fixing the relation supplied by x or y still allowed 3,456 or 3,432
complete originals. With Row then Repeat the counts were 3,456 and
3,444. Permuting which request supplied each relation preserved
46,848 and 47,136 of 110,592 relation bits respectively. The
corresponding strict gains from the correct wiring over permutation
were 6,668 [6,496, 6,796] and 6,690 [6,564, 6,792]. Both software
solvers passed all groups. Constant, inverted and identity controls
passed zero.

With Repeat then Row, recoding either source changed both final
answers in all 6,912 cases. Both views were correct in 6,864 and
6,912 cases respectively for the two outputs. With Row then Repeat,
recoding x changed each output 6,888 times and recoding y changed
each 6,912 times. Each output was correct on both views 6,888 times
for each recode. The strict counts additionally require invariance
under the three order edits and two alternative paths.

## One-call changes and cost

Each count includes the stop, out of 2,304 for each content and
coding combination. One malformed Repeat answer on the earlier
originals is included as a failure. There were none on the new panel.
Times are CPU wall seconds per process, with two threads per reader
and the six readers running concurrently. Probe time is part of total.

| Reader | Earlier | Earlier recoded | Fresh | Fresh recoded | Probe s | Total s |
|---|---:|---:|---:|---:|---:|---:|
| Repeat | 2,303 | 2,304 | 2,304 | 2,304 | 434.95 | 455.01 |
| New stream | 192 | 192 | 192 | 192 | 436.53 | 456.64 |
| Packet baseline | 193 | 170 | 206 | 189 | 426.72 | 447.76 |
| Row | 2,300 | 2,299 | 2,302 | 2,303 | 430.20 | 450.76 |
| Sequence baseline | 192 | 192 | 192 | 192 | 468.83 | 489.34 |
| Sequence row | 191 | 188 | 198 | 194 | 452.17 | 473.75 |

Use inference revision `3e95d2a` and the [locked instructions](../FANOUT-FRESH.md).
All 98,304 practice presentations passed the disjointness check.
The six readers supplied 27,648 new calls. Verifying both caches took
11.60 s and scoring took 25.85 s. Reuse across the grid represents
47,775,744 logical calls. Timing cached lookups does not measure
online execution speed. A second cache replay reproduced every field
except the two reduction timers. Local tests passed (17 core and five
integration). This is development evidence only.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m unittest sss_tests.test_reader_fanout_fresh sss_tests.test_reader_fanout sss_tests.test_reader_relay sss_tests.test_reader_chain
python -BS -m tools.residual.reader_fanout_fresh "$D/fresh-fanout.json"
python -BS -m tools.residual.reader_fanout_fresh "$OUT/replay.json" --source "$FRESH_CACHE" --earlier "$RELAY_CACHE"
```
