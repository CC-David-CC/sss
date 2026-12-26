# Frozen Level 0 and the branches above it

ASCII School Level 0 (`ascii-school.level0.v1`) is the original 21-skill
validation bank. Keep measuring it after a model has solved every case.
A higher score on a new branch cannot erase a regression on an older one.

## What a Level 0 score means

* The denominator is 675 questions. Twenty skills have 32 questions each.
  Exact retrieval (`needle`) has 35 so that each group of seven stays intact.
* Use the original ordered questions, tools, scripted replies, answers,
  tokenization and supervision masks. The original panel has 14,121 supervised
  positions. The checker is `ascii-exact-v2`. A whole answer passes only when
  causal argmax with the supplied correct prefix matches **every** supervised
  token, including calls and stops. Report free generation separately.
* Keep model, precision, inference settings, training budget and checkpoint
  visible when comparing runs. Report gains, losses and retained passes on the
  same case identities. Missing evidence stays unscored. These checks do
  not change the [qualification and blind evaluation rules](ASCII-SCHOOL.md).
* Preserve the original generator and grading protocol. Preparing a new bank
  draws a new seed and creates a different panel even at the same size.
  Keep seeds, examples, individual IDs, blind data and receipts private.

The [catalog and verifier](../sss/suites/ascii_school/levels.py) check the
protocol and a digest over the ordered validation rows and their rendered
token and mask identities. The [public audit](../tools/residual/audit_levels.py)
pins the released history and study records. The [original source tree](https://github.com/CC-David-CC/sss/tree/2c733069de2f47afba2f0c3acda02e215209dc51)
is available for replay. If a checker or a benchmark needs a correction,
issue a new version, describe the change and retain the original records.

## Where harder tests belong

Levels describe the curriculum. The [skill graph](ON-DISK-LAYOUT.md)
tracks prerequisites separately. Each branch has a stable identifier, a
parent and its own scoring unit. A study version such as v6 is an experiment
identifier. It does not mean the model has reached Level 6.

| Level | Branch | Question | Denominator per model and panel |
|---|---|---|---|
| 0 | [Original ASCII School](residual/dense3072/README.md) | Does the model still solve the same questions? | 675 validation questions |
| 1 | [subjects.v1](ASCII-SUBJECTS.md) | Do skills transfer to 79 additional subjects? | 2,528 validation questions |
| 1 | [t3-lookup-v1](residual/t3-lookup-v1/README.md) | Does free generation respond correctly to changing a queried key or fact? | 18 held-out tables per tool condition |
| 1 | [t3-equal-v1](residual/t3-equal-v1/README.md) | Does a model change its answer appropriately when a single character changes? | 12 development families |
| 1 | [dnpa.v1](residual/dnpa-v1/README.md) | Can two requests use shared paths? | 192 held-out graphs |
| 1 | [dnpa.v2](residual/dnpa-v2/README.md) | Can a producer preserve values with fixed routes? | 192 held-out graphs |
| 1 | [dnpa.v3](residual/dnpa-v3/README.md) | Do learned routes transfer to longer paths? | 192 graphs in each of two separate panels |
| 1 | [dnpa.v4](residual/dnpa-v4/README.md) | Does feedback from a second reader help? | 192 held-out graphs |
| 2 | [dnpa.v5](residual/dnpa-v5/README.md) | Is a rarely used field ready when demand changes? | 192 held-out graphs |
| 2 | [dnpa.v6](residual/dnpa-v6/README.md) | Does a query use the right evidence under matched coverage? | 192 held-out graphs |
| 2 | [dnpa.v7](residual/dnpa-v7/README.md) | Can past feedback predict which field a delayed reader will use? | 192 held-out graphs |
| 2 | [dnpa.v8](residual/dnpa-v8/README.md) | Can an early packet write serve a reader 64 steps later? | 192 held-out graphs |
| 2 | [dnpa.v9](residual/dnpa-v9/README.md) | Can two readers compose overlapping digits on unseen request pairs? | 192 held-out graphs |
| 2 | [dnpa.v10](residual/dnpa-v10/README.md) | Does seeing a sibling request interfere with transfer? | 192 held-out graphs |
| 2 | [dnpa.v11](residual/dnpa-v11/README.md) | Can a reader learn when the other request is necessary? | 192 held-out graphs |
| 2 | [dnpa.v12](residual/dnpa-v12/README.md) | Does early access improve later selective sharing? | 192 held-out graphs |
| 2 | [dnpa.v13](residual/dnpa-v13/README.md) | When should equally many sibling reads occur? | 192 held-out graphs |
| 1 | [structured.v1](residual/structured-teaching/replication/README.md) | Can a 30.45M learner locate and use a fact among distractors? | 96 held-out families per panel |

Within a packet study distinguish single answers from complete groups of
edited inputs. The v6 group requires 11 correct answers. Its three seeds
give 576 graph and seed pairs over 192 shared graphs. Report replay checks,
fresh transfer and training fit separately. The [Reference Packet Machine](https://github.com/CC-David-CC/reference-packet-machine)
checks execution and provenance. Its oracle results contribute no model passes.

## Add a branch

1. Name the parent, new skill or difficulty axis, fixtures, generator,
   checker, scoring unit and budget. Keep related examples in one split.
   Vary one axis at a time where possible. Preserve simpler controls.
2. Before evaluation, state the pilot rule and what happens if it fails.
   Use practice and validation to check learnability, shortcut controls and
   room for improvement. Record the choice before opening the new held-out
   panel. Keep the independent blind bank sealed.
3. Freeze the panel identities, schedules, checkpoints, metrics and comparison
   conditions. Evaluate the original benchmark separately for compatible
   models. For a specialist without the necessary interface, report Level 0
   as unmeasured. Record failures and denominators even when scores saturate.
4. Give any subsequent change a fresh ID. Add a row to the catalog and the
   corresponding evidence checks. For packet studies pin the summary and
   curves, link the generator and tests, and update the [evidence index](residual/DNPA-EVIDENCE.md).
   Preserve all earlier snapshots. A new pilot can select a new comparison
   window only for its own branch.

For example, the v6 pilot selected update 24 on validation. Under balanced
coverage exact feedback retained 242 groups across updates 24 and 48.
Semantic feedback retained 124. At update 48 alone the corresponding totals
were 555 and 572. Report both outcomes so the last observation cannot
silently replace the earlier comparison.

## Check the evidence

From a checkout, list the levels or check the public records with Python
3.11 or newer. These commands use only the standard library.

```sh
python -BS -m sss levels
python -BS -m tools.residual.audit_levels
python -BS -m unittest sss_tests.test_ascii_levels
```

With the original private bank, use the following commands to verify
validation alone, compare two native CUDA validation receipts, or reconcile
the sealed research history. Keep the output with the corresponding model
and run settings. The verifier never opens the blind split or seed.

```sh
python -BS -m sss levels --bank "$BANK"
python -BS -m sss levels --bank "$BANK" --receipt "$CURRENT/results.json" --previous "$EARLIER/results.json"
python -BS -m tools.residual.audit_levels --bank "$BANK" --sealed "$SEALED"
```

The receipt check verifies coverage, token counts and pass flags against the
bank. A receipt alone cannot establish how a model produced those predictions.
The last command expects the sealed directories named `dense-<seed>-3072-v1`.
It checks assessment digests and reconciles recorded passing IDs, per-skill
counts and round-to-round turnover against the [public history](residual/dense3072/README.md).
Across 9,216 assessments and 193,536 skill rows the final exact counts were
559, 530 and 538 for seeds 4201, 4202 and 4203 respectively. This rechecks
saved outcomes without rerunning the models.
