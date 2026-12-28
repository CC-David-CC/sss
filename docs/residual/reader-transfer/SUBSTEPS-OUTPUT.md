# Can an earlier output layer recover the next key?

The [frozen comparison](paired/substeps/KEY-RANK.md) found zero legal
free B keys on fresh examples at 52,224 updates. Choosing among keys
restored only two complete B→A paths per reader. Those observations
motivated this diagnostic. Fix the following comparisons before
running the crossed readouts. No new training or blind assessment.

## One pair per seed

Use the [six checkpoint identities](../../../sss/suites/ascii_school/reader_key_rank.py)
and verified [frozen measurements](paired/substeps/key-rank/summary.json).
P is the reader after 12,288 value and 36,864 field updates. C is
its own child after 3,072 additional AA, AB and BB updates. Use all
three 30,451,712-parameter packet readers, seeds 7612, 7613 and 7614.
No BA examples were practiced. Reuse the original deterministic
FP32 stack, 32-request chunks, prompts and order. Score validation
and fresh independently. Each contains 48 table pairs with twelve
starts per program, or 576 originals. Both panels are repeatedly
inspected development data.

| Cell | Model that reads the request | Output parameters |
| --- | --- | --- |
| PP | Parent | Parent |
| PC | Parent | Child |
| CC | Child | Child |
| CP | Child | Parent |

Use that order per seed. The first letter owns all input embeddings,
including that of the first generated token, and every transformer
block. At the output of the last block take the unnormalized answer
states from the [original forward](../../../sss_integration/reader_compose.py).
Apply the second reader's final normalization and token matrix as
`F.linear(output.norm(x[:, 98:]), output.token.weight)`. Its token
matrix ordinarily serves both input and output. Borrow it **only**
for the output multiplication. Do not replace a module or change
any weight. Both standalone reads in a path use the same cell.
No donor comes from another seed.

Recompute the body's own logits and require exact equality with
the native forward at both symbol and stop positions, including
when given a token selected by the other readout. Check that
first-pass states and row rankings agree across readouts of the
same body. Require PP and CC to reproduce all shared Self results
of the frozen comparison, including the ordered original and strict
path membership vectors. Check both model identities and output
digests before and after scoring. Reject the whole pair on a
mismatch. Preserve incomplete attempts and all seeds.

## What counts as recovery?

The primary count is **both correct stopped calls on original BA**
when the caller asks B directly for a key (30), accepts only IDs
0–11 followed by a stop, and asks A for a value (26) at that key.
Measure CP minus CC separately for every reader and panel.
Report the matched gains, losses and retained paths. Report the
same counts on the original plus all five edits as one strict
group. For an advantage over controls require CP to beat CC
and its own shifted handoff on both original and strict counts.
Report the remaining gap to PP. A shared advantage requires the
same strict inequalities in every seed on both panels. A single
gain over a zero baseline is weak evidence.

Measure the reverse substitution PC against PP as well. Show both
directions even if the first comparison fails. A loss at PC shows
the later output can impair the earlier reader. A gain at CP shows
earlier output parameters can help with the later states under
this interface. Neither outcome establishes which parameters
caused a change during training. The combination of normalization
and projection is a single intervention. Failure can reflect
incompatibility between them and the body.

Use the [same oracle and paired edits](../../../sss/suites/ascii_school/reader_compose.py)
and the [same six callers](../../../sss_integration/reader_switch_probe.py)
as in the early replay. Also report AA, familiar AB and BB, the
value translated by subtracting 14, the restricted key, its
accepted prediction toggled at the low bit, and separately the
true intermediate key and its low-bit swap. The toggle changes
the accepted restricted key. Its comparator is shared with the
[key study](SUBSTEPS-KEY-RANK.md). It does not change the free
decoder. Each decoder regenerates its own stop. A correct final
answer after a wrong first call remains a separate count.

For B and A separately, count top row, legal symbol, correct key,
stop, stopped key, true-key and type margins, and stopped value.
Check restricted identity against fixed zero (48) and the shifted
target. Separate the independent second call at the true key from
the chain. Report flips and correct pairs for changed key or
instruction, reordered records and an alternative path. Check
familiar AB costs. These are externally sequenced calls. This
experiment cannot establish unassisted two-operation performance.

## Frozen projection contract

One `output-{seed}.json` per seed in [paired/substeps](paired/substeps/).
Top-level fields are `plan`, `seed`, `panels`, `torch`, `parameters`,
`sources`, `cells`, `setup_s`, `restore_s`, `verify_s`, `elapsed`
and `peak` (allocated device bytes). Source keys P and C each contain
`step`, `checkpoint`, `model` and `readout`. Use the original model
digest and the same sorted name and tensor-byte hash on the final
norm and token matrix for the readout. Each cell stores the model
digest in `body`, the output digest in `readout`, `seconds` and
`scores`. Scores use the [early panel layout](../../../tools/residual/reader_switch_early.py)
with the full denominator. Only PC and CP include `change` for each
arm. Report original and strict kept, lost and gained from PP to PC
and CC to CP on the same ordered starts. Keep individual flags private.

Bound each seed to 720 seconds on its original device. Five forwards
per batch, 72 batches per panel, two panels and four cells give 2,880
forwards. Scaling the earlier 24-forward census at 128.5 seconds per
panel gives about 428 seconds before setup and verification. Record
actual costs separately. No changes to the original clocks or checkpoints.
