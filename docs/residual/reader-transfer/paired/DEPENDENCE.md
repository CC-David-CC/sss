# Restrict the input that practice shows is irrelevant

The mask advantage reversed when the task changed. In each of
three controller seeds, exposing only the relevant command gave
**6,816 and 6,864 complete groups out of 6,912** in the two mixed
reader pairings. Exposing only the irrelevant command gave zero.
A mask inferred from practice recovered the same result on a frozen
joint controller without a single further update. This is a change
in the computation supplied at inference. It leaves the trained
weights unchanged.

[Protocol](../DEPENDENCE.md) · [Original controller comparison](COMMANDS.md) ·
[Practice contrasts and oracle](../../../../sss/suites/ascii_school/reader_dependence.py) ·
[Controller and interventions](../../../../sss_integration/reader_dependence.py) ·
[All measurements](dependence1.json) · [Audit](../../../../tools/residual/reader_dependence.py) ·
[Tests](../../../../sss_tests/test_reader_dependence.py)

## Which input matters?

Each of the two downstream requests has an enable bit. When enabled,
its relation depends on the other source's generated symbol. Own uses
the role's own bit and Other uses its neighbor's. Practice covered
00, 01 and 10 on all 144 ordered pairs of symbols. On each role the
procedure changed one bit at a time from 00 and kept it if the target
relation ever changed. These label contrasts are additional practice
supervision. They reveal the input dependence on this noiseless task.

| Task | First role, bit 1 | First role, bit 2 | Second role, bit 1 | Second role, bit 2 |
|---|---:|---:|---:|---:|
|Own|72|0|0|72|
|Other|0|72|72|0|
|Either|72|72|72|72|
|Different|72|72|72|72|

The same frozen 30M [Repeat and Row checkpoints](FANOUT-FRESH.md)
provided two source outputs and two receiving calls. A group
requires all four correct with stops on all eight views for **each**
of the four commands. The scores below hold on every seed. The two
counts in each cell are Repeat then Row and Row then Repeat.

| Training or intervention | Own task | Other task |
|---|---:|---:|
|Own mask|6,816 / 6,864|0 / 0|
|Other mask|0 / 0|6,816 / 6,864|
|Discovered mask|6,816 / 6,864|6,816 / 6,864|
|Joint|0 / 0|0 / 0|
|Joint, apply discovered mask after training|6,816 / 6,864|6,816 / 6,864|
|Joint, apply swapped or closed mask|0 / 0|0 / 0|

For the two directions the paired differences against the wrong
restriction were 6,816 [6,624, 6,912] and 6,864 [6,768, 6,912].
Intervals resample 12 quartets 2,000 times, conditional on fixed
reader checkpoints. Homogeneous Repeat and Row scored 6,912 and
6,768 with discovered inputs. Blind, shifted supervision, swapping
the mask and substituting the previously failed reader each yielded
zero complete groups. The reversal met the predeclared gates.

Without intervention, Joint fit 432/432 practice pairs of decisions
and only 36/144 on withheld 11. Per role, the relevant changes got
72/144 both correct. Flipping the wholly irrelevant bit changed
72/288 decisions incorrectly. The inferred mask restored 144/144
held-out command pairs, all required changes and invariances. A
model trained from scratch under the wrong restriction fit only
288/432 practice pairs. The frozen intervention avoids attributing
this underfit to transfer. Its new inputs coincide with familiar
practice inputs. It requires the externally applied mask.

## Same evidence, conflicting rules

Either enables both roles if either bit is set. Different enables
them if exactly one is set. Both need both bits. The 432 practice
examples are identical under these two rules. At 11, however,
Either enables both and Different enables neither. Only 36/144
symbol pairs require the same pair of relations under both rules.
Use one fit and score it twice. Model and decision digests agree
at every reading.

| Controller seed | Either 11 /144 | Different 11 /144 | Either complete, Repeat then Row | Either complete, Row then Repeat |
|---:|---:|---:|---:|---:|
|7641|108|0|1,704|1,704|
|7642|99|0|1,296|1,272|
|7643|108|0|1,704|1,704|

These are the joint and discovered policies, identical within each
seed. Both solved every practice combination and zero complete
Different groups. The fixed Own mask even gave 144/144 on Either
11 but failed the four-command intersection. Closing both command
inputs gave 144/144 on Different 11 and also failed that intersection.
Selective access alone cannot tell these rules apart on the supplied
evidence. A new practice contrast must separate their predictions.

## Reproduction

Training revision `c450f51`, same 994-parameter controllers, 256
full-batch updates, 864 practice decisions, one CPU thread, PyTorch
2.7.1+cu118. The 45 distinct fits took 15.49 seconds, 17.23 seconds
including discovery and checks. Discovery took 0.63–0.84 ms per
task. Cache and input verification took 11.57 seconds and scoring
109.20 seconds. These are cached costs. The neural inference cost
is in the [fresh panel](FANOUT-FRESH.md). Nine local tests passed.
All twelve original fits matched at every reading. A separate second
run reproduced all 45 fits and interventions except timings.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_dependence sss_integration.test_reader_commands
python -BS -m unittest sss_tests.test_reader_dependence sss_tests.test_reader_commands
python -B -m sss_integration.reader_dependence "$OUT/fits.json"
python -BS -m tools.residual.reader_dependence "$OUT/aggregate.json" --cache "$FRESH_CACHE" --fits "$OUT/fits.json"
python -BS -m tools.residual.reader_dependence docs/residual/reader-transfer/paired/dependence1.json
```
