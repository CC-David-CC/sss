# How many examples should come before a question?

[Training context](../amount-rtx-12288/README.md) · [Native context](../cue-rtx-12288/README.md) · [Two-rule procedure](../choice-rtx-12288/README.md)

**Give the example a job.** Imagine a table with two possible instructions for each key. If the last question gives the instruction, the reader can look up the answer directly. If the instruction is missing, a single worked example can reveal it. That still leaves the reader with the job of finding and returning the new value.

- **Instruction given.** The isolated readers answered 283 of 288 correctly alone and 2 with one worked example. See [which question they answered](../CONTEXT-INTERVENTION.md).
- **Instruction missing.** A program compared two possible instructions using the same readers. With one, two and seven same-table examples it solved 137, 137 and 137 of 144 three-part tests. Using another table gave 136, 137 and 137. Seven examples required four times as many input positions as one.

That program already knew the alternatives. The separately trained local readers tried to use the examples directly. The chart shows both methods. These short, unambiguous examples cannot tell us how many demonstrations are useful when the examples are noisy or each supplies a different clue.

Read each row across. Each column adds one more solved example before the same final request. The reader must supply a value and stop. The scored targets come from development tables outside training.

![Example count and gains with longer prefixes](examples.svg)

## What does each row do?

- **Isolated** trains on eight independent questions per step. **Pairs**, **Groups of four** and **Full access** show earlier worked examples within groups of two, four and eight. During training the average question has 0.5, 1.5 and 3.5 earlier examples, respectively.
- **Local preference** keeps access but divides the attention odds by four per boundary crossed at equal scores. **Local + hidden** also omits the instruction in half of training packs.
- **Score two rules** uses the frozen isolated reader. An external procedure knows the two candidate instructions. It asks the reader which better predicts the worked answers and supplies its choice at the end. The procedure receives no target labels.

Each reader has 30,451,712 trainable parameters and trained for 12,288 updates. Compare lengths on the same row. Moving between rows can change both training and inference. The isolated row and two-rule procedure use identical weights within each seed on different tasks.

## Same final question, different histories

The first panel gives the operation and tests 96 requests per seed using same-table examples. In the last two panels one demonstration can identify the missing rule. At zero the instruction is ambiguous. U and V have identical worked answers. U and W have the same example keys. The required answer changes in both contrasts. All three must succeed. No displayed worked answer equals either candidate answer. See the [construction](../CONTEXT-CUES.md).

The three seeds reuse the same 48 tables. Other-table demonstrations reuse 24 reciprocal pairs. Totals count repeated evaluations. The 288 single questions and 144 triples are different outcomes. This exploratory synthesis was added after the first full local-preference run and uses development probes.

|Reader|Task|Out of|0|1|2|3|4|5|6|7|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Isolated|Given|288|283|2|3|5|5|5|5|5|
|Pairs|Given|288|27|25|28|30|29|24|23|24|
|Groups of four|Given|288|27|24|21|18|22|21|20|20|
|Full access|Given|288|22|22|22|22|21|24|25|25|
|Local preference|Given|288|22|24|26|28|29|30|29|29|
|Local + hidden|Given|288|14|17|17|20|20|18|22|18|
|Local preference|Hidden, same|144|0|0|0|0|0|0|0|0|
|Local + hidden|Hidden, same|144|0|0|0|0|0|0|0|0|
|Score two rules|Hidden, same|144|0|137|137|137|137|137|137|137|
|Local preference|Hidden, other|144|0|0|0|0|0|0|0|0|
|Local + hidden|Hidden, other|144|0|0|0|0|0|0|0|0|
|Score two rules|Hidden, other|144|0|136|137|137|137|137|137|137|

## Which training setup uses its time well?

Each update supervised eight questions at 800 positions total. With pairs there were four independent groups of two. With fours there were two independent groups of four. An answer sees earlier examples in its group only. The last two conditions use the same group of eight with a different attention preference.

All counts here are out of 3,456 standalone trials on the same 1,152 fresh questions across three seeds. **Row** counts how often block four's highest attention mass identified the right table row. **Row only** is the subset with a wrong final answer or stop. It is an internal measurement and cannot tell us whether the model actually used the row. **Kept** requires a correct answer and stop at both 9,216 and 12,288 updates. Divide kept by total training seconds. This yield depends on the chosen question bank and checkpoint interval.

|Training|Row|Row only|Exact|Kept|Train s|Kept/s|
|---|---:|---:|---:|---:|---:|---:|
|Isolated|3448|83|3370|3214|1519.4|2.115|
|Pairs|3284|2987|310|51|1610.5|0.032|
|Groups of four|2320|2122|291|1|1582.6|0.001|
|Full access|413|375|288|0|1972.8|0.000|
|Local preference|1354|1243|287|2|1892.3|0.001|
|Local + hidden|1407|1288|296|0|1831.6|0.000|

