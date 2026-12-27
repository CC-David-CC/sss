# Does two-operation reading emerge after 2,304 updates?

The [original BA comparison](paired/ORDERED.md) found no complete
six-view group at any reading. That measures early acquisition.
Keep the 2,304 benchmark frozen. Extend **all 24 histories** to
12,288 and then 49,152 updates to see whether familiar programs
become learnable and whether withheld BA follows. Register before
any continued updates. These are additional repeated development
measurements. No new selection, training on evaluation prompts,
promotion or blind assessment.

## Locked cohorts

Keep the [original generator, oracle, supervision and controls](COMPOSITION-CREDIT.md)
and three starts 7612–7614. On each seed run both architectures
with Answer, Trace, Both and Shift, in the original first eight
rotations. Match initial weights, device per seed, input order,
exposure and reading schedule within each comparison. Complete
the first milestone across all 24 before advancing the cohort.
Run later blocks across all 24 in order. Preserve and report every
failure. No exclusion or stopping for loss, accuracy, lack of
progress, successful location or a sweep. A resource interruption
is a separate attempt. Report missing cells until verified.

Continue the same Random(seed) stream of full permutations of
2,304 queries. Batch eight with no padding. Require the first
18,432 indices to reproduce the original eight epochs exactly.
Reconstruct the full order from the beginning, including partial
epochs, and check its prefix against each saved digest. Keep the
same FP32 AdamW, moments, step counters, clipping and hints. No
warmup, decay schedule or reset at a boundary. Reuse the same
30,451,712 trainable parameters. Each update costs 800 input
positions. Record extra replay, measuring, saving and archive
costs separately.

| Parent | Full probes at cumulative updates | Additional training positions |
|---:|---|---:|
|2,304|2,400, 2,592, 2,880, 3,456, 4,608, 6,144, 8,192, 10,240, 12,288|7,987,200|
|12,288|15,360, 18,432, 21,504, 24,576|9,830,400|
|24,576|27,648, 30,720, 33,792, 36,864|9,830,400|
|36,864|39,936, 43,008, 46,080, 49,152|9,830,400|

## Restart evidence

Bind the first archived checkpoint to its seed, cell, original
aggregate, model identity, optimizer, cursor, practice, fold and
order. Verify the file digest before decoding. Restore CPU and
device random state. Reproduce all scores at the starting step,
including the private success flags. Check two subsequent updates
both uninterrupted and with a save and restore after one update.
Compare weights, optimizer and random states exactly. Roll back
these diagnostic updates. Check each new checkpoint by independent
readback, including all new readings, and verify its archived bytes
before using it as a new parent. Limit each block to one hour and
400 MB per checkpoint. Use distinct immutable outputs.

On a failed restore keep the failed attempt and diagnosis. Recover
a verified copy first. If exact continuation cannot be established,
rebuild the matched trajectory from its original initialization,
checking all available order, model and score anchors. Identify any
divergence and keep a rebuilt pair separate. Never silently replace
the original benchmark or train a preferred survivor alone.

## What counts

Report familiar practice (2,304 groups), omitted practice-table
requests (768), familiar validation (1,728) and omitted BA
validation (576) separately. Omitted practice-table requests are
evaluation only. Show original and strict counts, stop, losses,
location and true margins by stage, answer flips, both correct
on key and relation changes and correct invariance on order and
alternative paths. Keep all shortcut, blind, shifted and solver
checks and the learned one-operation comparison. Group membership
and repeated-edge rules remain unchanged.

At each milestone use the final two scheduled probes for retention,
loss and gain. Primary BA retention uses 10,240 with 12,288 and
46,080 with 49,152. Apply the original 90% retention and five-point
paired superiority requirements to Both over Shift, Trace and
Answer within each architecture. Report the original crossed
2,000-draw seed and table intervals separately per milestone.
Use the same 90% retention threshold on familiar practice and
familiar validation to distinguish failure to acquire familiar
programs from a specific omitted-order gap. Track first and
sustained crossings. A late gain while still fitting practice does
not establish delayed transfer after fit. No significance or
ceiling claim follows from this search.

## Reproduction

