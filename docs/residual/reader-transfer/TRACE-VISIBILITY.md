# Can the second hint see the first result?

A packet reader has two different ways to point at the next row. The auxiliary
head scores each record separately. The answer prompt reads across records.
On the contrasts below, the auxiliary head can pick the correct second row at
most **1,152 times in 8,104 requests**. The answer prompt has no such limit
from this argument. The bound concerns the location of the second row. It
says nothing directly about answer accuracy.

## One example

Start at key 0 and do B followed by A. In table 0 the first B row stays in
position 16. Its value changes the next key from 1 to 10. Two other B rows
also change to preserve the table's constraints. All A rows stay identical.

| Version | First value as a key | Correct A row | Output symbol |
|---|---:|---:|---:|
| Original | 1 | 4 | 23 |
| First contrast | 10 | 1 | 19 |

Indices start at zero. Row 4 continues to map 1 to symbol 23 and row 1 maps
10 to symbol 19. A scorer looking only at the request header, the position
and one A row must rank those two rows the same way both times. At least
one of the two choices will be wrong.

## Why more training cannot remove this specific limit

In the [packet block](../../../sss_integration/structured_teaching.py),
the header sees only the header. A record can read its own fields and the
header. The answer prompt can read the bank, but no path writes its changing
state back to these records. Residuals, normalization and feed-forward
operations preserve that restriction. By induction, for fixed weights the
state of an unchanged candidate depends only on its own row, position and
the unchanged header.

The [composer](../../../sss_integration/reader_compose.py) projects each
record's last field into the auxiliary logits. The [scorer](../../../sss_integration/reader_compose_eval.py)
uses channel 2 after blocks four and six for the first and second trace
choices. The top candidate among all possible second targets is therefore
constant throughout a contrast group, with a fixed tie rule. Another row
can beat it, but that row is outside the set of correct second targets.
The targets are distinct, so at most one request per group can pass.
A softmax over the rows changes none of these rankings.

This applies separately at every checkpoint and to deterministic scores
computed from the same local information. A rule that consults another
row to resolve a tie has extra information. So does a head that receives
the first read or a later prompt state. Ordinary causal sequence attention
can also expose other records, depending on their positions.

## Calibration and controls

[The generator](../../../sss/suites/ascii_school/reader_visibility.py)
uses 24 synthetic development tables, all 12 keys and all four programs.
The source is the existing validation generator at indices 816000 through
816023, attempt zero. Each relation forms a directed cycle through twelve
vertices. We rotate the destination and payload together on exactly three
edges of the first relation, including the queried edge. We keep both
cycles, the codebook and distinct destinations for A and B at each key.
The starting key, operations, record positions and all candidate second
rows stay fixed. The program can repeat the same operation.

For each original, enumerate the legal cuts and take a largest compatible
set of distinct second targets containing the original. Ties follow row
index and cut order. Keep the 46 singleton groups in the denominator.
The panel has 1,106 groups with genuine changes. It is constructed to
test visibility. Requests share tables, and group sizes vary. No rate in
this table estimates performance on the previous training distribution.

| Program | Groups | Singletons | Requests | Maximum with local scores | Supplied | Shifted |
|---|---:|---:|---:|---:|---:|---:|
| AA | 288 | 25 | 1,206 | ≤288 | 1,206 | 0 |
| AB | 288 | 0 | 2,838 | ≤288 | 2,838 | 0 |
| BA | 288 | 0 | 2,825 | ≤288 | 2,825 | 0 |
| BB | 288 | 21 | 1,235 | ≤288 | 1,235 | 0 |
| All | 1,152 | 46 | 8,104 | ≤1,152 | 8,104 | 0 |

Supplied uses the value from the first lookup as the key for the next.
Shifted adds one to this key modulo 12. Repeating the original second choice
throughout a group always scores exactly one. These three deterministic
controls use the table directly. None is a trained network. A shared
learned scorer might do worse than the bound.

Run the [aggregate audit](../../../tools/residual/reader_visibility.py)
from the repository root. No training corpus, blind panel or checkpoint is required.

```sh
python3 -BS -m tools.residual.reader_visibility
python3 -BS -m unittest sss_tests.test_reader_visibility sss_tests.test_reader_compose
```

The ordered input digest is
`ec70241fc906f03657bd551556d08609690d1f4f478c8d0ddc112d8e7f23f3d6`.
It covers compact JSON for each group in generation order, followed by a newline.

## Does the implementation have that restriction?

Yes. We ran [the implementation check](../../../sss_integration/test_reader_visibility.py)
locally on CPU. On table 0 we took the first largest group of each program
and rotated the order once for the whole group to put the queried record
first. Across those four groups, 30 inputs yield 26 comparisons with their
own unedited originals. The changed records come before at least some of
the second candidates, so ordinary sequence attention can carry information
to those candidates.

The small control uses the same untrained weights, eight blocks and a width
of 32 in packet and sequence modes. In every group the sequence control
changed some candidate states and auxiliary scores. In packet mode the
fixed candidates stayed identical. The native route and prompt state
responded to the edit in each group.

The full packet check uses the existing untrained 30,451,712-parameter
composer in FP32. Each entry counts edited requests with any exact
difference from the original in the named tensor. Auxiliary scores cover
all four readings on the fixed candidate rows. Candidate row states, native
attention weights on those rows and the prompt state use block six.

| Program | Comparisons | Auxiliary scores changed | Row states changed | Native weights changed | Prompt changed |
|---|---:|---:|---:|---:|---:|
| AA | 4 | 0 | 0 | 4 | 4 |
| AB | 9 | 0 | 0 | 9 | 9 |
| BA | 9 | 0 | 0 | 9 | 9 |
| BB | 4 | 0 | 0 | 4 | 4 |
| All | 26 | 0 | 0 | 26 | 26 |

The native weights can respond even at initialization. These comparisons
do not establish useful direction, correct routing or causal use. The
auxiliary head cannot serve as the sole measure of whether this model
learned to chain two reads. A change to that head could condition its
second score on the prompt after the first read. To test it, keep the
current head, a shifted first read and a supplied correct read as controls,
and score independent answers and stops separately.

### Reproduce the forward checks

Use the same CPU PyTorch environment as the packet reader, with one thread
and one item per forward pass. The numerical equality check below concerns
this implementation and these shapes. Compare candidate rankings as well
as numerical differences when changing precision or kernels.

```sh
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -m unittest sss_integration.test_reader_visibility
python3 -B - <<'PY'
import torch
from sss_integration.test_reader_visibility import Composer, examples, probe

torch.random.default_generator.manual_seed(7716)
net = Composer(True).eval()
assert sum(p.numel() for p in net.parameters()) == 30_451_712
for group in examples():
    counts = probe(net, group)
    print(group.requests[0].ops, counts)
    assert counts["correct"] <= 1
    assert counts["trace_changes"] == counts["row_changes"] == 0
    assert counts["route_changes"] == counts["prompt_changes"] == counts["n"] - 1
PY
```