## How quickly did standalone answers stick?

Take the separate 1,152-question standalone census with the instruction shown. Each reader started with zero exact answers on this test. Kept counts the same questions answered correctly at both 9,216 and 12,288 updates. Each stable answer counts once. A rate divides that count by all training seconds through 12,288. It is a descriptive yield on this fixed bank. Learning can vary over time. A model can guess correctly twice. Training seconds exclude evaluation, saves and retries. Desktop load varied. See [measured clocks](../cue-rtx-12288/DETAIL.md).

|Seed|Training|9,216|12,288|Kept|Gained|Lost|Train s|Kept/s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|1152|1147|1147|0|5|567.5|2.021|
|7612|[Pairs](../depth-rtx-12288/7612-grouped-open2.json)|91|108|2|106|89|554.4|0.004|
|7612|[Groups of four](../depth-rtx-12288/7612-grouped-open4.json)|93|104|0|104|93|543.6|0.000|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|96|96|0|96|96|679.0|0.000|
|7612|[Local preference](../cue-rtx-12288/7612-local-explicit.json)|96|96|0|96|96|618.7|0.000|
|7612|[Local + hidden](../cue-rtx-12288/7612-local-latent.json)|96|96|0|96|96|647.3|0.000|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|987|1117|966|151|21|492.5|1.961|
|7613|[Pairs](../depth-rtx-12288/7613-grouped-open2.json)|89|101|9|92|80|493.6|0.018|
|7613|[Groups of four](../depth-rtx-12288/7613-grouped-open4.json)|90|91|1|90|89|515.9|0.002|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|98|96|0|96|98|618.0|0.000|
|7613|[Local preference](../cue-rtx-12288/7613-local-explicit.json)|96|94|0|94|96|568.6|0.000|
|7613|[Local + hidden](../cue-rtx-12288/7613-local-latent.json)|96|104|0|104|96|593.1|0.000|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|1146|1106|1101|5|45|459.3|2.397|
|7614|[Pairs](../depth-rtx-12288/7614-grouped-open2.json)|100|101|40|61|60|562.5|0.071|
|7614|[Groups of four](../depth-rtx-12288/7614-grouped-open4.json)|96|96|0|96|96|523.1|0.000|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|96|96|0|96|96|675.8|0.000|
|7614|[Local preference](../cue-rtx-12288/7614-local-explicit.json)|95|97|2|95|93|705.0|0.003|
|7614|[Local + hidden](../cue-rtx-12288/7614-local-latent.json)|96|96|0|96|96|591.3|0.000|

## Is the extra evidence worth the time?

Only the [two-rule procedure](../choice-rtx-12288/DETAIL.md) records a synchronized clock at each length. Count solved triples out of 48 per seed. Gained and lost compare with **one** example on the same target. Divide the total solved across all three seeds by the sum of seconds for all 432 histories, including failures. That clock covers choosing and generating. It excludes loading, constructing the probes and grading.

These are batched measurements in a fixed order, with one timing per seed and condition on a shared desktop. They describe this replay. Small differences need repeated, counterbalanced timings. Native timings do not isolate each length.

|Table|Shown|7612|7613|7614|Total /144|Gained|Lost|Seconds|Triples/s|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|same|1|48|44|45|137|0|0|1.490|91.96|
|same|2|48|44|45|137|0|0|2.227|61.51|
|same|3|48|44|45|137|0|0|2.976|46.03|
|same|4|48|44|45|137|0|0|3.724|36.79|
|same|5|48|44|45|137|0|0|4.455|30.75|
|same|6|48|44|45|137|0|0|5.208|26.31|
|same|7|48|44|45|137|0|0|5.954|23.01|
|other|1|48|43|45|136|0|0|1.501|90.58|
|other|2|48|44|45|137|1|0|2.243|61.09|
|other|3|48|44|45|137|1|0|2.991|45.80|
|other|4|48|44|45|137|1|0|3.726|36.77|
|other|5|48|44|45|137|1|0|4.470|30.65|
|other|6|48|44|45|137|1|0|5.220|26.25|
|other|7|48|44|45|137|1|0|5.969|22.95|

## Which part failed?

The [two-rule procedure](../CONTEXT-CHOICE.md) chooses an instruction and then asks the frozen reader for the final value. Each test requires success on all three histories of a table. **Both** means three correct choices and three exact answers with stops. **Choice only** means the reader missed at least one answer or stop despite all choices being correct. **Answer only** means at least one choice was wrong even though the three outputs were correct. **Neither** means both tests failed, possibly on different histories.

The four columns sum to 144 table trials per row. The final column counts answer failures despite correct choices, divided by the number of perfect choices. Its denominator can change with example count. Dashes indicate an empty denominator.

