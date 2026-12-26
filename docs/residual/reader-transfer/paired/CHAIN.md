# Reusing a generated answer as a request

**One frozen reader generated every intermediate answer correctly through eight externally ordered lookups.** It already answered all 2,304 individual calls correctly. Chaining those calls is then guaranteed to work. The eight other readers solved no complete groups even at depth one. These are the first nine scheduled endpoints on **validation**, with 15 pending. They do not establish a seed, curriculum or architecture effect. Learning which operation to apply is a [separate test](../COMPOSE.md).

[Protocol](../CHAIN.md) · [Generator and independent execution](../../../../sss/suites/ascii_school/reader_chain.py) · [Frozen model assessment](../../../../sss_integration/reader_chain.py) · [Block 1](chain1.jsonl) · [Block 2](chain2.jsonl) · [Block 3](chain3.jsonl) · [Audit](../../../../tools/residual/reader_chain.py) · [Regression](../../../../sss_tests/test_reader_chain.py)

## Individual calls and two-step outcomes

Eight models had intermediate teaching. The last used only answers. Each reused the 48 development tables, both row orders, 12 keys and both relations. Symbol counts the correct first token. Helper and top attention count correct rows at the last stage. Margin is the true symbol logit minus the largest competing logit. Depth two has 576 original paths. The last two score columns count correct final answers with stop, then how many of those had a wrong intermediate answer. Invalid output fails the path.

| Seed, learner and practice | Symbol /2304 | Helper /2304 | Top attention /2304 | Margin | Depth two final /576 | After error | Read / total CPU wall s |
|---|---:|---:|---:|---:|---:|---:|---:|
|7311 packet repeat|2304|2304|1250|19.054|576|0|251.2 / 256.2|
|7312 sequence new|192|2173|94|−0.064|48|42|275.9 / 280.8|
|7313 packet new|192|2304|389|−0.047|48|44|214.6 / 219.6|
|7311 sequence new|192|2304|2|−0.058|48|47|241.2 / 246.2|
|7312 packet new|192|2304|26|−0.032|48|42|282.1 / 287.5|
|7313 sequence repeat|209|408|265|−8.215|47|44|302.2 / 306.8|
|7311 packet new|192|2304|1151|−0.039|48|42|214.9 / 220.4|
|7312 sequence repeat|225|563|169|−6.787|47|43|255.1 / 259.8|
|7313 packet answer only repeat|196|95|74|−10.544|48|45|231.1 / 236.2|

Answer-only scoring at the end of a chain can hide almost all first-step mistakes among apparently successful outputs. For example, only one of 48 correct final answers for 7311 sequence new followed the right path. Three individual calls were malformed for 7313 sequence repeat. All other models returned a payload and stop on every call.

## Where the successful reader used information

For 7311 packet repeat, correct symbol counts after blocks 2, 4, 6 and 8 were 192, 854, 1,366 and 2,304. The corresponding top-attention counts were 18, 2,079, 1,259 and 1,250. The helper located all 2,304 rows at every reading. The output improved while top attention declined after block four. Forcing a single final location as an explanation would miss this difference.

The external controller passes the generated symbol as the next key. Strict means all five views and every intermediate step. In the substitution columns software supplies the key to the final neural call from the specified source. Those columns require the correct final output on all views. Order compares the two directions on the same starting key across 288 graph-pair and key combinations.

| Calls | Strict /576 | Helper /576 | Top attention /576 | Order must change, both correct | Order must stay, both correct |
|---:|---:|---:|---:|---:|---:|
|1|576|—|—|261/261|27/27|
|2|576|576|7|267/267|21/21|
|3|576|576|6|261/261|27/27|
|4|576|576|1|257/257|31/31|
|8|576|576|0|229/229|59/59|

The solver passed all groups. The software negatives passed none. For the successful reader supplying the true last key preserved all groups. A cyclic shift, fixed derangement or constant key yielded zero. It changed all 576 answers under each key and relation intervention and none under reordered rows or alternate valid paths at depth two. Every other reader failed both-correct on at least 264 of the 267 order changes. The 7313 repeat sequence reader flipped 232 answers there but solved only three such pairs. It also flipped 17 answers on the 21 order-preserving cases. At depth two, supplying the correct intermediate key rescued one strict group apiece for 7312 sequence repeat and 7313 packet answer only repeat, and zero for the six other failures. The largest gain at any depth was two groups for 7312 sequence repeat at depth eight, with a paired interval of 0 to 5. There is no five-point teacher benefit.

Strict groups gained and lost between one and two calls were zero in each run. All 24-pair bootstrap intervals for that change were [0, 0]. Each run was at floor or ceiling. These intervals say nothing about variation across new seeds or new graphs. The original [one-record positives](../../structured-teaching/delayed/README.md) all passed. The taught models pair architectures on new streams in seeds 7311 and 7312. All four failed the strict task. On 7311 the taught packet model went from 576 groups with repeated practice to zero with a new stream, despite locating all 2,304 rows in both cases. Both streams failed for the taught 7312 sequence reader. These within-seed comparisons require replication. Admission for further claims remains open.

## Reproduction

Use revision `117cfcf`, CPU FP32, PyTorch 2.7.1+cu118, two physical cores per process, batch 16, with CUDA hidden. Use the original model and checkpoint digests from the [long-run records](../../structured-teaching/delayed/README.md). Check each against its frozen 12,288-step endpoint. Supply the corresponding seed, cell, practice mode and SHA256 below. Generate one file per row and use this report revision to audit.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 CUDA_VISIBLE_DEVICES=""
python -Bu -m sss_integration.reader_chain "$ROOT/$seed/$cell-$mode-main" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
for block in 1 2 3
do
  python -BS -m tools.residual.reader_chain "$OUT/chain$block.jsonl" --block "$block" --source "$OUT"
  python -BS -m tools.residual.reader_chain "docs/residual/reader-transfer/paired/chain$block.jsonl" --block "$block"
done
python -BS -m unittest sss_tests.test_reader_chain sss_tests.test_structured_wave
python -B -m unittest sss_integration.test_reader_chain
```

Each model generated 2,304 symbol and stop pairs once. Across depths, 51,840 logical calls are requested for the five free views before invalid-output exits. Read time includes generation and stage probes. Total adds loading, verification, composition and intervals, including hardware pressure waits within the process. It excludes launch, final file output and archival. This cache tests functional composition and does not measure live eight-call latency.
