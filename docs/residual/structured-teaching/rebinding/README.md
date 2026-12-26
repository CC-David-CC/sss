# Shuffling practice records restored complete answers on seed 7310

[Completed eight-arm comparison](JOINT.md) · [All curves](forks8.svg)

[Follow-up with fixed row positions and changing values](RECODING.md) · [Six measured arms](forks6.json)

**Both histories retained 48/48 complete groups with shuffling
and 0/48 without.** Both controls still fit all 768 practice
answers at the end, as did both shuffled runs. This comparison
isolates the effect of varying record positions during further
practice on this seed. The validation families are familiar.
The [independent assessment](TRANSFER-RESULTS.md) now covers fresh tables and repeated calls. Seed replication remains open.

![Complete development groups by epoch and retained groups by elapsed time for both histories](forks4.svg)

[Four measured arms and receipts](forks4.json) ·
[Curve renderer](../../../../tools/residual/structured_rebinding_chart.py) ·
[Unchanged longer trajectories](../post-fit/FIT4096.md)

[Locked factorial f8610f5](PROTOCOL.md) ·
[Generator and oracle](../../../../sss/suites/ascii_school/structured_teaching.py) ·
[Practice and training 7065fe0](../../../../sss_integration/structured_rebinding.py) ·
[Restart and transform checks](../../../../sss_integration/test_structured_rebinding.py) ·
[Paired audit d71b84b](../../../../tools/residual/structured_rebinding.py) ·
[Report checks](../../../../sss_tests/test_structured_rebinding.py)

## Reading the comparison

Both histories started at the same 768-update taught checkpoint
on seed 7310. Continued teaching kept the optimizer. Answer-only
full tuning reset AdamW at that original switch. Each new intervention
resumes **its own** exact 294,912-update checkpoint with moments and
order intact. Compare interventions within each history. The histories
differ in more than supervision.

One epoch uses the same 768 tables and questions in every arm.
Order independently shuffles each table's 24 records on each epoch.
Every record carries its original contents and the requested answer
is unchanged. Only placement varies. Replay keeps placement fixed.
The original and altered schedules use the same minibatch order.
Each arm trains the 30,451,712-weight reader for 49,152 more updates,
batch eight, FP32 and 39,321,600 input positions. The reader must
generate the payload symbol and stop. A complete group requires the
original plus all seven edits. Retention requires the same group at
consecutive readings. These are 48 reused development families.

Both replay arms reproduced the eight original model digests,
practice losses and behavioral readings through 344,064 updates.
Each history's two arms had the same questions and answers in
the same order. Across 393,216 shuffled examples the requested
row stayed at its original position 16,282 times. Of 9,437,184
row placements, 393,323 stayed fixed. The counts matched between
histories. The [full comparison](JOINT.md) adds independent payload
permutations and joint changes to this registered layout contrast.

## When did the answers change?

The taught history solved all groups by the first observation.
Full tuning first solved all originals at 319,488 but still failed
11 groups under edits. It first solved all groups at 325,632.
The table gives counts out of 48. Every fixed-layout run scored
zero strict and retained at every reading. Parentheses give how
many strict groups were already correct at the preceding reading.

| Update | Fixed originals, taught / full | Shuffled originals, taught / full | Shuffled taught strict (retained) | Shuffled full strict (retained) |
|---:|---:|---:|---:|---:|
|301,056|3 / 3|48 / 16|48 (0)|0 (0)|
|307,200|4 / 3|48 / 35|48 (48)|4 (0)|
|313,344|3 / 3|48 / 43|48 (48)|24 (4)|
|319,488|6 / 6|48 / 48|48 (48)|37 (23)|
|325,632|5 / 4|48 / 48|48 (48)|48 (37)|
|331,776|5 / 4|48 / 48|48 (48)|48 (48)|
|337,920|4 / 3|48 / 48|48 (48)|48 (48)|
|344,064|4 / 4|48 / 48|48 (48)|48 (48)|

