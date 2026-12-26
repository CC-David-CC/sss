# What a single read contributes

**Removing the block-four read erased all 47 complete groups** for the
row-supervised packet reader. Exchanging that read between two correct
requests rarely exchanged both answers correctly. A different successful
packet reader kept all 48 groups after the same removal. These two
readers depend differently on the selected block in this test. Neither
passed the preregistered substitution criterion.

[Exchange design and commands](../EXCHANGE.md) · [Field design and numerical correction](../FIELD.md) · [All 14 measurements](read-interventions.json) · [Credit training](CREDIT.md) · [12,288-step references](../../structured-teaching/delayed/README.md) · [Audit](../../../../tools/residual/reader_exchange.py) · [Tests](../../../../sss_tests/test_reader_exchange.py)

## Exchange after output projection

The original [48 development families](../../../../sss/suites/ascii_school/structured_teaching.py)
each include the original, three causal edits and four nuisance edits.
Free and removal numbers require all eight generated answers including
stop. For each exchange, both directions must follow the donor correctly.
The last column lists block-four successes for key, relation and needed
fact, each out of 48. The sham preserved every generation.

| Frozen reader | Free | Remove 2 | Remove 4 | Remove 6 | Both follow donor at 4 |
|---|---:|---:|---:|---:|---:|
|7611 packet baseline|0|0|0|0|0, 0, 0|
|7611 packet row|47|48|0|46|4, 5, 2|
|7611 packet shift|0|0|0|0|1, 0, 0|
|7611 sequence baseline|0|0|0|0|0, 0, 0|
|7611 sequence row|0|0|0|0|0, 0, 0|
|7611 sequence shift|0|0|0|0|0, 0, 0|
|7311 packet taught repeat|48|48|48|47|0, 0, 0|
|7311 packet taught new stream|0|0|0|0|0, 0, 0|

All three relevant pairs started correct for every family on the
7611 packet row model. At block four, 3, 4 and 9 pairs respectively
kept both original answers. Most pairs neither exchanged correctly nor
kept both answers. On each nuisance edit 48/48 were correct after the
exchange. The block-four gains over block two were 4 [1, 8], 5 [1, 10]
and 2 [0, 5] using paired resampling over families. The last misses
the five-point threshold. All miss 90% exchange success. Blocks two
and six gave zero bidirectional inheritance on relevant edits for
this reader. For 7311 repeat all three blocks gave zero despite
perfect free performance and all nuisance pairs remaining correct.

This isolates immediate dependence on an attention contribution.
Removal can push an activation outside the training distribution.
The contribution still has to interact with the recipient's state.
The [whole-state exchange](RESIDUAL.md) moves additional information.
The readers differ in seed, training exposure and teaching as well
as behavior. These comparisons do not identify a unique mechanism.

## Keep the weights and change what they read

In this separate intervention we kept each head's learned record mass
at block four, changed which contextual value state it read and
preserved non-record contributions. Counts are correct originals
out of 48. The last column requires all eight views with forced payload.

| 7611 | Free | Source | Relation | Destination | Payload | Next row payload | Payload strict |
|---|---:|---:|---:|---:|---:|---:|---:|
|Packet baseline|3|2|3|3|3|4|0|
|Packet row|48|12|14|12|48|16|47|
|Packet shift|3|3|3|3|3|3|0|
|Sequence baseline|4|4|4|4|4|4|0|
|Sequence row|6|6|6|6|6|7|0|
|Sequence shift|4|4|4|4|4|4|0|

Free and sham matched on all six. Payload and free yielded identical
strict counts in all six with zero gained or lost, interval [0, 0].
Packet payload is the identity by construction. The packet row reader
assigned mean mass 0.999997 to the support payload. Forcing any other
field or moving the payload gave zero strict. Payload minus moved was
47 [45, 48]. Just one raw next-row symbol matched. Every other reader
got zero strict under every intervention.

The sequence row reader put 0.999989 on the correct relation token
and less than 0.000001 on the correct payload. Forcing the payload
failed to rescue it. Supplying access to a contextual state at one
block does not ensure that the remaining network can decode it.
No reader gained five points over both free and moved. This motivates
[testing field credit during practice](../ADDRESS.md). No promotion or
independent confirmation follows from this reused panel.

## Verification

The solver passed 48/48. Constant, dynamic wrong and permuted answers
passed zero. Each 7611 free aggregate agreed across the two independent
replays. Use `fcfd363` for exchange, `cd38e06` for all field measurements.
The earlier `f910caf` implementation stopped on packet baseline with a
numerical replay mismatch. The corrected version retained the tolerance
and used the same matrix shapes as ordinary inference. The two earlier
row results reproduced. The shifted packet used the verified training
replay. All reader identities matched before and after. PyTorch
2.7.1+cu118, CPU FP32, two threads, batch eight. End-to-end seconds
ranged from 444.4 to 517.0 for exchange and 264.9 to 293.0 for field,
including verification. These are diagnostic costs.

```sh
python -BS -m unittest sss_tests.test_reader_exchange sss_tests.test_reader_credit
python -BS -m tools.residual.reader_exchange docs/residual/reader-transfer/paired/read-interventions.json
python -BS -m tools.residual.reader_exchange "$OUT/check.json" --exchange "$EXCHANGE" --field "$FIELD"
```
