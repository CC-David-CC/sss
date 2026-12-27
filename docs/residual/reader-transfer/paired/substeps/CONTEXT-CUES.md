# When is a worked example necessary?

David (CC-David-CC) asked whether a longer sequence of worked examples
helps a small model learn faster. In the [original task](CONTEXT-DEPTH.md),
the last question already supplies every fact needed to answer it. The
[first models](CONTEXT-INTERVENTION.md) sometimes solved an earlier
question instead. This follow-up separates two possibilities. A model
might need a clearer boundary around the current request. It might also
need practice on a problem where ignoring all previous examples cannot
possibly work.

## Two new training conditions

Reuse the 30,451,712-parameter causal sequence reader. Match the starting
weight digest and exact grouped-open8 practice order separately on 7612,
7613 and 7614. Within a pack, eight different keys use one table and
relation. All eight answers, stops and existing training hints are
supervised. Every group is causal and all positions count.

1. **Explicit** keeps the relation visible in every question. Compare
   to the original grouped-open8 training to measure the change from
   one fixed locality preference. Grouped-single is a separate isolated
   reference.
2. **Latent** uses the same locality preference. In half the packs
   replace the instruction giving the relation with the existing mask
   symbol at every question, including every example. Keep both possible
   relations in each table. Match all remaining inputs, outputs and
   updates. Compare with explicit training to measure the effect of
   practicing with information missing from the current question.

Use the same fixed penalty in both treatments. Before the softmax,
subtract `ln(4) × number of example boundaries crossed` from each
causally available attention score. No penalty within the current
100 positions. At equal initial scores, eight equal segments would
give the current one about three quarters of the mass at its last
position. Learned logits can overcome this preference. We use the
same factor in every head and layer, chosen analytically with no
sweep. It changes no weights at initialization.

The order is explicit then latent on 7612 and 7614, reversed on 7613.
Both use full-weight AdamW, the original fixed 0.0003, existing route
and field objectives, clipping and deterministic execution. Each run
starts from scratch for 12,288 updates of 800 positions, counting
98,304 requests. The [schedule](../../../../../sss/suites/ascii_school/reader_context_cues.py)
balances hidden packs by table, relation and question. Within each
successive pair of 384-update epochs every practice request appears
twice in each form in latent training. Out of 6,144 hidden packs,
6,144 first questions provide no evidence of the rule and 43,008
later ones have at least one informative example. Keep the first
questions in the loss to preserve exposure. Their ambiguity is part
of this treatment.

## A paired question the last segment cannot solve

Each fresh table gives two different answers for every key, one per
relation. Derive an anchor relation for each of 48 tables. Each key
appears twice with each anchor. Construct three histories for the same
key and byte-identical final input tokens, all without visible relation
instructions.

|History|Earlier keys|Earlier answers|Required final answer|
|---|---|---|---|
|U|Anchor|Anchor|First possibility|
|V|Changed|Identical to U|Other possibility|
|W|Identical to U|Changed|Other possibility|

Each worked answer uniquely identifies the active relation when
combined with its own table and question. An independent solver must
recover the correct result from any one such example. An empty prefix
is ambiguous. Every prefix excludes both possible final answers.
One question's answer cannot be copied from a previous example.

Score U and V together and U and W together. Report all three correct
as a stricter check. Using only the final prompt or only the displayed
answers cannot solve both U and V. Using only the earlier questions
cannot solve both U and W. For each pair a deterministic system that
ignores the prefix can get at most half of the individual answers right
and zero complete pairs. Do not pool the three individual answers
because two of them have the same correct result.

## Controls added before training

An independent check of the first generator (`86adbfc`) found the final query key
in 37 of 48 seven-example V histories on unrelated tables, and in
none of the U or W histories. That difference could identify the
condition. Neither candidate answer appeared in the examples.

Version 2 (`4d063e2`) excludes the target key in all three histories, including
after choosing keys to preserve the answer sequence. Keeping the old
table pairs would leave 27 of 48 targets with only six eligible keys.
Instead, match even and odd table indices in ascending order, allowing
a pair only if either table supports the other with at least seven
eligible keys for **both** anchor relations. Each table still has
one reciprocal partner. This changes the unrelated-table probe only.
The same-table questions and training schedule are unchanged.

