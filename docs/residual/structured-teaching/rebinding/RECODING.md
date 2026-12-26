# Changing values alone restored complete answers on seed 7310

**The requested record stayed in place in all 393,216 practice
examples.** Both training histories retained 48/48 complete families
at the final two readings after recoding values. Their unchanged
replays retained zero. The [row-shuffle result](README.md) also
reached 48/48. Moving records was sufficient in that comparison
and unnecessary here. These observations concern the same 48 reused
development families and one initialization.

![Strict groups by additional practice epochs and consecutive successes by elapsed time](forks6.svg)

[Six runs with archive receipts](forks6.json) ·
[Design and replay](PROTOCOL.md) ·
[Generator and oracle](../../../../sss/suites/ascii_school/structured_teaching.py) ·
[Practice transform and execution](../../../../sss_integration/structured_rebinding.py) ·
[Reducer](../../../../tools/residual/structured_rebinding.py) ·
[Checks](../../../../sss_tests/test_structured_rebinding.py)

## What varied

Each 30,451,712-weight packet reader resumed its own verified
294,912-update state. One continued teaching throughout. The other
switched after update 768 to answer-only full tuning with reset
AdamW. Compare interventions within each history. Each intervention
used another 49,152 updates on the same 768 practice questions,
batch eight and 39,321,600 input positions. All six departures
from the two parents used the same minibatch order. The two fixed
controls reproduced the original trajectories.

For each practice table and epoch, permute the 12 payload codes
and apply the same mapping to the target. All 9,437,184 record
placements stayed fixed. Of 4,718,592 code assignments, 393,621
were unchanged. The correct answer stayed the same on 32,833
presentations. The two histories saw identical recodings.
Development questions and targets stayed unchanged in every arm.

## How quickly did the groups return?

A group requires correct free generation through stop on the
original and all seven edits. At each reading retention counts
the same groups correct at the previous and current reading.
Values below are strict groups with retained counts in parentheses.
Both unchanged replays scored zero throughout.

| Update | Recoded taught | Recoded answer-only | Shuffled answer-only |
|---:|---:|---:|---:|
|301,056|48 (0)|43 (0)|0 (0)|
|307,200|48 (48)|48 (43)|4 (0)|
|313,344|48 (48)|48 (48)|24 (4)|
|319,488|48 (48)|48 (48)|37 (23)|
|325,632|48 (48)|48 (48)|48 (37)|
|331,776|48 (48)|48 (48)|48 (48)|
|337,920|48 (48)|48 (48)|48 (48)|
|344,064|48 (48)|48 (48)|48 (48)|

Recoded answer-only first scored 47/48 originals with four flips
on the order edit. It fit 757/768 original and 758/768 recoded
practice answers. At the next reading it added five strict groups,
lost none and reached 768/768 on both fit measures. The taught
reader fit both practice panels completely throughout. Neither
recoded arm lost a strict group at any reading. The taught shuffle
also solved all 48 at every reading.

Relative to replay each recoding gained 48 and lost zero at the
endpoint, paired interval [48, 48]. The same differences held at
300, 600 and 900 elapsed seconds. The third readings finished at
298.80 and 298.98 seconds, very close to the first cutoff. The
second reading gave 48 and 43 retained. The 2,000 family draws
do not capture variation in runtime or between initializations.
Both histories pass the registered single-change gate. The primary
joint intervention remains pending.

## Which evidence was available?

At 344,064 both recoded readers got both sides of every key,
relation and needed-fact pair right with 48 flips per edit. They
solved every order, identifier, irrelevant-fact and alternative-path
pair with no flips. Both produced all 12 payloads and all 48 stops
on originals. The solver passed all groups and every negative
control solved zero throughout.

| Blocks completed | Taught top / original / strict | Answer-only top / original / strict |
|---:|---:|---:|
|2|8 / 4 / 0|48 / 20 / 0|
|4|48 / 19 / 0|48 / 48 / 47|
|6|48 / 29 / 4|48 / 48 / 48|
|8|48 / 48 / 48|48 / 48 / 48|

Top counts the true record ranked first by native attention
on originals. The final helper located the correct record on all
views for 48 taught groups and zero answer-only groups. Forcing
the correct read across layers yielded 48 and 43 correct originals.
Forcing a wrong read gave one each, closing the read four each
and uniform attention 11 and four. These interventions can disturb
the computation. The earlier success of the intermediate answer
readout in one history does not establish safe early stopping.

## Cost

| History | Restore | Boundary | Split | Prepare | Train | Elapsed | Save | Archive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Taught|13.08|14.79|1.84|5.75|684.37|751.23|0.70|14.57|
|Answer-only|12.88|14.71|1.88|5.77|682.32|748.75|0.72|87.41|

All times are seconds. Elapsed includes preparation, restart
checks, optimization and probes. Save and independent archive
verification are additional. Both endpoints occupied 365,491,027
bytes each and peaked at 803,974,144 allocated device bytes.
The respective rates were 0.0639 and 0.0641 retained groups per
elapsed second, 1.22 per million additional positions. They exclude
the common prefix. Archive times varied substantially.

Use training `7065fe0`, reduction `d71b84b`, the [locked
commands](PROTOCOL.md#execution) with count 6 and the earlier four
unchanged measurements. These results test a deliberate change
in practice after high fit. They do not establish a spontaneous
rise with elapsed training or identify the mechanism. The [fresh
single and repeated calls](TRANSFER.md) await all eight endpoints.

```sh
D=docs/residual/structured-teaching/rebinding
python -BS -m unittest sss_tests.test_structured_rebinding
python -BS -m tools.residual.structured_rebinding "$D/forks6.json"
python -BS -m tools.residual.structured_rebinding_chart "$D/forks6.json" "$D/forks6.svg" --check
```
