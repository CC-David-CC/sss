# Equal access at different times

**Early exposure helped the exact and straight-through gates learn sooner
on this panel.** At the same opening count, early access retained 218/576
strict groups with either credit, compared with 1 for late access and 54
for alternating access. The reader-conditioned prediction retained 53
early and 53 alternating. Every one of those three credit rules reached
576 by step 48 on all three forced schedules. The largest early differences
were concentrated in seed 6201. This specialist result leaves open whether
selective access helps a general model.

[Design](../../../sss/suites/ascii_school/dnpa_quota.py) ·
[Generator and oracle](../../../sss/suites/ascii_school/dnpa_share.py) ·
[Policy](../../../sss_integration/dnpa_share.py) ·
[Runner](../../../sss_integration/dnpa_share_train.py) ·
[Tests](../../../sss_integration/test_dnpa_quota.py) ·
[Summary](summary.json) · [Curves](curves.jsonl)

## Protocol

Revision `9d5a6e0`, dnpa.v13 after [v12](../dnpa-v12/README.md).
Use fresh families starting at 144000, excluding earlier waves through
v12 and keeping the repeated last edge exclusion for evaluation. Keep
the [v11 task, inputs, oracle, edits and optimizer](../dnpa-v11/README.md)
and v12 discounted practice predictions, open/closed diagnostics, fixed
parents and seeds 6201–6203. No inherited gate or selector weights.
The parent performs the address lookup and token decoding. The specialist
learns how to select the low digit. Level 0 and session lessons are
unsupported for this interface.

Each of 96 batches contains two examples per (operation one, operation
two, tag) triple from 1,536 shuffled practice rows. Check retrieved
context counts before each update. Each reader scores four contexts
(operation, tag) and chooses two by maximum score sum. Break ties in
lexicographic pair order. Decisions on a test item need no other item.
Use softmax over the six pair scores for training marginals. Exact uses
the open minus closed practice cost with current soft selector fixed.
The derivative through expected inclusion matches enumerating the six
subsets. STE substitutes the local gate derivative. Reader predicts that
difference from settled practice in the same role and context, shift
inverts the operation and mean pools everything. Discount by 0.8 per
update. A constant per reader, including the 0.01 charge, cancels under
the fixed quota. Free mean exactly reproduces the static tied scores.

Free uses the learned allocation throughout. Early opens everything for
eight updates then closes everything for eight. Late reverses these
windows. Alternating starts open and changes every update through 16.
All three continue learning gates during forced exposure, then use free
access. Each schedule opens **256 of 512** practice decisions through
step 16 and **1,536 of 3,072** through 96 per seed. This matches total
access, while the selected examples differ. Oracle and shuffled access
match the quota. Always and zero open every gate and never opens none.
All arms compute dense diagnostics and both counterfactual costs. Training
is synchronous. Always and zero match exactly in training.

Calibration uses validation only with seed 6199 and parent 6201. Select
the first of 16, 24, 32, 48, 64 where oracle reaches 48 strict groups
and beats never by 20 or more. At 16 the scores were 192 and zero.
Fallback 48 unused. Freeze 0/16/96 before held-out scoring. Count groups
wrong at 0, right at both 16 and 96. Losses pass at 16 and fail at 96.
Each strict group requires both answers for all ten variants and all four
need patterns. Each seed sees the same 192 validation and 192 held-out
families. Practice replay adds no fresh samples.

## Fresh strict groups and costs

All started at zero. Timings sum three seeds, including training,
diagnostics, validation, save and eight held-out probes. Last loss is
mean practice token cross entropy for updates 65–96.