Version 3 eliminates a second cue. In version 2, looking up the
unused relation at any displayed example key could return a possible
target value for **34 of 48** same-table and **39 of 48** unrelated
V histories at seven examples. This never happened in U or W. We
require both relations at every example key to exclude both possible
target answers in all three histories.

All original target questions, the reciprocal graph partners from
version 2, training examples and schedules are unchanged. The selected
examples change for both panels. For the unrelated control only, use
the first eligible permutation of the partner graph's alphabet from
a fixed per-table random stream. Rename input keys, destination IDs
and payloads together. Verify the graph identity. Require at least
seven admissible demonstrations under either anchor, and neither
partner output at the target key can equal either possible target
answer. This choice treats the two answers as an unordered set.
It never uses a model response or the active relation. These partner
graphs are deliberately screened and may differ from an unrestricted
sample of unrelated tables.

Only version 3 is eligible for the new training comparison.
The earlier [original trajectories](CONTEXT-DEPTH.md) use a separate
generator with the relation supplied and are unchanged.

## What we will measure

Use the [same training milestones](CONTEXT-DEPTH.md), model and restart
checks. At every reading score both standalone panels with the correct
relation visible, including retention. At 1,152, 2,304, 4,608, 9,216
and 12,288 include 0, 1, 3 and 7 prior examples. At 12,288 include
every length through seven, taking nested prefixes. Keep the standard
96 explicit questions separate from the new 48 triplets.

- For explicit retrieval, compare retained standalone answers,
  sample the first 50% and the first two consecutive 90% readings,
  then show final same-table and different-table prompts by length.
- For inference of the hidden relation, the primary count is **complete
  U,V,W triples out of 48 with seven demonstrations** at the last
  two checkpoints, including their intersection. Show every seed,
  fixed-length paired gains and losses, NLL for U and V, effects of
  longer prefixes, correct stops, and the number of pairs that would
  instead be right with the assignments exchanged.
- At the endpoint recheck the same relations using an unrelated
  demonstration table within the fresh split and a separate row
  ordering. At seven examples reverse their order, block access to
  earlier segments, remove earlier answers or expose earlier relation
  instructions. The latter is an easier visible-label control.
  A blocked prefix must solve zero U,V pairs. Removing example
  answers must solve zero U,W pairs. Keep the question being tested
  hidden in every version.

Treat the 48 graphs as groups. The unrelated-table control reuses the
same split in 24 paired groups. All observations on one graph are
dependent. These are repeated development probes and three exploratory
seeds. Do not fit to their outcomes or open the blind set.

Use complete trajectories, mark censored thresholds and keep all
negative results. Show training seconds separately from evaluation,
save and elapsed wall time, along with requests, positions and a
forward matrix-work estimate. Count every layer's dense QK and AV
products, output, QKV, feed-forward and auxiliary projections, including
masked score slots. One multiply-add counts as two operations. Report
this estimate separately from measured timing. It excludes softmax,
normalization, embedding lookup, elementwise arithmetic, backward and
optimizer work. Shared desktop and interrupted clocks require care.

## Related experiments

