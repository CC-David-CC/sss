# What the second read was taught to do

**Every two-read practice example ends by fetching text.** Of 1,000,000 examples, 62,500 look up a parent ID and then read text. Another 31,281 try the latest text in a session and fall back to a text lookup. This holds in each command format. The three formats render the same examples.

The [complete counts](roles1m.csv) come from decoding the prepared streams. The [audit](../../../tools/residual/memory_roles.py) checks the generator version, seed, vocabulary, example ranges, length and receipt hash for each shard. It maps labelled commands to their registered operators and counts the ordered sequences, ignoring arguments. The compact, SQL and JSON counts were byte-identical. The operation **read** here means a specific event-text lookup.

## What changes on the 32 requests?

| Required operations | Practice | Fresh histories | New combinations |
|---|---:|---:|---:|
| Parent ID → text | 62,500 | 8 | 0 |
| Latest text → text | 31,281 | 0 | 0 |
| Parent ID → actor | 0 | 0 | 8 |
| Parent ID → parent ID | 0 | 0 | 8 |
| Parent ID → parent text by join | 0 | 0 | 8 |
| Latest actor → actor | 0 | 0 | 5 |
| Latest actor alone | 62,500 | 8 | 3 |

These rows show every two-read sequence and one single-read comparison. The 29 new two-read requests require operations the models encountered earlier in other positions. No model saw any of those operations as a second call in this curriculum. Three other requests end after the first read because the session contains a matching event. Their question wording includes a fallback. Count these separately when interpreting first-call behavior.

An agent can always choose text when asked to make a second read and never pay a penalty for that choice during training. It still has to select the correct argument, decide when another call is required and generate the answer. This distribution permits a shortcut. The counts alone cannot show that a trained reader used it.

## A test that can distinguish the explanations

Keep the original curriculum and assessments fixed. In a separate training branch use multiple first reads that produce identifiers and vary the second operation while holding the first observation fixed. Counterbalance operators across positions, reserving entire ordered pairs for transfer. Include seen pairs on new records, new pairs of individually practiced operations, a single-second-operation control, and an unrelated observation edit.

Measure the first call, the second operation and its argument given just the correct first result, answer and stop with both results supplied, and unassisted end-to-end success separately. Change the intermediate identifier while holding the request fixed. Verify that the expected second argument and answer change, and check the unaffected comparison. Keep the four new intents separate. Match exposure, optimizer, initialization and schedule within each packet and sequential pair. Do not use evaluation records or prompts as lessons.

## Reproduction

Use the [prepared practice directories](README.md#local-reproduction) for seed 1701. Each panel in the table uses eight histories.

```sh
python -BS -m unittest sss_tests.test_memory_roles
for mode in compact sql packet
do
  python -BS -m tools.residual.memory_roles "$OUT/data" --mode "$mode" --through 1000000 > "$OUT/$mode.csv"
  cmp "$OUT/$mode.csv" docs/residual/episodic-memory/roles1m.csv
done
```
