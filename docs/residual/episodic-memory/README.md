# Can a 30M model ask for information and use the result?

[Second-call results across six readers](LINKS.md) · [Which field did they ask for?](link1m.svg)

[All six readers at one million examples](MILLION.md) · [Comparison chart](six1m.svg) · [JSON curves](json1m.svg)

[One million examples with SQL](SQL.md) · [Paired learning curves](sql1m.svg)

[One million examples with compact commands](COMPACT.md)

[Which operations occur on the second read?](ROLES.md) · [Does the reader carry the ID into the requested operation?](SECOND-CALL.md)

[Transfer at 100,000 lessons](TRANSFER.md) · [Learning curves](through100k.svg)

[First 10,000 lessons across all six readers](FIRST.md) · [Aggregate measurements](first.csv)

Start with a memory task. A policy receives a schema and a short question. It can answer immediately, request one bounded observation or use a returned identifier to issue another read. It generates its own stop. The policy never receives the full history. All evidence here is synthetic development evidence. The original Level 0 and sealed assessments stay unchanged.

[Worlds and questions](../../../sss/suites/episodic_memory/worlds.py) · [Commands and SQLite](../../../sss/suites/episodic_memory/algebra.py) · [Independent scan and interactive scoring](../../../sss/suites/episodic_memory/game.py) · [Codec](../../../sss/suites/episodic_memory/lexicon.py) · [Private preparation](../../../tools/residual/prepare_memory.py) · [Training adapter](../../../sss_integration/episodic_memory.py) · [Measurements](../../../sss_integration/episodic_probe.py)

## First comparison

* SQL-E01 tests acquisition on fresh histories. Count atomic reads separately from requests with a fallback, a second lookup or no read.
* SQL-E02 holds out combinations of known actions. The reader must use a returned parent identifier for a different operation or recover an actor from a missing session. Some recovery requests succeed with the first call. Break out the four intents.
* SQL-E03 uses an unseen table and column vocabulary for the same logical roles. The roles follow the header order below. This measures transfer to aliases within one logical schema. Unseen names can impair generation. A separate wording panel changes the question templates, and a combined panel changes all three factors.
* SQL-E04 crosses two architectures with three command representations. SQL uses canonical statements. The packet is a typed JSON operation. Compact commands express the same plans with fewer tokens. A packet action is a representation choice independent of packet attention. Only one memory environment serves all three formats.

Each SQL action must match a registered read. The handler resolves it to a fixed statement with a bound value. Each database is local to an episode or a set of immutable demonstrations. Construction finishes before query-only mode. Commands have a 300-character ASCII bound, a statement work limit, a scalar result limit and three attempts per episode, including malformed requests. A live neural policy can emit at most 100 tokens and never reads a future observation. Generation errors are scored. SQLite and infrastructure errors interrupt collection. This is a small vocabulary of database operations, with unrestricted next-token generation scored against that vocabulary. General SQL syntax is outside this test.

## Curriculum

Each world has 24 events across four interleaved sessions. The roles in order are table, event identifier, session, parent, time, speaker, event kind and text. Identifiers differ from timestamps. Histories include reversals, unrelated later events and names with a shared prefix. An FTS5 index covers message text. Reference reads execute in SQLite and must agree with an independent Python scan. Development cases and all practice worlds are generated in different split namespaces. The 16 lessons per world include the following intents.

| Stage | Task |
|---|---|
| SQL-00 to SQL-02 | Read one event, identify its actor and count events past a cutoff |
| SQL-03 to SQL-05 | Disjunction, latest record, count and first time |
| SQL-06 to SQL-08 | Join to a parent, aggregate by actor, find the speaker at maximum time |
| SQL-09 to SQL-10 | Full-text lookup, latest applicable setting and missing information |
| SQL-11 to SQL-12 | Follow an observed identifier, use a fallback only if empty, answer a known value directly |

The generator accepts up to 65,536 events for memory scaling. Extra rows belong to an unrelated session. The initial training run uses 24. Larger histories are a distinct future comparison. Language in these questions is deliberately restricted. A session number or the wording of a missing-value case can be a shortcut. Test the observation controls before attributing a hit to memory.

## Schedule before fitting

