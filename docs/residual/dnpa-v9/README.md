# Two overlapping requests on the same packet

Soft training followed by hard reads finished with **359/576** perfect
transfer groups. Straight-through training (STE) finished with **129/576**.
The predeclared retention comparison was inconclusive. Neither retained
a single transfer group across the specified window. This is evidence
about composing digits after retrieval with a frozen model. The three
seeds share graphs and the transfer panel reuses those graphs.

[Generator and oracle](../../../sss/suites/ascii_school/dnpa_compose.py) ·
[Policy and reads](../../../sss_integration/dnpa_compose.py) ·
[Runner](../../../sss_integration/dnpa_compose_train.py) ·
[Tests](../../../sss_integration/test_dnpa_compose.py) ·
[Summary](summary.json) · [Curves](curves.jsonl)

## Protocol and calibration

Revision `0665638`, branch dnpa.v9 after dnpa.v8. Generate 1,536 fresh
practice tables, 192 validation and 192 held-out with the v2 family
exclusions including prior waves through v8, offset 96000. Reject
repeated final edges in evaluation. Keep the frozen v3 STE address lookup,
digit embeddings, producer and next-token decoder. Each destination has two
digits per position, always different. Disjoint blocks of tens and units
separate the eight possible combinations of each entity. Each request has
three bits. XOR each bit with the retrieved binary tag to select a digit.
Generate N, three digits and END_TURN per reader. A 7→64→6 GELU policy
sees both requests and the retrieved tag, with no digit content or answer.
Structure and digit positions are given. Only membership parameters learn.

For row i use first request floor(i/6) modulo 8 and destination tag
floor(i/3) modulo 2. XOR request one with the mask indexed by floor(i/48)
modulo 4 for request two. Masks 0, 1, 3, 7 give 3, 2, 1, 0 shared digits.
On the same held-out tables use masks 2, 4, 5, 6 for transfer. This
withholds request **pairs** from practice while matching each marginal.
Score both original outputs and a strict group requiring both outputs for
all eleven inputs. Change key, relation, needed edge, tag or the low bit
of the first request. Preserve the answer under row order, inverse ID
renaming, irrelevant edge, equivalent full path and joint inversion of
the tag and both requests. The first-request edit must leave reader two
unchanged and can cross the mask split. Only originals isolate unseen
pairs. Overlap strata use the original requests.

On validation seed 6199 with parent 6201 choose the first of steps
2, 4, 8, 16, 24, 32 with at least 48 enumerated groups and 20 more than
fixed. **Calibration failed** with 0, 0, 0, 0, 0, 3 against all zeros.
Lock fallback 16 before the main runs. Retained means wrong at zero and
correct at both 16 and 48. Report a five percentage point exploratory
threshold, with 2,000 paired resamples of the 192 families conditional on
seeds 6201–6203. No promotion. Level 0 and blind scoring are unchanged.

## Matched results

Each column counts graph-seed pairs out of 576. Original requires both
readers on the unedited input. Kept and lost refer to strict groups from
16 to 48. Static anchors cannot gain. All transfer retained counts and
all 16-to-48 group losses were zero.

| Treatment | Base original 48 | Base groups 16 / 24 / 32 / 48 | Base kept | Transfer original 48 | Transfer groups 48 |
|---|---:|---:|---:|---:|---:|
| Fixed request only | 288 | 0 / 0 / 0 / 0 | 0 | 288 | 0 |
| Oracle membership | 576 | 575 / 575 / 575 / 575 | 0 | 576 | 575 |
| Independent STE | 567 | 9 / 105 / 269 / 446 | 9 | 369 | 129 |
| Independent soft | 570 | 3 / 81 / 198 / 515 | 3 | 504 | 359 |
| Exclusive | 144 | 0 / 0 / 0 / 0 | 0 | 0 | 0 |
| Whole field | 72 | 0 / 0 / 0 / 0 | 0 | 0 | 0 |
| Warm STE | 561 | 6 / 129 / 222 / 410 | 6 | 378 | 162 |
| Enumerated | 354 | 0 / 3 / 9 / 57 | 0 | 225 | 21 |

