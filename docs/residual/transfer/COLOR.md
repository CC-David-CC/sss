# Does the reader count the requested color?

The [384-step pilot](PILOT.md) asked for red throughout practice. On 22 lists where the red and blue totals differed, the continued model got both questions right once. The [same reader](SELECTION.md) now receives a controlled change to practice. Keep the original pilot and its development panel intact.

## Matched comparison

From each of the two starting states, train once with red requested throughout and once with requests cycling through red, blue and green. A seeded random offset sets the first requested color for each list. Every three visits to that list cover all three colors. The schedules share the original training inputs, owner selection, stories, language windows, optimizer, steps and teacher weight. Only the color in the question and its correct count change. Retain the original red, story and intervention scores. Each arm has a 12,288-update budget.

The new 48-scene development panel excludes the original practice and development boards, including changes of row order. Every scene has three questions. The selected list has three different color totals summing to six. Each of the sorted triples (0,1,5), (0,2,4) and (1,2,3) occurs in 16 scenes. All four owner positions appear equally often. Some short payloads can recur. The test measures use of a question within a fixed list length.

The primary score is scenes with three correct answers through the stop marker. Report each color, learned and forced selection, a forced wrong row, first observed sweep and subsequent regressions. A fixed-red question with the original three targets must score zero whole scenes. Forced wrong rows can accidentally match a blue or green count. A target color reaches the answer pass only. Selection must remain identical across the three requests. Compare at equal updates in each initialization pair. One seed cannot support a general ranking.

[Generator](../../../sss/suites/ascii_school/requested_color.py) · [Runner](../../../sss_integration/evidence_numbers.py) · [Local tests](../../../sss_integration/test_requested_color.py)

Use the [same parent commands](SELECTION.md) with separate output folders and `--colors red` or `--colors varied`. Leave `--condition taught` in both. Run `python -B -m unittest sss_integration.test_requested_color` locally.

[Full results through 12,288 updates, paired curves and controls](RESULTS.md)
