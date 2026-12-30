[Local checks](scripts/check_local.sh) · [Core tests](sss_tests/) · [Model and gradient tests](sss_integration/) · [Packet results and reproduction commands](docs/residual/DNPA-EVIDENCE.md)

[Coherence Lattice memory tests](docs/residual/coherence-lattice/README.md)
compare adaptive links, a moving average and a simple count. This CPU simulation
uses public tables and a supplied sequence of operations.

Run `bash scripts/check_local.sh` locally with Python 3.11 or newer.
The full set of software tests includes the controller inventory and
reader relabeling checks, which import PyTorch. A CPU installation is
sufficient. Add `--packets` for additional tests of packet credit, recurrence,
and the three-pass lookup experiment. Set `PYTHON` to the intended interpreter.
The checks use the checkout and public fixtures. Model training, private-bank
replay and GPU measurements have separate instructions in each study.
This branch uses local testing only.

[Turning coding sessions into training examples](docs/session-lessons/README.md)
is a shared model skill. Every text model gets the same development prompts
and checker. Run `python -m sss bench session-lessons prompts` for the input.
The separate MiniCPM export integration needs BranchWrite, PCC and a local
GGUF. Set `SSS_BW_ACTION_MODEL` and use `bash scripts/check_local.sh --bw-action`.
Software checks and model scores are reported separately.

[Frozen Level 0, separate research branches and replay checks](docs/ASCII-LEVELS.md) · [30.48M results and public checks through round 3072](docs/residual/dense3072/README.md) · [Packet lookup experiments, generators and tests](docs/residual/DNPA-EVIDENCE.md)

[A100 results, 22 December 2026](docs/residual/a100-20261222/README.md) · [30M learning curves](docs/residual/a100-20261222/learning.svg) · [115-category evidence matrix](docs/residual/a100-20261222/coverage.csv)

[Signed learning curves and full results matrix, rounds 128–512](docs/residual/signed-long/README.md)

[SSS research map and 30M experiments](docs/residual/README.md) · [All 115 categories](docs/residual/RESEARCH.md)

[Recent ASCII School experiments, data and controls](docs/benchmarks/README.md)

[Adaptive training through round 512](docs/residual/DENSE512.md) · [Learning curves](docs/residual/dense512/curves.svg)

[Model size and speed from 125M to 160B](docs/MODEL-SIZE.md) charts the measured GPU pilots and the cost of activating more experts.

[How practice volume and workflow reliability scale](docs/SSS-SCALING.md) includes projected lesson counts for 21 to 1,000 skills and success curves for tasks with up to 50 required steps.

[Step through the 15-page ASCII School experiment atlas](docs/benchmarks/explorer/README.md) · [Printable PDF](docs/benchmarks/explorer/atlas.pdf)

[Compare Q4 training accuracy, retention and peak VRAM](docs/ASCII-PRECISION.md).

[ASCII School](docs/ASCII-SCHOOL.md) adds [21 synthetic skills](sss/suites/ascii_school/__init__.py) to the SSS tree, from exact copying and arithmetic to pointer following, retrieval and typed tool calls. Run `python3 -m sss suite ascii-school` to see the list. [See the first matched training results and six geometry checks](docs/ASCII-SCHOOL-RESULTS.md).

[MiniCPM trained quantization results](docs/MINICPM-TRAINED-QUANTIZATION.md):
all seven formats measured on the same trained checkpoint. FP16/Q8 match its
476/864 FP32 total, with individual gains and losses recorded.

[MiniCPM original-model quantization results](docs/MINICPM-QUANTIZATION-PROGRESS.md):
all seven formats completed 864 questions each, with accuracy, natural stopping,
and per-question gains/losses. Additional trained panels are in progress.

[MiniCPM update-curve progress](docs/MINICPM-UPDATE-CURVES-PROGRESS.md):
interim fixed-68 comparison and separate LoRA-rank sweep. Scores are incomplete
and no candidate has been accepted.

[Fixed-compute study preparation](docs/FIXED-COMPUTE-PREPARATION.md): A100
optimizer qualification passes, and the larger arithmetic/state dataset passes
actual MiniCPM token/lesson admission. Learning and retention runs are next.

# Skills³ (S³)

[See the latest learning-loop chart and status](docs/LEARNING-LOOP-STATUS.md):
compare the original MiniCPM, its parent and the new candidate, including
answers gained and lost and the small tool-and-code diagnostic.

[Real MiniCPM Muon/AdamW mechanics](docs/MINICPM-OPTIMIZER-PILOT.md): full-weight
updates and reload pass; resumed Muon weights/moments match uninterrupted training
bit for bit. This is mechanics evidence; independent learning and retention are
not yet measured for these candidates.