Soft minus STE retained base groups by seed were −6, 0, 0, or −1.04 pp
with a conditional graph interval of [−2.26, 0] pp. The corresponding
transfer differences were all zero. At step 48 the **descriptive** group
differences were +27, +33, +9 on base and +125, +57, +48 on transfer.
From 32 to 48 STE lost 27 base and 39 transfer groups despite aggregate
improvement. Soft lost 6 and 0. Comparing just one or two shared digits,
STE got 282/288 original base pairs and 369/576 transfer, soft 288/288
and 504/576. Exclusive can only represent the no-overlap originals and
solved all 144 of those. Whole-field reads cannot represent mixed digits.
A one-bit intervention suffices to break either constraint for otherwise
representable cases. Zero groups under these constraints are structural.

On base at step 48 the first-request edit gave STE 510 both-correct
contrasts for reader one and 516 correct invariances for reader two.
Soft got 543 and 561. Reader two flipped spuriously 54 versus 15 times,
matching changes in its mask. Reader one's mean full-sequence log margin
for original over edited answer went from +20.46 to −17.68 for STE
and +20.04 to −18.71 for soft. Directional counts were 537 and 546.
Joint inversion caused 18 reader-two flips for STE and 12 reader-one flips
for soft. Irrelevant-edge changes caused zero flips for either. On transfer
the individual reader scores were 450/474 for STE and 537/543 for soft,
each out of 576. Forced memberships on originals scored 576 pairs in
both panels. Rolling selected masks by 73 rows on transfer scored 6 and 2.
This localizes the main transfer loss to membership. It leaves learned
addressing and token-only transfer open.

## Training and cost

Use the same shuffled practice epoch of 48 batches of 32 tables per seed,
two five-token losses per table, AdamW at .01 with weight decay .01.
Fixed ignores the tag. Oracle supplies the target mask at read time.
STE uses thresholded sigmoid gates with sigmoid backward. Soft trains on
mixtures and thresholds for scoring. Exclusive ties reader logits with
opposite signs, whole averages logits across positions. Warm adds practice
route BCE weighted by max(0, 1−step/16) before each update. Enumerated
minimizes the exact expected token CE under independent Bernoulli gates
by scoring eight masks per reader. This stochastic objective differs
from the greedy hard decision. The mean seed cosine between STE and
expected-loss logit derivatives on the STE trajectory fell from .724
in the first two updates to .140 over the last sixteen. This measures
surrogate discrepancy, with no causal attribution to that statistic.

Every arm computes the enumerated and hard diagnostics. The extra soft
forward and differing backward paths preclude equal-FLOP claims.
Instrumented training, validation, save and both panels took 0.789–0.812 s
per STE seed and 0.808–0.830 s per soft seed, with peak allocated memory
under 119 MiB. Retained original pairs per second were 133.1, 63.5, 53.2
for STE and 86.7, 88.0, 78.0 for soft. Retained base groups per second
were 11.1, 0, 0 versus 3.6, 0, 0. These measurements exclude startup,
generation, parent training, warmup and practice reconstruction. Whole
training and replay commands took about 36 and 45 seconds respectively.
There is no demonstrated latency advantage.

## Reproduce

Python 3.12, torch 2.14.0+cu132, one GPU. Supply the matching
[v2 and v3 experiment parents](../dnpa-v3/README.md) and the reserve in
bytes. Pilot verified split STE restart at 8 through 16. Probe reproduced
all 24 practice trajectories, validation rows, optimizer, final model and
RNG states. The [reducer](../../../sss/suites/ascii_school/dnpa_compose_report.py)
uses private masks. The [public audit](../../../tools/residual/audit_dnpa_v9.py)
regenerates data and checks aggregate constraints. Intersections and
bootstrap draws require the private replay or a new run.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_compose
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_compose_train "$phase" "$V2" "$V3" "$ROOT/study" --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_compose_report "$ROOT/study" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v9
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v9_evidence
```
