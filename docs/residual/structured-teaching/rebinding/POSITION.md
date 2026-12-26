# Does the needed record have to move?

The answer-only 7310 order branch reached 48/48 strict groups at
325,632 and retained all 48 through 344,064. Its unchanged replay
retained zero. Register this follow-up before examining any other
intervention except the two original replays. These results concern
one initialization and a reused development panel. Keep the remaining
[factorial](PROTOCOL.md), [independent evaluation](TRANSFER.md) and
[unchanged trajectories](../post-fit/BLOCKS.md) separate.

Changing record order can interfere with a memorized table even
when the needed record stays in its old location. Conversely, moving
just two rows can put the needed evidence at every address without
changing most of the table. Separate those explanations using four
new arms per history from the identical 294,912 parents. No content
or answer changes. No alteration to the packet reader or optimizer.
Use the original scheduled replay and order histories as references.
Use the same code path for the gathers, including payload identity
and visible-label collision checks.

## Practice interventions

Start from the same independent permutations for each practice
example and epoch as Order. Let p be the location of the requested
record in the original table. The permutation lists old row numbers
at new positions.

1. **Fixed.** Use the epoch-zero permutation throughout all epochs.
   This breaks the old layout once and then permits memorization.
2. **Stationary.** Apply the full permutation but exchange the
   record at p with the requested record to return it to p.
   The other 23 records have a uniform random permutation.
3. **Move.** Start from the original layout. Take the first two
   positions a and b in the random permutation after removing p.
   Exchange just positions p and a.
4. **Distractors.** Use the same a and b. Exchange just a and b.

All interventions use practice support only for constructing practice
inputs. No policy marker, answer or location is supplied to the
reader. Versions with correct supervision still receive the existing
practice-only hint loss. Neither sparse arm has fixed points at its
two selected positions. Both leave 22 rows unchanged. Record how often
the partner happens to carry the answer value, target placement
counts and accidental row matches. Randomness is common within each
history pair. No conditional redraw based on the value.

## Interpretation

Apply the original budget, controls, archive procedure and eight
readings. Run Move, Distractors, Stationary and Fixed, alternating
starting history from continued teaching. Preserve the fixed 49,152
updates even after a perfect score. Keep separate counts for original
practice, latest transformed practice and all eight validation views.
Include cost of preparing sparse transforms. Compare at the same
update and elapsed-time cutoffs as the factorial. Use the same
strict retention, gain, regression, position, edit and paired family
measurements and seed as in the factorial.

The primary contrast is Move minus Distractors at both final
readings jointly. Require at least three additional retained groups
and positive lower interval in both histories with at least 730
transformed practice answers at both readings in all four cells.
Apply the same test descriptively to Order minus Stationary and
Order minus Fixed. A contrast with poor fit remains inconclusive
about transfer conditional on fit. A stationary arm retaining at
least 44/48 in both histories would demonstrate that moving the
requested row during practice is unnecessary in this setting.
A successful sparse arm need not imply that two writes suffice for
inference. Require follow-up on independent seeds and fresh content
before generalizing.

## Reproduction

Use the [same command and environment](PROTOCOL.md#execution)
with `move`, `distractors`, `stationary` or `fixed` and a new
output directory. Start from the original parent each time.
[Practice generation](../../../../sss_integration/structured_rebinding.py) ·
[Independent permutations and optimizer replay](../../../../sss_integration/test_structured_position.py)

The fields `placed_0` through `placed_23` count new support
positions in each interval. The field `partner_answer` counts
displaced non-support records carrying the answer. There is one
such distractor per table before requiring displacement. Either
of two swapped distractors can carry it. In Move the only candidate
is the record exchanged with the requested row. Fixed reuses the
first Order layout so the first two updates must replay it exactly.

```sh
python -B -m unittest sss_integration.test_structured_position sss_integration.test_structured_rebinding sss_integration.test_structured_continuation
```

## Paired audit

[Reducer](../../../../tools/residual/structured_position.py) ·
[Tests](../../../../sss_tests/test_structured_position.py)

Use the complete factorial report, its private order histories,
the earlier 294,912 histories and a separate private run directory
for this study. Require exact prior order replay in the reduction.
Add complete history pairs only, giving counts 2, 4, 6 and 8.

```sh
python -BS -m unittest sss_tests.test_structured_position sss_tests.test_structured_rebinding
python -BS -m tools.residual.structured_position "$FACTORIAL" "$REPORT" --source "$OUT" --earlier "$BEFORE" --original "$FORKS" --count "$count"
python -BS -m tools.residual.structured_position "$FACTORIAL" "$REPORT"
```
