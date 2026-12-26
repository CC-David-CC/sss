# What changed when the row hints stopped?

**The original row readout failed on the evolving features. The
updated readout still located every requested row on the stored
features.** In this 30,451,712-parameter packet run the helper's loss
of accuracy followed a change in its inputs. The experiment cannot
determine whether the information disappeared from the network or
became inaccessible to these particular readouts.

[Design](PROTOCOL.md) · [All readings](switch.jsonl) ·
[Runner](../../../../sss_integration/structured_switch.py) ·
[Checks](../../../../sss_integration/test_structured_switch.py) ·
[Reduction](../../../../tools/residual/structured_switch.py) ·
[Regression](../../../../sss_tests/test_structured_switch.py)

## Location after step 768

Each entry counts the 48 validation groups where the auxiliary row
prediction was correct for the original and all seven edits. The first
four rows share the same taught 768-step model and subsequent inputs.
The never-taught baseline starts from the same random initialization
and has its own 768-step checkpoint. No independent test panel here.

| After 768 | AdamW | 768 | 769 | 772 | 784 | 832 | 896 | 960 | 1152 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Keep teaching | Carry |48|48|48|46|46|47|48|47|
| Keep teaching | Reset |48|48|48|46|40|48|47|46|
| Remove teaching | Carry |48|48|48|47|6|0|0|0|
| Remove teaching | Reset |48|48|48|21|0|0|0|0|
| Never taught | Carry |0|0|0|0|0|0|0|0|

The first observed loss of at least three groups that persisted to
the next measurement came at 784 with reset and 832 with carry after
removal. Reset with continued teaching lost eight at 832 but recovered
all eight by 896. The never-taught arm had no initial success to lose.

For both removal arms the frozen head on current features gave exactly
the counts above at all eight readings. Conversely the current head on
the original features scored 48 throughout. At 1,152 the relative
change in the helper weight norm measured as norm of the difference
divided by starting norm was 0.01121 with carry and 0.00114 with reset.
The interventions preserve the trunk's tied input embeddings. The
conditional stop uses the first token predicted by the crossed model.

## Helper losses and free answers

Final-stage helper loss is row cross entropy plus the mean of the key
and relation binary losses. Each entry gives loss on 768 fixed practice
originals followed by loss on 48 validation originals. The four taught
prefixes start at 0.01441 / 0.02016. All four stages, the three
components, interval training losses and the crossed readouts appear
in the aggregate file.

| After 768 and AdamW | 784 | 832 | 896 | 1152 |
|---|---|---|---|---|
| Keep, carry |0.0755 / 0.0713|0.0236 / 0.0403|0.0195 / 0.0225|0.0460 / 0.0339|
| Keep, reset |0.0858 / 0.0398|0.0694 / 0.1286|0.0046 / 0.0030|0.0018 / 0.0039|
| Remove, carry |0.0241 / 0.0075|2.6473 / 2.3146|9.3429 / 9.4628|8.6955 / 9.2993|
| Remove, reset |1.4160 / 1.5837|8.3634 / 8.8700|3.4644 / 3.4278|4.9142 / 5.3900|
| Never taught |4.0460 / 4.0563|4.0145 / 4.0166|4.0244 / 4.0255|4.0265 / 4.0209|

At 1,152 free original answers in table order were 4, 2, 3, 4 and 7
of 48. None solved a key contrast. Key changes flipped 9, 11, 10,
2 and 6 answers respectively. Irrelevant edits flipped 0, 0, 1, 0
and 7. None passed a strict group, including with either crossed
readout at that endpoint. The shared taught prefix had zero correct
originals at 768. There was no demonstrated whole-answer ability
there to forget. Software extraction from the helper solved 47, 46,
0, 0 and 0 groups at 1,152. Oracle extraction passed all groups.
Constant, input-blind and dynamic wrong controls passed zero groups.
See the [learned copy controls](../README.md) and separate [longer
taught comparison](../post-fit/README.md).

The never-taught 12,288-step run first reached 95% practice fit at
6,144 and finished at 760/768 with three correct validation originals,
zero strict groups and zero strict helper locations. All five near-switch
runs cost 77.0–78.2 measured seconds each. The independent baseline
cost 226.9 s. No conclusions about later ceilings, other seeds or the
value of teaching follow from one switch on this development set.

## Local replay

Use the [same environment](../full-tuning/README.md) and
`SSS_RELEASE_GRADS=1` with expandable segments. A first switch
attempt using `361e471` reached step zero and ran out of the capped
allocation before the 96 reading. We kept it separate. Revision
`5fe85c6` gathers batches on demand and completed with the same 0.0081
allocator cap. The never-taught long control used the unchanged delayed
runner from `361e471`. Replays check calibration, both shared anchors
and ordinary generation against the uncrossed computation. Keep OUT
private, including the individual correctness masks.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 SSS_RELEASE_GRADS=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
python -B -m unittest sss_integration.test_structured_switch
python -Bu -m sss_integration.structured_delayed "$OUT/base.jsonl" packet_off --device cuda
for arm in continue loss_only restart_taught full_ft packet_off
do
  python -Bu -m sss_integration.structured_switch "$OUT/$arm.jsonl" "$arm" --device cuda
done
python -BS -m tools.residual.structured_switch "$OUT/switch.jsonl" --sources "$OUT" "$OUT/base.jsonl"
python -BS -m tools.residual.structured_switch docs/residual/structured-teaching/switch/switch.jsonl
python -BS -m unittest sss_tests.test_structured_switch
```
