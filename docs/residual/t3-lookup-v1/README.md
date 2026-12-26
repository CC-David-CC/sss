# How much credit reaches the first of three passes?

[Evidence index](../DNPA-EVIDENCE.md) · [Level 0 and training curves](curves.jsonl) · [Free lookup results](summary.json) · [Public audit](../../../tools/residual/audit_t3_lookup.py)

**Full backpropagation improved whole-answer accuracy in all three pairs.**
Through round 16, the models learning through only the last pass had much
worse practice loss as well. This is evidence of underfitting in this
setting. It gives no limit on later learning or on alternative credit rules.

## Scratch training and Level 0

These six 30,482,944-parameter models started from random weights. They
are separate from the [round-3072 study](../dense3072/README.md) and
the [three-round P4 screen](../P4.md). Each uses three passes through eight
shared blocks, adding the original embedding at each pass. K is the length
of the differentiated suffix. K1 still trains the tied embedding and shared
layers through the last pass.

The [Level 0](../../ASCII-LEVELS.md) checker verified the ordered 675-case
validation panel and 14,121 supervised positions. All 21 skills use causal
argmax with correct prefixes, including every supervised call and stop.
Each row below gives seeds 5211, 5212 and 5213 in order. Fresh uses eight
new questions per skill per round. Familiar replays eight practice examples
per skill selected from round one. Never pool the three panels.

| Round | K | Level 0 /675 | Fresh /168 | Familiar /168 |
|---:|---:|---|---|---|
| 1 | 1 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| 1 | 3 | 23, 22, 21 | 5, 5, 5 | 6, 8, 7 |
| 4 | 1 | 0, 6, 0 | 0, 1, 0 | 0, 1, 0 |
| 4 | 3 | 31, 19, 38 | 7, 7, 11 | 11, 6, 10 |
| 8 | 1 | 0, 1, 0 | 0, 0, 0 | 0, 0, 0 |
| 8 | 3 | 51, 38, 56 | 14, 9, 11 | 11, 12, 14 |
| 16 | 1 | 0, 3, 1 | 0, 0, 1 | 1, 1, 0 |
| 16 | 3 | 59, 74, 72 | 21, 12, 17 | 16, 21, 19 |

At 16 the paired Level 0 differences were +59, +71 and +71. Fresh
differences were +21, +12 and +16. The fresh panel changes, so fresh
retention per second is unmeasured. On Level 0, between 15 and 16,
K3 retained 22, 26, 30, gained 37, 48, 42 and lost 28, 31, 29.
K1 retained zero in each seed, gained 0, 3, 1 and lost 0, 5, 3.
The curves include per-skill turnover each round. Of 205 final K3
passes, 47 came from equality. Neither arm passed any Level 0 lookup,
tool-box or tool-pair question at 16. No model qualified.

## Cost and comparability

The final training losses were 2.231, 1.230, 1.518 for K1 and 0.752,
0.734, 0.736 for K3. All arms used 1,024 updates and 5,469,389 nonpadding
input tokens per seed. Peak allocated training memory was 1,642 versus
3,905 MiB and peak evaluation memory was 551 versus 554 MiB. Median
training throughput over 48 rounds per arm was 4,579 versus 2,591 tokens/s.
The separate 32-token greedy timing probe after two warmups measured
25.46 versus 26.31 tokens/s. It recomputes the prefix.

| K | Cumulative training seconds | Launch through last save, seconds |
|---:|---|---|
| 1 | 1193, 1194, 1198 | 1692, 1717, 1696 |
| 3 | 2104, 2112, 2120 | 2777, 2617, 2728 |

Elapsed values include evaluation, startup, checkpoint waits and the
first seed's K3 split restart. They exclude subsequent archive and probe
work. Shared storage caused overlapping saves of 33–42 seconds. Pressure
guards delayed the second arms by 38, 36 and 29 seconds between runs.
K3 ran first for odd seeds and K1 first for the even seed. These are
matched update comparisons. A speed ranking at equal learning quality
would need more observations.

As a post hoc wall-time check, take the last K3 save within each paired
K1 launch-to-finish duration. Rounds 9, 10, 9 at 1,625, 1,635 and
1,556 seconds scored 39, 46 and 42 on the same Level 0 cases. The
changing fresh panels preclude an item-matched comparison at those times.

## Free lookup branch

The separate Level 1 branch `t3-lookup-v1` tests six-key lookup by
generation at each of one, two and three inference passes. Each table
has six distinct initial characters and six-character values. Sample
twelve distinct keys. Use the first six for the table and the others for
a bijective rename. Balance target position. For each table, change the
queried key or swap the necessary value to force the same new answer.
Separately rotate rows, rename keys or swap two irrelevant values to
preserve the answer. Keep the six variants together. Render both with
no tools and with an unused tool declaration. These differ in prefix
length, so a difference cannot isolate the effect of declaring a tool.

