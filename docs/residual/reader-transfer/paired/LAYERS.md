# When can a frozen reader use its own decision?

On the two packet readers with copy exposure, applying the reader's
final choice in **only the first four blocks** of a second pass recovered
all the strict successes of applying it throughout. Applying it only
in the last four recovered none. The first pass never solved an entire
group. Each result below comes from one checkpoint on a known development
panel. Neither architecture nor teaching is isolated across these seeds.

[Protocol](../LAYERS.md) · [Generator and oracle](../../../../sss/suites/ascii_school/reader_mixed.py) · [Interventions](../../../../sss_integration/reader_layers.py) · [Endpoint identities](ground1.jsonl) · [Prior assessment](mixed1.jsonl) · [Measurements](layers1.jsonl) · [Audit](../../../../tools/residual/reader_layers.py) · [Tests](../../../../sss_tests/test_reader_layers.py)

## Choice timing and conflicting instructions

Each count requires seven correct generations including stop, out of 192
groups with a base and an additional value competing. Early and late
force one half and leave the rest untouched. In conflict runs the
remaining half **forces the opposite choice**. First and last specify
which half receives the reader's own choice. The last column gives the
paired late minus early change and a descriptive 95% interval over 2,000
resamples of 12 unordered value pairs, conditional on this reader.

| Reader | Copy exposure | Soft all | Hard all | Early | Late | First | Last | Oracle all | Change [interval] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
|7511 sequence taught|Yes|0|0|0|0|0|0|0|0 [0, 0]|
|7511 sequence taught|No|0|0|0|0|0|0|0|0 [0, 0]|
|7512 packet taught|Yes|166|170|170|0|170|0|192|−170 [−192, −132]|
|7512 packet taught|No|0|0|0|0|0|0|0|0 [0, 0]|
|7513 packet answer only|Yes|74|192|192|0|190|0|192|−192 [−192, −192]|
|7513 packet answer only|No|0|0|0|0|0|0|0|0 [0, 0]|

Moving the intervention from early to late retained and gained zero
groups in every row. Losses were 170 and 192 on the grounded packet
readers and zero elsewhere. Reversed decisions in either half alone,
all-layer reversal, wrong oracle and constant first-row choice all
scored zero throughout. Forcing the opposite late read after a helpful
early read cost two groups on 7513. There was little evidence of
destruction by the late read relative to the cost of missing early
access. Only grounded 7513 passed the [local gate](../LAYERS.md).
This does not establish necessity during ordinary generation.

## Demand and cost

Each pair gives early / late. Base and additional count correct originals
out of 96 each. Switch and order require both original and edited answers
correct out of 192. Costs are CPU wall seconds. Choose is the initial
decision, decode is the second pass. Total includes all conditions and
integrity checks. No blocks were skipped.

| Reader with exposure | Base | Additional | Switch | Order | Choose s | Decode s | Total s |
|---|---:|---:|---:|---:|---:|---:|---:|
|7511|80 / 84|44 / 12|72 / 0|72 / 72|6.75|14.56 / 14.58|200.23|
|7512|90 / 96|96 / 0|180 / 0|184 / 96|7.23|14.69 / 14.66|201.85|
|7513|96 / 96|96 / 4|192 / 8|192 / 96|7.18|15.04 / 14.86|206.09|

The matched unexposed readers took 197.92, 204.15 and 204.96 seconds.
The [full records](layers1.jsonl) include the same breakdown for all
controls. The 7511 sequence reader failed the oracle check even with
exposure. Its strict floor cannot resolve timing. Test other seeds and
independent content before simplifying the reader.

## Reproduction

Use [the original mixed assessment](MIXED.md) at `e60456d` and its
individual compact JSON lines with trailing newline. For each of the
six readers hash its own file and follow [the layer commands](../LAYERS.md)
at `c9f6d90` with PyTorch 2.7.1+cu118 on CPU, two threads, FP32 and
batch 64. All seven reference outcomes including per-demand originals
replayed exactly. At this report revision use an empty output target
for reconstruction, or omit the first command to check the public file.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_layers "$OUT/layers1.jsonl" "$D" --block 1 --source "$OUT"
python -BS -m tools.residual.reader_layers "$D/layers1.jsonl" "$D" --block 1
python -BS -m unittest sss_tests.test_reader_layers sss_tests.test_reader_mixed
python -B -m unittest sss_integration.test_reader_layers
```
