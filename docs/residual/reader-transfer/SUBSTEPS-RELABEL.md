# Does the name of an operation break the link?

A reader can follow A then B on a table but fail on B then A.
Exchange the names A and B in **both** the question and every
table row. The second problem is now written AB. It still needs
the very same two rows, in the same order, and the same answer.

This is an assisted inference experiment. The rewrite uses the two
instructions and the relation tags. It needs no lookup, true key,
answer, model prediction or training update. The [earlier results
at 73,728](paired/substeps/TOTAL-73728.md) and deterministic control
counts below were known when specifying the test. No model result
on renamed operations was available.

## A shortcut earns a perfect score on the original questions

The rule “always run AB” ignores the instructions. When the caller
rewrites BA as AB it solves every original BA question, then misses
every strict group. A high original score could therefore come from
the caller selecting the program. Check the edits too.

|Rule after the BA rewrite|Fresh original|Fresh strict|Validation original|Validation strict|
|---|---|---|---|---|
|Exact solver|576|576|576|576|
|Constant|48|0|48|0|
|Starting key|43|0|41|0|
|First operation only|53|0|52|0|
|Last operation only|38|0|53|0|
|Reverse the requested order|68|11|51|3|
|Always AB|576|0|576|0|

These are deterministic software checks on 48 tables with 12 starts
each. See the [control generator](../../../tools/residual/reader_relabel_controls.py).
Each group includes the original, another key, a change to each
instruction separately, another row order and another first path to
the same intermediate. The rewrite is decided afresh for each view.
For example, changing the first instruction of BA gives AA. When
rewriting BA alone, the AA edit stays AA.

## Frozen comparison

Use all six original 30,451,712-parameter packet readers from the
[matched switch](SUBSTEPS-FIELD-SWITCH.md) at 73,728 total updates.
Test both forks on their original devices for seeds 7612 through
7614. The earlier fork began composition at 24,576, the later at
49,152. Keep the original stacks and both validation and fresh
development panels. The untouched files and their SHA-256 values
are given below.

* [Early](paired/substeps/switch-24576-73728.jsonl)
  `93cc8118755dfb5f7a7695018915ad70c7b4a0f24d68623277500937c02596a9`
* [Late](paired/substeps/switch-49152-73728.jsonl)
  `620c9f3a2f6ad594136cf061e37a4e7d4eead1ad0f7870d1ad13efdb6e80dfa9`

Freeze each verified endpoint. Match its size, digest, seed, fork,
step, optimizer, model, panels and training history before reading.
Use deterministic FP32 and the same 32-request batches, greedy free
symbol then a stop generated from that symbol. Reconcile untouched
answers, stops, five edit pairs, strict counts, AB versus BA controls
and block-four first and block-six second row and trace hits with
the saved [native evaluation](../../../sss_integration/reader_compose_eval.py).
Check unchanged weights, optimizer and random state. Preserve failures,
unavailable cells, launch and readback times, probes and peak memory.
No training, blind data, endpoint selection, checkpoint writes or export
of individual responses.

Make two passes through each bank of 4,608 unique requests per panel.
In the second pass flip 12 and 13 in both instruction positions and
in all 24 relation tags. Keep every other token, row index, batch
position and response vocabulary unchanged. Preserve the correspondence
by original request. Resorting the transformed bank by its new program
would misalign it. Check every actual input, target, traced row and
edit with the [independent reference](../../../tools/residual/reader_relabel.py).
The development tables stay distinct from practice and one another
under both labelings. The two passes cost 1,152 forward batches per
reader across both panels, before integrity checks.

Evaluate the following policies by selecting between measured outputs.

|Policy|When to exchange both instructions and all tags|
|---|---|
|direct|Never|
|global|Every request|
|to_ab|Only when the actual request says BA|
|to_ba|Only when the actual request says AB|

For BA originals, global and to_ab are identical. On some edits
they differ. For AB originals, to_ba supplies the reverse comparison.
Count symbol, stop, exact answer, exact on each edit pair, strict
group, first row, second row, both rows, both rows with an exact
answer and both trace scores separately. Row scores use the existing
[reader probes](../../../sss_integration/reader_signal_probe.py).
Location accuracy alone cannot show how a correct answer was obtained.

## Four ways to ask each original

Compare the input to the following changes, holding the start fixed.

|Change|Expected answer|Where the measurement comes from|
|---|---|---|
|None|Original|Direct response|
|Both instructions and table tags|Original|Global response|
|Only the two instructions|Other program|Direct on the complementary program|
|Only the table tags|Other program|Global on the complementary program|

The complementary programs are AB and BA, and AA and BB. Both
one-sided changes select two different rows from the original but
can reach the same answer. For BA the answer changes on 508 fresh
and 525 validation starts. For AA it changes on 535 and 521. Count
the coincidences separately. On different-answer starts report
how often a wrong direct answer becomes right under global, how
often both one-sided controls then also give their **own** correct
answer, and how often both renamed route locations are right.
Test the converse losses too. Agreement on a wrong answer earns
no credit.

## What would count as evidence?

For every seed, fork and panel compare direct with each rewrite on
the same starts. Keep exact, strict and both-row gains and losses
separate. For an assisted BA improvement require a positive net
original **and** strict advantage for to_ab over direct on all six
reader-panel comparisons within a fork. Report ties and exceptions.
Require strict performance above every fixed shortcut in that panel.
Report AA, AB and BB effects alongside, including changes on edits
that turn a familiar question into BA. The stronger practical target
remains at least 90% strict per panel in each seed. This single
endpoint cannot establish retention.

Separately report whether global gains on BA accompany losses on AB.
If only a particular spelling works, the interface matters even
when every correct intermediate is held fixed. A successful rewrite
demonstrates what an external caller can recover. It gives no evidence
that the reader chose the rewrite or learned a general composition rule.
A failure could also reflect sensitivity to the changed table tags.
Keep [the original scores](paired/substeps/TOTAL-73728.md) unchanged.

Run the [offline tests](../../../sss_tests/test_reader_relabel.py) and
software controls from the repository root. The final command emits
224 aggregate reference cells for all programs, policies and panels.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_relabel
python3 -BS -m tools.residual.reader_relabel_controls
python3 -BS -m tools.residual.reader_relabel_controls --all
~~~