At 319,488 the shuffled full-tuning arm lost one of 24 prior
successes and gained 14. Its original practice fit was 756 and
765 at the first two observations versus 765 and 767 on the
corresponding shuffled practice epochs. All four counts reached
768 by the third reading across the two shuffled histories.
The taught shuffle scored 768 on both practice measures throughout.
The minimum final-pair practice score across all arms was 765.

At 300 seconds the paired retention gains were 48 [48, 48] with
teaching and 4 [1, 8] with full tuning. At 600 seconds, 900 seconds
and the final two readings both gains were 48 [48, 48]. At the
endpoint, both gained 48 and lost zero relative to replay.
The 2,000 paired family draws resample only these 48 cases. Agreement
on every case makes those endpoint intervals degenerate. They say
nothing about variability across seeds. This passes the registered
single-change criterion for both histories.

## Evidence and interventions

At the endpoint each shuffled reader changed its answer correctly
on all 48 key, 48 relation and 48 needed-fact pairs. It answered
both members of every order, rename, irrelevant and alternate-path
pair correctly with zero nuisance flips. Neither fixed reader got
both members right on any relevant pair. Changing row order alone
flipped 45 and 43 answers in the fixed readers.

| History and practice | Helper all views | Native top | Free | Force support | Force wrong | Closed | Uniform |
|---|---:|---:|---:|---:|---:|---:|---:|
|Taught fixed|48|2|4|7|3|4|0|
|Taught shuffled|48|48|48|48|3|4|2|
|Full fixed|0|3|4|4|4|4|0|
|Full shuffled|0|48|48|37|1|4|0|

All denominators are 48. Helper counts complete location groups.
Other columns use originals. Forcing every layer to read the correct row at the answer prompt still
lost 11 answers with shuffled full tuning. That reader generated
every answer freely despite the helper failing every complete group.
The fixed taught reader showed the opposite dissociation. The
software solver passed every group at every reading. Constant,
blind, dynamic wrong, shifted target and permuted evidence solved
zero groups throughout. The earlier [7311 repeated and fresh-stream
controls](../delayed/README.md) remain separate checks.

## Cost and replay

Each endpoint occupied 365,491,027 bytes and passed independent
checksum verification. Peak allocated memory was 803,974,144 bytes.
Elapsed includes restoration, boundary and split checks, preparation,
training and probes. Save adds serialization and writing. Archive
adds independent transfer and verification. Rows give seconds.

| History and practice | Restore | Boundary | Split | Prepare | Train | Elapsed | Save | Archive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Taught fixed|12.79|14.70|1.84|5.79|686.55|753.47|0.71|15.68|
|Taught shuffled|12.83|14.83|1.78|5.85|686.64|753.22|0.72|39.92|
|Full fixed|12.98|14.71|1.89|5.79|681.92|748.88|0.71|15.10|
|Full shuffled|12.79|14.71|1.89|5.74|680.72|747.26|0.72|15.35|

Shuffling retained 0.0637 and 0.0642 groups per elapsed second
respectively, or 1.22 per million additional input positions in
both histories. Fixed replay retained zero at either cost scale.
The common training prefix is excluded from these incremental rates.

This intervention changes practice after fit. It tests whether
fixed positions matter for continued learning. The data cannot
identify the reader's algorithm or distinguish breaking an old
association from learning a new one. Elapsed time by itself does
not explain a difference between two practice streams.

[Fresh tables and repeated execution](TRANSFER.md), [moving only
two records](POSITION.md) and [layout from scratch](START.md)
are locked follow-ups. None contributes to the results here.

Run the [training and reduction commands](PROTOCOL.md#execution)
with count 4. Replay the aggregate with

```sh
D=docs/residual/structured-teaching/rebinding
python -BS -m unittest sss_tests.test_structured_rebinding sss_tests.test_structured_position
python -BS -m tools.residual.structured_rebinding "$D/forks4.json"
python -BS -m tools.residual.structured_rebinding_chart "$D/forks4.json" "$D/forks4.svg" --check
```
