# Does changing the second instruction disrupt the first lookup?

**Yes, in some readers. Others preserve the correct first lookup
but still fail the answer contrast.** On seed 7613 with trace
teaching, the sequence reader's first trace choice was correct
on BB and wrong on BA for at least 469 of 576 matched requests.
The packet reader had between one and ten such losses. With both
trace and native teaching on that seed, the sequence reader kept
the correct first trace location for at least 575 pairs but
answered both requests correctly on only three. Thus at least
572 pairs had two correct first trace choices and failed the
answer contrast. We cannot tell whether those readers used the
trace prediction internally.

This is an exploratory reduction of the [24 frozen histories at
12,288](BA12288-8.md). We chose it after seeing fluctuations at
later development readings. No weights, examples, timing,
training targets or gates changed. The observed pattern varies
by seed and objective. It cannot support an architecture ranking.

## Holding the first operation fixed

For each key on each table the [generator](../../../../sss/suites/ascii_school/reader_address.py)
pairs BB with BA. The [oracle](../../../../sss/suites/ascii_school/reader_compose.py)
applies B first in both cases. Only the second instruction differs.
The inputs encoding the starting key and table, row order and first
operation match exactly. The correct first row must stay fixed.
The correct second row and final answer must change. The
[alignment check](../../../../tools/residual/reader_ba_first.py)
verified these properties in both edit directions on 768
practice-table pairs and 576 validation pairs. Withheld BA
requests never enter training.

For N pairs let F count correct first locations pooled over
AA, AB and BB, and let B count correct first locations on BA.
The first two familiar programs can contribute at most 2N hits.
Therefore BB contributes between L = max(0, F − 2N) and
U = min(N, F). Even if every BA success overlapped a BB success,
at least max(0, L − B) pairs were correct only on BB. At most
min(U, N − B) were. Both first locations were correct on between
max(0, L + B − N) and min(U, B) pairs.

For example, the 7613 sequence Trace reader had 1,660 familiar
first trace hits. BB must supply at least 508. Only 39 BA hits
were observed, giving at least 469 BB-only hits. The
[tests](../../../../sss_tests/test_reader_ba_first.py) exhaust
all paired hit patterns through four pairs and every possible
AA plus AB total. The bounds are sharp given just these two
marginals. They are logical limits, not uncertainty intervals.
When both locations miss, whether the chosen row changed is
unknown.

## Validation results

Native and Trace measure the top attention row and auxiliary
prediction at block four. Each BA column gives direct first-row
hits. Each BB-only column bounds first-row hits lost when moving
from BB to BA. A zero lower bound leaves losses possible unless
the upper bound is also zero. Answers gives the **measured**
number both correct / changed response for the final block-eight
answer and generated stop. All columns use the same 576 pairs.

|Seed|Reader|Teaching|Native BA|Native BB only|Trace BA|Trace BB only|Answers|
|---:|---|---|---:|---:|---:|---:|---:|
|7612|Packet|Answer|20|0–27|23|0–67|1/44|
|7612|Sequence|Answer|23|0–75|26|0–65|0/0|
|7613|Packet|Answer|17|0–55|27|0–86|4/201|
|7613|Sequence|Answer|23|0–77|23|0–85|0/0|
|7614|Packet|Answer|44|0–67|21|0–89|1/220|
|7614|Sequence|Answer|41|0–63|26|0–76|1/64|
|7612|Packet|Both|470|106|208|365–368|0/0|
|7612|Sequence|Both|1|569–575|1|570–575|0/2|
|7613|Packet|Both|432|141–144|549|20–27|0/77|
|7613|Sequence|Both|575|1|576|0|3/80|
|7614|Packet|Both|295|278–281|263|304–313|4/249|
|7614|Sequence|Both|0|567–576|0|574–576|0/84|
|7612|Packet|Shift|301|0–248|546|30|8/419|
|7612|Sequence|Shift|31|0–545|25|35–551|0/2|
|7613|Packet|Shift|3|0–37|521|55|0/0|
|7613|Sequence|Shift|11|0–23|0|0–140|0/4|
|7614|Packet|Shift|24|0–45|545|27–31|1/306|
|7614|Sequence|Shift|29|0–47|205|284–371|0/116|
|7612|Packet|Trace|0|0–436|574|0–2|1/213|
|7612|Sequence|Trace|1|0–575|0|541–576|0/173|
|7613|Packet|Trace|1|0–86|566|1–10|2/359|
|7613|Sequence|Trace|31|0–66|39|469–537|0/81|
|7614|Packet|Trace|76|0–156|542|34|4/315|
|7614|Sequence|Trace|50|0–98|175|0–401|0/34|

The 7612 Both packet reader lost exactly 106 correct native first
rows. Its answer never flipped on these pairs. The 7614 Both
sequence reader lost at least 567 native hits, flipped 84 times
and solved no answer pair. Sensitivity in an internal prediction
need not produce useful sensitivity in the answer. A changed
second instruction is relevant to the task even though it must
leave the first oracle row invariant. Testing whether a supplied
key can repair a later read requires the separate [frozen
intervention](../BA-BRIDGE.md).

## Replay

Rebuild the ordered aggregate using the [12,288 instructions](BA12288-8.md#cost-and-audit).
Use `--all` for all four blocks on both splits and all steps.
The command prints answer counts at the displayed block. Take
locations from block four and answers from block eight to recover
the table. Omit the file for the original 2,304 benchmark, or
append complete earlier blocks in chronological order before
the latest paired block.

```sh
python -BS -m tools.residual.reader_ba_first "$OUT/ba12288-24.jsonl" --all
python -BS -m unittest sss_tests.test_reader_ba_first sss_tests.test_reader_ba_views sss_tests.test_reader_ba_diagnostic
```
