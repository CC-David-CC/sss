# Separating answer symbols from generated stops

## Locked offline diagnostic

The [7613 Both failure](paired/BA24576-4.md) motivated this
exploratory check. Its whole-response counts and the original
stop totals were already known. Register before any symbol
replay. Test whether the BA failure is confined to termination
or also affects the first answer symbol. Separate the two outputs
for every original and edit. Preserve all six-view strict scores,
timers, retention definitions and thresholds.

Use only existing verified development endpoints. Freeze the
[12,288 cohort](paired/BA12288-8.md) of 24 and the first 18
sealed runs at 24,576 in the same rotation order. Their combined
JSONL file digests, one per horizon, are

```
d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d
db52a28432927f802e1ad4deb275ea6f1c3d0a7841b9a0c4dd3a510605f077cd
```

At 24,576 the final three scheduled architecture pairs were
unavailable at registration. Keep them outside this snapshot.
No picking substitute checkpoints or comparing unmatched seeds.
At 15,360, 18,432 and 21,504, the runners saved aggregate probe
records without intermediate weights or individual symbol pairs.
Unobserved symbol results there remain **unknown**. In particular,
there is no trained replay of the zero-stop 18,432 checkpoint.
Do not recreate intermediate models by training.

## Comparisons

First evaluate the 7613 Both packet and sequence pair at both
saved steps. Next evaluate the same seed's Trace and Shift pairs
at both steps, then the remaining registered pairs in rotation
order, including Answer. Report all controls, unavailable and
failed cells. Use the same initialization, order, supervision
and step within each architectural pair. For a change over time
use only the same arms at both endpoints. The full 12,288
comparison stays separate. Retain the [one-step gate failures](paired/BA-ACCESS.md).
Require the exact solver, constant, input-blind and shifted-table
checks and retain all original shortcut controls.

Use [the same generator](../../../sss/suites/ascii_school/reader_address.py)
and [oracle](../../../sss/suites/ascii_school/reader_compose.py).
Count familiar AA, AB, BB and omitted BA by original program.
Keep familiar and omitted separate on practice tables (2,304
and 768 originals) and validation tables (1,728 and 576).
Preserve the original repeated-edge population and grouping.
Do not add a new data split or access blind material.

For blocks 2, 4, 6 and 8, feed each block's own free symbol into
its stop pass. Never give a correct prefix. On every view report
the two marginal hits and the four disjoint cells below.

|First symbol|Generated stop|Cell|
|---|---|---|
|Correct|Correct|Both, identical to exact|
|Correct|Incorrect|Symbol only|
|Incorrect|Correct|Stop only|
|Incorrect|Incorrect|Neither|

Compare the original to changed key, first instruction and
second instruction (the target must change), and reordered rows
and alternative path (the target must stay fixed). Count symbol
flips regardless of stop, flips of the second token, both tokens
changed, changes confined to each token and unchanged outputs.
Report symbol flips among pairs with both stops correct, with
that denominator. Count both symbols correct and both responses
correct for each edit. A correct invariant pair requires two
correct symbols. A flip alone is insufficient.

Primary descriptive contrast is the loss of original symbol
accuracy versus the loss of stop accuracy on BA for the matched
7613 Both readers, alongside familiar results. Compare with Shift,
Trace, Answer and the software controls. Give paired edit counts
on the same requests and rates with denominators. Report other
seeds separately and keep single-seed results descriptive. No
mechanism or architecture claim from differential stop failure.

## Execution constraints

No new training, intervention, changed decoding or checkpoint
writes. Use a separately timed offline assessment only when
an exclusive original-stack slot is available outside all training,
transfers and reserved work. Require the original P4 runtime,
deterministic FP32, batch 32, one immutable verified stream at
a time and a one-hour bound per assessment. Keep all host,
capacity, inference and archive guards. Defer on any conflict.

Require the pinned public trajectory, seed, cell, step, checkpoint
size and SHA-256, model identity, split and order. Reconcile the
private memberships and native scores at every available block
including controls and original edit counts before accepting any
new metric. A mismatch fails the assessment. Keep raw responses
in memory only and restore RNG state. Save aggregate counts and
timing separately. No replay performance enters the training
clocks. This plan supplies no new trained evidence.

## What the existing summaries establish