| Access | Credit | 16 | 24 | 32 | 48 | 96 | Lost | Retained by seed | Last loss | Seconds | Kept/s |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| Always | fixed |386|576|576|576|576|0|192,97,97|.0006|3.694|104.5|
| Always | zero |386|576|576|576|576|0|192,97,97|.0006|3.733|103.4|
| Never | fixed |0|0|0|0|0|0|0,0,0|.2190|3.709|0|
| Oracle | fixed |481|576|576|576|576|0|192,192,97|.0004|3.723|129.2|
| Shuffle | fixed |56|80|144|144|144|0|48,8,0|.1274|3.718|15.1|
| Static | fixed |61|113|117|156|157|23|9,0,29|.1144|3.723|10.2|
| Free | exact |82|93|117|133|157|0|53,0,29|.1143|3.764|21.8|
| Free | STE |61|113|138|133|296|0|32,0,29|.0975|3.709|16.4|
| Free | reader |82|93|117|133|157|0|53,0,29|.1144|3.699|22.2|
| Free | shift |79|58|32|29|53|26|53,0,0|.1818|3.734|14.2|
| Free | mean |61|113|117|156|157|23|9,0,29|.1144|3.779|10.1|
| Early | exact |218|341|576|576|576|0|192,0,26|.0004|3.729|58.5|
| Early | STE |218|270|434|576|576|0|192,0,26|.0004|3.802|57.3|
| Early | reader |53|321|576|576|576|0|53,0,0|.0004|3.732|14.2|
| Early | shift |26|0|0|0|0|26|0,0,0|.2221|3.738|0|
| Early | mean |32|85|117|113|137|23|9,0,0|.1165|3.733|2.4|
| Late | exact |1|93|345|576|576|0|1,0,0|.0007|3.679|0.3|
| Late | STE |1|93|345|576|576|0|1,0,0|.0006|3.692|0.3|
| Late | reader |1|93|117|576|576|0|1,0,0|.0008|3.788|0.3|
| Late | shift |26|50|26|0|0|26|0,0,0|.2282|3.683|0|
| Late | mean |1|93|117|113|157|0|1,0,0|.1166|3.669|0.3|
| Alternating | exact |54|341|576|576|576|0|53,0,1|.0004|3.701|14.6|
| Alternating | STE |54|341|576|576|576|0|53,0,1|.0004|3.705|14.6|
| Alternating | reader |53|111|481|576|576|0|53,0,0|.0005|3.698|14.3|
| Alternating | shift |80|0|0|0|0|80|0,0,0|.2225|3.807|0|
| Alternating | mean |54|93|117|113|157|0|53,0,1|.1157|3.694|14.6|

## Paired differences and interventions

The prespecified practical difference was five percentage points.
Early minus late retention was +37.7 points [36.1, 39.2] for both exact
and STE and +9.0 [6.9, 11.1] for reader. Early minus alternating was
+28.5 [25.5, 31.4] for both exact and STE, and zero [−2.4, 2.3] for
reader. Relative to free practice the respective differences were +23.6
[20.1, 27.3], +27.3 [23.8, 30.7] and −5.0 [−7.8, −2.1]. Early reader
beat early shift by 9.2 [7.1, 11.5] and early mean by 7.6 [5.7, 9.7].
Both gains came entirely from seed 6201. Intervals resample 192 paired
graph indices 2,000 times, conditional on the same three seeds. They do
not capture seed uncertainty.

At 16, flip the sibling request bit on the same graph, counting each
direction and each need pattern. Out of 2,304 relevant pairs, early
exact and STE got 1,344 both correct, early reader 768 and their late
counterparts 192 each. Out of 2,304 invariant pairs, early exact got
2,112 with zero spurious flips. Early STE and reader got 2,016 with
96 flips each. All three late arms got 2,304. At 96, early, alternating
and late exact, STE and reader opened every necessary gate and zero
unnecessary ones. Each got 2,304/2,304 in each condition. Their shifted
controls opened only unnecessary gates and got zero relevant pairs right.
See the curves for each need pattern, margin, route and state response.

An oracle access intervention at the same weights recovered 144, 168
and 432 original answer pairs at step 16 for early exact, STE and reader,
respectively, without losing any. For free exact and reader at 96 it
recovered none and lost 216 for each. This rules out a simple inference
fix for those particular policies. Timing and the selected examples
both changed. Final success saturated on several schedules. Always
sharing retained more than any learned arm at higher logical access.
This is no evidence of a sparse execution speedup or a comparison
between packet and ordinary token architectures.

## Reproduction and checks

A guard interrupted the first practice attempt. Preserve it separately.
Restart all arms from initialization with the same locked pilot.
All 25 completed records matched their reruns on settings, practice
events and validation. Only the complete retry supplied measurements.
The early reader restart at eight reproduced step 16. All 78 replays
matched practice events, validation, student, optimizer and RNG.
Peak allocated memory was 205,996,032 bytes. Timings exclude startup,
generation, warmup, parent training, practice reconstruction and archival.
The complete train and replay commands took about 96 and 126 seconds.
Use [v11 environment and parent settings](../dnpa-v11/README.md#reproduction)
and a fresh ROOT. Exact intersections require rerunning the
[reducer](../../../sss/suites/ascii_school/dnpa_share_report.py) with
private masks. The [audit](../../../tools/residual/audit_dnpa_v13.py)
checks digests, budgets, bounds, paired differences and interventions.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_quota sss_integration.test_dnpa_exposure sss_integration.test_dnpa_share
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_share_train "$phase" "$V2" "$V3" "$ROOT/study" --quota --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_share_report "$ROOT/study" "$ROOT/summary" --quota
python -BS -m tools.residual.audit_dnpa_v13
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v11_evidence sss_tests.test_dnpa_v12_evidence sss_tests.test_dnpa_v13_evidence
```
