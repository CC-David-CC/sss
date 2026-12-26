# Can a frozen 30M model use Qwen4’s n-gram table?

**For the same 288 adapter updates, three times as many practice positions helped more than changing the table precision.** Both frozen models did best with an adapter reading their own state. We could pass Qwen4’s features into both models, but neither showed convincing evidence that the pretrained associations improved transfer.

[Results](scores.json) · [Audit and budget calculator](../../../tools/residual/engram_reuse.py) · [Checks](../../../sss_tests/test_engram_reuse.py) · [Optional replay](../../../sss_integration/engram_reuse.py) · [Model training](../structured-teaching/dialogue/PROTOCOL.md)

![Mean packet validation loss across three readout seeds, with identical validation inputs and 288 updates](loss.svg)

## What changed with broader practice?

Mean next-token cross-entropy in nats on 1,536 held-out positions. **Lower is better.** Each adapted result averages three adapter initializations on the same backbone seed. The 9,216-position run was a follow-up after inspecting the first run. It includes the original practice windows. Both schedules consumed 36,864 target presentations.

| Frozen core | Practice positions × passes | Unchanged | Own state | BF16 | IQ4_NL | Wrong BF16 | Wrong IQ4_NL |
|---|---:|---:|---:|---:|---:|---:|---:|
| Packet | 3,072 × 12 | 2.1981 | 2.6345 | 3.1844 | 3.1878 | 3.1385 | 3.1287 |
| Packet | 9,216 × 4 | 2.1981 | **2.0191** | 2.2890 | 2.2968 | 2.3144 | 2.3159 |
| Sequence | 3,072 × 12 | 2.1448 | 2.5745 | 3.0049 | 3.0059 | 3.0068 | 2.9994 |
| Sequence | 9,216 × 4 | 2.1448 | **2.0130** | 2.2075 | 2.2087 | 2.2324 | 2.2327 |

The narrow packet BF16 run drove practice loss from 1.834 after one pass to 0.368 at its fixed endpoint. Held-out loss went from 2.107 to 3.184. The broader packet run had a smaller generalization gap. Its own-state adapter reached 1.967 at update 144 before finishing at 2.019. Validation readings are observations, not a stopping rule. The fixed endpoint leaves later behavior open.

**Dependence and useful transfer are different tests.** Keeping the broader packet BF16 adapter fixed and substituting the wrong rows at evaluation raised loss from 2.289 to 2.357. Training a separate adapter with the wrong addresses from the start gave 2.314. This comparison preserves a stable identifier for each context, so an adapter can still learn associations from scratch.

The broader packet comparison of correctly addressed BF16 against trained wrong addresses was −0.0254 nats, with a paired 95% interval of −0.0705 to +0.0232. For sequence it was −0.0249 [−0.0660, +0.0166]. In both cases the interval includes zero. In the packet case the comparison split by source was favorable on stories (3.217 versus 3.306) and unfavorable on dialogue (1.361 versus 1.323). These are exploratory slices. Failure to establish a benefit on this small sample does not rule one out.

## What was actually attached?

The [Qwen4-35B-A3B model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) and [configuration](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/config.json) describe the n-gram embedding. The single BF16 GGUF tensor in this run had 160,003,584 rows of width 128, including 498 padding rows. The host lookup selected eight bigram rows and eight trigram rows per ordinary Qwen token.

* We kept all weights frozen in the 30,482,944-parameter packet and sequence checkpoints, seed 7310, after 65,536 story and 16,384 dialogue updates. The same 4,096-entry SSS vocabulary and the original attention masks produced each final 512-coordinate state.
* For each prediction we reconstructed normalized text **only from SSS tokens already visible**. Dictionary tokens are space-separated and contiguous byte-fallback pieces rejoin. We tokenized that prefix again with Qwen4’s ordinary encoding. We used the final three Qwen IDs and the native Qwen4 row function. This tests static lexical lookup. It does not reproduce Qwen4’s internal gate, convolution or intermediate layers. The prefix lookup can cross a packet boundary even when the student reads only a summary of that packet.
* Each of the 16 heads in the wrong-address arms moves by half its own row range, modulo that head’s size. The shift is fixed for training and evaluation. Real and wrong rows come from the same checkpoint. Each precision has its own trained wrong-address arm.
* We read **101,473 distinct correctly addressed rows** on the larger schedule, 202,886 including controls. The reference GGML IQ4_NL encoder quantized each fetched row independently in blocks of 32, without an importance matrix. We decoded those blocks before training. The mean cosine of the 2,048-component BF16 and IQ4_NL inputs was 0.9969, and the relative L2 error was 0.0787. The corresponding full payloads would occupy 40.961 GB and 11.520 GB, respectively. No complete IQ4_NL file was required or verified. We made no claim about resident memory, cache behavior or speed.
* The adapter adds a residual to the final normalized state before the frozen tied vocabulary head. Each adapter has two bias-free linear maps, 2,048 → 64 → 512, SiLU and a zero-initialized final map. The 163,840 trainable parameters are separate from the core. Inputs are L2 normalized and scaled to unit root-mean-square. The state control repeats the normalized student state four times. This matches trainable parameter count while leaving the effective input rank and lookup cost different.
* Adapter seeds 101, 102 and 103 use matched batch orders and initialization. AdamW uses learning rate 0.001, weight decay 0.01, batch 128 and gradient norm limit 1. The two budgets use 24 or 72 updates per pass. All 60 fits finished. No teacher or target token enters the adapter input.
* We also ran two intentionally label-informed scoring checks, excluded from training and all model rankings. Adding a length-60 normalized answer embedding to the packet state reduced correct predictions from 868 to 838. A subsequent half-step along the exact negative loss gradient increased them to 913. The sequence counts were 870, 739 and 910. The failed first check is retained. A target vector alone can be a poor steering direction.

