# Values written for another request failed on relation changes

**Neither eligible reader solved any complete family with crossed
requests.** When the writer and reader shared a request, the same
two models solved 47/48 and 48/48 families. The clearest difference
was between changing the key and changing the relation. The first
reader solved 162 of 192 key pairs but just eight relation pairs.
The second solved 171 key pairs and zero relation pairs.

[Design and execution](../CROSSING.md) ·
[Generator](../../../../sss/suites/ascii_school/reader_crossing.py) ·
[Intervention](../../../../sss_integration/reader_crossing.py) ·
[Measurements](crossing1.json) · [Audit](../../../../tools/residual/reader_crossing.py) ·
[Tests](../../../../sss_tests/test_reader_crossing.py) · [Selective rewrite design](../REFRESH.md)

## Can a different request reuse the same stored content?

For example, let A0 ask for one record in the original table and
B1 ask for another in a recoded copy. Keep A0's queries and keys
but read B1's record values throughout the eight blocks. Score the
answer A should give on table 1. Neither correct source answer can
supply it. Use every direction, both orders, both recodings, and
both key and relation changes. A family requires 16 correct answers
including stop.

Row is the 7611 packet reader with native row supervision. Repeat
is the 7311 packet reader with teaching and repeated practice.
Only these two passed the free and same-request prerequisites.
The loss from same request to crossed was 47 families [45, 48]
and 48 [48, 48] on 2,000 paired family draws. Every crossed,
offset, block-four-only and request-only arm scored zero complete
families. No model passed the joint criterion.

| Reader | Free | Same | Crossed | Request only | Offset | Block four | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
|Row|766|766|458|458|9|99|563.3|
|Repeat|768|768|363|363|1|0|565.1|
|7611 packet baseline|65|65|55|55|12|58|532.1|
|7611 sequence baseline|58|58|58|58|0|58|666.1|
|7611 sequence row|56|54|54|51|54|57|629.1|
|7311 packet new stream|60|60|60|60|0|60|595.6|

Counts above are individual answers out of 768. After crossing,
Row got 457 of 764 calls correct when both sources were correct,
Repeat 363 of 768. Both generated every stop. First-symbol margins
averaged +1.18 and −4.26. They reproduced the actual donor output
on 31 and 386 calls. Matching the donor is a failure whenever its
own answer is correct. Moving the donor values over one record or
substituting at only block four gave far fewer correct individual
answers, despite equal scores on complete families.

## Changes and invariance

Entries are both-correct pairs / flips on crossed inputs. The
request-only control changed the writer's request without changing
its codebook and gave the same pair totals in both readers. For
these packet readers the address token cannot access the later
payload. The design uses both codebooks in both directions, so
these two results are related by exchanging codebooks. They do
not count as independent replications.

| Reader | Key /192 | Relation /192 | Payload /384 | Order /384 |
|---|---:|---:|---:|---:|
|Row|162 / 190|8 / 176|170 / 370|205 / 70|
|Repeat|171 / 190|0 / 192|171 / 383|180 / 3|

Repeat changed its answer on **every** relation pair without getting
both answers right on even one. Its low order flip count also hid
many errors. These models can handle a new codebook when the
request is consistent. Their stored values are sensitive to the
request that produced them. This intervention cannot locate the
interference in a specific row. The reader histories differ, and
the 48 families are reused development data.

## Verification

Training parents and checkpoint identities are in [binding](BINDING.md).
Use `1ae8464` for generation and frozen inference and `37cbfda` for
reduction. CPU FP32, two threads, PyTorch 2.7.1+cu118, batch eight.
Seconds include verification, selection of inputs, free generation
and interventions. The diagonal isolation check passed. Reconstructed
shams preserved all generations. The scan solved all 48 families.
Both source-copy rules, blind, constant and shifted controls solved
zero. Eight local checks passed with the report.

```sh
python -BS -m tools.residual.reader_crossing docs/residual/reader-transfer/paired/crossing1.json
python -BS -m unittest sss_tests.test_reader_crossing sss_tests.test_reader_binding sss_tests.test_reader_windows
```