[Press, Smith and Lewis](https://arxiv.org/abs/2108.12409) use a
distance penalty inside attention. Here the distance counts whole
questions and is constant within a question. [Chan and colleagues](https://arxiv.org/abs/2205.05055)
studied the role of clustered training data in learning from examples.
[Min and colleagues](https://arxiv.org/abs/2202.12837) found that some
tasks remain solvable with corrupted demonstration labels. That motivates
the matched-answer and matched-key controls here. None of those
results predicts a particular score for this reader.

## Reproduction

Use the same allocated 3070, PyTorch 2.7.1 and CUDA 11.8 as the original
grouped-open8 series. Use the same external limits on desktop activity,
temperature, I/O, memory and run duration. From the repository root, run
the checks on separate CPU capacity and train one condition at a time.

```sh
export OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
python -S -m unittest sss_tests.test_reader_context_cues sss_tests.test_reader_cue_report
python -m unittest sss_integration.test_reader_context_cues
python -Bu -m sss_integration.reader_context_depth "$new_private_dir" \
    --seed 7612 --cell grouped-open8 --cue explicit
```

Repeat with `--cue latent` and a separate directory, then the other seeds
in the registered order. Omitting `--cue` runs the original design.
A deliberate split uses e.g. `--until 2304` and then `--resume-sha`
with that boundary's verified digest. Every treatment restores only its
own checkpoint and activation of one treatment never changes another
directory. No probe labels, model weights or item flags enter the report.

Copy completed `run.json` aggregates under names like
`7612-local-explicit.json` to a new folder beside `depth-rtx-12288`,
which supplies the two original grouped training references per seed.
The reporter rejects unmatched starting weights, bank changes, impossible
paired counts, broken seals and incomplete trajectories.

```sh
python -S -m tools.residual.reader_context_cues "$new_folder"
python -S -m tools.residual.reader_context_cues "$new_folder" --check
```

## Six completed runs

[Chart and paired outcomes](cue-rtx-12288/README.md) ·
[Costs and trajectories](cue-rtx-12288/DETAIL.md)

**None of the six readers passed even one complete hidden-rule triple**
on either table panel at any length from one to seven demonstrations
at update 12,288. There were occasional correct individual answers.
At seven examples on the same table, no reader solved a U,W pair.
Changing only the worked answers did not get the reader to output
both required values correctly.

The readers also struggled when the standalone question gave them
the instruction. The three explicit runs answered 287 of 3,456
questions correctly and kept two between the final readings. The three
latent runs answered 296 correctly and kept none. A constant valid
symbol followed by a stop earns 288 on this balanced set across seeds.
All six produced a stop every time. We cannot isolate a failure to
infer a rule when using the correct rule is already difficult.

Two cases show how a good intermediate measurement can hide a poor answer.

- With seed 7613 the [explicit reader](cue-rtx-12288/7613-local-explicit.json)
  gave the most attention to a row with the right instruction on all
  1,152 trials. Just 99 of those rows had the right key. The
  [latent reader](cue-rtx-12288/7613-local-latent.json) matched the
  key on all 1,152 but the instruction only 569 times.
- The [7614 explicit reader](cue-rtx-12288/7614-local-explicit.json)
  scored the right row highest in 1,140 cases with no ties. Of those,
  95 produced the correct value and 1,045 did not. This reader emitted
  only two distinct first symbols across all questions. The attention
  measurement alone cannot show which information reached the answer.

These are development results at a fixed training budget. The
[two-rule test](CONTEXT-CHOICE.md) separately asks whether readers
trained with isolated examples can score candidate instructions.

The first explicit run resumed from update 9,216 after an I/O guard
stopped it. The first latent run yielded during startup, waited for
available memory and later resumed from 4,608 after a pressure event.
The second explicit run resumed from 2,304 after the host paged in
32 KiB. Each restart verified the last complete checkpoint. The long
wait for capacity dominates the first latent run's elapsed clock.

## How long did the runs actually take?

The training clock omits retries, evaluation and saving. To see their
combined cost, the last column uses the same host's UTC clock from the
first training launch through the final file checks, rounded to whole
seconds. It includes evaluation, saving, pauses, abandoned work and
waits before restarts. It excludes preflight rejections, separate
post-training probes and archiving. A launch means the trainer started.
A planned restart also counts. Only the training and evaluation columns
come from the aggregate JSON. Elapsed seconds and launches are independent
measurements from the private run logs, matched on the final file digest.
Desktop load varied. These elapsed times measure the cost of this experiment
and cannot isolate the computational cost of a training method.

|Seed|Training|Launches|Train s|Evaluation s|Elapsed s|
|---:|---|---:|---:|---:|---:|
|7612|[local-explicit](cue-rtx-12288/7612-local-explicit.json)|2|618.7|211.2|1041|
|7612|[local-latent](cue-rtx-12288/7612-local-latent.json)|3|647.3|197.7|7453|
|7613|[local-explicit](cue-rtx-12288/7613-local-explicit.json)|2|568.6|191.5|1035|
|7613|[local-latent](cue-rtx-12288/7613-local-latent.json)|1|593.1|197.0|808|
|7614|[local-explicit](cue-rtx-12288/7614-local-explicit.json)|1|705.0|215.8|939|
|7614|[local-latent](cue-rtx-12288/7614-local-latent.json)|1|591.3|194.0|803|
