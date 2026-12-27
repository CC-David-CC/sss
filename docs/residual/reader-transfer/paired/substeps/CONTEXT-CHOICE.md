# Could earlier examples identify which instruction to use?

David (CC-David-CC) asked how many worked examples to put before a task.
The [self-contained questions](amount-rtx-12288/README.md) already
specified the operation. Here the target omits it. The question is
whether a frozen reader can supply enough evidence to recover it with
a two-candidate procedure. This is a separate diagnostic from
[learning to use the prefix inside one model](CONTEXT-CUES.md).

## Fixed before the new measurements

Use the three [isolated sequence readers](depth-rtx-12288/README.md)
after 12,288 updates, trained on the same table within a batch. Their
standalone scores are already known. Use the exact archived checkpoints
and the original software and device family. No optimization, adaptation,
temperature tuning, additional fine-tuning, stopping based on scores or
selection among checkpoints. Reuse the v3 development contrasts only.
No blind test.

|Seed|Checkpoint SHA-256|
|---:|---|
|[7612](depth-rtx-12288/7612-grouped-single.json)|`74bc22f2ce3fc249b0582e698c6bbdf9110e4a678aac9975615624457e045f3a`|
|[7613](depth-rtx-12288/7613-grouped-single.json)|`1b28ace5d193e4e2cb8977f94cc2fe0c4d908b51f73011c8902ab147243f26d9`|
|[7614](depth-rtx-12288/7614-grouped-single.json)|`92e48688bc14e3292f3aa1cf7f869a3a2d5d143f73baef90be14a107da3d993d`|

For every worked example, ask the reader to score the displayed first
answer symbol under A and under B. Add the natural log probabilities
for each rule across examples. Select B only if its sum is higher.
Use A on any tie, including when there are no visible answers. Ask
the same model to answer the target with the chosen operation visible.
Greedily generate the value and then the stop using the emitted value.

The [selector](../../../../../sss/suites/ascii_school/reader_context_choice.py)
sees the masked query, masked example queries and displayed example
symbols. It never sees the target value, the hidden rule, the generator's
solver, the example index as an operation hint or any validation feedback.
An external procedure specifies the two possible rules and combines the
evidence. A good score would establish that the reader is useful in that
procedure. It would leave open whether the reader can infer a rule on
its own. Correlated examples can make the log margin misleading as a
confidence measure.

## Which comparisons matter?

- Use the same 48 target graphs and identical last question within
  each U, V, W triple. U and V keep the displayed answers fixed but
  change the example keys. U and W keep the keys fixed and change
  the displayed answers. V and W require the same target answer.
  The demonstrations exclude the final key and both possible answers.
  The other-table panel reuses 24 graph pairs and a screened alphabet.
- At zero examples the rule is ambiguous. One valid example is enough
  for a perfect table solver. The procedure gets no credit for solving
  both sides of an opposite pair by selecting one constant rule.
- Primary descriptive comparison per seed and panel is seven versus
  one example on the **same** triples. Count U,V,W all correct with
  a generated stop. Show gained, lost and retained triples. Additional
  examples help this measure only if gains exceed losses. Include all
  depths 0 through 7, paired changes since the prior length, and all
  three pair intersections. Report rule choice and stopped output
  separately. Track the intersection and the signed margin (log score
  of the true rule minus that of its competitor), averaged separately
  for U, V and W.
- At seven reverse the order, remove the displayed symbols, and rotate
  only the symbols by one within each history. Reversal must give
  identical decisions. Without displayed answers every decision must
  match depth zero. Rotation leaves the symbol multiset unchanged but
  breaks the binding. Rotated results are diagnostic and need not fall
  to chance. Independently supply the correct rule **after** the search
  for a reference. The same final requests occur in both panels, so
  score that control just once. It is a reference, not a bound on
  answers obtained by accident.

## Cost and scope

Each target with n visible demonstrations costs 2n standalone symbol
scores and one two-token generation. That generation costs two forwards.
The seven-example search therefore makes 16 full 100-position forwards
per request. There is no caching across questions. Count every example,
control and final generation, including the rule-supplied reference.
Each reader should have 24,192 score queries, 3,312 generation requests
and 30,816 forward sequences. The runtime batches up to 32 at once.
Report synchronized costs separately from the number of training updates,
which is zero. All three replays are sequential with a 180-second cap
each on the original RTX 3070. An incomplete replay is missing evidence.

## Reproduction

From the SSS root use a read-only checkpoint, a new output path and
an independent allocation with the same guards as the main series.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1
python -S -m unittest sss_tests.test_reader_context_choice sss_tests.test_reader_choice_report
python -m unittest sss_integration.test_reader_context_choice
python -Bu -m sss_integration.reader_context_choice "$checkpoint" "$new_json" --seed 7612
```

Repeat with the other corresponding checkpoints. The public aggregates
support auditing of counts and charts. Only an exact private checkpoint
supports [the actual replay](../../../../../sss_integration/reader_context_choice.py).

Save only the aggregate JSON under each seed's number, e.g. `7612.json`,
in a new directory. Generate and independently verify the offline report.

```sh
python -S -m tools.residual.reader_context_choice "$new_report"
python -S -m tools.residual.reader_context_choice "$new_report" --check
```

## Results on three frozen readers

[Chart and counts](choice-rtx-12288/README.md) ·
[All measurements](choice-rtx-12288/DETAIL.md)

With a single example from the target table, the two-rule procedure
chose the right instruction in every history on all 144 table trials.
The readers answered all three histories correctly on **137 of 144**.
At seven examples the same 137 passed. No trial was gained or lost.
The remaining seven failures occurred even with the right instruction.

With demonstrations from a different table, the readers passed
**136 of 144** at one example. The second example corrected one
choice and recovered one complete trial on seed 7613. No subsequent
length through seven improved on the 137. Giving the correct
instruction directly also yielded 137. We reuse the same 48 target
tables across the three seeds and both conditions.

Reversing the seven examples preserved the scores. Moving each answer
to a different example key reduced the totals to **4** and **1** for
same and other tables respectively. Removing the worked answers
reduced both totals to zero. Here the pairing between key and answer
matters, and reversing the display order preserves those pairings.

The batch clock for scoring and answering the 432 histories from
the same table across seeds was 1.490 seconds with one example and
5.954 with seven. The other-table times were 1.501 and 5.969.
These are single runs per seed and condition on a shared RTX 3070.
This procedure ran 30,816 forward sequences per seed including controls,
and took 30.73, 30.51 and 31.10 seconds in seed order inside the evaluator.

The procedure knew the two candidate rules. Each valid demonstration
disambiguated them for an exact table solver. This sets a low evidence
requirement. A reader that must discover the possible rules, combine
several incomplete clues or handle incorrect examples faces a different
problem. Compare the [direct attempts](cue-rtx-12288/README.md) with
care. Both training and inference differed.
