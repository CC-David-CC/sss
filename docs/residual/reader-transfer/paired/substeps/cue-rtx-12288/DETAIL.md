# Accounting for every example

[Overview](README.md)

The training clock is synchronized around updates. Evaluation is separate. Save covers writing and reading back the private rolling checkpoint. Wall includes setup, evaluation and saves through the final seal, excluding time between invocations and work discarded after the last verified save. A resumed historical control without a cumulative wall clock is marked unknown. Historical saves were not timed separately. The desktop also renders graphics. Resource comparisons are descriptive.

## Training costs

|Seed|Condition|Train s|Eval s|Save s|Wall s|Requests/s|Positions/s|Peak MiB allocated|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|679.0|112.7|unknown|809.8|144.8|14,479|951.8|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|567.5|104.3|unknown|unknown|173.2|17,322|788.5|
|7612|[Local preference](7612-local-explicit.json)|618.7|211.2|8.6|850.4|158.9|15,889|960.5|
|7612|[Local + hidden](7612-local-latent.json)|647.3|197.7|7.6|862.5|151.9|15,187|960.5|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|618.0|108.1|unknown|unknown|159.1|15,908|951.8|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|492.5|106.7|unknown|614.7|199.6|19,958|788.9|
|7613|[Local preference](7613-local-explicit.json)|568.6|191.5|7.4|777.1|172.9|17,289|960.5|
|7613|[Local + hidden](7613-local-latent.json)|593.1|197.0|7.3|802.8|165.8|16,576|960.5|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|675.8|126.4|unknown|unknown|145.5|14,546|951.8|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|459.3|125.8|unknown|596.2|214.0|21,402|788.9|
|7614|[Local preference](7614-local-explicit.json)|705.0|215.8|7.3|933.3|139.4|13,943|960.5|
|7614|[Local + hidden](7614-local-latent.json)|591.3|194.0|7.3|798.5|166.3|16,625|960.5|

## Standalone trajectory

All training positions count, including precursors. Estimated forward matrix work includes all dense attention score slots and projections. One TFLOP is one trillion operations. These are counts, not measured hardware throughput. See the [assumptions](../CONTEXT-CUES.md). Row counts block four's top row. Practice /1,536 and fresh /1,152 require the whole answer. Retained compares to the preceding reading.