|Table|Shown|Both|Choice only|Answer only|Neither|Failed after correct choices|
|---|---:|---:|---:|---:|---:|---:|
|same|1|137|7|0|0|7/144|
|same|2|137|7|0|0|7/144|
|same|3|137|7|0|0|7/144|
|same|4|137|7|0|0|7/144|
|same|5|137|7|0|0|7/144|
|same|6|137|7|0|0|7/144|
|same|7|137|7|0|0|7/144|
|other|1|136|7|0|1|7/143|
|other|2|137|7|0|0|7/144|
|other|3|137|7|0|0|7/144|
|other|4|137|7|0|0|7/144|
|other|5|137|7|0|0|7/144|
|other|6|137|7|0|0|7/144|
|other|7|137|7|0|0|7/144|

## Could the reader locate a key but still miss the answer?

On each of the 1,152 explicit standalone questions, the [reader](../../../../../../sss_integration/reader_context_depth.py) scores a table row. Key and instruction count matches to the two parts of its address. Row requires both. Row + answer also requires a correct output and stop. The symbols column counts distinct first outputs, including any outside the 12 possible answers. All counts use the final checkpoint.

A constant valid answer followed by a stop earns 96 exact answers. We reuse the [original scores](../../../../../../tools/residual/reader_context_amount.py). Skill is 100 × (exact − 96) / 1,056. Bits per answer symbol is log₂(12) minus the model's mean loss on that symbol in bits. A negative bits score means a uniform distribution on the 12 valid answers gave better average log likelihood. Neither baseline applies to the separate 96-request subset or to the hidden triples.

|Seed|Training|Key|Instruction|Row|Row + answer|Symbols|Exact|Skill|Bits/symbol|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Isolated|1151|1152|1151|1147|12|1147|+99.53|+3.5489|
|7612|Pairs|1116|1151|1115|105|11|108|+1.14|-0.0191|
|7612|Groups of four|1008|1147|1003|89|4|104|+0.76|-0.0095|
|7612|Full access|130|1152|130|14|1|96|+0.00|-0.0029|
|7612|Local preference|115|1152|115|10|3|96|+0.00|-0.0022|
|7612|Local + hidden|186|628|93|12|2|96|+0.00|-0.0065|
|7613|Isolated|1152|1146|1146|1112|12|1117|+96.69|+3.3336|
|7613|Pairs|1039|1140|1036|94|6|101|+0.47|-0.0234|
|7613|Groups of four|1130|1152|1130|90|5|91|-0.47|-0.0135|
|7613|Full access|187|1152|187|14|1|96|+0.00|-0.0045|
|7613|Local preference|99|1152|99|6|2|94|-0.19|-0.0028|
|7613|Local + hidden|1152|569|569|48|2|104|+0.76|-0.0077|
|7614|Isolated|1151|1152|1151|1106|12|1106|+95.64|+3.4536|
|7614|Pairs|1134|1151|1133|98|6|101|+0.47|-0.0298|
|7614|Groups of four|187|1152|187|19|1|96|+0.00|-0.0062|
|7614|Full access|96|1152|96|10|1|96|+0.00|-0.0071|
|7614|Local preference|1140|1152|1140|95|2|97|+0.09|-0.0121|
|7614|Local + hidden|1142|752|745|59|1|96|+0.00|-0.0088|

## Did six extra examples recover errors?

Each row uses the same 48 final questions for that seed and table source. Count all three histories correct with stops. The difference is seven minus one. Dashes mean only the net change can be recovered. The native other-table records measure transitions from a *same-table* one-example reference. They cannot tell us which answers changed within that row.

