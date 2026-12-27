# Does a reader carry an ID into the right operation?

[Second-call results across six readers](LINKS.md) · [Which field did they ask for?](link1m.svg)

The [practice audit](ROLES.md) found that all second calls in the million examples read text. An unfamiliar question may require looking up the actor, following a second link or joining to another record. Two mistakes can look identical in the [end-to-end measure](README.md). The reader can lose the identifier between steps or keep it and ask for the wrong thing.

## Fixed comparison before looking at the new decisions

Use all six original million-example endpoints, two readers by three command formats. Keep the model seed 7701, world seed 1701, vocabulary, prompts, schemas and original development panels. Load the verified model, reproduce its reference scores on the atomic and composition panels, freeze all parameters and confirm the model identity again after the test. There is no new training. The separate locked test set is untouched.

1. Generate one free call from the question. Grade it independently.
2. Start again with the correct first call and its actual observation. Generate up to the next execute or stop. No second command, answer tokens or candidate list enter the input. Parse only registered commands. Malformed commands, early answers and generation limits have separate counts. Never execute generated strings.
3. Repeat the second decision after renaming the returned parent ID throughout the database. Swap it with the next legal ID in cyclic order, excluding the queried event and grandparent. Confirm by re-execution that the question, first command and final answer are identical and exactly one token in the input changed. The expected event argument has changed. The expected operation has not.
4. Hide the first observation in both versions. They now have identical inputs. Decode that input once. A blind reader can guess one ID but cannot pick both correctly.

Use the original 100 generated token and 250 context token caps, charging the supplied call against both. Decode greedily in groups of eight with right padding. Run each distinct input once. Compare cold first-call counts against the separate reference-prefix counts. Report discrepancies, including any from different batch shapes. The original free interaction remains the test of independent end-to-end execution.

## What counts as a case?

| Panel | Cases | Question |
|---|---:|---|
| Original fresh histories | 8 | Does the familiar parent → text sequence still work? |
| Original new combinations | 24 | Does the reader use the parent ID for actor, link and join, eight requests each? |
| Original conditional requests | 8 + 8 | Does the reader answer when the first read succeeds and make the specified fallback call only when empty? |
| Same event, four questions | 8 groups | Does changing the requested field change the operation while holding the first result fixed? |

The last contrast takes each original grandparent question and constructs the other three forms using the existing short templates at the same event. The two linked IDs are the same across all four forms. These 32 decisions include the eight original grandparent requests. Report them separately. The 16 conditional requests have no parent-ID intervention. The three nonempty new requests and five empty ones are separate strata. A single read is supposed to end with an answer.

## Reading the output

* **first** counts exact commands from the question alone. **exact** counts exact second calls starting with the supplied first result. **both** requires the first decision and the supplied-prefix decision to match on the same example. When a single call suffices, **answer_exact** requires the entire answer and stop.
* **correct_op** and **correct_id** score the operation and event argument separately. Only event-ID operations qualify. A count of the right number of items is irrelevant. **choice_** columns count actual decisions.
* **moved_id** requires the correct event argument on both original and renamed inputs. **moved_exact** additionally requires the right operation twice. **moved_text** counts pairs in which the reader used both IDs correctly but asked for text twice. That is a success on the familiar question and an error on all three novel ones.
* **same_clean** counts worlds with one identical valid second command on all four questions. **text_both** counts worlds where all eight choices ask for text. **all_eight_exact** requires the complete quartet before and after renaming. A valid-command count alone says little about the selected field.

Use the eight worlds as paired units within a panel. Show raw counts by skill, reader and format. Two worlds out of eight is the minimum difference worth pursuing in a follow-up. For a count of k show sensitivity to deleting any one world, from max(0, k−1) to min(k, 7) out of seven. Do not pool the overlapping panels or turn one model seed into a general architecture ranking. If binding holds but the requested field is wrong, prioritize practice varying the second operation on the same event. If binding fails even on the familiar control, first investigate the observation interface.

## Local reproduction

The [test generator](../../../sss/suites/episodic_memory/second_call.py) uses the original SQLite worlds. [Standard library tests](../../../sss_tests/test_memory_second_call.py) include an oracle and a deliberately inflexible reader that always selects text but successfully tracks renamed identifiers. [Adapter tests](../../../sss_integration/test_second_call_probe.py) check prefix limits, padding, real miniature policies, record identity and score replay.

```sh
python -BS -m unittest sss_tests.test_memory_second_call
python -B -m unittest sss_integration.test_second_call_probe
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python -B -m sss_integration.second_call_probe "$RUN" "$CHECKPOINT_SHA256" packet sql
```

Repeat with the independently saved endpoint digest for each run, reader `packet` or `sequence` and format `compact`, `sql` or `packet` (JSON). Use the original single-device BF16 environment. One bounded pass covers six existing endpoints. Stop on any identity mismatch or failed reference replay. The local outputs contain counts and provenance. No training examples, checkpoints or individual trajectories belong in the repository.
