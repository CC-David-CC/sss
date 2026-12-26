# Can a short lookup renew a previous packet cache?

[Two writes](paired/RETARGET.md) and [one write plus erasure](paired/ERASURE.md)
restored all 48 families for Repeat on separate panels. In both
experiments the query still received freshly computed keys at **all
24 positions**, and both addresses came from complete forwards.
A useful memory might reuse almost all previous writes. Test the
stronger intervention with a real cache of both keys and values.

## Lock

Use the same four frozen packet readers. Repeat is primary. Use
validation indices 264000–264047, first valid attempt with edited
topologies disjoint under the coordination exclusions and also from
the coordination panel. Verify against the 98,304-example packed
stream. Require 24 balanced positions, 12 balanced payloads and
two balanced relations on originals. Use [the crossed requests](CROSSING.md)
at the new indices. Each family gives 16 calls through stop, with
key or relation changes, both directions, original and recoded
tables and two orders. Keep the table fixed as the request changes.
The answer must follow the table actually in memory. Use the same
target as in the earlier donor intervention. In every quartet,
the old request and table are at index i XOR 3, the new request
on that same table is i XOR 2. No answer or support in allocation
or generation. This is an independent development panel. No
parameter changes, policy fitting or protected questions.

For each prior request, store the projected relation keys and
payload values for 24 records at all eight layers. Keep its block
two auxiliary scores. At a new request run the first two blocks
on the whole table with the new header. Read auxiliary channel two
(zero based) at every record. Use the highest scoring new and
old records with the earlier collision rule. Discard all other
products of this short forward. Recompute just these two records
from their raw tokens and the new header in isolation. Keep original
positions. Use the existing causal writer, including both header
tokens and all four fields. Read the resulting bank by executing
the original answer-prompt path, then generating stop from the
predicted symbol. No fresh hidden states or keys from the short
forward enter that path.

## Comparisons and accounting

* **Stale** reads the old cache directly. **Full** uses the new
  cache. Require replay of ordinary symbol and stop for each
  corresponding header, with first logits within absolute 0.0001
  and relative 0.00001. Also compare ordinary generation in its
  original ordering. The complete recomputation is an upper-cost
  reference and cannot determine sparse choices.
* **Pair** installs both new keys and values for the predicted
  pair. **Single** installs just the current one. **Erase** also
  zeros the previous payload, keeping its old keys. **Offset**
  moves only the second write, using the earlier collision rule.
  **Sham** rewrites both with the old header, which must reproduce
  stale generation. **Shift** moves both addresses by one cyclically.
* **Values** updates both payloads while leaving every key stale.
  **Keys** updates both keys while leaving every payload stale.
  **Fresh keys** updates both payloads but also takes *all* keys
  from the complete new cache. This last diagnostic has extra
  information and compute. It tests what is lost when reusing keys.
* Include an explicit **scan pair** using the two correct addresses
  as a locator diagnostic only. Check full generation against the
  independent token scan. Include the earlier blind, own-table,
  shifted and constant negatives. Verify frozen model and checkpoint
  hashes on entry and exit. Score all failures separately.
* Execute Pair first after building the old cache. Time the two-block
  selector, isolated writes and neural read separately. For fair
  controls compute two isolated records even when discarding one
  or both. Report old cache setup, replay and additional analysis
  separately. Cache lookup at each layer includes the original
  attention over 24 records. Count processed token positions by
  layer, also reporting the cache footprint and the common initial
  measurement. No GPU speed or streaming throughput claim follows
  from a CPU batch measurement.

Score every method over 48 families and 768 calls. Include both
correct and flips, key and relation totals, order invariance, margin,
location, collisions and elapsed cost. Use paired whole-family
bootstrap differences (2,000 draws of 48 with replacement from
Random(7693), indices 49 and 1,949) and report gains and losses.
Keep the previously failed readers even if the helper works.
Require scan 48, blind, own, constant and shifted at most two,
complete recomputation at least 44 and both exact replays.

