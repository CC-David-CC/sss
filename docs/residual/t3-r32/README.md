# Does a third pass of credit still help at 2,048 updates?

[Round 16](../t3-k2/README.md) · [Original model and protocol](../t3-lookup-v1/README.md) · [Endpoint pinning](../t3-k2/ENDPOINTS.md) · [Session lessons](../../session-lessons/README.md) · [Aggregate evidence](r32.json) · [Reconciliation](../../../tools/residual/t3_round32.py) · [Tests](../../../sss_tests/test_t3_round32_evidence.py)

## Design

All six models execute three forward passes. K2 differentiates the last two and K3 all three. Start each continuation from its own verified round-16 state, including optimizer and random generator. Keep the same seed on the same device. Run K2 first for 5211 and 5213, K3 first for 5212. Each continuation adds 16 rounds of 64 AdamW updates and 2,048 examples per round. The predeclared screen requires K2 to stay within five percentage points of K3 on both Level 0 and fresh cases in every seed. These 30,482,944-parameter runs are independent of the round-3072 study and the structured selection models.

![Three-pass learning trajectories](trajectories.svg)

Level 0 uses the same 675 validation questions each round. Familiar uses eight examples per skill from round-one practice. Fresh uses eight per skill sampled anew each round. Each comparison matches the selections, nonpadding token totals and panel identities across arms. Only the fixed panels support item-level retention. The curves use cumulative training seconds, excluding evaluation, checkpoint writes, staging and archival. The averages in the right column pair the same rounds, which occur at different times.

## Matched endpoints

| Seed | K | Level 0 at 16 / 24 / 32 | Fresh at 16 / 24 / 32 | Familiar at 16 / 24 / 32 | Practice / validation loss at 32 |
|---|---:|---|---|---|---|
| 5211 | 2 | 2 / 0 / 7 | 2 / 0 / 2 | 0 / 1 / 1 | 1.211 / 1.188 |
| 5211 | 3 | 59 / 84 / 142 | 21 / 20 / 39 | 16 / 23 / 37 | .421 / .418 |
| 5212 | 2 | 18 / 29 / 25 | 3 / 6 / 4 | 1 / 6 / 6 | .968 / .971 |
| 5212 | 3 | 74 / 103 / 194 | 12 / 26 / 48 | 21 / 30 / 47 | .370 / .366 |
| 5213 | 2 | 10 / 15 / 19 | 2 / 4 / 5 | 1 / 6 / 4 | 1.022 / 1.003 |
| 5213 | 3 | 72 / 97 / 171 | 17 / 28 / 43 | 19 / 27 / 37 | .434 / .447 |

K2 minus K3 was −135, −169 and −152 cases on Level 0 and −37, −44 and −38 on fresh. Both deficits exceeded five points in all three seeds. A practice loss gap of this size makes insufficient fit at this budget plausible. Three paired seeds cannot establish a limit on later learning.

## Which answers lasted?

New at 24 means wrong at 16 and correct at 24. Kept and lost refer to those same cases at 32. Late means wrong at both earlier readings and correct at 32. Gone counts all 16 successes absent at 32. These snapshots cannot establish uninterrupted success between readings.

| Seed | K | New kept | New lost | All three | Recovered after 24 | Late | Gone | 31 to 32 retained / gained / lost |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 5211 | 2 |0|0|0|2|5|0|0 / 7 / 1|
| 5211 | 3 |21|37|17|15|89|27|78 / 64 / 63|
| 5212 | 2 |4|14|7|1|13|10|18 / 7 / 12|
| 5212 | 3 |40|29|17|22|115|35|137 / 57 / 40|
| 5213 | 2 |1|12|2|4|12|4|10 / 9 / 12|
| 5213 | 3 |34|23|19|14|104|39|116 / 55 / 49|

Each arm added 5,469,402 nonpadding tokens for 10,938,791 total. In seed order, training took another 1,646.3, 1,650.6 and 1,653.5 seconds for K2 and 2,100.3, 2,113.2 and 2,106.8 seconds for K3. Launch through the final save took 2,145, 2,164 and 2,151 seconds for K2 versus 2,601, 2,614 and 2,608 for K3. Exclude archival and later probes. New Level 0 successes still present at 32 per 1,000 elapsed continuation seconds were 0, 1.8 and 0.5 for K2 and 8.1, 15.3 and 13.0 for K3. The K3 models entered this block with higher scores. These are matched-update path comparisons, with different starting weights at round 16. Storage contention varied.

## Skill differences

At 32 the K3 models passed at least one Level 0 case in 15, 17 and 16 of 21 skills. K2 reached 5, 5 and 6. K3 repeat reached 28, 31 and 29. Brackets ranged from 7 to 32. Tool-box rose from zero in all three K3 models at round 16 to 22, 27 and 11 on Level 0 and 7, 8 and 2 of eight on fresh. Tool-pair reached three on Level 0 and three of eight fresh only in 5212 K3. All K2 tool scores remained zero at 32. Lookup stayed at zero on Level 0, fresh and familiar in all six runs. The gains in other skills did not establish reliable use of lookup evidence.

## What if training time is the constraint?

