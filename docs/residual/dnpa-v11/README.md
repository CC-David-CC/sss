# When should a reader share a request?

**Always sharing retained 437/576 groups.** With unrestricted access the
digit selector learned to ignore the sibling when appropriate. A separate
learned gate sometimes closed on necessary inputs. Straight-through (STE)
gate credit retained 202 groups, exact gate credit 102 and a forecast from
earlier practice 58. An oracle gate retained 576. The oracle supplies the
dependency rule. These results concern a small read policy over a frozen
lookup model. They leave Level 0 unchanged. The session lesson assessment
is unsupported for this digit-only interface.

[Generator and oracle](../../../sss/suites/ascii_school/dnpa_share.py) ·
[Read and credit](../../../sss_integration/dnpa_share.py) ·
[Runner](../../../sss_integration/dnpa_share_train.py) ·
[Tests](../../../sss_integration/test_dnpa_share.py) ·
[Summary](summary.json) · [Curves](curves.jsonl)

## Matched inputs and scoring

Revision `664441c`, dnpa.v11 after v10. The [family generator](../../../sss/suites/ascii_school/dnpa_readers.py)
uses offset 120000 and excludes earlier families through v10, including
edits. Keep the v2 repeated final edge exclusion in evaluation. Generate
1,536 fresh practice graphs, 192 validation and 192 held-out graphs.
Within each block of 192, each of the three hop counts has all 64 pairs
of three-bit requests. Balance both low bits, tag and operation pair
jointly within hop. Practice uses one operation pair per graph.

Each reader has an operation bit. If it differs from the retrieved tag,
use the sibling's low request bit. Otherwise use one's own. The upper two
bits always come from one's own request. XOR all three selected bits with
the tag to choose between distinct digits at each position. Generate N,
three digits and END_TURN. A changed low bit necessarily changes the
answer wherever used. Test all four patterns of need on **each** graph
with the same requests and payload. For each pattern require both answers
on the original, each low-bit flip, key, relation and needed-fact edits,
and four invariant edits (irrelevant fact, row order, inverse ID mapping,
alternative path). Keep operations fixed through edits. A graph edit can
change the tag. A strict group needs all 80 answers correct. Each seed
uses the same 192 families. Seeds 6201–6203 vary initialization, practice
order and frozen v3 parent.

Before held-out scoring, calibrate on validation with seed 6199 and
parent 6201. Select the first of 8, 16, 24, 32, 48, 64 with oracle at
least 48 groups and ahead of never by 20 or more. Fallback 48 unused.
At 8 both scored zero. At **16** oracle scored 192 and never zero.
Count a group as retained if wrong at 0 and right at both 16 and 96.
Loss counts groups right at 16 and wrong at 96. Replay checks practice
and adds no new observations.

## Matched training and credit

Freeze v3 address lookup, digit embeddings, producer and token decoder.
Supply the upper two selections. A shared 4→32→1 GELU network predicts
the low selection from own low bit, gated sibling low bit, operation and
retrieved tag. Bits are centered at ±1 and a closed input is zero. Mix
digit embeddings by sigmoid during practice, threshold at evaluation.
Each reader has four gate logits indexed by operation and retrieved tag,
initialized at 0.1. Open for positive logits. Use 96 batches of 16,
one pass without replacement. AdamW uses learning rate 0.02 and weight
decay 0.01 for the selector, 0.1 and zero decay for gates. Clip combined
gradient norm to one. Minimize mean teacher-forced token cross entropy.
Only the selected branch trains the selector.

All arms compute both branches and the local gate derivative on practice.
The learned gate update multiplies a detached cost difference plus 0.01
per opening by the sigmoid derivative. Exact uses open minus closed loss,
the derivative in opening probability for a Bernoulli gate with the current
soft selector fixed. STE uses the local derivative at the hard decision.
Reader predicts the difference by the running mean for that role, operation
and retrieved tag **before** settling this batch. Shift looks up the opposite
operation. Both settle the actual difference after the update. This is a
synchronous comparison. Zero applies no gate credit or charge and exactly
reproduces always in training. Oracle uses operation XOR retrieved tag.
Shuffle rolls oracle decisions by five practice rows and rotates the four
patterns within each evaluation graph by graph index modulo four. This
preserves counts and leaves a quarter unshifted.

## Fresh groups and regressions

