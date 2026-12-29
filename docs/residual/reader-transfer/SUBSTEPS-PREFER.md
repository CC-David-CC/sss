# Can the reader pick the more reliable spelling?

A fixed caller can [exchange two operation names](paired/substeps/RELABEL.md)
throughout a request without changing the answer. On earlier readers it
helped to turn BA into AB. Exchanging every request also turned easy AB
questions into difficult BA questions.

Can the reader's own output probabilities select a useful version
without being told which program was absent from practice?

This is a proposed frozen comparison on the [long rehearsal](SUBSTEPS-REHEARSE.md)
states. We know prior naming results and have seen some rehearsal
scores. The rules precede any confidence comparison on these states.
No new training or blind assessment is involved.

## Fix the observations

Use all three seeds, all three histories and both saved steps, 73,728
and 76,800. Score the same eight tables and twelve keys for each
program in each development panel. Keep fresh and validation separate.
Reuse immutable states only after the paired training checks. If a
state is unavailable, mismatched or unverified, report the gap and
leave common conclusions open. Neither a high nor a low score changes
which states are required.

Generate two greedy tokens in the same order, batches of 32 and FP32
stack as the original reader. Repeat on a second version in which
every occurrence of A and B is exchanged in both the instructions
and the table tags. Keep keys, row locations, contents and answers
fixed. Require the same native results and the same BA intervention
as in the parent study, including the original and edited views.

Each state and panel uses 768 distinct requests per spelling, including
the second row order. A request can belong to several groups. Compute
the choice once per actual request. Reuse it wherever that request
appears. Never give the selector the base program for a group, correct
tokens, row positions, a success bit or the name of the missing lesson.

## Choose before grading

For each spelling, let the two actually generated tokens be x and y.
Score their joint negative log probability.

```text
cost = -log P(x | prompt) - log P(y | prompt, x)
```

Use the probability of the second generated token even when it fails
to stop. Do not replace either token with its target. The
[selector](../../../tools/residual/reader_prefer.py) performs
the scalar calculation on the returned logits in double precision,
with the greedy term separated in each normalization. This preserves
very small costs when possible. Resolve an exact tie in favor of the
unchanged spelling on both confidence rules. Report ties separately.

| Rule | Choice |
| --- | --- |
| Direct | Always use the original |
| Global | Always use the exchanged version |
| Caller | Exchange only BA, using the actual instructions on each view |
| Prefer | Choose the lower cost |
| Reverse | Choose the higher cost |
| Oracle | Count a request if either reply is correct, for diagnosis only |

The oracle can choose different spellings on different views. Its
strict score can exceed the union of the two fixed strict success
sets. The confidence rule runs two complete decodes. Report both
passes, scoring, state restoration, verification and any failed
attempts separately. No timing here estimates a one-pass router.

## Is the confidence useful for this particular question?

A system can always choose the same spelling for a program and
still look intelligent. Keep the replies fixed. Move only the
Prefer decisions in two ways.

* Use the decision from another table with the same program, row
  order and starting key. Test all seven nonzero cyclic shifts.
* Use the decision from another starting key on the same table,
  program and row order. Test all eleven nonzero cyclic shifts.

These controls preserve the number of exchanges within each
stratum. Each repeats a single rule on all six views of every
group. An instruction-only preference will tie these controls.
The controls share decisions and examples. They are descriptive
comparisons, with no claim of independent trials.

## Decisions

Score the generated answer and stop together on the original, then
require both tokens on all six views for a complete group. Record
same-start gains and losses in both directions. Evaluate each history
and checkpoint separately across the six seed and panel combinations.

1. **Improvement on BA** requires more original and complete successes
   under Prefer than under both Direct and Reverse in all six
   comparisons. Also report the difference from Caller, Global and
   Oracle. A win over Direct alone could come from a fixed bias.
2. **Evidence for using this question** requires Prefer to beat
   every table rotation and every key rotation on both BA measures
   in all six comparisons. Show the differences from the mean and
   strongest rotation of each kind. This intentionally demanding
   check can fail at a ceiling. Report ties and available headroom.
3. **Familiar cost** flags any loss in total original or complete
   successes relative to Direct on AA, AB or BB, separately on each
   panel. Also count individual losses when the net is positive.
   An edit of AA or BB can itself contain BA.
4. **Durability** requires the same finding at both saved steps.
   There are only two snapshots for this comparison. They cannot
   establish uninterrupted success between snapshots.

The [aggregate checks](../../../tools/residual/reader_prefer_checks.py)
reconcile the choice counts, paired outcomes and saved comparisons.
The [tests](../../../sss_tests/test_reader_prefer.py) include a rule
that always prefers the wrong answer, an instruction-only rule,
key-dependent and table-dependent choices, and the case where only
the stop is wrong.

```sh
python3 -BS -m unittest sss_tests.test_reader_prefer
```

Even a successful selection uses an outside program to propose both
forms and compare them. The reader has yet to demonstrate that it can
invent the rewrite, choose a route in one pass or combine unfamiliar
operations without assistance.