The [generator](../../../sss/suites/ascii_school/t3_lookup.py) uses the
native verifier. An [independent parser](../../../sss_tests/test_t3_lookup.py)
checks the validation oracle. Greedily generate seven tokens and ignore
any suffix after END_TURN. Require six correct characters and the stop.
A group needs all six variants correct. Score the original minus changed
sequence log probability under each input, with correct target prefixes
including the stop. Directional success requires positive before and
negative after. Both-correct and flip counts are separate.

The six-table validation pilot used seed 5211, K3. Check that identities,
shapes and scores are valid, then keep the fixed schedule regardless of
accuracy. No tuning. It yielded zero complete answers on the originals
at each depth. CPU and GPU validation agreed on all discrete aggregates.
The largest mean margin difference was below 0.000002. The held-out
panel has **18 fresh tables per model and condition**, shared across seeds,
passes and arms. The primary contrast was K3 minus K1 at three passes,
with a five-point practical threshold and 2,000 aligned bootstrap resamples
of tables conditional on three seeds.

**The diagnostic hit the floor.** Neither arm generated a single correct
whole answer on any of the 108 inputs per condition, at any pass or seed.
At three passes each arm scored 0/54 groups per condition. Differences
were zero in every seed. The bootstrap interval [0, 0] reflects resampling
only observed failures. It gives no equivalence evidence. No correct
invariance or both-correct contrasts were observed.

| K at three passes | Tool declaration | Key flips | Needed fact flips | Reorder flips | Rename flips | Irrelevant flips | Directional key / fact |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | Absent | 39 | 46 | 50 | 48 | 38 | 4 / 3 |
| 3 | Absent | 11 | 22 | 37 | 25 | 24 | 0 / 1 |
| 1 | Present | 39 | 49 | 51 | 47 | 48 | 2 / 5 |
| 3 | Present | 2 | 11 | 20 | 6 | 19 | 0 / 2 |

Each count is out of 54. Output sensitivity to irrelevant changes was
common. Across the 54 original inputs with a declaration, K3 emitted
a call first twice at one pass, once at two and never at three. No tools
were executed. The two conditions and three depths together took
76.0–76.2 seconds per model after loading. The supplement measures
response behavior and cannot locate the internal cause of failure.

## Reproduction

Use the [P4 environment and optimizer](../P4.md#reproduction) and
[training source at 76d2ee5](https://github.com/CC-David-CC/sss/tree/76d2ee52b295321d2ae8e180180bf443be737152).
Use the original bank, one allocated card per seed, FP32, uniform skill
allocation, 2,048 examples per round, 32 per update, 2,048-token
microbatches, 64 warmup steps to 0.00055, then constant. Use independent
output directories. For 5211 K3 stop after round one, verify the checkpoint,
then resume with the same settings through 16. Use a new output root
outside the bank and a Unix deadline within the allocation.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 CUDA_DEVICE_ORDER=PCI_BUS_ID
mkdir -p "$OUT/$seed"
CUDA_VISIBLE_DEVICES="$CARD" python -Bu -m sss_integration.ascii_depth_screen \
  "$BANK" "$OUT/$seed/t3k$k" --seed "$seed" --until 16 \
  --forward 3 --backward "$k" --reserved-until "$UNIX_DEADLINE"
(cd "$OUT/$seed/t3k$k" && sha256sum -c slot0.sha256 slot1.sha256)
```

Use [probe revision cc83299](https://github.com/CC-David-CC/sss/tree/cc83299)
for the [adapter](../../../sss_integration/ascii_t3_lookup.py) and
[reducer](../../../tools/residual/t3_receipt.py). Independently copy each
final slot0.pt and slot0.sha256 into an unused directory COPY per model,
verify checksums and remove write permissions. Keep private outputs
separate from the two public aggregate files. Run validation once for
5211 K3 on CPU. The additional GPU validation check uses a separate
output. Run held-out probes for all six copies, K1 then K3 per seed.

```sh
CUDA_VISIBLE_DEVICES="" python -B -m sss_integration.ascii_t3_lookup \
  "$COPY/slot0.pt" "$OUT/validation-t3.json" --seed 5211 --k 3 --split validation --device cpu
CUDA_VISIBLE_DEVICES="$CARD" python -B -m sss_integration.ascii_t3_lookup \
  "$COPY/slot0.pt" "$OUT/t3-$seed-$k.json" --seed "$seed" --k "$k" --split heldout --device cuda
CUDA_VISIBLE_DEVICES="" python -B -m tools.residual.t3_receipt "$OUT" "$BANK" "$OUT/report"
python -BS -m tools.residual.audit_t3_lookup
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_t3_lookup sss_tests.test_t3_evidence
python -B -m unittest sss_integration.test_ascii_t3_lookup
```

The reducer joins endpoint and checkpoint identities, checks all matched
selections and panel identities, and reconciles validation and familiar
turnover before removing individual outcomes. The public audit regenerates
synthetic panels and checks paired totals. Independent bootstrap replay
requires the private intersections.