| Gate | 8 | 16 | 24 | 32 | 48 | 64 | 96 | Lost | Retained by seed | Seconds | Kept/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| Always |150|437|576|576|576|576|576|0|53,192,192|3.459|126.3|
| Never |0|0|0|0|0|0|0|0|0,0,0|3.392|0|
| Oracle |384|576|576|576|576|576|576|0|192,192,192|3.401|169.4|
| Shuffle |12|81|144|144|144|144|144|0|48,23,10|3.390|23.9|
| STE |96|269|288|269|274|274|250|67|5,192,5|3.397|59.5|
| Exact |48|126|144|432|432|437|413|24|48,49,5|3.401|30.0|
| Zero |150|437|576|576|576|576|576|0|53,192,192|3.396|128.7|
| Reader |48|125|125|106|125|274|250|67|48,5,5|3.394|17.1|
| Shift |0|29|0|0|0|0|0|29|0,0,0|3.433|0|

All started at zero strict groups. Seconds sum three seeds including
training, diagnostics, validation, endpoint save and eight held-out
probes. Peak allocated GPU memory was 205,908,480 bytes. Excludes startup,
generation, warmup, parent training, practice reconstruction and archive.
Full train and replay commands took about 49 and 58 seconds. Dense work
is matched. No acceleration from closing a gate was measured.

Against always, paired retained differences in percentage points were
STE −40.8 [−42.9, −38.4], exact −58.2 [−62.0, −54.2] and reader −65.8
[−69.3, −62.0]. Reader beat shifted credit by 10.1 [7.3, 13.4] points,
above the five-point practical threshold, but differed from shuffled
routing by −4.0 [−8.5, 0.7]. Intervals use 2,000 paired bootstrap samples
of 192 graph indices shared across seeds, conditional on these three
seeds. Seed variation is large. Exact finished at 192, 192, 29 groups.

## Which distinctions survive at step 96?

Each need pattern below requires all ten inputs for both readers, out of
576. Opens count decisions on originals out of 2,304 in each condition.
Flip the **other** request bit in each direction. Relevant counts require
two correct, different answers. Invariant counts require two correct,
identical answers. Each has 1,152 cases per direction, 2,304 in total.

| Gate | Neither | Both | First only | Second only | Needed opens | Unneeded opens | Relevant | Invariant |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Always / zero |576|576|576|576|2304|2304|2304|2304|
| Never |193|0|0|0|0|0|0|2304|
| Oracle |576|576|576|576|2304|0|2304|2304|
| Shuffle |352|144|224|222|1152|1152|1152|2304|
| STE |442|384|293|293|1536|0|1536|2304|
| Exact |509|480|436|433|1920|0|1920|2304|
| Reader |442|384|293|293|1728|0|1536|2304|
| Shift |212|0|0|0|0|2112|0|2304|

Relevant flips equaled the relevant correct counts, evenly split between
directions. No nuisance flips occurred. All forced selections produced both
original answers on 2,304/2,304 cases. Reader opened 192 more necessary
inputs than it used successfully. The curves include gate changes, packet
distances, paired answers, flips and old versus new answer log margins
over changed outputs (including own-bit effects). The final 32 updates'
mean practice token losses were 0.0006 always, 0.0754 STE, 0.0346 exact
and 0.0707 reader. Incomplete fit remains a limitation.

On the reader trajectory over those updates, mean per-seed cosine to
the exact gate difference was 0.605 for the forecast and −0.096 for the
shifted forecast. Including the charge, signs agreed on 2,717 versus
851 of 3,072 decisions. Better prediction did not establish a benefit
over giving the selector both inputs. A useful next test is to vary early
exposure to the open branch at matched cost. This can distinguish a gate
that closes before the selector learns from a poor predictor of later
reader benefit.

## Reproduction

Use Python 3.12, torch 2.14.0+cu132, one GPU, the same V2 and V3 parent
directories as [v9](../dnpa-v9/README.md), a fresh ROOT and the applicable
free-byte RESERVE. The reader restart at 8 reproduced step 16. All 27
practice replays matched events, validation, model, optimizer and RNG.
The [reducer](../../../sss/suites/ascii_school/dnpa_share_report.py) uses
private masks. The [aggregate audit](../../../tools/residual/audit_dnpa_v11.py)
checks panel digests, model parents, counts, bounds and effects. Exact
intersections require the original receipts or rerunning the study.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_share sss_integration.test_dnpa_interference sss_integration.test_dnpa_compose
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_share_train "$phase" "$V2" "$V3" "$ROOT/study" --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_share_report "$ROOT/study" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v11
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v11_evidence
```
