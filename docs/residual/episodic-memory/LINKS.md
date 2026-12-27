# The reader followed the right ID and asked for the wrong field

**Ask who acted and every reader fetched the text instead.** All six readers used the correct record number on both the original and renamed input in 8/8 matched worlds. Each selected the actor field in 0/8. On questions requiring a join, every reader began answering early in 8/8 worlds, even with the correct first call and result supplied.

These failures need different tests. For the actor, vary the question while holding the record fixed. For the join, first measure whether the reader makes a second call at all.

[Registered comparison](SECOND-CALL.md) · [All 66 counts by reader and skill](link1m.csv) · [Aggregate source](link1m.json) · [Original free runs](MILLION.md)

![For every reader the text question passed eight paired ID checks and the actor question caused eight wrong text lookups. Five readers stopped early on every second link and all six on the join. The table shows separate scores on the original 32 requests.](link1m.svg)

## What changed in the second step?

Each of eight synthetic histories has four questions about the same event. All four start by finding its parent. The second request must fetch the parent's text, fetch its actor, find its own parent ID or join to that next record for its text. The experiment supplies the correct first call and observation, then lets the reader choose. It swaps two event numbers in the database and repeats the decision. Re-execution verifies that the question and answer stay fixed. Only one observation token changes. No second call is supplied.

The verb matters. A model can successfully carry an ID to a later step while doing the wrong thing with it.

| Requested operation | Result on the original ID | Correct operation and ID on both versions |
| --- | --- | ---: |
| Text | All six fetched the correct text field in 8/8 worlds | 8/8 each |
| Actor | All six requested text with the correct ID in 8/8 | 0/8 each |
| Next parent ID | Five readers began answering in 8/8. The compact sequence reader requested text in 8/8, with the right ID in 3/8. It followed both IDs in 2/8 | 0/8 each |
| Joined text | All six began answering in 8/8 | 0/8 each |

The lower part of the figure uses the original 32 new combinations. Its first column counts free first calls. The next two columns score all calls and the final answer separately, giving the correct previous tokens. The last column requires the entire unassisted path. For example, the SQL sequence reader could complete 30/32 answers with the observations supplied and 0/32 paths on its own. A count of right answers alone would miss where it needed help.

## Controls and overlap

* On the original fresh histories, all six readers followed the text lookup through both ID versions 8/8 times. With the observation hidden they recovered the original ID 0/8 times. On the matched histories, the SQL packet reader guessed the original ID on 2/8 text questions and 2/8 actor questions when blind. All other matched blind counts were zero. A single hidden input serves both versions, so a blind guess cannot follow both.
* On the original new actor, second link and join questions, the same second-decision counts held as on the matched questions. The matched panel reuses the eight original second-link requests. Do not count these panels as independent replications.
* Every reader scored 0/8 for each registered four-question group measure. No reader made one identical valid call on all four, asked for text on all four, asked for text on all eight versions or made all eight correct calls in any world. The behavior varied with the question. The text and actor pair pinpoints where two different intents still produced the same mistake on the actor question.
* A perfect reference policy and a policy which always fetches text from the right ID separate the two capabilities in the [tests](../../../sss_tests/test_memory_link.py). The latter follows both IDs on every matched question and solves zero complete groups.

## When should a reader fetch again?

For the unfamiliar conditional question the correct first result already contains the answer in three histories. In the other five it is empty, so the reader must request an actor by ID. The first command from the question alone failed on all eight for each reader. Supplying that command and result reveals this split.

| Commands | Reader | Answer and stop when present, /3 | Choice when empty, /5 | Exact fallback, /5 |
| --- | --- | ---: | --- | ---: |
| Compact | Packet | 3 | 5 early answers | 0 |
| Compact | Sequence | 3 | 5 early answers | 0 |
| SQL | Packet | 0 | 5 text calls with the right ID | 0 |
| SQL | Sequence | 3 | 5 early answers | 0 |
| JSON packet | Packet | 3 | 5 invalid decisions | 0 |
| JSON packet | Sequence | 0 | 5 early answers | 0 |

All six answered and stopped correctly in the eight familiar conditional cases. Those eight all had nonempty results. There is no familiar empty-result control in this small panel. Starting an answer early is a decision to answer, regardless of whether its later tokens would have been correct.

## How much depends on one history?

The six checkpoints share model seed 7701 and world seed 1701. They each saw one million examples over 125,000 updates. Each has 30,482,944 parameters. These are development histories. There is no comparison of independent training seeds or locked-test estimate here. Removing one of the eight histories leaves the following possible counts.

| Original successes out of 8 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Successes left out of 7 | 0 | 0–1 | 1–2 | 2–3 | 3–4 | 4–5 | 5–6 | 6–7 | 7 |

The eight-world difference between text and actor remains seven after any one deletion, above the registered two-world threshold for follow-up. The two paired ID successes on the second link could drop to one. That small exception warrants a repeat. It does not establish a reader ranking.

## What to teach next

The [practice audit](ROLES.md) found only text lookups in the second position. Compare additional text-only practice with practice asking two different questions after the same observation. Keep the starting model, optimizer, updates and histories paired. Score intact text lookup, new actor selection, renaming and complete free paths separately. Keep a second link and a join outside that first intervention to measure transfer. Include empty and nonempty results in a separate continuation test. The present comparison cannot establish which training change will help.

## Reproduce locally

The [frozen endpoint procedure](SECOND-CALL.md) rechecked the original panel scores and model identity, with 246 distinct decoder inputs per reader. The first commands generated from the questions gave the same **counts** as scoring the original correct prefixes. In chart order both series were 8, 16, 8, 10, 8 and 8 out of 32. Matching totals do not guarantee identical item-level decisions.

The [validator](../../../tools/residual/memory_link.py) checks the six aggregate reports against the published histories and reconstructs the CSV. The [chart](../../../tools/residual/memory_link_plot.py) uses those same inputs. Blank CSV cells are inapplicable. A zero indicates a measured count. The original and matched panels remain separate. See the [column definitions](SECOND-CALL.md) for the paired counts. The checks below need only Python and the repository. They replay the analysis, without re-running model inference.

```sh
python -BS -m tools.residual.memory_link
python -BS -m tools.residual.memory_link_plot --check
python -BS -m unittest sss_tests.test_memory_link sss_tests.test_memory_second_call
```