Use SSS TextModel with 30,482,944 parameters, eight layers and a 4,096-entry vocabulary. Training starts from random weights, model seed 7701, world seed 1701. The token vocabulary is specific to this experiment. Both architectures share initial weights, the AdamW recipe, batch eight, clipping, mixed precision on GPU and a 128-update warmup. The packet model can read earlier message boundaries and its current message. The sequential model can read the entire prefix. Only actions, answers and their delimiters receive next-token loss. Match examples across runs and report actual supervised tokens, unpadded tokens, processed positions and time. This comparison does not match FLOPs.

Run compact, SQL and JSON in that order with packet and sequential attention in each pair. Preserve all six arms. Use nested prefixes of the same fresh stream and retain optimizer state across milestones. Every world stays together, and each of its 16 question occurrences counts once. Questions, actions and answers can repeat across databases. The numbers below count world-question pairs, not distinct strings.

| Cumulative practice examples | Worlds | Updates | Role |
|---:|---:|---:|---|
| 10,000 | 625 | 1,250 | First observation and matched replay fork |
| 100,000 | 6,250 | 12,500 | Intermediate learning curve |
| 1,000,000 | 62,500 | 125,000 | Long observation |

The [adapter](../../../sss_integration/episodic_memory.py) lists intermediate measurements. The replay control cycles the original 10,000 examples starting from the same first milestone. Keep it separate from fresh continuation. Resume from a verified checkpoint on a resource interruption. No performance-based stopping, replacement of weak runs, blind tuning or automatic promotion. A single seed is exploratory. Report all missing runs and continue matched replications before making a general claim.

## Reading the scores

At each reading, check whether every greedy prediction along the verified trajectory matches, including the stop. First action and all action counts exclude no-read examples. Answer accuracy given reference observations isolates reading. Exact trajectory success is stricter than answering correctly by another route. The hidden-observation control keeps the reference actions. It can still expose structural information. The current-port test requires joint success on the original, a changed setting with a changed answer and a distractor edit with the same answer.

At each scale run a separate free interaction on all five development panels. Each observation follows the model's actual command. Count correct answers, exact paths, invalid actions, premature answers, extra reads, generated tokens and stops separately. A premature guess can count as an answer. It cannot pass the prescribed retrieval path. The first comparison has eight histories per panel, with 128 requests each for new histories, wording and schema, and 32 each for new compositions and combined changes. Track all readings and lost skills alongside the first success.

## Local reproduction

Use a Python environment with SQLite FTS5. Core tests require only the standard library. The training adapter uses the same NumPy and PyTorch dependencies as the [language study](../structured-teaching/dialogue/PROTOCOL.md). Set OUT to a private location outside Git. Outputs are exclusive. No external benchmark or conversation data is required.

```sh
python -BS -m unittest sss_tests.test_episodic_memory
python -B -m unittest sss_integration.test_episodic_memory
python -BS -m tools.residual.prepare_memory "$OUT/data" --through 1000000
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python -B -m sss_integration.episodic_memory "$OUT/data" "$OUT/a" packet compact --device cuda --stop 1250
sha=$(sha256sum "$OUT/a/endpoint.pt" | cut -d' ' -f1)
python -B -m sss_integration.episodic_memory "$OUT/data" "$OUT/b" packet compact --device cuda --stop 12500 --parent "$OUT/a/endpoint.pt" --checksum "$sha"
```

Use the recorded checksum of each next parent at the next boundary. Add `--repeat` when forking replay from the first checkpoint and on all its continuations. Modes are `sql`, `packet` and `compact`. Architectures are `packet` and `sequence`. For a different policy, use `assess(policy, mode, split)` from the core package. The callback receives just the public message history and returns a pair containing an action or answer tag and text. Check [environment tests](../../../sss_tests/test_episodic_memory.py) and [model tests](../../../sss_integration/test_episodic_memory.py).

## Beyond the initial four comparisons

SQL-E05 through SQL-E08 cover constrained decoding, feedback, query depth and temporal conflict. SQL-E09 through SQL-E12 cover memory size, retention, adapter composition and synthetic gradients. SQL-E13 through SQL-E16 compare learned and oracle retrieval, raw and consolidated histories, unfamiliar lengths, and associative retrieval. These are proposed studies. The first comparison uses ordinary backpropagation.
