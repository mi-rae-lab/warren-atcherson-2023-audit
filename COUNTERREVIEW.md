# Counterreview of the reconstructed scores

A separate AI context examined the analysis and results. These exploratory tests were chosen after seeing the discrepancies. Run `python scripts/counterexample.py` from the repository root to check the [constructions and rank bounds](scripts/counterexample.py).

## How strong is the positive finding?

Using the published bilateral links and equally weighting listeners, **all ten** late noise changes are positive. The smallest is +2.03 percentage points (pp). Each axis could move by 1 pp in either direction and every listener would still improve. Under independent symmetric changes, the two-sided exact signed-rank tail stays at 2/1024.

For CNC, ten listener changes are positive and one is −0.275 pp. The next smallest absolute change is +3.06 pp. At ±0.5 pp per axis only the first sign can change. Even if negative, it has the smallest absolute rank because 0.275 + 1 < 3.06 − 1. The two-sided exact tail is at most 4/2048, including the possibility of dropping a zero. Both bounds stay below .05 even multiplied by nine. These are deterministic sensitivities to bounded readout error. They assume the correct scores were plotted and the sign model applies. They do not address practice, selection or time effects. See [contrasts](results/contrasts.csv) and [ear choices](results/one_ear.csv).

## Can another analysis explain the published labels?

**CNC.** A fractional-score example jointly fits all three Figure 3 means and all four p values. A mixed-integer search fixed the three means, kept the observed signs except for an S11 tie between visits, and targeted negative rank sums of 13, 4 and 24 respectively. The script verifies the resulting example directly. It needs up to 0.755 pp movement on an axis, beyond the primary 0.5 pp radius but within the wider 1 pp test. These synthetic fractions need not be attainable with a particular list. In fact, for 13 equally weighted whole-percent scores, an immediate mean displayed as 47.67% would put the total strictly between 619 and 620 under either nearest rounding or truncation. A different denominator, weighting, fractional scoring or a different bar label could resolve that condition. No specific list length is established.

**Noise.** The [rank enumeration](results/rank_states.csv) misses .020 even at ±1 pp per axis. A larger disturbance can account for it. Keeping the missing immediate observation absent, match all three bar means, reverse the immediate and late ordering for S18, and make small compensating changes elsewhere. The constructed scores stay within 1.31 pp of each plotted axis. They also reverse S11's baseline versus immediate ordering. Three of the four p labels fit. Both constructions are synthetic and have no role in the estimated effects. They match selected summaries only.

| Constructed example | Friedman p | Immediate vs baseline | Late vs baseline | Late vs immediate |
|---|---:|---:|---:|---:|
| CNC | .006230 | .023130 | .003729 | .239317 |
| Noise | .020059 | .109511 | .002873 | .016369 |

Here all pairwise probabilities use **raw**, two-sided asymptotic signed ranks with no continuity correction. This fit would leave the Bonferroni question open. An immediate CNC p of .023 passes if already adjusted, or with two baseline comparisons if raw. It misses a three-comparison Bonferroni threshold if raw. Conversely, the [listener-level analysis](results/contrasts.csv) gives a three-way adjusted exact p of .041 for this contrast. Its significance depends on the unit, reference distribution and family.

## A conditional limit independent of digitization

Take 11 complete noise triples and the additional baseline and late pair. Assume no tied condition values, zero changes or tied absolute changes. Use a chi-square Friedman reference with two degrees of freedom and the positive-direction results of raw two-sided asymptotic signed-rank tests without continuity correction. Allow either nearest rounding or truncation independently at each printed label.

* The late versus baseline .003 over 12 permits negative rank sums 1 or 2. At most one change is negative since the two smallest ranks sum to 3.
* The late versus immediate .010 over 11 permits negative rank sum 4. At most two changes are negative since the three smallest ranks sum to 6.
* Each loss of the late condition to another condition reduces its within-triple rank by one. Its rank sum over the 11 triples must therefore be at least 33 − 1 − 2 = 30.
* With rank sums a, b, c totaling 66, the Friedman statistic is (a² + b² + c²)/11 − 132. Enumerating sorted integer sums from 11 to 33, only (15, 23, 28) and (16, 21, 29) fit .020. Neither allows 30.

This rules out a joint explanation **only under the specified assumptions**. Ties are plausible for bounded speech scores. Other analysis sets, exact tails or corrected labels would require different calculations. The key missing evidence consists of the unrounded triples, the analysis masks and the original test output. In particular, the reported .003 alone is consistent both with the reconstructed raw asymptotic result and with a threefold adjusted exact result. This ambiguity has limited impact on evidence for the late comparison.

## Why the Lien ratio remains credible

Figure-based extraction readily explains small changes in both the paired mean and its SD. [Constructed examples](WITNESS.md) fit both workbook entries. The hundredth-point grid gives concrete evidence for one divisor only if that grid was actually used. A different set of continuous scores fits the sample divisor as well. A positive noise benefit persists even after [omitting the row](results/pools.csv). The two-report electrode discrimination coefficient is more vulnerable to omission, and a test against zero answers a different question from a [contrast against the weighted mean](results/moderator.csv).
