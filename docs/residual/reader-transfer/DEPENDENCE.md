# Which command can a reader safely ignore?

Follow-up to [the withheld command result](paired/COMMANDS.md).
Restricting each role to its own bit converted an unseen joint
command into familiar individual inputs. Reverse which bit matters.
Can practice interventions determine which restriction will work?
Keep the symbolic interface and the four calls to frozen 30M models.
This tests a small controller attached to existing readers. The
[ordered program study](COMPOSITION-CREDIT.md) separately tests full
30M training without this supplied interface.

## Matched tasks

Retain the [commands protocol](COMMANDS.md), all six reader pairs,
four commands, 144 symbol pairs, eight views, fixed validation
tables, denominators and learned and negative checkpoints. Change
only how a command enables the two connections. An enabled role
still needs the other upstream symbol. The disabled role keeps
its fixed relation. Use all four definitions independently.

| Task | First enabled by | Second enabled by |
|---|---|---|
| Own | First bit | Second bit |
| Other | Second bit | First bit |
| Either | Logical OR | Logical OR |
| Different | Exclusive OR | Exclusive OR |

Practice commands 00, 01, 10. Withhold 11. Do not feed the task
name or truth table into the learned controllers. Either and
Different give identical practice targets and opposite enabled
states on 11. Reuse exactly the same fit for that pair. Score both
counterfactuals. They are an identification check. A policy that
solves one could still fail the other with identical evidence.

## Causal restriction and recovery

For each task and role compare practice labels on the 144 matched
symbol pairs when changing one command bit from zero to one while
the other stays zero. Retain an input bit for that role iff any of
these 144 labels differ. Publish the four change counts. This rule
assumes noiseless observations and can miss pure interactions. It
does not use validation answers or scores. It supplies which bits
to expose, never the requested relation or content. Use the same
pairs and label comparisons for every arm. Charge the discovery
cost separately.

Fit Joint, Own mask, Other mask, Discovered mask, its within-role
bit permutation, and Blind (both symbols masked, commands visible).
Zero unused bits at their original positions. Fit the previous
Shift control on the joint interface as well. Keep the same training
budget, seeds, optimizer and readings. Reuse identical fits when
input tensors and labels match, and count them once. Check all
twelve Own reference runs by parameter and decision hash. Compare
to the fixed software solver, inverted roles' decisions and always
and never enabled. Require identical practice inputs, training
parameters and predictions for Either and Different. Keep teacher
access confined to practice.

On the final Joint controller, also change its input mask at
evaluation only. Intervene with the discovered mask, the swapped
mask and removal of both bits. These are frozen counterfactuals.
They require no retraining or relabeling. Compare the first with
training under the same restriction from scratch. No recovery
update is implicit in this comparison. Check frozen identity before
and after every intervention.

## Measurements and decision

For each fitted controller record full practice label fit, practice
and withheld both-correct counts at the five readings, plus both
roles' paired outcomes under changes to each bit, separated by
whether the true decision changes. Repeat final assessments after
the three mask interventions. Grade command edits by comparing
outputs on the same symbols. For the graph, count complete originals,
eight-view success and the four-command intersection with the
previous causal edits and nuisance invariance by output. Compare
each command to the corresponding verified software graph. Keep
the failed reader substitutions, solver and all timing separate.
Retain the same 30M endpoints. Use a maximum of 10 CPU minutes
for training and one CPU hour for scoring, no new GPU training or
protected content for this interface study.

Primary test is a reversal. Require Own mask over Other mask on
Own, and Other mask over Own mask on Other, by at least five points
in four-command intersection in each mixed pair and every seed.
Require a strictly positive lower paired limit in each direction
using the same 2,000 quartet draws seeded 7621. Require discovered
inputs to match the appropriate mask, at least 90% intersection
in every positive pair, all symbolic decisions correct and at least
five points over blind, shift, swapped mask and failed reader
substitutions on both tasks. Report the Joint intervention separately
even if it matches retraining. For Either and Different report both
outcomes without preferring one rule. No claim about identification
without practice contrasts that distinguish the alternatives.
