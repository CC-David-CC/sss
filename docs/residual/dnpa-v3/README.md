# Learning to route after learning to copy

[Evidence index](../DNPA-EVIDENCE.md) · [Summary](summary.json) · [All checkpoints](curves.jsonl) · [Audit](../../../tools/residual/audit_dnpa_v3.py)

**Practice supervision made the biggest difference when only the router
could learn.** With the value encoder and decoder frozen, correct forced
reads gave 384/384 answers for every seed. Without route supervision the
same students generated only 57, 64 and 57 correct answers on free paths.
With supervision they generated 384 each. Shuffling the trained paths across
tables cut this to 39 each. At four and five hops the corresponding shuffled
count was 45. This is evidence that the selected rows matter for answers.

![Three-seed group learning curves by training depth and unseen depth](learning.svg)

Counts below follow seeds 6201, 6202, 6203. Each depth panel has 384
original questions on 192 graphs. A retained group failed at initialization
and passed **all eight variants** at both 192 and 384 updates. Short and
long mean one to three and four to five hops respectively. A single value
means all three seeds agreed.

| Trainable parts | Short answers at 384 | Long answers at 384 | Short retained groups | Long retained groups |
|---|---:|---:|---:|---:|
| Router | 384 | 384 | 192 | 191, 192, 192 |
| Router + decoder | 384 | 384 | 192 | 192 |
| Router + producer | 384 | 384 | 192 | 191, 192, 191 |
| Joint | 384 | 384 | 192 | 192 |
| Router without route labels | 57, 64, 57 | 42, 42, 34 | 0 | 0 |
| Joint without route labels | 380, 382, 384 | 377, 370, 384 | 187, 178, 185 | 179, 146, 183 |
| Raw ASCII Transformer | 13, 5, 11 | 0, 0, 1 | 0 | 0 |

The joint supervision effect on retained groups was +4.51 percentage points
on short paths (95% graph interval +2.95 to +6.25), below the prespecified
five-point practical threshold. On longer paths it was +11.81 points
(+9.38 to +14.24). Differences were +13, +46 and +9 groups, so seed
dependence is substantial. Intervals resample 192 graph indices 2,000 times
in common across arms and seeds, conditional on these three initializations.
Repeated success at two observations does not exclude interim forgetting.

At step 384 the four supervised treatments selected every original path
correctly, including every active hop given a correct prefix. The long-panel
router-only seed 6201 failed one ID change. Training the producer with the
decoder frozen left two failures across seeds, one change of key and one
necessary edge. Joint training with supervision passed every relevant edit
with a correct flip and every nuisance edit without a spurious flip.
Long-path joint training without hints gave 553, 562 and 562 both-correct
pairs for key, relation and necessary changes out of 576 seed-graph pairs
each, despite 575, 575 and 570 flips. See the curves for true-answer margins,
pass counts, route and read changes, swapped reads and input ablations.

Router-only supervised training retained 337, 356 and 352 fresh short answers
at 207, 247 and 246 per measured second. Joint retained the same counts at
200, 211 and 200. Measured time adds both panels' probe time to training
including validation and endpoint save. It excludes graph preparation, parent
training and loading, warm-up and post hoc reconstruction. Training took
0.94–1.28 s per packet arm and 8.64–23.50 s for the token control, which
includes cold startup and six saves. These are short diagnostic windows.
The token control matches practice labels and order only. It starts from
scratch, parses the text itself and has different compute and checkpoint
costs. There is no claim of deployment speed, general reasoning, transfer
to the 21 skills or an accuracy ceiling.

## Reproduce the study

Use code revision `d7c2994` and the [v2 protocol](../dnpa-v2/PROTOCOL.md)
with Python 3.12 and PyTorch 2.14.0+cu132. Set V2 to the directory containing
the three v2 zero treatment directories. The [trainer](../../../sss_integration/dnpa_route_train.py)
checks their step-384 identities. Each provides a frozen-at-initialization
random value encoder, trained copy decoder and unused initial router.
Start fresh optimizers. The [packet model](../../../sss_integration/dnpa_student.py)
takes structured triples and a known path length. Its hard straight-through
selector runs freely during practice. Each active hop contributes to mean
route cross-entropy with weight one through step 96, declining linearly
to zero at 192. The ce0 arms always use zero. The five-token next-token loss
continues throughout. Route labels enter the auxiliary loss only on practice.
AdamW rates are 0.005 for addresses and 0.0002 for other active parameters,
weight decay 0.01 and global norm cap one. The trainable counts in table order
are 20,672, 2,686,592, 399,232 and 3,065,152 before the two ce0 repeats.

The [generator](../../../sss/suites/ascii_school/dnpa_routes.py) starts at
index 24,000 and uses 25,536 for the four/five-hop stream. Generate 1,536
practice and 192 validation graphs plus both independent evaluation panels.
Exclude graph families from v1 and v2 including edited topologies. Retain
the [v2 repeated-edge rule](../dnpa-v2/PROTOCOL.md). Check answers with
the [independent parser](../../../sss/suites/ascii_school/dnpa_lookup.py).
Use the [seven interventions](../../../sss/suites/ascii_school/dnpa_pairs.py)
and scoring conventions in the index, including inverse ID mapping and
equivalent paths. Both queries share the prefix. Full-path accuracy requires
all active addresses to match. The teacher-prefix probe supplies the true
previous node at each hop. Forced reads supply the complete path. The
shuffled control rolls the read weights six tables.

Use 384 updates of 32 paired tables over eight permutations, 122,880 target
tokens per treatment, checking steps 0, 48, 96, 192, 288 and 384. The
[3,192,192-parameter Transformer](../../../sss_integration/dnpa_tokens.py)
uses four causal layers, width 256, four heads, feedforward width 960,
384 positions, math attention, four microbatches of 16, AdamW at 0.001
with decay 0.01 and norm cap one. It receives the whole ASCII prompt.
Free generation receives no label tokens.

Use a fresh ROOT and set RESERVE to the free-space floor in bytes. Run the
[packet replay](../../../sss_integration/dnpa_route_probe.py) and
[token replay](../../../sss_integration/dnpa_token_probe.py) separately from
practice. All 18 practice reconstructions matched the logged model identities,
validation and loss at every checkpoint and final trainable weights, optimizer
and RNG state. All 18 token snapshots matched their receipts. Keep masks,
models and per-run output private. Only the [reducer](../../../sss/suites/ascii_school/dnpa_route_report.py)
outputs aggregates.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_routes
mkdir "$ROOT"
python -Bu -m sss_integration.dnpa_route_train "$V2" "$ROOT/experiment" --seed 6201 6202 6203 --device cuda --reserve "$RESERVE"
python -Bu -m sss_integration.dnpa_route_probe "$V2" "$ROOT/experiment" --seed 6201 6202 6203 --device cuda
python -Bu -m sss_integration.dnpa_tokens "$ROOT/experiment" --seed 6201 6202 6203 --device cuda --reserve "$RESERVE"
python -Bu -m sss_integration.dnpa_token_probe "$ROOT/experiment" --seed 6201 6202 6203 --device cuda
python -BS -m sss.suites.ascii_school.dnpa_route_report "$ROOT/experiment" "$ROOT/summary"
```

From the report revision, the following commands regenerate the graphs and
practice orders, check parent identities against v2, verify endpoint counts,
retention bounds and paired differences, and compare the plot. Exact
intersections and bootstrap draws require private per-graph outcomes.

```sh
python -BS -m tools.residual.audit_dnpa_v3
python -BS -m unittest sss_tests.test_dnpa_v3_evidence
```
