# High practice fit through 49,152 updates

**Neither arm solved a complete validation group at any of the 20
readings.** In the [locked comparison](../full-tuning/POST-FIT.md),
all 48 families therefore failed the joint criterion at 43,008 and
49,152 in both arms. Neither reached the two-reading 50% threshold.
This is a single repeated-practice seed on development data. It leaves
open whether other seeds, longer budgets or changed teaching can work.

[Aggregate measurements](pair.json) · [Audit](../../../../tools/residual/structured_postfit.py) ·
[Tests](../../../../sss_tests/test_structured_postfit.py) · [Next fixed budget](EXTENSION.md)

Seed 7310 used the same 30,451,712-parameter packet model, 24 records,
eight examples per update and full gradients. Both arms started with
768 taught updates. Continue kept row teaching and AdamW. Full tuning
optimized only answer and stop over all parameters with a fresh AdamW.
This joint change cannot isolate either component. See the
[shorter factorial controls](../full-tuning/README.md).

## After the original schedule

Fit counts all 768 repeated practice originals. Answer counts whole
validation originals through stop out of 48. Location requires the
auxiliary head to identify the row on all eight views of each family.
Strict answer groups remained at zero even when location was perfect.

| Update | Continue fit | Answer | Location | Full tuning fit | Answer | Location |
|---|---:|---:|---:|---:|---:|---:|
|12288|761|6|48|733|4|0|
|15360|752|2|46|760|7|0|
|18432|760|4|48|738|4|0|
|21504|725|1|48|765|3|0|
|24576|763|3|48|745|2|0|
|30720|767|3|48|765|4|0|
|36864|763|6|48|767|3|0|
|43008|767|4|48|765|2|0|
|49152|768|4|48|767|7|0|

The first observed 95% practice crossings were 12,288 and 9,216
respectively. Practice fit subsequently regressed, including to
725/768 at 21,504 with teaching. Neither arm showed sustained transfer
after the crossings. On the final key change the continued learner
flipped 21 answers and never got both answers right in the same
family. Full tuning flipped 23 and solved one pair. They generated
12 and 10 distinct original responses. A single constant prediction
cannot explain these failures. Forcing correct versus wrong support
gave 0 versus 2 correct originals for continuation and 2 versus 3 for
full tuning. The intervention provides no positive rescue here.

The independent solver passed 48 groups. Constant, blind, changing-wrong
and permuted evidence passed zero at both endpoints. The [copy checks](../README.md)
test the easier task separately. No protected assessment entered this
comparison.

## Reproduction and cost

Use the [pilot environment](../full-tuning/README.md) and the
[post-fit commands](../full-tuning/POST-FIT.md) with the controller's
`6dfa23c` training logic and the memory housekeeping in `3746254`.
Use deterministic FP32 with `SSS_RELEASE_GRADS=1` and
`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`. The shared GPU
wrapper tightened the process allocator limit to 0.0081 of device
memory. Every earlier model digest and all comparable readings matched
the 12 pilot anchors per arm, including the switch and regressions.
The run order was continued teaching then full tuning.

Each replay covered 393,216 examples and 39,321,600 input positions.
Update times were 679.9 and 680.2 s. Total measured times through the
last probe were 760.3 and 760.8 s. Peak allocated GPU memory was
804,637,696 bytes in each. These include replay from initialization,
exclude external launch checks and archival, and give zero sustained
strict groups per second. Shared service timing limits comparisons.
The audit at `d06f196` reduces the two private files. Verify the public
pair and pinned regression at this report revision.

```sh
python -BS -m tools.residual.structured_postfit "$OUT/pair.json" --paths "$OUT/continue.jsonl" "$OUT/full_ft.jsonl"
python -BS -m tools.residual.structured_postfit docs/residual/structured-teaching/post-fit/pair.json
python -BS -m unittest sss_tests.test_structured_postfit
```
