# Learning which record to read

[Do earlier solved examples speed up learning?](paired/substeps/CONTEXT.md) · [30M long-run design](paired/substeps/CONTEXT-DEPTH.md)

Can the same computation act on new content? We trained two 30,451,712
parameter readers from scratch on the same explicit left and right
requests. A request names a logical side. The records can appear in
either order. [Protocol and open questions](PROTOCOL.md) ·
[Three-seed results and routing admission](paired/README.md) · [Aggregate smoke curves](smoke.jsonl) · [Checks](../../../sss_tests/test_reader_evidence.py)

## Validation smoke, seed 7410

After 96 updates, **neither reader solved any complete edit group**.
Both auxiliary heads identified every requested row on the original
questions, even for symbols that never occurred in practice. Neither
model generated a correct answer on those new symbols. This small test
shows why locating a row and using its contents need separate scores.

| Taught reader | Practice /576 | New pairs /192 | Strict /192 | New symbols /48 | Native top row /192 | Train s | Total s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ordinary | 48 | 16 | 0 | 0 | 144 | 7.08 | 66.43 |
| Packet | 314 | 76 | 0 | 0 | 98 | 10.93 | 63.60 |

The paired counts below include the stop token. Each cell gives the
number correct on both versions followed by the number of output changes,
out of 192. In the first three columns the correct answer must change.
In the last three it must stay the same.

| Reader | Switch side | Swap values | Replace needed | Replace other | Reorder | Exchange IDs |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 0 / 0 | 0 / 0 | 0 / 0 | 16 / 0 | 16 / 0 | 16 / 0 |
| Packet | 4 / 132 | 12 / 118 | 24 / 164 | 56 / 124 | 56 / 100 | 76 / 2 |

The packet reader changed its answer often, including 124 flips when
only the other payload changed. Only four switched-instruction pairs
were both correct. The ordinary reader never changed its answer across
these edits. Masked payloads, exchanged payloads, forced correct reads
and forced wrong reads each passed zero strict groups for both learners.
The failed correct intervention leaves the source of failure unresolved.
An intact solver and a working row probe cannot establish learned use.
The small symbol panel and linked views provide little independent
information. No architecture ranking, generalization or later-stage
claim follows from this smoke. Three seeded comparisons and their copy
controls are separate measurements.

## Reproduce

Use revision `46937a1` for the [generator and independent parser](../../../sss/suites/ascii_school/reader_transfer.py),
[adapter](../../../sss_integration/reader_transfer.py) and
[model](../../../sss_integration/structured_teaching.py).
Use the [structured environment](../structured-teaching/README.md)
with one P4, FP32 deterministic kernels and an empty private OUT directory.
The smoke uses 768 presentations and 9,216 input positions per learner.
Training seconds include updates. Total seconds include setup, restart,
measurements, waiting under I/O pressure and checkpoint verification.
Compare equal exposures here. Instrumented wall times from this single
pair do not establish a speed ranking.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python -BS -m unittest sss_tests.test_reader_transfer
python -B -m unittest sss_integration.test_reader_transfer
mkdir "$OUT/7410"
for cell in sequence_on packet_on
do
  python -Bu -m sss_integration.reader_transfer "$OUT/7410/$cell" --device cuda --seed 7410 --cell "$cell"
done
```

With the [report reducer](../../../tools/residual/reader_evidence.py)
from this report revision, use the first command to regenerate aggregate
measurements privately. Time, memory and serialized checkpoint hashes can
vary. The remaining commands verify the recorded public evidence offline.

```sh
python -BS -m tools.residual.reader_evidence "$OUT/smoke.jsonl" --source "$OUT"
python -BS -m tools.residual.reader_evidence docs/residual/reader-transfer/smoke.jsonl
python -BS -m unittest sss_tests.test_reader_evidence
```
