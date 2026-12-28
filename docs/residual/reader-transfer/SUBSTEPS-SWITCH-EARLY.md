# How soon does the reader stop returning a usable key?

This is a diagnostic replay of the first 3,072 updates of the
[late switch](paired/substeps/SWITCH-49152-52224.md). Both historical
endpoints have already been examined. The [key ranking comparison](SUBSTEPS-KEY-RANK.md)
asks which keys survived at those endpoints. Here the question is
when the first change becomes visible *between* them. Lock the
following readings before running any intermediate probe.

## One existing history per seed

Use packet readers 7612, 7613 and 7614, each with 30,451,712 parameters.
Use the six [registered snapshots](../../../sss/suites/ascii_school/reader_key_rank.py)
and their original private run records in pairs. Verify the source
bytes against the published checkpoint digests and lengths. Each
49,152 parent completed 12,288 value and 36,864 field updates.
Its own 52,224 child is a verification target only. The [practice
stream](../../../sss/suites/ascii_school/reader_substeps_field_switch.py)
continues from the parent with AA, AB and BB, batch eight. Reproduce
the 24,576 examples and 2,457,600 input positions in their original
order. Keep BA, all evaluation examples and probe outputs out of
updates. Do not add field rehearsal, change the learning rate,
write new checkpoints or extend the series. These are neither the
interleaved readers nor the frozen readers with a learned controller.

Use the [original update](../../../sss_integration/reader_ordered.py)
with objective `both`, original deterministic P4 FP32 execution,
PyTorch 2.7.1+cu118, optimizer settings and execution order. Use
the same checks as the [switch runner](../../../sss_integration/reader_substeps_p4.py).
Verify the initial model, parent, absolute cursor, practice digest,
batch order, optimizer state, CPU and device random states. Match
the complete boundary assessment and its memberships, the split
test after one update, rollback and model after two measured updates.
At every extra probe use evaluation mode without gradients. Preserve
training mode on return. Verify unchanged parameters, optimizer
state and random states around the probe.

**Interpret a history only after it reproduces the child.** Require
the final cursor, model, AdamW buffers and steps, random states,
interval means, full assessment and individual group memberships
to match the original child. The full checks include practice,
validation, fresh, native two-operation requests and their controls.
Exclude new execution clocks from equality tests. Preserve missing
and failed attempts separately. A mismatch prevents a timing
conclusion for that reader. Keep all three seeds regardless of
their scores.

## Eight readings

Take the small probe at offsets **0, 1, 8, 32, 128, 512, 1,536 and
3,072** after 49,152. Use the first eight whole table pairs in
generator order on each of validation and fresh. These are separate,
repeatedly inspected development panels. The sealed blind bank stays
closed. Take all twelve starting keys and both operations on both
row orders. This gives 384 standalone requests per panel per prompt,
exactly the first twelve original chunks of 32. Use the same starts
at all eight readings, including the two full assessment boundaries.
The 96 original starts in each program are clustered within eight
tables. Never present the subset as a new independent test.
The digest of the two ordered subsets together is
`9577ca3fec50993e29323728f9977932141d688552cc4169a36c72151d317019`
using the [record digest](../../../sss/records.py) on the mapping
from each panel name to its first eight pairs.

* Ask for the value (26) and directly for the key (30). Keep
  the reader's own attention. Score A and B separately. Count the
  correct top row at block four, legal symbol, correct symbol,
  stop and correct stopped response. For 30 compare the unrestricted
  decoder with the best key among IDs 0 through 11. Regenerate
  the stop from each emitted symbol over all 32 tokens. Break ties
  by lowest ID and count ties. Keep the true key minus best rival
  key and best key minus best outside logit margins. Compare against
  a fixed guess of zero with stop (8/96) and the true key with its
  low bit toggled, with and without a stop requirement.
  Include the starting key as a shortcut. On the starts where
  destination and key differ, count stopped choices of each. There
  are 84 such starts per operation on validation and 87 on fresh.
* Use the [unchanged oracle and edits](../../../sss/suites/ascii_school/reader_compose.py).
  Join the standalone calls on the same table. For BA pass the
  actual stopped B key or subtract 14 from a valid stopped B value.
  Ask A at that key for the value. An invalid handoff fails. Separately
  supply the true key, its wrong low-bit counterpart, and the restricted
  prediction with the low bit toggled after acceptance. Verify the
  wrong key changes the oracle answer. No supplied key enters a free
  path. The caller chooses the operation and can reuse the census
  without another model forward.
* Record first success, independent A success at the true key, final
  answer, both calls correct and both correct across all six views.
  Separate finals after incorrect handoffs. Count correct pairs and
  flips on changed keys, either instruction, row order and alternative
  paths. Keep AB, AA and BB separate. For each caller report retained,
  gained and lost paths on consecutive readings. Preserve standalone
  row and key decisions separately from chained outcomes.

## Comparisons and bounds

The primary series is the number of original B requests with a
correct stopped key under unrestricted decoding. Report the first
sampled decline from offset zero, the last preceding reading and
any subsequent recovery. A tie is not a decline. Show the same
trajectory for legal key symbols, row rank, restricted key identity,
restricted stopped keys, stopped B and A values, and complete BA
paths. Compare restricted B against both controls separately at
each reading, as in the endpoint study. Distinguish a lost output
type with a still correct ranking from a wrong ranking, missing
stop, or an independent second-call failure. Show signed changes
by seed and panel. Claim a shared direction only for the same
strict sign across all three seeds on both panels.

Report the full series even when the first change is immediate.
These observations bracket sampled changes. They cannot identify
an unobserved first failure or establish permanent loss. Successful
external calls do not show that the reader learned to issue them.

## Cost limit

The original three [block times](paired/substeps/SWITCH-49152-52224.md#cost-and-reproduction)
were 1,284–1,313 seconds each. Each extra reading uses two forwards
for the value and three for the key, sharing its first logits.
Eight readings cost 960 batches of 32 across both panels per reader.
For planning, the same device class required about 128.5 seconds
per full panel of 48 pairs with 24 forwards per input in the
[key diagnostic](../../../sss_integration/reader_key_panel.py).
Scaling only by forward count gives about 71 seconds of extra work
per reader. The estimate excludes extra state checks, reductions
and load variation.

Use a **1,800-second limit per attempt**, with the existing resource
guards and read-only sources. Report setup, restore, split, training,
boundary and final assessments, extra readings, verification and
elapsed cost separately. Preserve the original training clocks.
Log any capacity deferral or incomplete execution. No new result
is implied by this plan.
