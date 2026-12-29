# How to read the two-spelling comparison

The [protocol](SUBSTEPS-PREFER.md) fixes which states, requests and checks
belong in the comparison. The [summary](../../../tools/residual/reader_prefer_summary.py)
first requires all 18 frozen states and their verified
[rehearsal](SUBSTEPS-REHEARSE.md) parents. A missing state leaves the full
comparison open.

## What did the selector do?

The input table has two equivalent spellings. Direct always uses the
original and Global always exchanges A and B. Caller exchanges BA only,
including when an edit changes the program. Prefer selects the more
probable of the two generated answers, including their second tokens.
Reverse takes the less probable answer. Both stay with the original on
an exact tie. Oracle gets to see which generated answer is right.

Each row of a program comparison covers 96 starts within one seed,
history, panel and checkpoint. Exact requires both the symbol and the
stop on the original. Strict requires that pair to be right across all
six views. Several groups can reuse the same request. The panels and
checkpoints are repeated measurements of the same trained readers.

The [tables](../../../tools/residual/reader_prefer_tables.py) retain the
following counts, each under the `prefer-` prefix.

| CSV | Rows | What to compare |
| --- | ---: | --- |
| readings | 720 | Five executable rules, with symbols, stops, exact and strict answers, row heads and their intersection with exact answers |
| choices | 144 | Votes on originals, identical replies, disagreements and correctness when only one spelling works |
| pairs | 1,440 | Prefer against each alternative, including Oracle, on the same starts |
| rotations | 5,184 | Every shift of the decisions across tables or keys |
| controls | 576 | Strongest shift, mean, ties and headroom to Oracle for each axis |
| decisions | 36 | Whether each seed and panel improves on BA and what it costs on AA, AB or BB |
| gates | 6 | How many of the six comparisons pass for each history and step |
| snapshots | 3 | Which findings hold at both steps for each history |
| cost | 18 | Time in seconds and peak allocated bytes once per restored state |

In choices, `stay` means the original had strictly lower cost.
Ties add to the number actually kept. Among the cases with just one
correct answer, `choose_right` and `choose_wrong` count strict votes.
The two `tied` columns count what keeping the original did on ties.
These four columns must sum to `direct_only + global_only`.

In pairs and rotations, gains and losses are from the other rule to
Prefer. For example, if Prefer gets 63 right, Direct gets 31 and
25 are common, there are 38 gains and six losses. Their net is 32.
A positive difference can conceal many losses.

In controls, divide `sum_scores` and `gap_sum` by `count` to obtain
the mean score and mean advantage over rotated decisions. Each
`top_gap` compares Prefer with the best shift of that kind.
A positive mean gap and a zero top gap fail the strict check. A tie
at a perfect score leaves no room for a strict win. A large gap from
Oracle means that a better choice could still help.

## How far does the result go?

Read BA improvement and sensitivity to individual questions separately.
Each requires both exact and strict wins on all six seed and panel
comparisons. `specific` requires positive top gaps on both axes.
Familiar harm means **any** net decrease on a familiar program and
measure. Even without a net decrease, inspect individual losses.
The two snapshots may differ and neither fills in the time between
them. The same aggregate finding could involve different questions.

The cost table includes generating each version, computing the choice
and checking the outputs. The two panels share setup and state loading.
Do not sum overlapping subtotals into elapsed time. The individual
passes here do not measure a deployed router. Any extra attempts or
time outside this measurement interval must be reported separately.

## Reproduce locally

The [tests](../../../sss_tests/test_reader_prefer_tables.py) use synthetic
cases, including a fixed preference that gets every answer right and
fails both rotation checks. With verified reports present the second
command checks the nine CSVs byte for byte.

```sh
python3 -BS -m unittest sss_tests.test_reader_prefer_tables
python3 -BS -m tools.residual.reader_prefer_summary
```

Use `--write` for initial generation only. The writer refuses to
replace an existing result.
