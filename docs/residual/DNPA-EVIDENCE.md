# Packet lookup evidence index

[Study overview](DNPA.md) · [30.48M parent study](dense3072/README.md)

| Question | Evidence | Scope |
|---|---|---|
| Does a shared boundary receive both derivatives once? | [Manifest and sum](../../sss_integration/dnpa_credit.py) · [Identity tests](../../sss_integration/test_dnpa_credit.py) · revision `76d2ee5` | Analytic, finite difference, reverse order, cancellation, disconnected and invalid consumer sets. Fixture only. |
| Are the paired tasks answerable? | [Generator and interventions](../../sss/suites/ascii_school/dnpa_pairs.py) · [Independent parser](../../sss/suites/ascii_school/dnpa_lookup.py) · [Tests](../../sss_integration/test_dnpa_student.py) | Both original queries and all seven edits are checked by deterministic traversal. |
| Do split derivatives recover the reference update signal? | [Student](../../sss_integration/dnpa_student.py) · [Split vs joint test](../../sss_integration/test_dnpa_student.py) | All parameter gradients on a six-table CPU fixture, for fixed and straight-through selection. The straight-through check uses the same surrogate on both sides. |
| Does changing producer credit affect copying or routing? | [Training adapter](../../sss_integration/dnpa_train.py) · [Protocol below](#pilot-v1) | Exploratory synchronous comparison. The independent routing subnetwork always receives downstream gradients where differentiable. |

## Pilot v1

Run with Python 3.12, PyTorch 2.14.0+cu132 and one allocated CUDA device.
Use a fresh output path per combination. The JSON lines contain split and
order hashes, checkpoint digests and aggregate validation curves. Keep local
state files private. Each snapshot is for evaluation only. Long experiments
require optimizer, RNG and cursor restoration and a split restart check.

```sh
python -B -m unittest sss_tests.test_dnpa_lookup sss_integration.test_dnpa_credit sss_integration.test_dnpa_student
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -Bu -m sss_integration.dnpa_train "$OUT" "$SEED" "$SELECTOR" "$ARM" --device cuda --steps 192
```

Use seeds 6101–6103. For `fixed` run `bp`, `dni`, `conditioned` and `zero`.
For `ste` run `bp` and `conditioned`. The zero control freezes the producer.
AdamW uses learning rate 0.001, weight decay 0.01 and separate norm caps of
one for the student and predictors. Each update uses 32 tables with two
answers apiece. Each epoch permutes 1,536 practice tables. The fit probe
uses the first 192 practice tables, including possibly unseen rows early in
training. Validation and held-out each have 192 separate tables. Evaluate
every 24 updates including step zero. The validation timer starts after data
preparation and includes scoring and checkpoint writes. It includes cold
startup costs and excludes any later independent probes.

The 24 facts form two or three relation-specific permutations over 12 or
eight entities. Both queries share a start and all but their final relation.
Within a pair, length, graph degree and endpoint frequency stay fixed.
One to three hops have equal representation. Check key, last relation and
necessary edge changes against order, ID substitution, irrelevant edge and
alternative path controls. Graph identity ignores serialization and node
renaming while preserving relation labels. Entity strings and individual facts
can recur. This panel tests new tables within the trained range. It cannot
by itself establish transfer to new lengths, isolated new facts, other
tasks or raw-prompt reasoning.