As a descriptive check after the fixed-step analysis, take the latest complete K3 round within each seed's cumulative K2 training time through round 32. There is no interpolation. The clocks exclude evaluation and saves.

| Seed | K2 minutes | K2 Level 0 | K3 round | K3 minutes | K3 Level 0 | K3 next round Level 0 |
|---|---:|---:|---:|---:|---:|---:|
|5211|54.9|7|25|54.7|89|92|
|5212|55.0|25|24|52.8|103|138|
|5213|55.1|19|24|52.9|97|103|

K3 led on the same 675 cases even at the earlier checkpoints. At these readings K3 used about 8.2–8.5 million tokens, K2 about 10.9 million. For 5212 the next K3 round missed the cutoff by less than a second. The two readings bracket the budget and both support the same direction. Comparing fresh scores at different rounds would also change the examples.

## Free lookup replay

Replay the [same 18 tables](../t3-lookup-v1/README.md#free-lookup-branch) under each prefix, with and without an unused tool declaration. At all three inference depths, every model scored **0/108 whole answers and 0/18 complete groups** per prefix. Both-correct pairs were zero for each edit. The K2 minus K3 difference in complete groups was zero on every table. A degenerate paired interval at this floor cannot establish equivalence or bound future learning.

At pass three with the plain prefix, changing the necessary value flipped K3's answer on 18, 16 and 16 of 18 tables. Reordering alone flipped all 18 in every seed. The correct preference reversal in full-sequence log probability occurred on 3, 7 and 5 necessary edits, and zero key edits in each seed. With the tool declaration, the corresponding counts were 5, 6 and 3 for necessary edits and 0, 1 and 0 for key edits. Neither preference changes nor output changes suffice to demonstrate useful lookup. Prefix length also changes. This replay adds no independent test cases. It lacks a learned positive for the full task at these checkpoints and cannot diagnose internal collapse.

## Session lessons at round 32

All six immutable copies completed both [development assessments](../../session-lessons/README.md) in CPU FP32. We verified the checkpoint before and after each assessment. Every model scored 0/12 complete plans, including 0/8 extractions and 0/4 abstentions. This grader takes causal argmax with correct prior tokens through stop. The easier recognition test compares only A and B logits. No ties or unavailable items occurred.

| Seed | K | Forced choices /32 | Both verdicts in original order /8 | Both verdicts in both orders /8 |
|---|---:|---:|---:|---:|
|5211|2|16|0|0|
|5211|3|14|4|0|
|5212|2|16|0|0|
|5212|3|15|0|0|
|5213|2|16|0|0|
|5213|3|16|0|0|

All six had 16/32 forced choices and zero matched pairs at round 16. The four original-order successes for 5211 K3 disappeared under the stricter order check. Its overall forced-choice score fell by two. The small reused panel shows no reliable order-invariant use of the verdict. There was no practice on this skill and the results give no estimate of how readily it can be taught.
## Reproduction

Use the [original training settings](../t3-lookup-v1/README.md#reproduction) at `76d2ee5` and the verified [K2 and K3 round-16 states](../t3-k2/README.md). The local execution guard accounted for projected writes on the research volume. Model and optimizer settings were unchanged. Use independently copied complete histories under RUNS, a new private location for the round-32 copies and one device per seed. Check both slot hashes before continuation and at completion. Use 64 updates of 32 examples per round with the original warmup and constant learning rate 0.00055. Level 0 grades every supervised position with correct prefixes. No model qualified for promotion.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 CUDA_DEVICE_ORDER=PCI_BUS_ID
CUDA_VISIBLE_DEVICES="$CARD" python -Bu -m sss_integration.ascii_depth_screen \
  "$BANK" "$RUNS/$seed/t3k$k" --seed "$seed" --until 32 \
  --forward 3 --backward "$k" --reserved-until "$UNIX_DEADLINE"
(cd "$RUNS/$seed/t3k$k" && sha256sum -c slot0.sha256 slot1.sha256)
```

Use the [pin and lookup commands](../t3-k2/ENDPOINTS.md) with COPY set to `$RUNS/copies` and OUT set to RUNS. Verify archival copies first. Run the two CPU assessments once for both treatments. Keep case masks and raw results private. Reproduce the reducer at `e5d2d85`, then the chart and regression at this report revision.

```sh
export CUDA_VISIBLE_DEVICES=""
python -BS -m tools.residual.t3_continuation "$RUNS" "$BANK" --through 32
python -B -m sss_integration.session_lessons_t3 "$RUNS/copies" --round 32 --k 2 3 > "$RUNS/plans-r32.jsonl"
python -B -m sss_integration.session_lessons_t3 "$RUNS/copies" --round 32 --k 2 3 --choice > "$RUNS/choice-r32.jsonl"
python -B -m tools.residual.t3_round32 "$RUNS/r32.json" --source "$RUNS" "$BANK"
python -BS -m tools.residual.t3_trajectory "$RUNS/r32.json" "$RUNS/trajectories.svg"
python -BS -m tools.residual.t3_round32 docs/residual/t3-r32/r32.json
python -BS -m unittest sss_tests.test_t3_round32 sss_tests.test_t3_round32_evidence
```
