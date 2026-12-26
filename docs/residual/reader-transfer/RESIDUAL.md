# Where does the first answer symbol become usable?

Frozen validation intervention after the [six external reuse
assessments](paired/CHAIN.md). On the 7311 packet repeat reader, the
helper already identified all queried rows at block two. Native top
attention was strongest at block four. Correct symbols continued
increasing through block eight. New-stream failures often had good
helper accuracy too. Test whether changing the answer-prompt state can
carry a counterfactual through the remaining computation. A probe can
decode information that the next layer never uses.

## Question and scope

Use each of the first six frozen long endpoints in the first two
[rotations](../../../tools/residual/structured_wave.py), then repeat
on the third block. No parameter updates or selection using these
outputs. Reuse all 48 original validation families, with all seven
edits. Require checkpoint SHA, model hash, optimizer cursor, initial
design and unchanged model after assessment. Use the original free
generation through stop as a behavior reference and record any
disagreement across CPU and GPU separately. Interventions below score
**the first symbol only**. They cannot count as whole answers.

For each pair run the two complete prefixes independently. Save the
residual stream immediately after blocks 2, 4, 6 and 8. At each cut,
combine the original header and 24 records with the edited answer
prompt. Run the remaining blocks normally. In the complementary
hybrid, keep the original prompt and supply the entire edited prefix
before it. Never change the order of any prefix positions inside
a donated state. There are no future tokens present. This exchanges
the prompt between the two members. The complementary measurement
also gives the reverse direction. No labels or row selectors enter
these swaps.

Check replay without substitution and complete substitution as
numerical controls. Require the same winning symbol and logits within
1e-4 absolute and 1e-5 relative error. Swapping the prompt after block
eight must reproduce the donor logits by construction. Score key,
relation and needed-fact changes against both original and donor
targets. Score order, ID, irrelevant and alternate-path edits against
the unchanged target. For every cut report original and donor hits,
flips, both directions correct after prompt exchange, both directions
retaining their own targets, and margins. Report performance on all
48, plus a separate count among pairs already answered correctly.
For failures record diversity and margins even when that subset is empty.

Primary diagnostic is the first preterminal cut with at least 90%
both-direction inheritance on each of the three relevant edits and
90% both-correct on each nuisance edit. Require both unpatched members
correct on at least 90% per edit and the original learned one-record
positive before interpreting a cut. Give paired bootstrap intervals
for the block-six minus block-two change across 48 families, 2,000
resamples with seed 7611. The original endpoint cohorts are unmatched
except where explicitly paired. Do not infer a necessary circuit or
generalization. A gain of five percentage points with preserved
nuisance performance motivates a layer-specific credit follow-up.
Budget 30 CPU minutes and 4 MB per endpoint. Keep raw activations
in process memory only.
