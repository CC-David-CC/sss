# When the selected symbol is unfamiliar

**All three answer-only packet readers placed their highest final
attention on the requested row across all 48 unseen-symbol groups.**
Extracting from that row in software solved all groups. Ordinary
generation yielded zero correct originals. Even requiring the model
to choose between the two visible symbols and then emit stop solved
zero complete groups.

[Diagnostic design](../INTERFACE.md) · [Measurements](interface.jsonl) ·
[Interventions](../../../../sss_integration/reader_interface.py) ·
[Audit](../../../../tools/residual/reader_interface.py) ·
[Regression](../../../../sss_tests/test_reader_interface.py)

These are the original frozen [paired endpoints](README.md) on
**validation**. Use seeds 7411, 7412 and 7413 in order. Counts require
all seven views. The first column is a separate reference of 192 groups
on familiar symbols. All others use 48 groups on three unseen symbols.
Recode replaces the three inputs with familiar IDs and maps the output
back. All three rotations gave the same counts. Native and auxiliary
are software extractions from raw inputs, with a supplied stop.

| Reader | Familiar /192 | Raw /48 | Recode /48 | Native /48 | Auxiliary /48 |
|---|---|---|---|---|---|
|Sequence copy|192, 192, 192|0, 0, 0|48, 48, 48|—|—|
|Packet copy|192, 192, 192|0, 0, 0|48, 48, 48|—|—|
|Sequence taught|52, 70, 62|0, 0, 0|4, 16, 20|0, 0, 4|32, 12, 0|
|Sequence answer only|0, 8, 0|0, 0, 0|0, 4, 0|0, 0, 4|0, 19, 0|
|Packet taught|192, 192, 120|0, 0, 0|48, 48, 24|0, 48, 48|0, 48, 12|
|Packet answer only|192, 108, 192|0, 0, 0|48, 48, 48|48, 48, 48|12, 12, 0|

The broken decoder solved zero groups throughout. On raw unfamiliar
inputs both higher and lower restricted choices solved zero groups in
every two-record run, with no ties. For the answer-only packet readers
the higher choice got 23, 22 and 24 original answers through stop, the
lower choice 25, 26 and 24. A restriction can recover occasional
originals without reliable selection across edits. All matched oracle
extractions passed and wrong-row extractions missed every original.

Both copy cells met the recoding and reference requirements. Among
two-record cells only answer-only packet training met the recoding
margin in every seed. Its 7412 endpoint passed 108/192 familiar
validation groups, below the required 183. The three recoded familiar
IDs use a subset of familiar pairs. A working subset can coexist with
errors elsewhere. No two-record cell passed the complete diagnostic
gate. Native attention plus software extraction does not establish how
the model would use the selected value. The external mapping supplies
the alphabet. [Copy grounding](../PORTS.md) tests whether learning to
emit these symbols separately suffices without a mapping at inference.

## Local replay

Use the original private OUT from the [paired instructions](README.md).
Run diagnostic revision `47c50f7` with PyTorch 2.7.1+cu118 on CPU and
two threads, without an optimizer. The runner checks all raw stage
counts against training-time GPU evaluation, including edit responses,
and checks checkpoint and final model identity again. Some CPU probes
shared cores. Do not compare their elapsed times. The report revision
adds the aggregate audit and checks all 18 identities and panels.

```sh
mkdir "$OUT/interface-cpu"
for seed in 7411 7412 7413
do
  for cell in sequence_copy packet_copy sequence_on packet_on sequence_off packet_off
  do
    OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python -B -m sss_integration.reader_interface "$OUT" "$OUT/interface-cpu/$seed-$cell.json" --device cpu --seed "$seed" --cell "$cell"
  done
done
python -BS -m tools.residual.reader_interface "$OUT/interface.jsonl" --source "$OUT/interface-cpu"
python -BS -m tools.residual.reader_interface docs/residual/reader-transfer/paired/interface.jsonl
python -BS -m unittest sss_tests.test_reader_interface
python -B -m unittest sss_integration.test_reader_interface
```
