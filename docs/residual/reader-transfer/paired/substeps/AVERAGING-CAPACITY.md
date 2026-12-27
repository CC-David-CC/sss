# Three 30M readers fit on one RTX 3070

Three full FP32 copies of the 30,451,712-parameter packet reader fit
together on the 8 GiB card. The highest live PyTorch allocation was
1.71 GiB with three separate AdamW histories. One shared AdamW history
peaked at 1.25 GiB. Both measurements cover the actual training steps.

This is a capacity check for [David's proposal](../../UPDATE-AVERAGING.md).
Each run started from scratch and ended after 96 updates. The longer
continuation from trained parents and its generalization tests remain open.

## Matched measurements

|Seed|Averaged|Allocated MiB|Reserved MiB|Seconds|Updates/s|Positions/s|Clips|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Gradient|1284.5|1322.0|16.09|6.14|14,734|288/288|
|7612|Signed change|1753.4|1800.0|18.38|5.27|12,659|288/288|
|7613|Gradient|1284.5|1322.0|18.20|5.36|12,862|288/288|
|7613|Signed change|1753.4|1800.0|21.01|4.70|11,271|288/288|
|7614|Gradient|1284.5|1322.0|22.33|4.39|10,539|288/288|
|7614|Signed change|1753.4|1800.0|19.91|4.86|11,655|288/288|

Seconds includes the first eight warmup updates. Rates use the last 88,
timed with CUDA synchronization on both ends. Each step processes 2,400
positions across 24 presentations of eight distinct requests. These rates
exclude setup, input generation, model checks and archival. Allocated and
reserved are separate CUDA allocator peaks measured from data placement
through the last step. They overlap.

Whole-card samples during the runs peaked at 1,819 MiB for gradients and
2,297 MiB for signed changes. The smallest observed free space was
5,542 MiB. These readings include concurrent desktop graphics. Samples
roughly 0.7 seconds apart can miss short peaks. The test used PyTorch
2.7.1+cu118 and CUDA 11.8, disabled TF32 and capped the allocator at 55%
of the card. Each run used a fresh process. Seed order was 7612, 7613,
7614, testing gradients first except on 7613. The speed ordering reversed
on 7614. Timing on this shared desktop cannot establish a speed winner.

## What ran

For each seed, draw 768 distinct familiar requests from the existing
2,304 training requests. The three copies see the original, shuffled rows
and a consistent renaming of keys, destinations and payloads. The order
of the two operations stays fixed. BA is excluded. The solver verifies
the transformed answers. The three copies share one initialization
and resynchronize after every step. They execute sequentially on one
device and remain resident. No layer recomputation is used here.

Each copy uses the existing Both objective. Clip each gradient separately
at norm one. In the first arm, average the three gradients and step once.
In the second, take three AdamW steps with distinct moment histories,
average their signed changes from the common weights and apply once.
The learning rate falls linearly from 0.0003 to 0.000075. All 1,728
individual gradients in the six runs exceeded the clipping threshold.
Include a pooled clipping control before drawing conclusions about learning.

The two seeds with earlier struggles had different trained parents.
This test does not load any of those parents. The first and last answer
losses in the [aggregate records](averaging-capacity.json) are training
observations from different batches. No validation, blind examples,
promotion decisions or retained model checkpoints enter this screen.

## Reproduce

[Training views](../../../../../sss/suites/ascii_school/reader_averaging.py) ·
[Trainer](../../../../../sss_integration/reader_averaging.py) ·
[Report checks](../../../../../tools/residual/reader_averaging.py)

Use a fresh output directory and one available CUDA device. The commands
below check the published report and run the first pair. Repeat in the
order above with the other two seeds. Preserve each result separately.
The report function accepts a list of all six decoded JSON records.

```sh
python -B -m unittest sss_tests.test_reader_averaging sss_integration.test_reader_averaging sss_tests.test_reader_averaging_report
python -BS -m tools.residual.reader_averaging
export CUDA_VISIBLE_DEVICES=0 CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1
python -B -m sss_integration.reader_averaging 7612 mean_gradient "$OUT/7612-gradient.json"
python -B -m sss_integration.reader_averaging 7612 mean_delta "$OUT/7612-delta.json"
```
