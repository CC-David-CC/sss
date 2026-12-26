# Can an answer serve as the next request?

Independent exploratory test of repeated computation, after six
[24-record endpoints](../structured-teaching/delayed/README.md). The
7311 taught packet repeat endpoint solved all 96 fresh one-hop groups.
Both taught learners also showed failures on new practice. Lock this
diagnostic before composing the readers. It uses validation only.
It cannot qualify a two-record reader for [stage two](ROUTING.md).

## Frozen program

Use each of the 24 main 12,288-step models as available, including
failed cells, in the same [rotation](../../../tools/residual/structured_wave.py).
Verify endpoint, seed, order, original restart and optimizer cursor, and
model identity before and after. No training. Computation order and
the numeric payload-to-key conversion are supplied. The net has never
been trained to execute a sequence of calls or choose a program here.
This tests reusability under an external controller. A future learned
controller must be evaluated separately.

Use all 48 original validation graphs and their existing row-order
variants, from the [structured generator](../../../sss/suites/ascii_school/structured_teaching.py).
Pair graph i and i+24 for i from 0 to 23. A uses relation i mod 2,
B uses floor(i/2) mod 2. Test both starting directions AB and BA,
alternating the two calls through depths 1, 2, 3, 4 and 8. Exhaust
all 12 initial keys in each direction, giving 576 groups per depth.
A call consumes the standard 99-token prefix. Require a generated
symbol 14 through 25 followed by stop. Subtract 14 from the symbol
to obtain the next key. Any malformed call fails that execution.
Never repair a generated key with a target in the free arm.

Each table and relation is a permutation. Check two independently
implemented oracles for all keys. Each operation and each composition
must yield every endpoint once. In the first call alone change the key
by one or switch relation. Both must change the final answer. Separately
reorder the first call's table, or switch its relation and use the
unique alternate key reaching the same payload. Both must preserve the
answer. All five inputs have identical length, degree and balanced
endpoints. Separately score AB versus BA on the same starting key at
every depth, splitting equal and different targets. Report both correct
and flips for each contrast. Never condition the denominator on
a model's behavior.

## Attribution and controls

* Score generated final answers, all intermediate answers through stop,
  first failure by hop, eventual correct despite an error and all five
  views correct. Separate exact output from strict all-step success.
* Intervene just before the final call. Supply the true key, its cyclic
  successor, a seeded fixed derangement or zero. Also route by the
  trace head or top native attention, directly extracting the indicated
  raw symbol at each preceding call. Only the final call generates the
  scored answer in these interventions. Report teacher dependence and
  failed controls. No direct extraction counts as neural generation.
* Include exact software execution, constant output, input-blind
  key passthrough and deliberately changed final answer. Check learned
  one-record controls from the same seed. At each neural stage report
  true-symbol margins, symbol accuracy, helper and native location on
  the exhaustive one-hop inputs. Count invalid codes and missing stops.
  Cache deterministic answers by table, order, relation and key once
  per frozen model. Report physical calls, elapsed time, and logical
  work separately. Cached timing is not sequential inference latency.

Primary diagnostic is strict all-step retention at depth two versus
one under free reuse. Report per-seed paired lost and gained groups.
Pursue a separate new-panel replication if a cell attains 90% strict
at depth two in every seed with learned copy positives, solver 100%,
and at least five percentage points over the negative controls. A
gain of at least five points in strict final groups with teacher keys
over free keys warrants a separate routing test. Give descriptive
paired intervals over 24 graph pairs, resampling whole pairs with both
directions and all keys 2,000 times with seed 7610. No significance
claim from searching cells. The validation tables are familiar and
the compositions new. Report each incomplete run. Bound each CPU
assessment to 45 minutes and 16 MB output. No new model checkpoints.
