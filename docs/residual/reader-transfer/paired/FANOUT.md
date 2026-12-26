# Two generated answers can drive two other readers

**The two mixed pairs solved 6,720 and 6,792 of 6,912 complete
groups** on the overlapping graph. Both homogeneous pairs also
cleared 90%. Each group required all four responses, including stops,
on all eight views. Removing either cross-request dependency cost
every complete group. A frequency-preserving permutation left 216.
All 32 reader pairings involving a previous failure solved zero.

Here software takes the generated answers x and y, uses them as
keys and uses the parity of each to choose the other request's
relation. These are new compositions of frozen calls on reused
development graphs. The result supports substitution under a supplied
rule. Whether the network can learn the rule remains unresolved.

[Locked design and equations](../FANOUT.md) · [Generator and grader](../../../../sss/suites/ascii_school/reader_fanout.py) · [One-call cache and model identities](RELAY.md) · [All 36 pairs and controls](fanout.json) · [Audit](../../../../tools/residual/reader_fanout.py) · [Tests](../../../../sss_tests/test_reader_fanout.py)

## Reuse and substitution

Repeat is the 7311 taught packet reader after 12,288 updates on
repeated practice. Row is the 7611 packet reader after 2,304 updates
with block-four location supervision. Each has 30,451,712 weights.
One reader makes both initial calls. The other makes both final calls.
Upstream and downstream count both correct responses at that stage
on originals. Complete requires both stages on originals. Strict
requires every stage on every view. Independent is strict with both
cross-request dependencies absent from the task and the wiring.
All columns have denominator 6,912.

| Source | Receiver | Upstream | Downstream | Complete | Strict | Independent |
|---|---|---:|---:|---:|---:|---:|
|Repeat|Repeat|6,888|6,888|6,888|6,864|6,864|
|Repeat|Row|6,888|6,840|6,840|6,720|6,864|
|Row|Repeat|6,888|6,888|6,888|6,792|6,792|
|Row|Row|6,888|6,840|6,840|6,648|6,792|

Replacing the receiver changed strict overlap success by −144
[−360, 0] with Repeat upstream and +144 [0, 360] with Row upstream.
The point differences satisfy the five-point limit. The first interval
still includes a loss above five points. The 2,000 paired draws
resample 12 whole table quartets. They do not estimate variation
across training seeds. The failed substitutions were the 7311 packet
new stream and 7611 packet baseline, sequence baseline and sequence
row readers, each tested in both positions.

## Which edges matter?

The table gives complete **originals** under overlap scoring while
changing the wiring. Fixing the relation contributed by x or y
can give the right answer by coincidence on one view. Recoding the
contributing value by one flips its parity, so a fixed bit cannot
track both. Removing both edges gives the independent wiring.
Inverting both gave zero. Using the overlap rule when independent
answers were required also gave zero strict groups.

| Source | Receiver | Remove x | Remove y | Remove both | Permute |
|---|---|---:|---:|---:|---:|
|Repeat|Repeat|3,444|3,456|1,728|1,240|
|Repeat|Row|3,444|3,432|1,728|1,240|
|Row|Repeat|3,432|3,444|1,716|1,240|
|Row|Row|3,432|3,420|1,716|1,240|

Permutation preserved the distribution of generated inputs by
rotating the contributing request keys. It happened to preserve
47,496/110,016 issued relation bits for Repeat and 47,616/110,592
for Row. The mixed pairs gained 6,504 [6,308, 6,672] and 6,576
[6,428, 6,732] strict groups over permutation, respectively.
Software positives solved 6,912/6,912 and inverted, constant and
identity software controls solved zero.

For Repeat then Row, recoding x gave 6,888 and 6,792 both-correct
pairs on the two final answers, with 6,888 and 6,840 flips. Recoding
y gave the same both-correct counts with 6,888 and 6,864 flips.
For Row then Repeat the both-correct counts were 6,888 and 6,912
for x and 6,888 and 6,864 for y. All 6,912 flipped on each output.
The aggregate separates invalid outputs from incorrect changes and
includes both alternative paths and all three order edits.

## Replay and cost

Use `440a9c6` for the new graph and the original [verified relay
settings](RELAY.md). The same 27,648 previously evaluated one-call
responses supply the grid. No additional neural forward was needed.
Verifying reader metadata, rebuilding the panel and reproducing the
previous relay grid took 12.98 seconds. New scoring took 25.87 seconds
on one CPU core. A second replay reproduced all measurements except
timers. The six wiring conditions across 36 pairs schedule 47,775,744
logical calls. Missing inputs blocked both downstream calls on 6,048
executions, leaving 47,763,648 logical calls. These costs cannot
estimate online speed or a benefit from parallel execution.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m unittest sss_tests.test_reader_fanout sss_tests.test_reader_relay sss_tests.test_reader_chain
python -BS -m tools.residual.reader_fanout "$D/fanout.json"
python -BS -m tools.residual.reader_fanout "$OUT/replay.json" --source "$RELAY_CACHE"
```