[What we are discovering](docs/FINDINGS.md): readable findings about context
cost, tool differences, training, forgetting and practical next steps.

[Getting seven harnesses working with MiniCPM](docs/MINICPM-HARNESS-FIELD-NOTES.md):
six external clients completed live model/tool exchanges with the same weights.
Codex, OpenCode, pi and Hermes passed independent artifact checks; Qwen Code
and DeepSeek failed different task requirements. BW now passes three Python objectives; two shell objectives remain under
investigation in the follow-up screen below. This is one discovery task, not a general harness ranking.

[Four-condition harness comparisons](docs/HARNESS-COMPARISON.md) have tested
offline planning and evidence checks. [Isolated model transport](docs/MODEL-SOCKET.md)
keeps actual client tools and private receipts separate from task grading. [Wen's full-update pilot](docs/WEN-FULL-UPDATE-PILOT.md)
changed the protected score from 17/54 to 19/54, with three gains and one
regression. The candidate was rejected and was not promoted. A larger
[paired assessment](docs/WEN-PAIRED-ASSESSMENT.md) found place value improved
from 23/96 to 29/96, with seven gains and one loss; 96 review outcomes were
unchanged. Uncertainty and the original rejection remain explicit.
[Joint learning and harness hill-climbing](docs/JOINT-LEARNING-LOOP.md) records
the next live cycle, per-domain controls and conditional release gate.
Development checkpoint: [foundations and workflow validation](validation/foundations-20261023/README.md). Broader skill qualification and MiniCPM learning/retention remain pending.


**New foundations preview:** [Start here](docs/START-HERE.md), [on-disk skill graph](docs/ON-DISK-LAYOUT.md), [operator handoff](docs/OPERATOR-HANDOFF.md), and [implementation gates](docs/FOUNDATIONS-PLAN.md). The reference machinery and model mastery are reported separately.

**Skills, Scoring, Stability.** Know what an assistant can do, teach it something
new, and check that it still remembers how to do its other jobs.

Repository and Python import: **`sss`**. Distribution: **`skills-cubed`**.
Say **“Skills cubed.”**

S³ is an independent project. A model server or an app can import its skill tree,
tests, scoring and practice curriculum. It is intended to support a useful
coding and Linux administration assistant, with basic reasoning underneath.

| Part | Responsibility |
| --- | --- |
| **Strata core** | Run supported models and provide native computation. |
| **COW / PCC** | Manage model context, versions, native training and resources. |
| **BranchWrite** | Handle user tasks, files, tools, grants and the canonical task ledger. |
| **S³** | Define skills, evaluate evidence, detect regressions and choose mixed practice. |

S³ does not grant shell access, replace BW's workflow runtime, or promote a model
by itself. Its model-only benchmark executes calls against isolated mock files;
host adapters use the real runtime and its receipts. A skill score never grants
a capability.

## The tree we want

- **Tool-use foundations:** read, write, edit, finish; arguments; interpreting
  outputs; multi-step dependencies; recovering from failures; respecting scope.
- **Linux administration:** services, logs, processes, storage, permissions,
  networking, configuration, packages and owned GPU jobs.
- **Coding:** understanding code, making bounded changes, writing scripts,
  testing and reviewing the result.
- **Supporting reasoning:** arithmetic, units, paths, quoting and instructions.

The broad map marks model proficiency **unmeasured**. Available tools are not
proof that a model uses them well. The legacy configured training adapter covers
five integer-arithmetic skills. The progressive-graph training preview activates
nine math/state skills with their prerequisites. Linux and coding packs need
their own model trials and owned execution fixtures; they are not silently
marked passing.

## What exists now

- A versioned tree with required practice, validation and blind coverage on every
  active leaf. Missing results never count as passes.
- Preservation checks for individual questions. A gain elsewhere cannot hide
  losing a previously correct answer.
- A bounded curriculum that interleaves focused lessons and replay from other
  skills. A regression changes the next round's practice priorities.
- Separate practice and evaluation inputs, including token-level overlap checks.
  Failed test questions do not become LoRA labels.
- Nine original tool-use scenarios and deterministic host-trace graders covering
  reading, writing, editing, verified completion, recovery and file scope.
- Optional PCC and BW integration fixtures using real tool boundaries, HTTP
  requests and native CPU updates. Their injected skill outcomes prove wiring,
  not model competence.
- A separate PCC/BW recovery-receipt audit that checks the original job,
  successful reload, deliberate interruption, no second training dispatch and
  final `candidate_pending` state. Its saved-evidence tests are not part of the
  fixed 68-update optimizer comparison and do not measure model quality.

Guarded jobs have a frozen policy, explicit step budget and maximum round count.
Blind evaluation runs after validation qualifies; a blind failure rejects the
candidate rather than becoming another adaptive teaching round. Candidates
remain unpromoted. Interrupted jobs retain their original identities and are
not blindly replayed.

**First real model comparison:** Wen 1 passed **5/9** and Wen 1.1 **4/9** on the
same bounded mock-tool suite/A100. The extra 1.1 failure was a correct read answer
without the required finish action; shared newline failures have unresolved
model/parser attribution. These are strict stack scores, not a general model
ranking. [Read the case-by-case report and limits](docs/MODEL-COMPARISON.md).

The completed five-skill native mixed-practice pilot preserved earlier successes
but stayed at **14/40** held-out checks after four rounds/16 updates. No hat
qualified. [Full learning evidence](validation/README.md).

The new progressive-graph pilot has completed 18-example/one-update and
108-example/18-update experiments across nine skills. Both stayed at **17/54**
protected checks, with zero gains or regressions. The larger LoRA candidate
passed serving and native reload checks, but did not qualify.
[Current foundation pilot and its limits](docs/FOUNDATION-TRAINING-PILOT.md).

## Try it

The core uses Python 3.11+ and the standard library. It needs no model or GPU.

```sh
git clone https://github.com/CC-David-CC/sss.git
cd sss
python -m pip install -e .
sss tree
sss suite tool-use
```

For the full software tests, use an environment with PyTorch and run
discovery from the checkout root. The top-level directory keeps tests
in the `sss_tests` package so shared fixtures resolve correctly.

```sh
python -m unittest discover -s sss_tests -t . -p 'test_*.py'
```

The native/BW integration tests are separate and require matching host checkouts.
See [integration and ownership](docs/INTEGRATION.md),
[the skill map](docs/SKILL-MAP.md), and [measured status](validation/README.md).
The private recovery-receipt audit and its standalone tests are described in
the integration guide.

For the complete explanation of the tree, scores, teaching loop and limitations,
read [the S³ user guide](docs/USER-GUIDE.md). Model comparisons and historical
hardware results belong in [the benchmark report](docs/MODEL-COMPARISON.md).
The [benchmark procedure](docs/BENCHMARKING.md) explains how to run the same
bounded tool tasks against two models without giving either access to your PC.

An application can import the core without importing a model runtime:

```python
from sss import SkillTree, SkillGuardRunner
from sss.catalog import catalog
from sss.suites.tool_use import scenarios, grade
```

## Inspiration and provenance

**Strengthened by ideas incorporated from [LearnHarness](https://github.com/amosblomqvist/learnharness).**
Its teaching design inspired S³’s new, independently checked joint-premise,
premise-change, reverse-support and method-selection exercises. Skill
prerequisites, lesson arguments and measured mastery stay separate.
[Try the reasoning curriculum and delayed archive revisit](docs/REASONING-CURRICULUM.md).

[SeraphimSerapis/tool-eval-bench](https://github.com/SeraphimSerapis/tool-eval-bench)
informed the tool-use categories: tool selection, precise arguments, dependency
chains, read-before-write, recovery and truthful completion. Its mock-tool scope
does not establish whole-agent or Linux-administration competence. S³'s initial
file scenarios and graders are newly written around host-supplied evidence.
See [references and credit](docs/REFERENCES.md).

The first tree/guard and arithmetic-study code was extracted from PCC and BW
development work. Their runtime APIs stay in those projects; the curriculum and
tests live here. Raw private traces, model weights and operational handoffs stay
outside this repository.

## Latest native development checkpoint

[BW follow-up and training mechanics](docs/MINICPM-HARNESS-FIELD-NOTES.md#bws-broader-follow-up-and-native-training-mechanics)
separate three Python passes/two shell failures from independently checked tiny
native full/LoRA backprop. No MiniCPM weights were trained. Next: investigate BW,
then qualify Muon and compare frozen-test performance at a fixed compute budget.
Broader optimizer ablations are stretch goals.

### Scoring a local service recovery

Run `python -m sss_integration.bw_service_recovery RUN_DIRECTORY` from the S³ checkout with BranchWrite installed in that interpreter. Use the evidence directory printed by the [Cached batch-limit fixture](https://github.com/CC-David-CC/cached_Inkling-2-Mini/tree/cf18e13/docs/benchmarks/inkling/branchwrite-systemd-repair/batch-limit). The adapter reads the BranchWrite tool ledger, workspace and service journal. It scores five decisions separately and leaves missing observations ungraded. A successful health check requires the worker's independently logged greeting.

[Replayable coding and Linux service-recovery tests](examples/coding-linux/README.md)
