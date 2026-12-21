# Bit protection in the 30.48M ASCII School network

[Research categories 61–70](RESEARCH.md#6170--protected-capabilities-in-the-30m-model) · [Separate AdamW residual control](README.md)

**Question.** Does constraining a subset of integer codes during training prevent useful skills from being overwritten, and how much new learning does it cost? Start with the actual eight-layer, width-512, feed-forward-2048 model, eight query heads, two KV heads, shared character embedding and output projection. There is no task-specific output head.

## Keep four states distinct

* Optimizer carry stores discarded updates in weight units. It never contributes to the forward pass.
* Refinement fields can participate in inference. Bit order, layout, scale and zero point are part of their contract.
* A learned route chooses which computation runs. Report missed or unwanted invocations separately.
* KV state carries context. Reset between independent examples and test future-token isolation.

## Test sequence

1. **61 and 65.** Validate on a CPU-only scratch fixture at full dense parameter count. Use one real attention output matrix for the first controlled edit. Keep the rest trainable. Compare dynamic scaling, fixed scales, and the same fixed scales with locked high bits from identical initial codes. Save the same lesson IDs, masks and update boundaries. Check clipping, weight decay, moment updates, packing, scale integrity, full restart and deliberate corruption. Require movement in writable fields. Isolate effects of quantization from the effects of locking.
2. **64 and 69.** On independently archived copies, derive sensitivity rankings on training probes only. Compare single-bit interventions with matched random positions and null interventions. Run both skill orders. Restore before every intervention. Save before and after logits, movement, prior gradients, margins, retention and unexpected changes. Evaluation scores never choose the protected set.
3. **63 and 67.** Compare gradual locks against fixed and randomly allocated bits with matching protected byte budgets. Gates may increase locks only at predeclared training boundaries. Save masks, anchors, decoder and stage transitions atomically. Reject any resume that downgrades a lock. Separate inherited moment history from explicit reset controls.
4. **62, 66 and 68.** Verify a bounded arithmetic or state primitive against a separate oracle. Insert it into the same model with a typed interface. Test its input, decoder and output in isolation, then routing, then final answers. Include broken scale, ordering, bypass and stale-cache controls. Only exhaustive discrete checks over a declared domain earn a preservation guarantee.
5. **70.** Compare programmed, learned-then-consolidated and still-writable regions in one network. Remove each in turn under matched capacity and accounting. Measure performance across 21 skills, composition and new tasks with the same 30M architecture. Run three or more paired seeds before scaling.

## Decision rules

No protected bit or protected decoder may drift. A lower precision view must reproduce its original values exactly. This does not guarantee unchanged full logits or retention. Compare fixed-scale controls first. Report tradeoffs in answers, interference, supervision, time and bytes without an assumed tolerance for quality. Reject unreachable routes and stalled writable regions as evidence of useful preservation.

The existing Q4 representation stores two offset codes per byte with zero point eight, signed levels from −7 to 7 and one FP32 scale per 32 weights. Code zero is unused. Clamp proposed codes into the intersection of the protected prefix interval and [1,15]. A bitwise merge by itself can wrap the writable field across a boundary. The first screen covers contiguous prefixes. Arbitrary masks require a nearest-valid-code projection with explicit tie handling. One locked field shares a decoder with its whole group.

Use a separate study ID and outputs from R4. Add Muon, saved optimizer residuals, distributed replicas and noncontiguous masks only after separate numerical and recovery checks. Never infer portability to them from a single-process AdamW test. Start the editor as a read-only inspection of candidate copies. Any eventual editing creates a new candidate with a verified source digest, an intervention record and a rollback by selecting the old candidate.

A full 30,482,944 by 16 by 21 FP32 sensitivity table would take 40,969,076,736 bytes before metadata. Screen positions before intervening and store only the selected traces. No allocation follows from this estimate.

## CPU scratch outcome

[Three-arm aggregate](fixture-v1/projection.json). The first attention output projection has 262,144 weights. Each group locks all four bits of eight codes and the upper two bits of sixteen codes, leaving eight codes unrestricted. Other matrices remain dense. The optimizer is AdamW with fresh FP32 moments, two single-example microbatches per update, norm clip 1, decay 0.1 and rate 0.00055. Both updates used the same ordered practice IDs and masks in each arm.

| Treatment | Code changes, steps 1 and 2 | Blocked proposals | Changed scales | Exact split replay |
| --- | --- | --- | --- | --- |
| Dynamic scales | 85,697 and 54,269 | 0 | 8,192 each step | Yes |
| Fixed scales | 86,930 and 54,632 | 0 | 0 | Yes |
| Fixed scales with locks | 54,706 and 32,174 | 54,504 | 0 | Yes |

No lock violations. Counts are events, so a given weight can appear twice. An unpacked anchor and mask use 262,144 bytes each, plus 32,768 bytes of reference scales. The simulation deliberately keeps those arrays even for controls and has dense FP32 parameters. No memory savings or behavioral guarantee follows. The restart check compares the next model, moments, trace and RNG. Corrupt scales, masks, offsets, protected codes and unused codes fail independent checks.
