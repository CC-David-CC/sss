# Do the readers know the same steps in a different form?

The [original rehearsal study](SUBSTEPS-REHEARSE.md) asks for a key
then a value. The Target lesson rehearses those fields for B and A.
The Swap lesson rehearses the opposite assignment. We have seen two
waves of original results. The comparisons below are a follow-up on
development questions, fixed before scoring the new field pairs.
They cannot change any result of that earlier study.

## Change how the calls communicate

Keep B then A in that order. On these tables a key from 0 to 11 and
a value from 14 to 25 describe the same link after adding or
subtracting 14. An unrelated destination identifier can differ from
both. Never use an answer, a row number or a destination to choose
the next call.

A fixed external caller chooses the two prompts. K requests a key
and V requests a value. The frozen reader chooses from **all 32
tokens** and generates its own stop for each call. Reject a response
outside the requested range or missing its stop. An invalid first
reply cannot make a second call. Normalize a valid first V to a key
by subtracting 14. At the second step, normalize a valid K to a
value by adding 14. A wrong, valid first symbol is passed on unchanged
apart from this conversion.

| Pair | B returns | A returns | Interpretation |
| --- | --- | --- | --- |
| KV | Key | Value | Original external test |
| VV | Value | Value | Existing translated-value control |
| VK | Value | Key | Reverse field assignment |
| KK | Key | Key | Repeated key prompt |

Keep these four rules fixed by position on all edits. Also score
two rules that choose by the operation in the actual request,
independently at each step. Target tags ask B for K and A for V.
Swap tags ask B for V and A for K. On original BA these rules agree
with KV and VK, respectively. On a first-instruction edit, BA
becomes AA. The same rules would ask VV and KK. This separates a
specific choice of fields on BA from reuse on related programs.

## Controls and outcomes

Use all nine histories from the three readers and all three lessons.
Restore both saved states, at 73,728 and 76,800 updates. Check every
model, optimizer and random state against the saved reference. Use
the same two panels, eight tables, twelve starts, row orders, batch
size 32, stack and unconstrained greedy predictions. Keep the blind
set closed.

Reproduce KV and VV, including every program, first and final
correctness, complete paths and edit checks. Reproduce the recorded
KV membership for BA. Check each original path against the
[range allowed by its two call totals](SUBSTEPS-RECODE-LIMITS.md).
Report a gap on any missing state, failed check or unfinished run.
Retain every attempt. No performance-based exclusions.

* **Original path** requires the right intermediate result and right
  final result, each with its own stop. A lucky final answer after a
  wrong handoff is counted separately.
* **Strict path** requires that success across the original, new key,
  first instruction change, row order, alternative start and second
  instruction change. An original alone can conceal a broken link.
* **Supplied key** asks the same second prompt with the true key.
  Its score gives the ceiling for fixing the first call alone.
  Separately flip the low bit of that true key. The reference second
  answer must change on this permutation. Grade the reader against
  the original target to count accidental matches.
* **Changed handoff** flips the low bit of a valid generated key,
  preserving the first stop. Report final successes and the number
  still correct among originally complete paths. Flipping an incorrect
  key can help by chance. Never credit that as a correct original path.

Run the same audit on AA, AB and BB. Each original and edited request
selects from a complete bank of single-call outputs. This is equivalent
to repeated deterministic single calls for scores. Report the work of
creating the entire bank and scoring it separately. This procedure
does not measure latency for an on-demand, sparse caller.

## Decide separately at each snapshot

1. A **crossing on originals** requires KV to beat VK after Target
   and VK to beat KV after Swap in all six seed and panel comparisons.
   For a crossing on strict groups require both strict wins as well.
   Show Discard, KK and VV alongside the crossing. An interaction
   averaged over readers can hide a reversed sign.
2. A **benefit from using the operation tag** requires the
   corresponding tag rule to beat the same lesson's fixed pair on
   strict BA groups in all six comparisons. Originals must match.
   Report the paired gains and losses and any declines on familiar
   programs.
3. **Reliable reuse** of one rule for a lesson requires at least 87
   of 96 strict BA groups on every seed and panel, with more final
   successes than on the changed handoff and the wrong supplied key.
   Report this separately for each rule and lesson. Require the
   result at both snapshots to describe it as repeated. No claim of
   continuous success between snapshots is possible here.

The [external caller](../../../tools/residual/reader_recode.py)
supplies the field choices and translation. This task tests what
the frozen readers can supply across that interface. Even a perfect
result does not establish a learned caller, an autonomous one-prompt
solution, or transfer to tables without an exact conversion.

## Verify locally

The [capture](../../../sss_integration/reader_recode.py) reuses the
single-call probe. Its existing restricted-key pass is included in
the work count. RECODE uses only the two unrestricted replies per
request. Each panel has 384 distinct single-call requests and 60
forward batches including that extra pass. Two panels cost 120
forward batches per saved state before accounting for setup and
verification. No generated tokens or request identifiers are exported.

The [checks](../../../tools/residual/reader_recode_checks.py) require
agreement with the existing caller and the single-call results. The
[verifier](../../../tools/residual/reader_recode_verify.py) binds
reports to both original checkpoints and the full prior study.
The [caller tests](../../../sss_tests/test_reader_recode.py) exercise
field swaps and accidental correct answers. The
[capture tests](../../../sss_tests/test_reader_recode_run.py) include
the exact reference solver and changed evidence.

```sh
python3 -BS -m unittest sss_tests.test_reader_recode
python3 -B -m unittest sss_tests.test_reader_recode_run
d=docs/residual/reader-transfer/paired/substeps
for seed in 7612 7613 7614
do
    python3 -BS -m tools.residual.reader_recode_verify "$seed" --public "$d/recode-$seed.json"
done
```

The last command requires all three public summaries. Rerunning
inference would separately require the checkpoints and private
verification records.