The [locked plan](BA-SYMBOLS.md#locked-offline-diagnostic) is
commit `5b77731`. The [aggregate audit](../../../tools/residual/reader_ba_symbols.py)
uses the files through `fd136b0` without loading any model.
At block eight, **163 of 168 original panels** identify all four
cells. A panel here means one reader at one step, split and
program group. They share tables, so these are not 168 independent
experiments. There has been no new trained checkpoint replay.

For each panel of N originals, let E be exact and S be correct
stop. Both is E and stop only is S − E. Symbol only and neither
sum to N − S. This gives E through E + N − S correct symbols.
Only when every original stopped does that interval automatically
collapse to E. A missing stop says nothing by itself about the
first symbol.

### Both hints, seed 7613

Block eight on repeated validation tables. Familiar has 1,728
originals, BA has 576. The first four counts partition originals.
The last five count changes of the first symbol regardless of
stop, one pair per original. Key, first and second are relevant.
Alternative and order preserve the target. These are directed
comparisons by original program, including [crossing edits](paired/BA-INSTRUCTIONS.md).

|Step|Reader|Group|Both|Stop only|Symbol only|Neither|Key|First|Second|Alternative|Order|
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|12,288|Packet|Familiar|134|1594|0|0|607|497|499|586|unknown|
|12,288|Packet|BA|48|528|0|0|98|189|77|182|unknown|
|12,288|Sequence|Familiar|180|1548|0|0|1226|960|1014|1463|unknown|
|12,288|Sequence|BA|53|523|0|0|533|330|80|523|unknown|
|24,576|Packet|Familiar|177|1551|0|0|1443|1488|1398|1558|unknown|
|24,576|Packet|BA|48|528|0|0|332|504|494|536|unknown|
|24,576|Sequence|Familiar|155|1573|0|0|1444|unknown|unknown|unknown|unknown|
|24,576|Sequence|BA|3|118|unknown|unknown|unknown|unknown|unknown|unknown|unknown|

For packet BA the first-symbol count stayed at 48/576 (8.3%)
and stop at 576/576. This does not identify individual retention.
At 24,576 that reader flipped symbols more often for alternative
paths (536/576) than for any relevant edit, with only 5/576
alternative pairs both exact. Sequence BA fell from 576 to 121
correct stops (21.0%). Its 53/576 correct symbols at 12,288
became **between 3 and 458** at 24,576. Even the sign of that
change remains unknown. The 118 stop-only errors exclude perfect
symbol accuracy. They cannot tell us what happened on the other
455 failures.

The audit checks that key changes permute the same original
requests and that first, second and alternative edits pair each
BA request with exactly one familiar original in each direction.
If all familiar originals stop, each missing BA stop forces one
response flip per such edit in each direction. Removing these
455 guaranteed flips leaves 119, 119 and 118 symbol flips among
the 121 BA pairs with both stops correct. At 18,432 there were
zero such pairs. Row reordering uses separate calls with no
saved stop marginal. A whole-response flip there cannot identify
a symbol change. Zero response flips always imply zero symbol
flips.

### Matched controls and remaining gaps

At 24,576 the 7613 Trace readers got 41 packet and 49 sequence
symbols right on BA validation, with 520 and 451 key flips.
Shift got 41 and 51 right with 488 and 510 key flips. All four
stopped on all 576 originals. At 12,288 the Shift packet and
Answer sequence readers both got 48 right and changed no symbols
on any BA edit. The 7613 Answer pair at 24,576 falls outside
the registered snapshot. These controls show why changes alone
do not measure successful use of evidence.

Beyond 7613 Both BA validation, four panels lack a full partition.
Its BA practice-table counterpart had 1 both, 169 stop only and
598 unresolved. Familiar originals each had one unresolved case
for 7614 sequence Shift on validation at 12,288 and practice at
24,576, and 7613 sequence Trace on validation at 24,576.
The aggregate command below emits all seeds and controls at all
four blocks for the readers and at the final readout for software
controls. It includes the known counts, conservative bounds and
explicit unknowns on both splits. The 2,184 data rows have CSV
SHA-256 including header and LF endings
`2b3a76ae8545b832ffa4e745fd4c0e60003c9a27a0c1b50f9c86db9482fe8e3b`.

```sh
python -BS -m tools.residual.reader_ba_symbols > "$OUT/ba-symbol-bounds.csv"
python -BS -m unittest sss_tests.test_reader_ba_symbols
python -B -m unittest sss_integration.test_reader_ba_symbols sss_integration.test_reader_ba_frozen sss_integration.test_reader_ba_bridge
```

### Pending free decoding

The [offline scorer](../../../sss_integration/reader_ba_symbols.py)
uses the [existing archive verifier](../../../sss_integration/reader_ba_frozen.py)
and the [native free calls](../../../sss_integration/reader_compose_eval.py).
The [fixtures](../../../sss_integration/test_reader_ba_symbols.py)
use small untrained readers on generated practice inputs. They
test two distinct wrong endings as well as correct stops. In the
output, `symbol_flips` counts changes of the first token including
when both changed. `changed_symbol_only` excludes simultaneous
second-token changes. `both_symbols` counts pairs with both
symbols correct regardless of termination.

All 42 full assessments await spare resources. Follow the order
above. Before each invocation check the signed-off archive receipt
against the endpoint, enforce the external one-hour limit and
resource guards, and supply its verified byte stream on standard
input. Use a new private output path. If an arm fails, record it
and leave the pair unscored. Reconcile both sides with their
published summaries before any paired comparison.

```sh
python -B -m sss_integration.reader_ba_symbols "$OUTFILE" "$SEED" "$CELL" "$STEP" "$SHA256" "$BYTES" "$MODEL"
```

No intermediate weights or missing per-request trajectories can
be recovered by this procedure. No change to training or grading.
