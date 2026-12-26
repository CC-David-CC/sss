# Do learned operations transfer between content vocabularies?

Independent version 2. Specified after the original explicit reader's
three-seed admission failed, including 160/192 retained for the untaught
packet model in seed 7411. No thresholds from [version 1](PROTOCOL.md)
change. Do not use those results as version 2 confirmation data. This
design tests learning a transferable operation with content grounding.
The no-exposure symbols remain a separate negative control.

## Distinguish reading from writing

Keep the same 30,451,712 parameter packet and sequence models, STOP,
eight blocks, FP32, full gradients, optimizer and answer generation.
Explicit left and right, no forced row, copy head or external codebook
during the assessment. Compare the following two matched curricula.

* Grounded. Teach the response vocabulary on one-record copy calls.
  Show two-record selection only on the base alphabet. Ask whether the
  trained reader can use copy-only symbols in a competing pair.
* Exposure control. Give the identical one-record tasks, with copy-only
  symbols replaced by base symbols. Use exactly the same two-record
  examples, order and count as in the grounded arm. This arm controls
  for extra easy supervision. Differences in symbol frequency and label
  entropy are part of this intervention. Do not call it a mechanism
  comparison by itself.

Use 12 base symbols and six additional copy symbols. Reserve tokens
0 and 1 for side, 2 for operation, 3 and 4 for IDs. Assign symbols
8–25 via a reproducible seed-specific permutation. Keep 5–7 completely
unsupported and assess only on confirmation. Use new seeds 7511–7513.
Seed 7510 is a validation-only smoke, first 96 updates per learner and
curriculum with teaching. Use each confirmatory seed for both curricula,
both architectures and teaching on and off, with the same initialization.
Rotate order. No changes after smoke without a new version.

Within each 96-step epoch shuffle the 576 two-record base originals at
distances 1–3 with a persistent seeded generator. Add 192 one-record
calls. Show each base symbol eight times and each additional symbol
16 times. Cross both sides and both nuisance IDs equally. For the
exposure control replace each of the 96 extra calls' values with one
of the 12 base symbols, eight times per symbol, likewise balanced.
Shuffle within each source. Interleave three selection batches then one
copy batch throughout. Full epoch has 6,912 selection and 1,536 copy
positions. Use 24 epochs, 2,304 updates, 18,432 presentations and
202,752 input positions. Same 0.25 intermediate loss or zero. No early
stop. Measure at 0, 96, 384, 768, 1,152, 1,728, 2,304. Keep optimizer,
cursor, identities and split restart checks. Compare useful success
per second and per input position. Preserve regressions after fit.

## Crossed probes

Apply the seven views, oracle and negatives in version 1. Use all
ordered distinct pairs inside the first three additional symbols on
validation and inside the other three on confirmation (48 groups each).
Use base pairs at distances four and five respectively (192 each).
All replacements remain inside their split. Use the unsupported triad
only on confirmation (48 groups). Keep validation throughout and
confirmation only at 1,728 and 2,304. No mixed-alphabet pairs. Audit
disjoint two-record inputs including edits. At every reading also
measure single-record generation on each assessed alphabet by dropping
the unrequested row. This positive can repeat practice. Report separate
scores for direct extraction, teacher-forced reads and neural generation.

Primary outcome is strict groups correct at both last readings on the
additional alphabet. Compare grounded minus exposure control per seed,
architecture and teaching condition. Also require base retention and
report unsupported, flips, per-pass use, wrong reads, elapsed cost,
learning then loss and recovery. The operational gate requires at least
95% strict retention on each supported alphabet in every seed, 95%
original copy on each at both readings and at most 5% strict under
each neural negative on both panels and readings. Require the solver
to pass every group and software negatives to fail every group. A
failure on a required control blocks that cell. Report unsupported
copy failure independently. Never advance version 1 using these gates.

Require positive paired gains in all seeds and a mean gain of five
percentage points to pursue a curriculum effect. Report descriptive
95% crossed intervals as in version 1 with seed 7511, indexing pairs
before permutation. Three extra-symbol pairs and shared replacements
limit inference. Treat all contrasts as exploratory. Any positive
result requires fresh replication. A passing endpoint permits a new
locked frozen-substitution test with novel commands. Keep tests of
composition, continued training and alternate credit independent.
