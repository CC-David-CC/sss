# Learning the order of two reads

Independent 30M development branch. The [frozen reuse test](CHAIN.md)
supplies the program and the intermediate call. In its first completed
reader, every one-hop call was right. Composition under those conditions
follows from exact execution. This branch asks whether a single model
can learn both steps from an instruction with no execution between
them. It has separate examples, controls, seeds and admission tests.
Do not advance a failed reader from another branch.

## Task and controls

Use a regular table with twelve keys, two relations A and B, a random
payload bijection and a single fixed request prefix. For key x and
relation r, let F(r,x) be the payload of that row minus 14. Return
14 + F(s,F(r,x)) then stop. The graph destination ID and the payload
code differ. The second request depends on the first **payload**.
Retain the original four-field records. Use two distinct instruction
slots for r and s. Present both to each learner. No intermediate answer,
location or answer token appears in the prefix as a supplied hint.

Use the first 64 tables from the locked validation-independent practice
stream of the 24-row study, and its 48 validation tables. For each
table exhaust all 12 starting keys. For each of the four programs in
order AA, AB, BA, BB, hold it out in turn. Within one fold use only
the other three programs in practice. Thus every operation appears
in each slot. Generate a separate check of the same fold on new
validation content. Report four strata separately.

| Table | Program | Interpretation |
|---|---|---|
|Practice|Practice|Familiar fit|
|Practice|Omitted|New composition on familiar data|
|Validation|Practice|Familiar operation on new data|
|Validation|Omitted|Joint novelty|

For every starting key change just the key by +1, first relation or
second relation. Each must change the answer because the maps are
bijective and the two relations disagree at every key. Also reorder
rows or change the first key and relation together to hit exactly the
same intermediate. Match length, endpoint frequency and graph degree.
Each contrast is with the original. A changed program can cross the
omission boundary. Keep accuracy within strata separate from strict
all-view groups, and label each group by its original. Contrast AB
with BA on the same table and key, separating equal targets from
different targets. Count repeated use of the identical edge separately.
Never remove these cases. Do not count the same program twice within
an accuracy denominator.

Generate two independent software executions, via row scans and
permutation composition. Require exact agreement and 100% correct.
Negative solvers include constant, identity, first-only, second-only,
reversed execution and fixed AB. Report
where a shortcut is actually valid, especially commuting pairs and AA
or BB under reversal. Score masked input and a cyclic shift by one
whole table at the same key and program, with outputs scored against
the unchanged target. Require an independently trained one-call
positive on the same input format. Also report the published one-hop
copy check separately. Failure blocks specific claims, not other runs.

## Fixed development screen

Use the existing eight-block 30,451,712-parameter learner pair and
two query embeddings. Give the second query position the embedding of
the first relation plus a half-width circular shift of the second
relation embedding, scaled by one over the square root of two. The
same codebook and slot transform apply to both models. For the one-call
positive omit the shifted term and use the unscaled first embedding.
All other positions, causal or packet access, tokens and weights are as
in [structured teaching](../structured-teaching/README.md). Match raw
records, requests and initialization per seed. Use exact gradients,
AdamW as in the [delayed protocol](../structured-teaching/delayed/PROTOCOL.md),
batch eight, 100 positions per presentation and the existing answer
plus stop loss. No intermediate decoding or routed teacher inputs.

Cross sequence and packet with answer-only, correct two-stage hints,
and shuffled hints. At stages one and two use the usual source match,
relation match and support losses for the first read. At stages three
and four use them for the second read, including the intermediate
key as a target only. Average stages with weight 0.25 or zero. Shuffled
means rotate each batch's complete auxiliary labels by one example,
including locations. Keep answer labels unchanged. Record accidental
matches. Report positive and negative interventions individually.

First run validation seed 7610, omitted BA, one-call positives and all
six cells, to **576 updates**. Two-call epochs use 2,304 examples
(288 updates). One-call positives use both relations and all keys,
1,536 examples per epoch. Use independent deterministic shuffles via
Python Random(seed), reshuffling a canonical list once per epoch. Read
at 0, 96, 288 and 576. All eight runs receive identical total updates
and 460,800 positions each. The smoke checks wiring, headroom and fit.
No inference of a ceiling, no confirmation panel and no promotion.

Report practice and validation accuracy, exact stop, strict groups,
both-correct, flips, true margins, per-stage row predictions, native
attention and answers, update and probe times, forecasts versus
observed compute, and gains, losses and retention from 288 to 576.
Reject a positive if the independent oracle fails, if learned one-hop
strict validation falls below 90%, or if input-blind or table-shifted
strict exceeds 5%. A five-point gain in strict joint novelty above
both answer-only and shifted hints warrants a new matched design.
Validation-only screening has no significance claim. Three-seed
longer budgets, all four folds, uncertainty over graph and seed and
untouched panels require a new lock after the smoke. Preserve failed
runs. Do not use a performance threshold to shorten a run.

[Generator, row trace and permutation solver](../../../sss/suites/ascii_school/reader_compose.py) · [Split and control checks](../../../sss_tests/test_reader_compose.py)

Reproduce the design via `tables()`, `training(data, single, omitted)`
and `schedule(single, 7610)`. For each table iterate the program, then
the starting key. Use `views(pair, key, ops)` for all contrasts.
Practice reordering is a diagnostic only. The validation cases reuse
the original validation row permutation. Run
`python -BS -m unittest sss_tests.test_reader_compose` without a model.

## Local screen

[Adapter](../../../sss_integration/reader_compose.py) · [Assessment](../../../sss_integration/reader_compose_eval.py) · [Runner](../../../sss_integration/reader_compose_run.py) · [Split tests](../../../sss_integration/test_reader_compose.py)

Use one P4, PyTorch 2.7.1+cu118, FP32 and an empty private ROOT.
Single uses correct one-hop hints throughout. A shared deterministic
shuffle stream indexes each study bank. The shifted-table negative
keeps each request unchanged and takes the response from the next
available table in reverse cyclic order, including the same view of
its row order. The blind control masks every token and instruction.
We reuse exact call outputs for edits. Count 10,752 distinct two-call
prefixes or 5,376 single-call prefixes per probe, plus one blind
prefix per split. Each uses five forwards for four stages with their
own generated first tokens. Expect 215,080 two-call or 107,560
single-call probe forwards counted per individual example across
four readings, plus 4,608 training examples. Report the cost of the
independent split check and setup separately from training. Budget
one hour per cell with up to 16 MB of aggregate and private records.
This short screen records state digests and all readings. Reproduce
from initialization after interruption and require identical completed
model digests.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_compose
for mode in single off correct shuffled
do
  for arch in packet sequence
  do
    cell=${arch}_${mode}
    python -Bu -m sss_integration.reader_compose_run "$ROOT/$cell" --cell "$cell" --device cuda
  done
done
```
