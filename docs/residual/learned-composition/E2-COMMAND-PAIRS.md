# Do the two orders produce different commands?

[Results for all three readers, observed commands and complete paths](E2-COMMAND-PAIRS/README.md)

This is a follow-up to the [instruction selection experiment](E2-SLOT-LEARNING.md).
It uses existing development observations. The [registered outcome](E2-SLOT-VERIFY.md)
remains the number of complete groups that pass at both late readings.
This companion analysis asks where mistakes occurred.

Consider two requests that start on the **same table with the same key**.
One requests A then B and the other requests B then A. A controller
that always sorts its instructions can get the first right while doing
exactly the same thing for the second. Changing a returned value can also
break the answer after the controller made the right choices. A count of
final answers alone cannot separate the two cases.

## What to read

Each panel contains 48 tables with 12 starting keys apiece. Count 576
pairs, including prematurely stopped and unissued requests. The four
choices at each decision are the table, relation, input register and
whether to finish. For the sequence to count as correct, both calls
must run. The second must use the first call's actual return.

| Count | Denominator | Question |
|---|---:|---|
| `same_choices` | 576 pairs | Were the entire sequences of choices identical, including any early stops? |
| `same_completed` | 576 pairs | Did both requests issue two calls with identical choices? |
| `both_issue_AB` | 576 pairs | Did both execute A then B, regardless of source or stop errors? |
| `ordered` | 576 pairs | Did the controller choose and issue both requested orders with all four fields correct? |
| `all_four` | 576 starts | Were AA, AB, BA and BB all executed with the correct fields? |
| `commands_all_views` | 576 groups per program | Were the intended calls issued with the correct fields across all six views? |
| `failed_despite_commands` | 576 groups per program | Did the path fail even though the intended commands ran in every view? |

A complete group also checks the actual values returned by the reader.
For example, passing along an incorrect symbol can satisfy the handoff
rule while failing the task. An operation that never runs cannot count as
a correct command. A wrong stop or an unavailable register can prevent
later commands from running. For that reason, a group outside
`commands_all_views` does not by itself locate the first fault.

The six views include changes to the instructions themselves. For an
original AA group, a change to the first instruction asks for BA.
Report original and six-view results separately. The `changes` field
compares the same starting situations with the previous reading, counting
pairs retained, lost, gained and correct at neither reading. No growth
in the total is required for that membership to change.

For the late comparison, require both orders correct at 9,216 and
12,288 for the same start. Compare these pairs for the taught controller
against the matched control. Each reader and panel has a separate
descriptive 95% interval using 2,000 whole-table resamples. The interval
reflects the spread across tables within a training history. It cannot
account for changing the training seed or the reader.

## Reproduce

Run the synthetic checks with the Python standard library.

```bash
python -BS -m unittest sss_tests.test_learned_command_pairs
```

For an archived pair, supply the same two completed controller directories
as in the [paired screen](E2-SLOT-LEARNING.md). Each directory name is its
registered run ID. Use a new file for the aggregate output.

```bash
python -BS -m tools.residual.learned.command_pairs \
  "$CONTROL" "$TREATMENT" "$OUT"
```

The audit verifies the initial state, course of supervision, reader,
practice order, step ancestry and group identities. It rebuilds the
instructions and grades all reached calls. It reads the saved responses
without starting inference. Compare with the [live test](E2-SLOT-ONLINE.md)
before drawing conclusions about what happens on an actual reader.
This comparison cannot establish how a policy handles longer programs or
unseen operations.