|Seed|Condition|Steps|Requests|Positions|Score entries|TFLOP|Train s|Practice|Row|Fresh|Retained|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|96|768|76,800|3,932,160,000|5.678|5.0|128|48|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|288|2,304|230,400|11,796,480,000|17.034|15.5|129|99|95|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|576|4,608|460,800|23,592,960,000|34.067|30.6|128|119|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|1,152|9,216|921,600|47,185,920,000|68.134|62.7|128|120|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|96.1|128|114|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|128.1|128|128|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|172.2|128|101|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|257.5|128|125|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|333.3|128|208|96|0|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|494.7|128|144|96|96|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|679.0|128|130|96|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|96|768|76,800|491,520,000|4.797|4.4|128|47|96|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|288|2,304|230,400|1,474,560,000|14.391|13.1|128|59|96|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|576|4,608|460,800|2,949,120,000|28.782|25.8|128|98|96|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|1,152|9,216|921,600|5,898,240,000|57.564|57.2|128|127|96|96|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|1,728|13,824|1,382,400|8,847,360,000|86.347|82.8|128|198|96|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|2,304|18,432|1,843,200|11,796,480,000|115.129|108.3|130|332|102|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|3,072|24,576|2,457,600|15,728,640,000|153.505|142.0|141|698|99|0|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|4,608|36,864|3,686,400|23,592,960,000|230.258|209.1|134|1140|95|45|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|6,144|49,152|4,915,200|31,457,280,000|307.010|316.6|727|1104|539|49|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|9,216|73,728|7,372,800|47,185,920,000|460.515|444.1|1536|1152|1152|539|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|12,288|98,304|9,830,400|62,914,560,000|614.020|567.5|1530|1151|1147|1147|
|7612|[Local preference](7612-local-explicit.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7612|[Local preference](7612-local-explicit.json)|96|768|76,800|3,932,160,000|5.678|4.6|128|51|96|0|
|7612|[Local preference](7612-local-explicit.json)|288|2,304|230,400|11,796,480,000|17.034|13.5|128|48|96|0|
|7612|[Local preference](7612-local-explicit.json)|576|4,608|460,800|23,592,960,000|34.067|27.3|128|99|96|0|
|7612|[Local preference](7612-local-explicit.json)|1,152|9,216|921,600|47,185,920,000|68.134|54.8|128|100|96|96|
|7612|[Local preference](7612-local-explicit.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|81.1|128|75|96|0|
|7612|[Local preference](7612-local-explicit.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|108.8|128|111|96|0|
|7612|[Local preference](7612-local-explicit.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|144.7|131|103|99|0|
|7612|[Local preference](7612-local-explicit.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|216.5|127|97|97|0|
|7612|[Local preference](7612-local-explicit.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|287.8|128|102|96|0|
|7612|[Local preference](7612-local-explicit.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|441.5|128|99|96|0|
|7612|[Local preference](7612-local-explicit.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|618.7|128|115|96|0|
|7612|[Local + hidden](7612-local-latent.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7612|[Local + hidden](7612-local-latent.json)|96|768|76,800|3,932,160,000|5.678|4.5|128|49|96|0|
|7612|[Local + hidden](7612-local-latent.json)|288|2,304|230,400|11,796,480,000|17.034|13.3|128|48|96|0|
|7612|[Local + hidden](7612-local-latent.json)|576|4,608|460,800|23,592,960,000|34.067|26.4|128|47|96|0|
|7612|[Local + hidden](7612-local-latent.json)|1,152|9,216|921,600|47,185,920,000|68.134|53.1|128|48|96|96|
|7612|[Local + hidden](7612-local-latent.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|79.8|128|55|96|0|
|7612|[Local + hidden](7612-local-latent.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|106.5|128|50|96|0|
|7612|[Local + hidden](7612-local-latent.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|142.6|128|50|96|0|
|7612|[Local + hidden](7612-local-latent.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|222.6|128|62|96|0|
|7612|[Local + hidden](7612-local-latent.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|308.4|124|58|98|89|
|7612|[Local + hidden](7612-local-latent.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|487.7|128|68|96|8|
|7612|[Local + hidden](7612-local-latent.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|647.3|136|93|96|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|0|0|0|0|0.000|0.0|0|52|0|—|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|96|768|76,800|3,932,160,000|5.678|4.5|127|48|97|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|288|2,304|230,400|11,796,480,000|17.034|24.1|128|94|96|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|576|4,608|460,800|23,592,960,000|34.067|39.1|128|109|96|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|1,152|9,216|921,600|47,185,920,000|68.134|69.2|128|92|96|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|98.3|128|82|96|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|127.6|129|100|96|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|164.4|127|102|98|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|238.9|128|95|97|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|316.4|128|106|96|1|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|465.6|128|170|98|0|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|618.0|128|187|96|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|0|0|0|0|0.000|0.0|0|52|0|—|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|96|768|76,800|491,520,000|4.797|4.2|129|49|95|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|288|2,304|230,400|1,474,560,000|14.391|11.4|128|49|96|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|576|4,608|460,800|2,949,120,000|28.782|22.7|128|102|96|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|1,152|9,216|921,600|5,898,240,000|57.564|44.6|128|457|96|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|1,728|13,824|1,382,400|8,847,360,000|86.347|68.5|130|646|91|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|2,304|18,432|1,843,200|11,796,480,000|115.129|91.8|128|848|96|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|3,072|24,576|2,457,600|15,728,640,000|153.505|123.2|128|1007|94|0|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|4,608|36,864|3,686,400|23,592,960,000|230.258|185.9|385|1140|265|1|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|6,144|49,152|4,915,200|31,457,280,000|307.010|245.9|867|1130|635|79|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|9,216|73,728|7,372,800|47,185,920,000|460.515|376.2|1340|1119|987|516|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|12,288|98,304|9,830,400|62,914,560,000|614.020|492.5|1508|1146|1117|966|
|7613|[Local preference](7613-local-explicit.json)|0|0|0|0|0.000|0.0|0|52|0|—|
|7613|[Local preference](7613-local-explicit.json)|96|768|76,800|3,932,160,000|5.678|4.4|128|49|96|0|
|7613|[Local preference](7613-local-explicit.json)|288|2,304|230,400|11,796,480,000|17.034|13.1|128|50|96|0|
|7613|[Local preference](7613-local-explicit.json)|576|4,608|460,800|23,592,960,000|34.067|26.2|128|59|96|0|
|7613|[Local preference](7613-local-explicit.json)|1,152|9,216|921,600|47,185,920,000|68.134|53.1|128|51|96|0|
|7613|[Local preference](7613-local-explicit.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|80.7|128|82|96|0|
|7613|[Local preference](7613-local-explicit.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|108.2|128|76|96|0|
|7613|[Local preference](7613-local-explicit.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|142.9|128|50|96|0|
|7613|[Local preference](7613-local-explicit.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|213.3|128|54|96|0|
|7613|[Local preference](7613-local-explicit.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|283.3|128|88|96|96|
|7613|[Local preference](7613-local-explicit.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|423.6|128|78|96|0|
|7613|[Local preference](7613-local-explicit.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|568.6|132|99|94|0|
|7613|[Local + hidden](7613-local-latent.json)|0|0|0|0|0.000|0.0|0|52|0|—|
|7613|[Local + hidden](7613-local-latent.json)|96|768|76,800|3,932,160,000|5.678|4.4|128|49|96|0|
|7613|[Local + hidden](7613-local-latent.json)|288|2,304|230,400|11,796,480,000|17.034|13.0|128|587|96|0|
|7613|[Local + hidden](7613-local-latent.json)|576|4,608|460,800|23,592,960,000|34.067|26.9|128|575|96|0|
|7613|[Local + hidden](7613-local-latent.json)|1,152|9,216|921,600|47,185,920,000|68.134|53.9|128|576|96|0|
|7613|[Local + hidden](7613-local-latent.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|81.0|128|582|96|0|
|7613|[Local + hidden](7613-local-latent.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|108.6|128|605|96|0|
|7613|[Local + hidden](7613-local-latent.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|144.9|128|572|96|0|
|7613|[Local + hidden](7613-local-latent.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|220.2|128|588|96|0|
|7613|[Local + hidden](7613-local-latent.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|293.8|128|571|96|96|
|7613|[Local + hidden](7613-local-latent.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|443.6|128|600|96|0|
|7613|[Local + hidden](7613-local-latent.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|593.1|155|569|104|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|96|768|76,800|3,932,160,000|5.678|4.3|128|48|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|288|2,304|230,400|11,796,480,000|17.034|12.7|128|90|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|576|4,608|460,800|23,592,960,000|34.067|26.1|128|104|96|96|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|1,152|9,216|921,600|47,185,920,000|68.134|51.9|128|96|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|77.1|128|90|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|106.8|128|107|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|143.0|128|98|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|228.0|128|93|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|315.6|128|89|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|498.4|128|103|96|0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|675.8|128|96|96|0|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|96|768|76,800|491,520,000|4.797|3.2|128|48|96|0|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|288|2,304|230,400|1,474,560,000|14.391|9.7|128|50|96|0|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|576|4,608|460,800|2,949,120,000|28.782|19.9|128|565|96|0|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|1,152|9,216|921,600|5,898,240,000|57.564|41.0|128|1082|96|0|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|1,728|13,824|1,382,400|8,847,360,000|86.347|61.8|143|1100|94|0|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|2,304|18,432|1,843,200|11,796,480,000|115.129|83.6|240|1088|160|6|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|3,072|24,576|2,457,600|15,728,640,000|153.505|112.9|576|1144|424|108|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|4,608|36,864|3,686,400|23,592,960,000|230.258|169.2|1489|1146|1114|416|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|6,144|49,152|4,915,200|31,457,280,000|307.010|225.0|1530|1152|1146|1108|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|9,216|73,728|7,372,800|47,185,920,000|460.515|342.8|1532|1151|1146|1140|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|12,288|98,304|9,830,400|62,914,560,000|614.020|459.3|1475|1151|1106|1101|
|7614|[Local preference](7614-local-explicit.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7614|[Local preference](7614-local-explicit.json)|96|768|76,800|3,932,160,000|5.678|4.4|128|49|96|0|
|7614|[Local preference](7614-local-explicit.json)|288|2,304|230,400|11,796,480,000|17.034|13.1|128|49|96|0|
|7614|[Local preference](7614-local-explicit.json)|576|4,608|460,800|23,592,960,000|34.067|26.9|128|99|96|96|
|7614|[Local preference](7614-local-explicit.json)|1,152|9,216|921,600|47,185,920,000|68.134|57.1|128|110|96|0|
|7614|[Local preference](7614-local-explicit.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|88.8|128|162|96|0|
|7614|[Local preference](7614-local-explicit.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|122.2|129|190|95|0|
|7614|[Local preference](7614-local-explicit.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|166.0|128|302|96|0|
|7614|[Local preference](7614-local-explicit.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|256.6|128|349|96|0|
|7614|[Local preference](7614-local-explicit.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|348.7|128|527|96|0|
|7614|[Local preference](7614-local-explicit.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|536.1|128|718|95|0|
|7614|[Local preference](7614-local-explicit.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|705.0|150|1140|97|2|
|7614|[Local + hidden](7614-local-latent.json)|0|0|0|0|0.000|0.0|0|48|0|—|
|7614|[Local + hidden](7614-local-latent.json)|96|768|76,800|3,932,160,000|5.678|4.4|128|47|96|0|
|7614|[Local + hidden](7614-local-latent.json)|288|2,304|230,400|11,796,480,000|17.034|13.1|128|48|96|0|
|7614|[Local + hidden](7614-local-latent.json)|576|4,608|460,800|23,592,960,000|34.067|26.8|128|96|96|96|
|7614|[Local + hidden](7614-local-latent.json)|1,152|9,216|921,600|47,185,920,000|68.134|54.5|128|157|96|0|
|7614|[Local + hidden](7614-local-latent.json)|1,728|13,824|1,382,400|70,778,880,000|102.201|81.3|128|578|96|0|
|7614|[Local + hidden](7614-local-latent.json)|2,304|18,432|1,843,200|94,371,840,000|136.268|109.0|128|634|96|0|
|7614|[Local + hidden](7614-local-latent.json)|3,072|24,576|2,457,600|125,829,120,000|181.691|146.1|128|652|96|0|
|7614|[Local + hidden](7614-local-latent.json)|4,608|36,864|3,686,400|188,743,680,000|272.536|221.8|128|725|96|0|
|7614|[Local + hidden](7614-local-latent.json)|6,144|49,152|4,915,200|251,658,240,000|363.382|295.3|128|750|96|0|
|7614|[Local + hidden](7614-local-latent.json)|9,216|73,728|7,372,800|377,487,360,000|545.072|443.0|128|813|96|0|
|7614|[Local + hidden](7614-local-latent.json)|12,288|98,304|9,830,400|503,316,480,000|726.763|591.3|128|745|96|0|

## Hidden instruction

Each step records 48 triples. U,V and U,W are two balanced pairs sharing a member. NLL averages the 96 correct first symbols across U,V only, in nats. New and lost compare the seven-example triples to the previous seven-example reading. At other lengths see the JSON for comparisons with one example.

|Seed|Condition|Steps|N|U|V|W|U,V|U,W|Triple|New|Lost|U,V stops /96|NLL|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|[Local preference](7612-local-explicit.json)|1,152|0|1|4|4|0|0|0|—|—|96|2.4996|
|7612|[Local preference](7612-local-explicit.json)|1,152|1|1|4|4|0|0|0|—|—|96|2.5013|
|7612|[Local preference](7612-local-explicit.json)|1,152|3|1|4|4|0|0|0|—|—|96|2.5041|
|7612|[Local preference](7612-local-explicit.json)|1,152|7|1|4|4|0|0|0|—|—|96|2.5115|
|7612|[Local preference](7612-local-explicit.json)|2,304|0|8|2|2|0|0|0|—|—|96|2.4845|
|7612|[Local preference](7612-local-explicit.json)|2,304|1|3|8|8|0|0|0|—|—|96|2.4882|
|7612|[Local preference](7612-local-explicit.json)|2,304|3|3|8|8|0|0|0|—|—|96|2.4907|
|7612|[Local preference](7612-local-explicit.json)|2,304|7|3|8|8|0|0|0|0|0|96|2.4929|
|7612|[Local preference](7612-local-explicit.json)|4,608|0|1|4|4|0|0|0|—|—|96|2.5036|
|7612|[Local preference](7612-local-explicit.json)|4,608|1|2|2|3|0|0|0|—|—|96|2.5015|
|7612|[Local preference](7612-local-explicit.json)|4,608|3|1|4|4|0|0|0|—|—|96|2.4975|
|7612|[Local preference](7612-local-explicit.json)|4,608|7|3|2|4|0|0|0|0|0|96|2.4990|
|7612|[Local preference](7612-local-explicit.json)|9,216|0|1|3|3|0|0|0|—|—|96|2.5018|
|7612|[Local preference](7612-local-explicit.json)|9,216|1|1|3|3|0|0|0|—|—|96|2.5002|
|7612|[Local preference](7612-local-explicit.json)|9,216|3|1|3|3|0|0|0|—|—|96|2.4999|
|7612|[Local preference](7612-local-explicit.json)|9,216|7|1|3|3|0|0|0|0|0|96|2.4999|
|7612|[Local preference](7612-local-explicit.json)|12,288|0|3|8|8|0|0|0|—|—|96|2.4838|
|7612|[Local preference](7612-local-explicit.json)|12,288|1|3|8|8|0|0|0|—|—|96|2.4832|
|7612|[Local preference](7612-local-explicit.json)|12,288|2|3|8|8|0|0|0|—|—|96|2.4829|
|7612|[Local preference](7612-local-explicit.json)|12,288|3|3|8|8|0|0|0|—|—|96|2.4826|
|7612|[Local preference](7612-local-explicit.json)|12,288|4|3|8|8|0|0|0|—|—|96|2.4822|
|7612|[Local preference](7612-local-explicit.json)|12,288|5|3|8|8|0|0|0|—|—|96|2.4819|
|7612|[Local preference](7612-local-explicit.json)|12,288|6|3|8|8|0|0|0|—|—|96|2.4817|
|7612|[Local preference](7612-local-explicit.json)|12,288|7|3|8|8|0|0|0|0|0|96|2.4815|
|7612|[Local + hidden](7612-local-latent.json)|1,152|0|1|4|4|0|0|0|—|—|96|2.5001|
|7612|[Local + hidden](7612-local-latent.json)|1,152|1|1|4|4|0|0|0|—|—|96|2.5040|
|7612|[Local + hidden](7612-local-latent.json)|1,152|3|1|4|4|0|0|0|—|—|96|2.5065|
|7612|[Local + hidden](7612-local-latent.json)|1,152|7|1|4|4|0|0|0|—|—|96|2.5097|
|7612|[Local + hidden](7612-local-latent.json)|2,304|0|3|8|8|0|0|0|—|—|96|2.4856|
|7612|[Local + hidden](7612-local-latent.json)|2,304|1|3|8|8|0|0|0|—|—|96|2.4857|
|7612|[Local + hidden](7612-local-latent.json)|2,304|3|3|8|8|0|0|0|—|—|96|2.4857|
|7612|[Local + hidden](7612-local-latent.json)|2,304|7|3|8|8|0|0|0|0|0|96|2.4860|
|7612|[Local + hidden](7612-local-latent.json)|4,608|0|3|1|1|0|0|0|—|—|96|2.4964|
|7612|[Local + hidden](7612-local-latent.json)|4,608|1|3|1|1|0|0|0|—|—|96|2.4954|
|7612|[Local + hidden](7612-local-latent.json)|4,608|3|3|1|1|0|0|0|—|—|96|2.4955|
|7612|[Local + hidden](7612-local-latent.json)|4,608|7|3|1|1|0|0|0|0|0|96|2.4956|
|7612|[Local + hidden](7612-local-latent.json)|9,216|0|1|3|3|0|0|0|—|—|96|2.5051|
|7612|[Local + hidden](7612-local-latent.json)|9,216|1|1|3|3|0|0|0|—|—|96|2.5047|
|7612|[Local + hidden](7612-local-latent.json)|9,216|3|1|3|3|0|0|0|—|—|96|2.5046|
|7612|[Local + hidden](7612-local-latent.json)|9,216|7|1|3|3|0|0|0|0|0|96|2.5048|
|7612|[Local + hidden](7612-local-latent.json)|12,288|0|1|3|3|0|0|0|—|—|96|2.4887|
|7612|[Local + hidden](7612-local-latent.json)|12,288|1|1|5|4|0|0|0|—|—|96|2.4880|
|7612|[Local + hidden](7612-local-latent.json)|12,288|2|1|5|5|0|0|0|—|—|96|2.4864|
|7612|[Local + hidden](7612-local-latent.json)|12,288|3|1|5|6|1|0|0|—|—|96|2.4866|
|7612|[Local + hidden](7612-local-latent.json)|12,288|4|1|5|6|1|0|0|—|—|96|2.4877|
|7612|[Local + hidden](7612-local-latent.json)|12,288|5|1|5|6|1|0|0|—|—|96|2.4864|
|7612|[Local + hidden](7612-local-latent.json)|12,288|6|1|5|5|1|0|0|—|—|96|2.4847|
|7612|[Local + hidden](7612-local-latent.json)|12,288|7|1|6|5|1|0|0|0|0|96|2.4840|
|7613|[Local preference](7613-local-explicit.json)|1,152|0|8|2|2|0|0|0|—|—|96|2.5046|
|7613|[Local preference](7613-local-explicit.json)|1,152|1|8|2|2|0|0|0|—|—|96|2.5046|
|7613|[Local preference](7613-local-explicit.json)|1,152|3|8|2|2|0|0|0|—|—|96|2.5045|
|7613|[Local preference](7613-local-explicit.json)|1,152|7|8|2|2|0|0|0|—|—|96|2.5029|
|7613|[Local preference](7613-local-explicit.json)|2,304|0|3|8|8|0|0|0|—|—|96|2.4837|
|7613|[Local preference](7613-local-explicit.json)|2,304|1|3|8|8|0|0|0|—|—|96|2.4839|
|7613|[Local preference](7613-local-explicit.json)|2,304|3|3|8|8|0|0|0|—|—|96|2.4840|
|7613|[Local preference](7613-local-explicit.json)|2,304|7|3|8|8|0|0|0|0|0|96|2.4840|
|7613|[Local preference](7613-local-explicit.json)|4,608|0|4|4|4|0|0|0|—|—|96|2.4852|
|7613|[Local preference](7613-local-explicit.json)|4,608|1|6|3|3|0|0|0|—|—|96|2.4842|
|7613|[Local preference](7613-local-explicit.json)|4,608|3|6|3|3|0|0|0|—|—|96|2.4828|
|7613|[Local preference](7613-local-explicit.json)|4,608|7|6|3|3|0|0|0|0|0|96|2.4818|
|7613|[Local preference](7613-local-explicit.json)|9,216|0|2|6|6|0|0|0|—|—|96|2.4839|
|7613|[Local preference](7613-local-explicit.json)|9,216|1|2|6|6|0|0|0|—|—|96|2.4841|
|7613|[Local preference](7613-local-explicit.json)|9,216|3|2|6|6|0|0|0|—|—|96|2.4844|
|7613|[Local preference](7613-local-explicit.json)|9,216|7|2|6|6|0|0|0|0|0|96|2.4854|
|7613|[Local preference](7613-local-explicit.json)|12,288|0|5|6|6|0|0|0|—|—|96|2.4862|
|7613|[Local preference](7613-local-explicit.json)|12,288|1|6|4|4|0|0|0|—|—|96|2.4859|
|7613|[Local preference](7613-local-explicit.json)|12,288|2|5|1|1|0|0|0|—|—|96|2.4855|
|7613|[Local preference](7613-local-explicit.json)|12,288|3|5|1|1|0|0|0|—|—|96|2.4852|
|7613|[Local preference](7613-local-explicit.json)|12,288|4|5|1|1|0|0|0|—|—|96|2.4848|
|7613|[Local preference](7613-local-explicit.json)|12,288|5|5|1|1|0|0|0|—|—|96|2.4853|
|7613|[Local preference](7613-local-explicit.json)|12,288|6|5|1|1|0|0|0|—|—|96|2.4860|
|7613|[Local preference](7613-local-explicit.json)|12,288|7|5|1|1|0|0|0|0|0|96|2.4861|
|7613|[Local + hidden](7613-local-latent.json)|1,152|0|1|3|3|0|0|0|—|—|96|2.5255|
|7613|[Local + hidden](7613-local-latent.json)|1,152|1|1|3|3|0|0|0|—|—|96|2.5223|
|7613|[Local + hidden](7613-local-latent.json)|1,152|3|8|2|2|0|0|0|—|—|96|2.5191|
|7613|[Local + hidden](7613-local-latent.json)|1,152|7|8|2|2|0|0|0|—|—|96|2.5170|
|7613|[Local + hidden](7613-local-latent.json)|2,304|0|5|2|2|0|0|0|—|—|96|2.4986|
|7613|[Local + hidden](7613-local-latent.json)|2,304|1|5|2|2|0|0|0|—|—|96|2.4956|
|7613|[Local + hidden](7613-local-latent.json)|2,304|3|5|2|2|0|0|0|—|—|96|2.4926|
|7613|[Local + hidden](7613-local-latent.json)|2,304|7|5|2|2|0|0|0|0|0|96|2.4914|
|7613|[Local + hidden](7613-local-latent.json)|4,608|0|4|4|4|0|0|0|—|—|96|2.4694|
|7613|[Local + hidden](7613-local-latent.json)|4,608|1|4|4|4|0|0|0|—|—|96|2.4694|
|7613|[Local + hidden](7613-local-latent.json)|4,608|3|4|4|4|0|0|0|—|—|96|2.4690|
|7613|[Local + hidden](7613-local-latent.json)|4,608|7|4|4|4|0|0|0|0|0|96|2.4682|
|7613|[Local + hidden](7613-local-latent.json)|9,216|0|6|3|3|0|0|0|—|—|96|2.4850|
|7613|[Local + hidden](7613-local-latent.json)|9,216|1|6|3|3|0|0|0|—|—|96|2.4857|
|7613|[Local + hidden](7613-local-latent.json)|9,216|3|6|3|3|0|0|0|—|—|96|2.4858|
|7613|[Local + hidden](7613-local-latent.json)|9,216|7|6|3|3|0|0|0|0|0|96|2.4857|
|7613|[Local + hidden](7613-local-latent.json)|12,288|0|8|2|2|0|0|0|—|—|96|2.4964|
|7613|[Local + hidden](7613-local-latent.json)|12,288|1|8|0|0|0|0|0|—|—|96|2.4986|
|7613|[Local + hidden](7613-local-latent.json)|12,288|2|7|2|2|0|0|0|—|—|96|2.4992|
|7613|[Local + hidden](7613-local-latent.json)|12,288|3|7|3|2|1|0|0|—|—|96|2.4962|
|7613|[Local + hidden](7613-local-latent.json)|12,288|4|8|2|2|0|0|0|—|—|96|2.4963|
|7613|[Local + hidden](7613-local-latent.json)|12,288|5|6|1|2|0|0|0|—|—|96|2.4946|
|7613|[Local + hidden](7613-local-latent.json)|12,288|6|7|4|2|0|0|0|—|—|96|2.4936|
|7613|[Local + hidden](7613-local-latent.json)|12,288|7|6|2|2|0|0|0|0|0|96|2.4932|
|7614|[Local preference](7614-local-explicit.json)|1,152|0|5|6|6|0|0|0|—|—|96|2.5003|
|7614|[Local preference](7614-local-explicit.json)|1,152|1|5|6|6|0|0|0|—|—|96|2.5000|
|7614|[Local preference](7614-local-explicit.json)|1,152|3|5|6|6|0|0|0|—|—|96|2.4990|
|7614|[Local preference](7614-local-explicit.json)|1,152|7|5|6|6|0|0|0|—|—|96|2.4977|
|7614|[Local preference](7614-local-explicit.json)|2,304|0|6|1|1|0|0|0|—|—|96|2.5175|
|7614|[Local preference](7614-local-explicit.json)|2,304|1|5|1|1|0|0|0|—|—|96|2.5110|
|7614|[Local preference](7614-local-explicit.json)|2,304|3|5|1|1|0|0|0|—|—|96|2.5033|
|7614|[Local preference](7614-local-explicit.json)|2,304|7|5|1|1|0|0|0|0|0|96|2.4951|
|7614|[Local preference](7614-local-explicit.json)|4,608|0|3|1|1|0|0|0|—|—|96|2.4977|
|7614|[Local preference](7614-local-explicit.json)|4,608|1|3|1|1|0|0|0|—|—|96|2.4971|
|7614|[Local preference](7614-local-explicit.json)|4,608|3|3|1|1|0|0|0|—|—|96|2.4966|
|7614|[Local preference](7614-local-explicit.json)|4,608|7|3|1|1|0|0|0|0|0|96|2.4948|
|7614|[Local preference](7614-local-explicit.json)|9,216|0|6|3|3|0|0|0|—|—|96|2.5007|
|7614|[Local preference](7614-local-explicit.json)|9,216|1|2|4|4|0|0|0|—|—|96|2.4974|
|7614|[Local preference](7614-local-explicit.json)|9,216|3|2|5|5|0|0|0|—|—|96|2.4932|
|7614|[Local preference](7614-local-explicit.json)|9,216|7|2|6|2|0|0|0|0|0|96|2.4831|
|7614|[Local preference](7614-local-explicit.json)|12,288|0|4|3|3|0|0|0|—|—|96|2.4964|
|7614|[Local preference](7614-local-explicit.json)|12,288|1|5|3|3|0|0|0|—|—|96|2.4885|
|7614|[Local preference](7614-local-explicit.json)|12,288|2|4|3|3|0|0|0|—|—|96|2.4890|
|7614|[Local preference](7614-local-explicit.json)|12,288|3|4|3|3|0|0|0|—|—|96|2.4870|
|7614|[Local preference](7614-local-explicit.json)|12,288|4|4|2|5|0|0|0|—|—|96|2.4845|
|7614|[Local preference](7614-local-explicit.json)|12,288|5|4|3|3|0|0|0|—|—|96|2.4817|
|7614|[Local preference](7614-local-explicit.json)|12,288|6|5|3|2|0|0|0|—|—|96|2.4813|
|7614|[Local preference](7614-local-explicit.json)|12,288|7|4|4|3|1|0|0|0|0|96|2.4810|
|7614|[Local + hidden](7614-local-latent.json)|1,152|0|5|6|6|0|0|0|—|—|96|2.5052|
|7614|[Local + hidden](7614-local-latent.json)|1,152|1|5|6|6|0|0|0|—|—|96|2.5044|
|7614|[Local + hidden](7614-local-latent.json)|1,152|3|5|6|6|0|0|0|—|—|96|2.5033|
|7614|[Local + hidden](7614-local-latent.json)|1,152|7|5|6|6|0|0|0|—|—|96|2.5020|
|7614|[Local + hidden](7614-local-latent.json)|2,304|0|1|4|4|0|0|0|—|—|96|2.5135|
|7614|[Local + hidden](7614-local-latent.json)|2,304|1|1|4|4|0|0|0|—|—|96|2.5130|
|7614|[Local + hidden](7614-local-latent.json)|2,304|3|1|4|4|0|0|0|—|—|96|2.5120|
|7614|[Local + hidden](7614-local-latent.json)|2,304|7|1|3|3|0|0|0|0|0|96|2.5104|
|7614|[Local + hidden](7614-local-latent.json)|4,608|0|3|8|8|0|0|0|—|—|96|2.5070|
|7614|[Local + hidden](7614-local-latent.json)|4,608|1|3|8|8|0|0|0|—|—|96|2.5073|
|7614|[Local + hidden](7614-local-latent.json)|4,608|3|3|8|8|0|0|0|—|—|96|2.5071|
|7614|[Local + hidden](7614-local-latent.json)|4,608|7|2|8|8|0|0|0|0|0|96|2.5067|
|7614|[Local + hidden](7614-local-latent.json)|9,216|0|6|3|3|0|0|0|—|—|96|2.4991|
|7614|[Local + hidden](7614-local-latent.json)|9,216|1|3|1|1|0|0|0|—|—|96|2.4982|
|7614|[Local + hidden](7614-local-latent.json)|9,216|3|3|1|1|0|0|0|—|—|96|2.4974|
|7614|[Local + hidden](7614-local-latent.json)|9,216|7|3|1|1|0|0|0|0|0|96|2.4966|
|7614|[Local + hidden](7614-local-latent.json)|12,288|0|2|6|6|0|0|0|—|—|96|2.4980|
|7614|[Local + hidden](7614-local-latent.json)|12,288|1|2|6|6|0|0|0|—|—|96|2.4947|
|7614|[Local + hidden](7614-local-latent.json)|12,288|2|2|6|6|0|0|0|—|—|96|2.4929|
|7614|[Local + hidden](7614-local-latent.json)|12,288|3|2|6|6|0|0|0|—|—|96|2.4917|
|7614|[Local + hidden](7614-local-latent.json)|12,288|4|2|6|6|0|0|0|—|—|96|2.4911|
|7614|[Local + hidden](7614-local-latent.json)|12,288|5|2|6|6|0|0|0|—|—|96|2.4902|
|7614|[Local + hidden](7614-local-latent.json)|12,288|6|2|6|6|0|0|0|—|—|96|2.4892|
|7614|[Local + hidden](7614-local-latent.json)|12,288|7|2|6|6|0|0|0|0|0|96|2.4885|
