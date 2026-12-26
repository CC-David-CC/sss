# The 2,048-epoch comparison

At 196,608 updates both 30,451,712-parameter packet models solved
768/768 practice questions. **Neither solved a complete validation
group at any of the 44 readings.** The taught model had 32 readings
at or above 95% practice fit, the full-tuned model 34. All 48 families
failed the paired retention criterion at 190,464 and 196,608 for both
arms. No first or sustained transfer crossing occurred. Both added
zero retained groups per second and per input position.

[Schedule and commands](BLOCKS.md) · [Earlier fork](CONTINUED.md) · [Generator](../../../../sss/suites/ascii_school/structured_teaching.py) · [Checks](../../../../sss_tests/test_structured_continuation.py) · [Both histories and seals](pair196608.json) · [Audit](../../../../tools/residual/structured_continuation.py)

## Another 512 passes over the same practice tables

Seed 7310. The columns give practice fit out of 768, whole original
validation answers out of 48 and how many of those were also correct
at the preceding measurement. Full tuning switched off the hint loss
and reset AdamW at 768. Neither branch changed settings again.

| Update | Teaching fit | Correct | Retained | Full tuning fit | Correct | Retained |
|---:|---:|---:|---:|---:|---:|---:|
|147,456|768|1|1|768|3|2|
|153,600|767|7|1|768|3|2|
|159,744|768|3|2|766|5|1|
|165,888|768|5|2|765|2|0|
|172,032|766|5|2|768|4|1|
|178,176|768|3|1|768|2|2|
|184,320|768|4|2|768|4|2|
|190,464|768|5|1|768|4|3|
|196,608|768|3|1|768|4|2|

At 153,600 teaching gained six correct originals. At the next reading
it lost five of seven. From 190,464 to 196,608 it gained two and lost
four. Full tuning stayed at four correct originals but replaced two.
The taught helper located the right row across all views for 48/48
groups at each of the eight added readings. The full-tuning helper
did this for zero. Both generated 12 distinct original answers at
the end. Their final top attention matched the relevant row twice
and once, respectively. Forcing the correct versus the wrong read
yielded five versus six correct originals with teaching and three
versus three with full tuning. Both lost every previously correct
original under the correct read.

| Edit at 196,608 | Teaching both / flips | Full tuning both / flips |
|---|---:|---:|
|Key|0 / 21|1 / 27|
|Relation|0 / 14|0 / 17|
|Needed fact|0 / 10|0 / 17|
|Row order|0 / 40|0 / 42|
|IDs|1 / 16|2 / 22|
|Irrelevant fact|2 / 10|2 / 14|
|Alternative path|1 / 20|2 / 25|

Every row counts 48 pairs. The independent solver passed all groups.
The blind, constant, changing-wrong and permutation controls passed
none. The separate [learned copy checks](../README.md) address an
easier task. This describes one seed on repeated development data.
The two training changes at the fork remain confounded. No time bound
on future learning follows. The next locked block runs through 245,760.

## Incremental costs and verification

Use `b6f919c` with the preceding 147,456 report as input and the
[fixed commands](BLOCKS.md), PyTorch 2.14.0+cu132, FP32, batch eight.
The [parent digest](CONTINUED.md) is pinned by the regression.
Each branch added 39,321,600 input positions. Elapsed through the probe
includes restoration, checks and training. The three checkpoint costs
follow the probe. Peak allocation was 804,637,696 bytes per arm.
Independent verification matched both 365,490,899-byte streams.

| Seconds | Teaching | Full tuning |
|---|---:|---:|
|Restore|11.78|11.76|
|Boundary|11.65|11.68|
|Split replay|1.77|1.77|
|Updates|678.70|684.75|
|Elapsed through probe|729.41|735.62|
|Prepare|0.524|0.540|
|Stream|0.185|0.183|
|Archive and verify|15.560|19.739|

```sh
D=docs/residual/structured-teaching/post-fit
python -BS -m tools.residual.structured_continuation "$D/pair196608.json" --previous "$D/pair147456.json"
python -BS -m unittest sss_tests.test_structured_continuation sss_tests.test_structured_extension
```