|Seed|Reader|Table|One|Seven|Kept|Gained|Lost|Net|
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|[Local preference](../cue-rtx-12288/7612-local-explicit.json)|same|0|0|0|0|0|+0|
|7612|[Local preference](../cue-rtx-12288/7612-local-explicit.json)|other|0|0|—|—|—|+0|
|7612|[Local + hidden](../cue-rtx-12288/7612-local-latent.json)|same|0|0|0|0|0|+0|
|7612|[Local + hidden](../cue-rtx-12288/7612-local-latent.json)|other|0|0|—|—|—|+0|
|7612|[Score two rules](../choice-rtx-12288/7612.json)|same|48|48|48|0|0|+0|
|7612|[Score two rules](../choice-rtx-12288/7612.json)|other|48|48|48|0|0|+0|
|7613|[Local preference](../cue-rtx-12288/7613-local-explicit.json)|same|0|0|0|0|0|+0|
|7613|[Local preference](../cue-rtx-12288/7613-local-explicit.json)|other|0|0|—|—|—|+0|
|7613|[Local + hidden](../cue-rtx-12288/7613-local-latent.json)|same|0|0|0|0|0|+0|
|7613|[Local + hidden](../cue-rtx-12288/7613-local-latent.json)|other|0|0|—|—|—|+0|
|7613|[Score two rules](../choice-rtx-12288/7613.json)|same|44|44|44|0|0|+0|
|7613|[Score two rules](../choice-rtx-12288/7613.json)|other|43|44|43|1|0|+1|
|7614|[Local preference](../cue-rtx-12288/7614-local-explicit.json)|same|0|0|0|0|0|+0|
|7614|[Local preference](../cue-rtx-12288/7614-local-explicit.json)|other|0|0|—|—|—|+0|
|7614|[Local + hidden](../cue-rtx-12288/7614-local-latent.json)|same|0|0|0|0|0|+0|
|7614|[Local + hidden](../cue-rtx-12288/7614-local-latent.json)|other|0|0|—|—|—|+0|
|7614|[Score two rules](../choice-rtx-12288/7614.json)|same|45|45|45|0|0|+0|
|7614|[Score two rules](../choice-rtx-12288/7614.json)|other|45|45|45|0|0|+0|

## Count the work as well

The [native reader](../../../../../../sss_integration/reader_context.py) runs two passes over an entire sequence of n + 1 requests. The [external procedure](../../../../../../sss_integration/reader_context_choice.py) runs two independent scores per demonstration plus two passes to generate the final answer. Both process 200 × (n + 1) positions per final question. Neither caches the first pass. Dense attention scores grow quadratically in the first case and linearly in the second.

Quantities below are **per final question**, counting masked score slots in eight heads and eight blocks. The forward matrix estimate uses [the same projections and counting convention](../CONTEXT-CUES.md), two operations per multiply-add. This excludes softmax, masking, normalization, lookup, elementwise work, scheduling and selection. These numbers cannot establish a wall-clock speed ratio.

|Shown|Positions|Native score slots|Two-rule slots|Native GFLOP|Two-rule GFLOP|
|---:|---:|---:|---:|---:|---:|
|0|200|1,280,000|1,280,000|12.492|12.492|
|1|400|5,120,000|2,560,000|25.640|24.985|
|2|600|11,520,000|3,840,000|39.443|37.477|
|3|800|20,480,000|5,120,000|53.901|49.969|
|4|1,000|32,000,000|6,400,000|69.015|62.461|
|5|1,200|46,080,000|7,680,000|84.784|74.954|
|6|1,400|62,720,000|8,960,000|101.208|87.446|
|7|1,600|81,920,000|10,240,000|118.288|99.938|

## How many triples per million processed positions?

Divide each total by 144 triples × three final questions × the positions per question, then multiply by one million. Seven examples require four times as many positions as one. To increase the yield per position they must solve more than four times as many triples. The zero-example condition is ambiguous and omitted here.

|Reader|Table|1|2|3|4|5|6|7|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|Local preference|Same|0.00|0.00|0.00|0.00|0.00|0.00|0.00|
|Local + hidden|Same|0.00|0.00|0.00|0.00|0.00|0.00|0.00|
|Score two rules|Same|792.82|528.55|396.41|317.13|264.27|226.52|198.21|
|Local preference|Other|0.00|0.00|0.00|0.00|0.00|0.00|0.00|
|Local + hidden|Other|0.00|0.00|0.00|0.00|0.00|0.00|0.00|
|Score two rules|Other|787.04|528.55|396.41|317.13|264.27|226.52|198.21|

## Three different uses of examples

1. **Training in batches.** A batch can save hardware time while each question keeps its own attention mask. In a different setting, [the Llama 3 team, §3.2](https://arxiv.org/html/2407.21783v3) found that separating documents mattered more during very long context training than in standard pretraining. Our questions are short and the same table may recur within an update.
2. **Prompting.** The model reads a longer sequence and generates the answer itself. [Agarwal et al.](https://arxiv.org/html/2404.11018v2) saw accuracy rise and later fall as they added GPQA demonstrations with reference rationales. The useful counts in that study cannot predict the useful counts here.
3. **Choosing an instruction.** A program can test a proposed rule by asking how likely it makes the demonstrated answer. [Zhou et al.](https://arxiv.org/pdf/2211.01910#page=5) studied this score for candidate prompts. Here we supply just two possible rules in advance and measure the selected rule and the final answer separately.

## Reproduce from the SSS root

Run the following commands offline with the published aggregates.

```sh
python -S -m unittest sss_tests.test_reader_context_budget
python -S -m tools.residual.reader_context_budget docs/residual/reader-transfer/paired/substeps/context-budget-12288 --check
```

Omit `--check` and give a new directory to build another copy. This report requires the complete three-seed set. No training, tuning, blind evaluation or new checkpoint selection takes place.
