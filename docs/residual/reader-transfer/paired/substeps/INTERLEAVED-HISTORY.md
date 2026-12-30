# Which groups stayed correct across four readings?

The [main comparison](INTERLEAVED-73728.md) follows the
[registered decisions](../../SUBSTEPS-INTERLEAVED-EXTENSION.md).
This extra [count table](interleaved-history.csv) answers a narrower
question about the same saved measurements. It requires no further training
or model calls. We added this analysis after seeing earlier results.

## Why count again?

Say a reader passes one group at the first check, two at the next,
and one at the last. Each pair of adjacent checks shares one passing
group. It could be the same group both times. It could also be two
different groups. The two overlaps alone cannot distinguish those cases.

The registered analysis uses bounds. If each adjacent pair shares
L and R successes and the middle reading has M successes, at least
max(0, L + R − M) and at most min(L, R) passed all three readings.
The new table directly counts each pattern across four saved readings.
It leaves the registered bounds and threshold unchanged.

## Read a row

Each row fixes the architecture, seed, development panel, instruction
family and method. The groups are the 576 withheld BA starts or 1,728
familiar starts on that panel. A pass requires the original and all
five edits. With two requests it also requires both correct stopped
answers on each version. The caller provides the instructions.

The columns from `pass_0000` to `pass_1111` are mutually exclusive.
Their four positions refer in order to **36,864, 49,152, 61,440 and
73,728 updates**. A one means that the group passed that reading.

| Quantity | Groups counted |
| --- | --- |
| `before`, `anchor`, `middle`, `end` | All successes at each of the four readings |
| `prior_kept`, `first_kept`, `last_kept` | Successes shared by each consecutive pair |
| `anchor_new` | Failed at 36,864 and passed at 49,152 |
| `new_through_middle` | Those new groups also correct at 61,440 |
| `new_through_end` | Those new groups correct again at both later readings, pattern 0111 |
| `all_three` | Passed at 49,152, 61,440 and 73,728, patterns 0111 and 1111 |
| `lost_then_back` | Passed at 49,152, failed at 61,440 and passed at 73,728, patterns 0101 and 1101 |
| `all_four` | Passed on all four readings, pattern 1111 |
| `chain` | SHA-256 of the four concatenated checkpoint hash strings in chronological order |

The readings are 12,288 updates apart. A group could fail and recover
between them. This analysis cannot establish uninterrupted performance
or the exact time of first acquisition.

## Reproduce locally

From the repository root, run the [synthetic tests](../../../../../sss_tests/test_reader_call_history.py)
and check the published counts against the individual reports.

```sh
D=docs/residual/reader-transfer/paired/substeps
python3 -BS -m unittest sss_tests.test_reader_call_history
python3 -BS -m tools.residual.reader_call_history --check "$D/interleaved-history.csv"
```

These checks reconstruct the table from the 16 bins in each row,
verify every marginal and adjacent overlap, compare the checkpoint
identities and test the bounds. The public reports alone cannot
reconstruct which individual groups passed all four checks.

With access to the private replay outputs, run the
[extractor](../../../../../tools/residual/reader_call_history.py)
once per reader, passing four directories in chronological order.
Each directory contains the original `run.json` and compressed endpoint
probe from the [same run](../../SUBSTEPS-INTERLEAVED-REPLAY.md).
Set `OUT` to a private output directory outside the checkout.

```sh
python3 -IBS tools/residual/reader_call_history.py --extract \
  "$AT_36864" "$AT_49152" "$AT_61440" "$AT_73728" > "$OUT/$SEED-$ARCH.json"
```

Then use Bash to join the six aggregate count files in seed order.

```bash
python3 -BS -m tools.residual.reader_call_history --join \
  "$OUT"/{7612,7613,7614}-{packet,sequence}.json |
  cmp - "$D/interleaved-history.csv"
```

The extractor checks saved probe digests, common panel ordering,
reader identity, parent checkpoints and boundary model digests.
Only counts and checkpoint identities leave this step. No membership
lists, evaluation records or weights are needed for the public checks.
