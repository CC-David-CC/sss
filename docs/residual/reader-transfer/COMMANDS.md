# Can a learned controller combine two familiar connections?

The [fresh four-call grid](paired/FANOUT-FRESH.md) showed that
two frozen 30M readers can cooperate when the routing rule is given.
Keep those same four calls and checkpoints. Learn the two relation
decisions on commands without tables, then plug them into the graph
on generated answers. Compare seeing both commands with seeing
only one's own. This tests modularity at a small trainable interface
to real 30M readers. The separate [two-read study](COMPOSITION-CREDIT.md)
tests internal composition with full-weight learning.

## What is new?

The first receiver always takes key x and the second key y, where
x and y are the two actual source outputs. Give each receiver its
own command bit. Bit zero means the fixed relation for this role
(0 then 1). Bit one means select the relation from the other output
(parity of y then complemented parity of x). Learn decisions for
commands 00, 01 and 10. Withhold 11 entirely from practice. Every
symbol pair occurs under every practice command. The two parity
functions and each connection occur individually during practice.
Only simultaneous activation is new. Use lexicographic command,
x and y order, all 144 pairs per command, both roles. Never feed
an oracle output, parity bit, table or evaluation example into
controller training. Generate practice directly from integers 0–11.

This is a recombination test. Previously measured 30M reader
responses on 48 validation tables are deliberately reused. The new
command combination is withheld from controller optimization but
the software result for this graph is known. Do not claim new
content replication or generalization to new individual symbols.

## Matched practice

Use a shared controller on each of the two roles. Its inputs are
two one-hot 12-way symbols, the two command bits in fixed order
and a two-way role indicator. Use a linear layer from 28 to 32,
tanh then a linear layer to two logits, biases throughout (994
parameters). Default PyTorch initialization, seeds 7641–7643,
deterministic CPU FP32 with one thread. AdamW, learning rate 0.03,
betas 0.9 and 0.95, decay 0.01, default epsilon, no clipping. Mean
cross entropy across all 864 requests, 256 full-batch updates,
no early stop. Measure at 0, 8, 32, 128 and 256. Report label fit
and correct decisions separately. Use the same matrix sizes,
initialization per seed, commands, updates and argmax throughout.

* Joint sees the complete inputs.
* Local zeros the other role's command bit. Both symbols remain
  visible. This imposes a restriction on communication. It can turn
  new combinations into familiar local inputs. It is a positive
  control for the sufficiency of local decisions.
* Blind zeros both symbol vectors, preserving commands and role.
* Shift uses joint inputs and gives each role its practice target
  for (x+1,y+1) modulo 12. Keep and count coincidences.
* Compare with the fixed software solver, never activate, always
  activate, inverted decisions, and a truth table fitted only on
  observed commands with the role's fixed relation elsewhere.

No updates on reader outputs. Freeze the final controller and hash
its parameters again after prediction. No teacher forcing between
calls. Preserve the exact two command bits in the joint condition,
even when the other command is a nuisance. Changing the other
command alone must keep this role's relation and answer fixed.
A degenerate always-on rule can pass 11 alone.

## Measurement

First score decisions on all 576 symbolic combinations at each
reading. Report both decisions correct, and for 11 report the
wrong decisions per role. For each role compare flipping its own
bit versus flipping the other. Separate own changes that should
alter the relation from changes that should preserve it. Count
both-correct and wrong changes. Keep the 432 practice and 144
withheld combinations separate.

Then score every final controller on all four commands, with the
two mixed reader pairs from the fresh study. Include both homogeneous
positive pairs and the two substitutions of New for Repeat in the
mixed pairs as negative controls. Reuse the verified new cache at
unchanged model hashes. Group by the same 12 quartets. For each
command keep the same key and endpoint balance as the original
[graph](FANOUT.md), checking each relation against its own bit.
Verify all eight views independently. Under 01 only the second role
uses a cross connection. Under 10 only the first does. Preserve
causal and nuisance counts per receiver, both-correct changes and
invariance, flips, complete originals and eight-view success. Keep
the stricter intersection over **all four commands** on each of
the same 6,912 groups. Report the paired difference in this
intersection for local minus joint with 2,000 resamples of 12 whole
quartets seeded 7621 per seed and pair. Also show 11 alone.

Require all symbolic combinations correct on practice and withheld
for reliable controller transfer. Require the solver to reproduce
the earlier 00 and 11 counts and both software tasks to solve all
groups with perfect readers. Require at least 90% all-command
intersection in each positive pairing and a gain of five percentage
points over each negative controller and each failed reader pair
on every seed for a practical lead. A local advantage additionally
requires five points over joint with positive lower interval on
both mixed pairs in every seed. Report failure of any gate.
No architecture ranking or significance after search. Keep the
controller time separate from cache scoring and prior neural cost.
Limit the controller fits to five CPU minutes and cached assessment
to one CPU hour. Keep invalid cells and timeouts.
