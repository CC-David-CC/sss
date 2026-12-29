# Which answers stayed correct?

Read one card at a time. Its two lines start at the same saved
reader. Each card compares 3,072 more updates on the same batches.
The top plot shows the score at each check. The lower plot counts
starts that stayed correct at every check since the fork.

Both plots use 96 starts. If the reader passed none at the fork,
it had no successes to protect. Its upper plot can rise as it
learns. Its lower plot must stay at zero. A square inside a circle
shows equal counts. To see if these were the same successes,
read the [partition table](SUBSTEPS-KEEP-TABLES.md).

The final difference in scores is Keep minus Discard. Three
signed differences account for that change.

- **Held** counts starts that stayed correct across all nine checks.
- **Back** counts starts correct at the fork and again now after
  at least one observed miss.
- **New** counts starts missed at the fork and correct now. They
  could have changed more than once since the fork.

For example, a gain of six held and a loss of six returns can leave
the score tied. The [comparison rules](SUBSTEPS-KEEP-GATES.md)
test continuous success separately from current performance.
The first gap spans one update and the last spans 1,536. The
plots show the checks at equal spacing. A dip between them can
go unseen.

## Draw from the verified progress table

After reproducing the tables, run the [figure builder](../../../tools/residual/reader_keep_curves.py)
from the repository root.

```sh
table=docs/residual/reader-transfer/paired/substeps/keep-progress.csv
for panel in fresh validation
do
  for metric in path strict BA BA_strict b_returned true_a
  do
    python3 -BS -m tools.residual.reader_keep_curves "$table" "$metric" "$panel" > "keep-$metric-$panel.svg"
  done
done
```

`path` joins the two calls outside the reader. `BA` asks for the
answer in one prompt. `strict` and `BA_strict` require the original
and five related edits on their respective interfaces. The two
step checks isolate B returning its key and A answering with the
correct key supplied. They can locate an error even when the
combined task fails.

The [figure checks](../../../sss_tests/test_reader_keep_curves.py)
use synthetic counts and the same summary code as the experiment.
Every panel must be present. The renderer checks the schedule,
counts, sums, overlaps implied by the task, absence of change
on Sham and the order of losses and returns. It cannot verify
individual identities from aggregate data alone.
