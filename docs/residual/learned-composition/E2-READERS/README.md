# E2 | What can the frozen readers do before learning a caller?

We restored the three P4 field readers at 49,152 updates. Each has 30,451,712 parameters. Each practiced single reads for 12,288 updates and field selection for 36,864. None received composition training. The historical [field results](../../reader-transfer/paired/substeps/P4-49152.md) supply an independent check.

## Single requests on fresh tables

The value, destination and next-key columns count the correct symbol with a stop. On conflict groups, destination and next key differ. Both fields must be right across all five views for a strict success.

| Seed | Value /1,152 | Destination /1,152 | Next key /1,152 | Both fields on conflicts | Strict conflicts |
|---|---:|---:|---:|---:|---:|
| 7612 | 1152 | 1151 | 1150 | 1069/1072 | 1057/1072 |
| 7613 | 1152 | 1152 | 1152 | 1072/1072 | 1072/1072 |
| 7614 | 1152 | 1152 | 1152 | 1072/1072 | 1072/1072 |

## What changes when the caller supplies B followed by A?

Each column is out of 576 BA groups per seed and panel. The native reader answers in one request. The supplied loop requests the next key and then the value. It uses the emitted key. A strict path needs both stopped calls correct in all six views. Shifting adds one to the emitted key modulo twelve. The shifted column scores the original final answers only.

| Seed | Panel | Native originals | Native strict | Supplied final | Supplied strict paths | Shifted final |
|---|---|---:|---:|---:|---:|---:|
| 7612 | validation | 46 | 0 | 576 | 572 | 0 |
| 7612 | fresh | 52 | 0 | 576 | 571 | 0 |
| 7613 | validation | 52 | 0 | 576 | 576 | 0 |
| 7613 | fresh | 53 | 0 | 576 | 576 | 0 |
| 7614 | validation | 52 | 0 | 576 | 576 | 0 |
| 7614 | fresh | 53 | 0 | 576 | 576 | 0 |

## Replay cost

Times are seconds on a Tesla P4. Ingest includes setup of the network and loading the sealed weights. Replay includes the complete original evaluation. The supplied-loop scores are joins of recorded free calls. Online timings and learned control are separate experiments.

| Seed | Free calls | Setup | Ingest | Replay | Allocated peak MiB | Reserved peak MiB |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 38412 | 1.77 | 3.70 | 450.00 | 348.49 | 486.00 |
| 7613 | 38412 | 1.89 | 3.75 | 449.49 | 348.49 | 486.00 |
| 7614 | 38412 | 1.89 | 3.70 | 449.60 | 348.49 | 486.00 |

[All instruction counts and fingerprints](controls.json) · [Replay steps](../REPRODUCE.md)