## Sample and uncertainty

The [source protocol and pinned links](../structured-teaching/dialogue/PROTOCOL.md) cover TinyStories and TinyDialogues. We sampled from the first million bytes of each train and validation text file, discarded the final potentially partial document, and chose one 48-token window per sampled document. Exact duplicate normalized documents and duplicate 47-token window prefixes were excluded within this sample. We used 96 then 288 training windows per source and the same 48 validation windows per source. We predicted the last 16 targets with causal masks. The first scored state also passed a prefix-only recomputation check. Input order within the expanded training set preserves the original windows within each source.

We verified equality of validation inputs and all four feature tensors across schedules. Of 1,536 held-out targets, 1,136 and 1,000 respectively had a final three-ID Qwen context absent from the corresponding practice sample. This is novelty relative to adapter practice, with possible overlap in pretraining. We do not know which examples Qwen4 saw. This small development sample supports no broad reasoning, blind transfer or grokking claim.

The audit averaged the three adapter seeds within each window, then resampled the 48 story and 48 dialogue windows independently with replacement for 4,000 draws, random seed 104. The reported limits are the 2.5th and 97.5th percentiles of paired mean loss differences. They describe window variation for these checkpoints. They exclude uncertainty over backbone seeds, source selection and multiple comparisons. In the larger packet trial IQ4_NL minus BF16 was +0.0078 nats [0.0032, 0.0124]. The sequence estimate was +0.0011 [−0.0035, +0.0056]. The precision gap is small here. These observations do not establish equivalence.

## Audit and replay

From the repository root, the following local commands need only Python’s standard library.

```sh
python -B -m tools.residual.engram_reuse
python -B -m unittest sss_tests.test_engram_reuse
```

In [scores.json](scores.json), each held slice is [mean loss, summed hits, summed positions]. Adapter counts repeat the same evaluation positions three times. The unchanged counts include each position once. The audit reconciles schedules, subset totals, matched controls and paired differences. Only aggregates are public.

The optional, checkpoint-specific replay requires authorized local copies of the matching SSS weights and lexicon, ordinary Qwen4 tokenizer assets, a single-tensor BF16 GGUF with a 256-byte header, the native Strata Q4Lite source and tokenizer utility, and a GGML library exporting the reference IQ4_NL routines. The Python runner checks the two checkpoint hashes. Use Python 3.12 with PyTorch 2.14, NumPy 2.5.5 and tiktoken 0.14.0. Keep all working files outside the repository.

Use a fresh private directory for each schedule. Place the matching checkpoints as `language.pt` (packet) and `sequence.pt`, plus `lex.json`, Qwen4 `tiktoken.model` and the first 1,000,000 bytes of each of the four source files under their original names. Set `SSS` to this checkout, `ENGINE` to the Q4Lite engine tree and `QWEN_TOOLS` to the directory with `qwen4_tokenizer.py`. Set `QWEN4_BF16_GGUF` and `GGML_LIB` to absolute file paths. Use `COUNT=96` and then `COUNT=288` in separate directories.

```sh
export PYTHONPATH="$SSS:$QWEN_TOOLS"
export QWEN4_BF16_GGUF GGML_LIB
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -I "$ENGINE/include" -O2 -std=c++17 -fPIC -shared \
    "$ENGINE/src/q4lite/q4_ple.cpp" "$SSS/tools/residual/qwen4_lookup.cpp" -o indices.so
python -B -m sss_integration.engram_reuse prepare --per-source "$COUNT"
python -B -m sss_integration.engram_reuse packet --per-source "$COUNT"
python -B -m sss_integration.engram_reuse sequence --per-source "$COUNT"
```

The [native bridge](../../../tools/residual/qwen4_lookup.cpp) uses layer index 0, seed 1234 and document boundary ID 248044. The private audit rebuilt all four feature tensors for the original sample and reproduced all 15 readings for the first packet adapter seed exactly with the optional runner.

## What to test next

Pair an adapter that can gate the student state and lexical features with a matched state-only control. Separately teach a recurrent reader to use the current state to retrieve a new key. Freeze the reader, change only the facts in a held-out bank and check whether answers follow the edits. Include a correct-row oracle, shuffled values, empty results, distractor edits and the unchanged core. Measure answer accuracy, read count and time independently. A fixed Qwen n-gram table alone cannot establish that a reader transfers to an unseen bank.
