# Can a reader learn a computation independently of content?

Version 1, frozen before training. This separate structured experiment
leaves the [prior replication](../structured-teaching/replication/PROTOCOL.md)
and its banks unchanged. No selection against the blind school bank.
Keep unsuccessful cells, missing controls and interruptions visible.
Each later gate needs its own frozen settings and checks before running.

## 1. Learn explicit left and right

Use the prior scratch Learner without changing layers, readout or vocabulary.
Pair ordinary causal sequences and packet banks at 30,451,712 parameters.
Both see exactly the same request (side and fixed operation), records
(side, operation, nuisance ID, payload), answer prompt and two targets
(payload, STOP). Left and right are logical slots 0 and 1. Present rows in
both orders. Neither gets an oracle row in free generation. Row order,
the two nuisance IDs and payload order are independently counterbalanced.
No numeric comparison or content-conditioned rule is needed.

Use a 12-symbol ring (8 through 19). Practice contains every ordered pair
at circular distance 1, 2 or 3. Validation uses distance 4, confirmation
distance 5. Distance 6 is unused. Test genuinely new atomic payloads
separately using all ordered distinct pairs from 20–22 on validation
and 23–25 on confirmation. They never occur anywhere in practice. This
stronger test probes tied-embedding extrapolation as well as selection.
Do not pool it with transferring the operation to new combinations.
Include both instructions, both presentation orders and both ID assignments
for each pair. Thus 576 practice originals, 192 compositional and 48 novel
atomic groups per evaluation split. No practice on edits or evaluation
examples. An independently parsed token oracle must agree everywhere.
Within each group measure the original and six edits.

* Switch the request, swap the two payloads or replace just the requested
  payload. Each must change the answer.
* Replace just the other payload, reverse record order or exchange nuisance
  IDs. Each must leave the answer unchanged. A replacement is the other
  neighbor of the fixed payload in the same split and at the same distance.

Seed 7410 validation smoke (96 updates on each architecture, taught).
Confirm on 7411–7413 with both teaching on and off, never tune on
confirmation. Rotate architecture and teaching order by seed. Shuffle
all practice originals once per epoch with a persistent Python Random
seeded by the model seed. Batch eight, seed-matched initialization,
full FP32 AdamW, lr 0.0003, betas 0.9/0.95, weight decay 0.01, clip 1.
Same final answer loss and optional 0.25 row teaching as the prior study.
Measure at 0, 32, 96, 288, 576 and 1,152 updates (16 epochs, 110,592
non-padding training positions, 18,432 answer targets). Keep all horizons
even at ceiling or floor. Check deterministic split restart. Save model,
optimizer, RNG, cursor, data and schedule hashes for the final state.
Use the same card per seed. Separate probe time, training time, checkpoint
cost and peak memory. Incomplete jobs can be replayed with digest checks.

Score validation throughout and confirmation at 576 and 1,152 only.
Measure free whole answers including stop, paired both-correct, flips,
true-answer margins, strict groups (all seven), losses and recoveries.
At each two-block stage trace answer, state and native row response.
Inspect final-layer credit to the two preceding payload states separately.
Compare forced correct and wrong row reads with unchanged values, including
for the ordinary learner. These interventions can be off distribution.
Do not treat extraction or auxiliary location as generated answers.

Require exact parsed oracle and a learned one-record copy positive on
the same familiar alphabet per architecture and seed (96 answer-only
updates using the same orders and requested record, at least 95% whole
on confirmation). Separately score novel-symbol copy. Require zero strict
for constant, side-only, always-left, reversed and dynamic wrong software
controls. Also mask both payloads or exchange them without changing the
grader. Require at most 5% strict for each neural negative. Missing or
failed controls block the corresponding inference. Include never-taught
arms regardless of taught outcomes. Measure answer diversity and correct
format separately to distinguish collapse from wrong selection.

Primary quantity per split and cell is the fraction strict at **both**
576 and 1,152. Require at least 95% in each seed plus all controls on
that split, including copy. Report seed counts and paired differences
with 2,000 crossed bootstrap draws (seed 7411) resampling seeds and
unordered payload pairs. The tiny atomic panel is descriptive. A pass
on combinations licenses only combination tests. Claim independent use
of unseen symbols only after both gates. Keep failures and do not rank
architectures on failed gates. Validate a future repair on separate data.

## Conditional stages

2. Freeze each eligible endpoint. Check model SHA-256 at load and after
each router, disable reader gradients, and swap only the request source.
Compare synthesized oracle, reversed, constant, balanced random and learned
routes with the same information and cost accounting. Keep external route
success distinct from the reader's actual answers.
3. Advance through 1:1, N:1, 1:N and N:M with declared reader dependencies,
overlap, actual fanout and alternative paths. Check every edge and reader.
4. Remove components singly and jointly against sham. Measure immediate
failure, alternate substitution and recovery at equal fixed practice and
compute budgets. Keep frozen references intact.
5. Withdraw external guidance and measure sustained free answers on new
content and both kinds of edit. Report all earlier failures and never
impute success at an unrun stage.

## Independent questions alongside these stages

A failed gate blocks claims that depend on it. It leaves other hypotheses
open. Track them separately from the explicit reader and predeclare each
new panel, cost and endpoint before measuring. In particular, separate
new data from a new computation over familiar operations. These are open
questions and candidate controls, with no measured outcomes here.

| Question | Matched positive and negative | Next distinction |
|---|---|---|
| Can learned operations compose in a new order? | Seen chains, oracle intermediate, reversed and shuffled intermediate | Factor new chains and new values independently. Match depth, multiplicity and marginal frequency. |
| Which components can be replaced? | Exact synthesized function, sham substitution, constant or reversed function | Compare frozen substitutions to joint training and new routes. Check identities and causal effects. |
| Can equal access rescue errors? | Correct and decoy read, alternate path with one edge removed | Vary overlap, packet size, symmetry, precision and retrieval conditional on state. |
| Is memory or credit missing? | Exact through-time gradients, truncated and shuffled pending credit | Hold forward work fixed. Cross recurrent access, truncation, synthetic credit and STE. |
| Does teaching change acquisition or reliance? | Answer-only and continuous help, valid and wrong intermediate targets | Pair fading, reintroduction, reversed and alternating schedules. Score sustained unaided use after fit. |
| Do explanations identify evidence actually used? | Correct grounds, plausible irrelevant or contradicted grounds | Score task-language explanations separately from causal dependence of free answers. |

Keep each axis open to additional controls. Record both durable gains and
repeatable failures. Treat search contrasts as exploratory. Use a separate
locked replication for a selected effect and correct for multiplicity in
any family of formal tests. No claim of delayed generalization from early
learning or practice fit alone.

### Scope of controls and analysis units

For the copy positive, projecting away the unrequested row can reproduce
practice inputs even in the familiar confirmation panel. This is a learned
format and copy check only. The full two-record panels preserve pair
separation. Counts include matched views of the same unordered pair.
Replacement edits also link neighboring pairs. Pair resampling describes
sensitivity to the finite panel and cannot establish independent trials.
Use original whole-answer accuracy for the copy threshold. Apply both
neural negative bounds to strict groups at both confirmation readings.
Use one immutable model state per reading for validation and confirmation.
The credit trace differentiates final answer-token loss with respect to
each payload after block six, just before the last two-block stage.
