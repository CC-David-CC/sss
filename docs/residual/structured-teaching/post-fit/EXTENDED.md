# Perfect practice fit after 1,024 epochs

**Neither branch solved a single complete validation group at any of 28 readings.** Both ended with 768/768 repeated practice answers. Continued teaching located the right row on every view of 47/48 groups at the end. It generated just three correct original answers. Answer-only full tuning generated two. Neither met the sustained 24-group criterion or showed a late rise. The paired result for strict success at both 92,160 and 98,304 was zero for both, zero exclusive to either and 48 for neither.

[Design](EXTENSION.md) · [Earlier comparison](README.md) · [Generator](../../../../sss/suites/ascii_school/structured_teaching.py) · [Runner](../../../../sss_integration/structured_extension.py) · [Both trajectories and archive receipts](extended.json) · [Audit](../../../../tools/residual/structured_extension.py) · [Regression](../../../../sss_tests/test_structured_extension.py)

## After the first 512 epochs

Seed 7310, 30,451,712 parameters, 24 records per table. Both branches descend from the same taught 768-update model. Teaching keeps the objective and AdamW state. Full tuning removes the hint loss and resets AdamW once at that fork. These results cannot isolate those changes. Each entry gives practice fit out of 768, free original answers out of 48, then original answers retained from the preceding reading out of 48. The last column counts complete families located by the taught helper. The full-tuning helper scored zero throughout this extension.

| Update | Teaching | Full tuning | Taught locator /48 |
|---:|---:|---:|---:|
|49,152|768 / 4 / 3|767 / 7 / 0|48|
|55,296|768 / 3 / 2|766 / 6 / 3|48|
|61,440|768 / 4 / 3|768 / 4 / 2|48|
|67,584|768 / 2 / 1|768 / 4 / 4|48|
|73,728|765 / 3 / 1|768 / 4 / 3|48|
|79,872|766 / 4 / 2|767 / 5 / 1|48|
|86,016|768 / 4 / 1|768 / 2 / 1|48|
|92,160|768 / 2 / 0|768 / 1 / 1|48|
|98,304|768 / 3 / 1|768 / 2 / 1|47|

Both generated 12 distinct original responses at the endpoint. Changing key, relation or needed fact gave **zero both-correct pairs** for each edit and arm. Shuffling row order flipped 43 and 44 answers, leaving only one and zero pairs correct. Irrelevant changes flipped six and twelve. Forcing the correct versus wrong row gave 2 versus 2 correct originals under teaching and 5 versus 3 under full tuning. The independent solver passed all 48 groups. Constant, blind, changing-wrong and both permutation controls passed none. The [learned copy positives](../README.md) are a separate easier task. This single repeat stream shows severe order sensitivity after practice fit. It cannot predict outcomes on other seeds or new training tables. The [next fixed block](CONTINUATION.md) retains this result regardless of later changes.

## Reproduction and costs

Use training revision `f1377f7`, audit `6a523cb`, the [same GPU settings](README.md) and PyTorch 2.14.0+cu132. Run continued teaching first. Each rebuilt trajectory matched all 20 earlier model identities and comparable observations before extending. Each saw 786,432 presentations and 78,643,200 input positions in total. We streamed the endpoint to a new private archive with the checkpoint descriptor option, verified its size and SHA256 against the in-memory receipt and kept the originals intact. With sufficient space the file option below produces a local checkpoint. For reduction supply each independently checked archive receipt as one line containing SHA256, byte count and archive seconds in the named order.

| Seconds | Teaching | Full tuning |
|---|---:|---:|
|Setup including initial restart|17.39|17.39|
|Replay through 49,152 including setup and probes|767.17|766.05|
|Update time through 49,152|686.00|684.78|
|Total update time|1370.16|1372.85|
|Through last probe including replay|1476.91|1479.72|
|Prepare and verify snapshot|0.583|0.591|
|Write to stream|0.195|0.191|
|Transfer and archive verification|9.693|15.998|

The elapsed rows overlap. Generation, fit, hashing, earlier measurement checks and reporting share the non-update time. Generation alone was not timed. Peak allocation was 804,637,696 bytes for both. Each retained zero strict groups per second and per input position. Shared-device times exclude external preflight. This uses repeated validation only.

```sh
mkdir "$OUT/results"
for arm in continue full_ft
do
  python -Bu -m sss_integration.structured_extension "$OUT/results/$arm.jsonl" "$arm" --device cuda --checkpoint "$OUT/$arm.pt"
done
# After independent archival and verification, provide $OUT/{continue,full_ft}.archive.
python -BS -m tools.residual.structured_extension "$OUT/extended.json" --source "$OUT"
python -BS -m tools.residual.structured_extension docs/residual/structured-teaching/post-fit/extended.json
python -BS -m unittest sss_tests.test_structured_extension sss_tests.test_structured_postfit
python -B -m unittest sss_integration.test_structured_extension sss_integration.test_structured_continuation
```
