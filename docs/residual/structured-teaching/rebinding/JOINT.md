# After memorization, either practice change was sufficient on seed 7310

Every arm with changing layouts, changing values or both retained
**48 of 48** complete development families at updates 337,920 and
344,064. Both unchanged controls retained **zero** despite fitting
all 768 practice answers at the end. The joint intervention passed
the registered comparison against replay. At this endpoint there
was no room to detect a further advantage over either single change.

![Strict answers and consecutive successes in all eight runs](forks8.svg)

[Locked design f8610f5](PROTOCOL.md) ·
[Generator and oracle](../../../../sss/suites/ascii_school/structured_teaching.py) ·
[Training 7065fe0](../../../../sss_integration/structured_rebinding.py) ·
[All eight curves and seals](forks8.json) ·
[Audit d71b84b](../../../../tools/residual/structured_rebinding.py) ·
[Report checks](../../../../sss_tests/test_structured_rebinding.py)

## Same parent, different continued practice

Each 30,451,712-weight packet model continued from its own
294,912-update parent with the same optimizer moments, RNG,
minibatches and order. The two histories share the first 768
taught updates. One retained teaching throughout. Full tuning
removed teaching and reset AdamW at 768. All comparisons below are
within history. The fixed arms reproduced the unmodified checkpoints
at all eight probes. Each arm got 49,152 additional updates at batch
eight, or 39,321,600 input positions.

Joint shuffled the 24 records and independently permuted the 12
value codes for each practice example each epoch. It transformed
the practice answer and hint targets consistently. Among 393,216
presentations the support stayed in place 16,282 times, the answer
stayed unchanged 32,833 times and both coincided 1,298 times.
The two histories saw the same transformations.

| History and change | Strict at each of eight readings | Retained by 300 s | 600 s | 900 s |
|---|---|---:|---:|---:|
| Taught fixed | 0 at all readings | 0 | 0 | 0 |
| Taught order, values or both | 48 at all readings in each arm | 48 | 48 | 48 |
| Full fixed | 0 at all readings | 0 | 0 | 0 |
| Full order | 0, 4, 24, 37, 48, 48, 48, 48 | 4 | 48 | 48 |
| Full values | 43, 48, 48, 48, 48, 48, 48, 48 | 48 | 48 | 48 |
| Full joint | 47, 48, 48, 48, 48, 48, 48, 48 | 48 | 48 | 48 |

Readings are 6,144 updates apart. Retention requires all eight
views correct including stop at the two latest completed readings.
Joint gained 48 groups with no losses versus fixed in both
histories at every time cutoff and the endpoint. Paired family
limits were [48, 48]. At 300 seconds full joint led full order
by 44 [40, 47]. The third joint readings completed within 0.3 s of
that cutoff. At the previous reading, retention was 47 for full
joint, 43 for full values and zero for full order. The intervals
exclude runtime variation and uncertainty across seeds.

## What the successful models read

At 301,056 full joint fit 767/768 original and 768/768 transformed
practice answers. It solved all original questions but flipped one
answer under an alternative path. By 307,200 it gained that group
and restored original fit. Taught joint had full fit throughout.
Neither joint run lost a complete group between readings. Both
ended with all 48 correct pairs for each edit, 48 flips each for
key, relation and needed fact, and none for order, renaming,
irrelevant evidence or alternative path. Solvers passed all groups
and each negative control solved zero throughout.

| Joint endpoint | Strict by stage | Native location by stage | Helper groups | Correct patch | Wrong patch | Closed | Uniform |
|---|---|---|---:|---:|---:|---:|---:|
| Taught | 0, 3, 15, 48 | 5, 48, 48, 48 | 48 | 48 | 2 | 4 | 4 |
| Full | 27, 48, 48, 48 | 48, 48, 48, 48 | 0 | 44 | 1 | 4 | 4 |

Denominators are 48, using original views for native location
and injected reads. Free generation in full joint worked even
though its auxiliary head failed every complete location group.
Forcing the correct location through all blocks cost four correct
originals. A single top location and a forced route each give an
incomplete account of how the learned reader uses information.

## Cost and limits

| Joint run | Restore | Boundary | Split | Prepare | Train | Elapsed | Save | Archive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Taught | 12.90 | 14.85 | 1.80 | 5.73 | 684.45 | 751.11 | 0.71 | 8.75 |
| Full | 13.30 | 14.76 | 1.85 | 5.75 | 683.96 | 750.96 | 0.71 | 15.27 |

Times in seconds. Both retained 0.0639 groups per elapsed second
including setup and evaluation, before save and verification,
or 1.22 groups per million additional input positions. Both used
803,974,144 peak allocated bytes. All eight checkpoint digests
matched independent archive copies. See [layout](README.md) and
[recoding](RECODING.md) for earlier costs and trajectories.

The observed change followed a change in practice after high fit.
These familiar validation results cannot establish a spontaneous
late transition, a benefit of combining the interventions, or a
difference between architectures. The [independent transfer
test](TRANSFER.md) and [from-scratch comparison](START.md) use
separate evidence.

```sh
D=docs/residual/structured-teaching/rebinding
python -BS -m unittest sss_tests.test_structured_rebinding
python -B -m unittest sss_integration.test_structured_rebinding
python -BS -m tools.residual.structured_rebinding "$D/forks8.json"
python -BS -m tools.residual.structured_rebinding_chart "$D/forks8.json" "$D/forks8.svg" --check
```