Follow the [original eight rotations](paired/ORDERED.md#first-24-runs)
to reconstruct the aggregate BA8.jsonl and create the checkpoint
and run records. Use the [same order](../../../sss/suites/ascii_school/reader_ba_long.py)
and [continuation adapter](../../../sss_integration/reader_ba_long.py).
The first parent is the existing 2,304 directory. Later parents are
verified block directories. Each parent must include step readings,
run.json, the audited reduction in aggregate.checked and matching
ready and archive.ok receipts containing the SHA-256 and byte count.
Keep the receipts and checkpoints local. Pass a verified input
stream on descriptor 8 and a new independent sink on descriptor 7.
Use the original deterministic single-device environment.

```sh
python -BS -m unittest sss_tests.test_reader_ba_long
python -B -m unittest sss_integration.test_reader_ba_long
python -Bu -m sss_integration.reader_ba_long "$NEW" "$PARENT" "$OUT/BA8.jsonl" \
  "$SEED" "$CELL" "$START" "$SHA256" --source-fd 8 --checkpoint-fd 7
```

The [independent audit](../../../tools/residual/reader_ba_long.py)
replays seed order and accidental agreement with shifted labels
over every interval. It checks the original reference, predecessor
hashes, budgets, every control and causal panel, and retained BA by
table. Each block file contains one compact JSON record per line in
rotation order, from `summarize(seed_directory, cell)` after verified
readback. The last block can be a prefix of complete two-rotation
sets. Only a full block yields all paired contrasts.

```sh
python -BS -m tools.residual.reader_ba_long "$OUT/BA8.jsonl" "$OUT/block12288.jsonl"
```

[CPU checkpoint readback](../../../sss_integration/reader_ba_readback.py)
takes the block directory, seed, cell, original reference and any
earlier complete blocks in chronological order. Supply checkpoint
bytes on standard input. It verifies the digest before loading,
binds all readings and original identities, checks finite weights
and moments, nonnegative second moments, optimizer clocks and saved
random state. It records the reduction only after these checks.
Exact device RNG restoration is tested on the device at resume.
Archive the same bytes and compare the destination size and digest
before acknowledging the transfer. The [fault injection test](../../../sss_integration/test_reader_ba_readback.py)
includes newly checksummed but invalid optimizer states.

```sh
python -B -m unittest sss_integration.test_reader_ba_readback
python -B -m sss_integration.reader_ba_readback "$BLOCK" "$SEED" "$CELL" "$OUT/BA8.jsonl" < "$STREAM"
```

To assemble results after archive verification, supply the block
root with its per-seed directories. Two rotations include all three
architectural pairs in the first set. Add two rotations at a time,
checking that the earlier prefix remains byte-identical. The
collector recomputes the reduction from step records, compares it
with independent readback and checks both receipts before writing a
new file. Each later milestone takes the earlier complete block
files in order between the reference and the new filename.

```sh
python -BS -m tools.residual.reader_ba_long "$OUT/BA8.jsonl" "$OUT/first6.jsonl" \
  --source "$BLOCK" --rotations 2
python -BS -m tools.residual.reader_ba_long "$OUT/BA8.jsonl" "$OUT/first12.jsonl" \
  --source "$BLOCK" --rotations 4 --prefix "$OUT/first6.jsonl"
```

## Handoff from 12,288 to 24,576

The [handoff check](../../../sss_integration/reader_ba_handoff.py)
independently replays all 24 assignments, including the unfinished
epoch at update 12,288. Each seed has seen 42 full permutations
and 1,536 of the next 2,304 queries. Resume with its remaining
768 queries before the next permutation. The first two updates
after the boundary must use the same 16 ordered queries across
all eight arms on that seed. Probes remain fixed at 15,360,
18,432, 21,504 and 24,576.

The [software test](../../../sss_integration/test_reader_ba_handoff.py)
exercises all 24 combinations on CPU using miniature readers.
Give each reader one update on the final pre-boundary batch, then
test the split using the actual next two batches. Compare parameters,
nonempty AdamW state and RNG before and after rollback, then repeat
the two updates and check the model digest. These are software
checks only. The 30M runs must still verify their own complete
histories, split and native scores on their original device.

With a verified paired prefix, preview checks the available
parents against the original reference, independent readback,
archive acknowledgment, final model and order. The remaining
assignments are marked pending. Preview never authorizes training.
For the complete check supply **all 24** collected runs. Require
a successful exit and a final line beginning `complete 24 of 24`
before opening the next block. Check the incoming bytes against
the matching archive digest again at each launch.

```sh
python -B -m unittest sss_integration.test_reader_ba_handoff
python -B -m sss_integration.reader_ba_handoff "$BLOCK12288" "$OUT/BA8.jsonl" "$OUT/ba12288-6.jsonl" --preview
python -B -m sss_integration.reader_ba_handoff "$BLOCK12288" "$OUT/BA8.jsonl" "$OUT/ba12288-24.jsonl"
```

Here `$BLOCK12288` contains the private seed and cell directories.
At later boundaries use the latest such directory and append all
completed aggregate blocks after the reference in chronological
order. Give the [new checkpoint readback](../../../sss_integration/reader_ba_readback.py)
the same ordered list of earlier blocks. Keep every assignment,
including the two 7613 Trace readers in the first two rotations.

## Handoffs at 24,576 and 36,864

The [same split test](../../../sss_integration/test_reader_ba_handoff.py)
covers two different order boundaries across all 24 assignments.
At 24,576 each arm has consumed 85 complete permutations and 768
requests of the next. Keep the remaining 1,536 requests in order.
At 36,864 all 128 permutations are complete. The next request begins
a new permutation from the same seeded stream. The miniature test
uses the actual last batch before each boundary and first two batches
after it, with a fresh test model per case. A successful test does
not establish a trained checkpoint's identity or score.

After the [12,288 assembly](paired/BA12288-8.md#cost-and-audit),
use this preview on the first six sealed 24,576 histories. A full
handoff requires all four paired files at the current horizon in
rotation order, all previous blocks complete and a separate
`complete 24 of 24` receipt. Never promote individual early arrivals.

```sh
D=docs/residual/reader-transfer/paired
python -B -m unittest sss_integration.test_reader_ba_handoff
python -B -m sss_integration.reader_ba_handoff "$BLOCK24576" "$OUT/BA8.jsonl" "$OUT/ba12288-24.jsonl" "$D/ba24576-rotation2.jsonl" --preview
python -B -m sss_integration.reader_ba_handoff "$BLOCK24576" "$OUT/BA8.jsonl" "$OUT/ba12288-24.jsonl" "$OUT/ba24576-24.jsonl"
python -B -m sss_integration.reader_ba_handoff "$BLOCK36864" "$OUT/BA8.jsonl" "$OUT/ba12288-24.jsonl" "$OUT/ba24576-24.jsonl" "$OUT/ba36864-24.jsonl"
```

## Strict retention across a checkpoint boundary

The within-block curves start each continuation with a fresh
report. A strict count of one on each side of a save can be one
retained success or one loss and one gain. Check this separately
using the [boundary audit](../../../tools/residual/reader_ba_boundary.py).
The question arose after seeing equal familiar practice counts
on the 7614 Both sequence reader at 24,576 and 27,648. Apply
the same check to every pair, split and stratum. This descriptive
audit leaves the registered final-two-probe tests and clocks intact.

Use two consecutive verified run directories with the original
per-arm logs. Pass completed public blocks starting with 12,288
and ending with the later block. Only the last block may be a
partial cohort of complete architecture pairs. Recheck the
log digest, each step record, independent readback, archive
acknowledgment, original identities and order. Join the last
private flags to the first flags after the save by their unchanged
generator positions. Keep individual memberships private. With
only public counts the intersection is generally unknown.

```sh
python -BS -m unittest sss_tests.test_reader_ba_boundary
python -BS -m tools.residual.reader_ba_boundary "$BLOCK12288" "$BLOCK24576" "$OUT/ba12288-24.jsonl" "$OUT/ba24576-24.jsonl"
```

The 24 comparisons from 12,288 to 15,360 gave one familiar
practice gain and one familiar validation loss on the 7614
Answer packet reader. All other transitions were zero. This
reproduces the [earlier observation](paired/BA24576-6.md)
without running the model again.