Primary test on Repeat requires Pair at least 44 with at least
five additional strict families and positive lower limits over
Stale, Shift and Sham. Separately ask if Pair exceeds Single and
Offset by the same criterion. Report the loss against Full, Scan
pair and Fresh keys even if the primary fails. Report Erase versus
Pair, Values and Keys descriptively. The cache control is external.
Success would demonstrate reuse under an explicit schedule, without
showing that the network learned the schedule or that changing
query order across long streams is safe. A single request change
cannot measure cumulative cache drift.

Use deterministic FP32 CPU execution in the [earlier environment](RETARGET.md),
batch eight, two threads, one hour and 4 MB of aggregate output per
reader. Keep tensors in memory only. Freeze generator and input
digests before evaluating any reader.

## Accounting details

One completed prompt and its stop by the original uncached decoder
process (99 + 100) × 8 = 1,592 token positions across layers. Once
the old cache is available, Pair processes 99 × 2 for the selector,
2 × 6 × 8 for the isolated records and 2 × 8 for prompt and stop.
That totals 310. The last isolated layer projects keys and values
without a feedforward update. This is a count of projected positions,
not a FLOP estimate. Each old cache contains 8 × 2 × 24 × 512 FP32
values (786,432 bytes) plus 24 previous location scores, original
inputs and runtime buffers. Give setup and steady-state time
separately. A conventional cached decoder could also avoid processing
the whole table at stop. Do not treat this as a matched deployment
benchmark.

[Generator](../../../sss/suites/ascii_school/reader_cache.py) ·
[Oracle and direction tests](../../../sss_tests/test_reader_cache.py) ·
[Sparse decoding](../../../sss_integration/reader_cache.py) ·
[Cache agreement and work checks](../../../sss_integration/test_reader_cache.py)

## Execution lock

With the packed practice stream and earlier panels excluded the
48 families have digest
`71e7b6951b4ef829d5a93d31c0f6068f75ddd8b766eac815d10ef067a947af52`.
The 768 ordered inputs have digest
`2be0ccbd5a0819be4a713183e793ece4a520d64c6ccc274f5c15b7559a4f8324`.
The small generator test uses an empty exclusion set. Its different
digests are for a test fixture only. The full exclusion pass replaced
families at zero-based offsets 7, 12, 32, 39 and 47. Two builds
matched both digests. The [runner](../../../sss_integration/reader_cache_run.py)
rebuilds the full exclusions and checks both locked digests before
issuing requests. [Scoring tests](../../../sss_integration/test_reader_cache_run.py)
exercise replay disagreement, task direction and paired contrasts.

Use [these four endpoints and packed file](WRITE-BUDGET.md#local-reproduction).
Run once per endpoint with an empty output directory.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -BS -m unittest sss_tests.test_reader_cache
python -B -m unittest sss_integration.test_reader_cache sss_integration.test_reader_cache_run
python -Bu -m sss_integration.reader_cache_run "$ROOT" "$PACKED" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

Setup includes the old free forward and a separate call to save
the previous location scores. Full times a read of the reference
bank available by symmetry in the batch. Free times the entire
ordinary forward including stop. Report both. For rewrite controls
the recorded time is the additional write and read after shared
location. Scan uses supplied addresses computed independently of
the current and prior location scores. Count numerical replay
failures even when the top token agrees. Sham requires token
agreement. Retain its logit deviations for inspection too.

## Verification

The [aggregate checks](../../../tools/residual/reader_cache.py)
compare each reader with its frozen identity, check call, family,
address and timing totals and recompute the two decisions.
[Tests](../../../sss_tests/test_reader_cache_audit.py) include
agreement failures and a renewal that fails to establish the
benefit of a second address. Numerical agreement and resampling
require the original execution to reproduce.

```sh
python -BS -m unittest sss_tests.test_reader_cache_audit
python -BS -m tools.residual.reader_cache "$RESULT" --source "$OUT"
python -BS -m tools.residual.reader_cache "$RESULT"
```
