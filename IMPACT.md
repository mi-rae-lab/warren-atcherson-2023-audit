# Which conclusions survive?

## For an adult who completed the study

The strongest claim supported is a **within-listener improvement after exclusive use**, especially for words and sentences in noise. At the digitized values, mean changes are +13.38 pp (95% t interval 6.51 to 20.24) and +14.02 pp (9.48 to 18.56) when each person has equal weight. Exact signed-rank p values are .001953 each and .01758 each after nine-test Holm. The [counterreview](COUNTERREVIEW.md) shows why these two results survive a ±.5 pp reading scenario. A sign-only check is less powerful for words (10 positive, 1 negative, p = .01172 before adjustment). In quiet, a +4.32 pp nominal mean interval barely excludes zero but exact signed ranks give .06738 before adjustment and .26953 after nine tests. The quiet result cannot establish either benefit or equivalence.

[Leaving one person out](results/influence.csv) gives mean gains from 11.80 to 14.74 pp on CNC and 12.95 to 15.35 pp in noise. Retaining [one ear per bilateral user](results/one_ear.csv) in all four configurations yields noise changes of 13.28 to 14.76 pp and standardized changes from 1.89 to 2.47. One substantial change in the size of the ratio follows from averaging ears with different directions. This changes both the dispersion and the unit being estimated.

The claim that improvement *increases with time* requires the direct late-minus-early contrast. Listener changes are +2.97 pp for words, +2.68 pp in quiet and +7.33 pp in noise. For noise the exact p is .00977, .02930 with three-way Bonferroni and .06836 with nine-test Holm. The other two contrasts are not compelling. A stronger preference after use is plausible, but any positive preference increased by just one record. One bilateral listener preferred opposite programs on the two sides. A sound-quality contribution remains possible.

A gain in any one endpoint does not guarantee a clinically important overall gain. No common clinical threshold or instrument-independent utility weights are justified. The finding that all seven AB records have some gain, versus two of five CN and the sole ME record, is descriptive. There are six, four and one distinct listeners in these groups. Device, availability of measurable outcomes, score ceilings, history and selection differ. No randomized manufacturer contrast or independent validation of selection by pitch is available.

## Tracing 1.949 to the extraction

[Lien, Williges and Vickers (2025)](https://doi.org/10.1038/s41598-025-09610-x) favor sentence scores when available. The quiet input is AzBio, separate from CNC. Row 31 specifies RawFromFig, an SD source of Raw, a correlation of .92, a 3–6 week intervention, inclusion, site selection and electrode discrimination. The correlation agrees to two decimals with our late noise pairs (r = .9183). It is not an input to the quotient formula. Our quiet correlation is .9427.

| Outcome | Printed late − B | Digitized mean | Sample SD | d using n − 1 / n | Lien mean / SD | Lien ratio |
|---|---:|---:|---:|---:|---:|---:|
| Noise, 12 ears | 12.45 | 13.230 | 7.136 | 1.854 / 1.937 | 13.37583 / 6.86239 | 1.94915 |
| Quiet, 13 ears | 3.97 | 3.958 | 6.215 | .637 / .663 | 4.02846 / 5.98566 | .67302 |

Scores and changes use percentage points. The standardized change is a ratio to the SD **of paired differences**. It has no percent unit. [Detailed checks](results/lien.csv) show 1.868 using early-panel baseline where available and 1.774 using only complete noise triples. Both are sensitivities. The matched late panel best targets the requested 12 pairs.

The printed noise means constrain an equally weighted paired mean to 12.44–12.46 pp under nearest rounding. Even mixing nearest rounding and truncation leaves over .91 pp between the highest allowed gap and the spreadsheet. The corresponding quiet difference also falls outside simple rounding of the means. An independent chart reading is an explicit alternative and explains how small average coordinate changes accumulate. The [integer and continuous examples](WITNESS.md) support the credibility of 1.949 as a figure-based estimate. If input changes were recorded in hundredths of a point, only divisor n fits among the two conventions checked. Converting those same changes to sample SD would give 1.866. Continuous values permit both conventions. No forced correction is warranted.

## What reaches the synthesis?

The 32 notebook cells ran with only the spreadsheet path replaced. Independent code reproduced its endpoint filters, the 21 noise and 14 quiet rows, and the 14 noise and 10 quiet site-selection rows. Each row uses variance (2 + d²/4)/N. Fixed weights are inverse variances. Q is their weighted residual sum of squares. Estimate between-row variance as (Q − k + 1) divided by the sum of fixed weights minus their squared norm divided by that sum. Every fitted value here is positive. Recompute weights, mean, 1.96-SE interval, normal tail, Q, I² and the row's share after each replacement. Only this contribution changes. This reproduces the synthesis convention without endorsing its variance as a general paired-effect estimator. Cross-study dependence and biases in other rows are outside this substitution.

* [Pools](results/pools.csv). Warren receives 4.61% of the overall noise weight and 6.85% in site selection. Substituting the digitized sample-standardized value changes the overall noise estimate from .483 to .479. The site-selection estimate goes from .587 to .581, with I² from 71.5% to 70.9%. Omission gives .481, p = .0146, I² = 65.9%. The positive average in noise survives.
* In quiet the study carries 9.57% in site selection. Substitution shifts .287 (p = .0360) to .281 (p = .0371). Deletion gives .246 (p = .0875). Deletion also widens uncertainty. This is influence, with no stated reason to exclude the study.
* [Category regression](results/moderator.csv). Fit weighted least squares without an intercept using a category indicator for each of eight measures, weights equal to inverse within-row variance and common residual scale RSS/(k − 8). Electrode discrimination includes this study and Saleh. The category coefficient .969 is a mean against zero (p = .021), while its difference from the inverse-variance grand mean is .587 (p = .086). For that deviation the variance is the fitted scale times the difference of reciprocal category and total weights. Substitution gives .952 (p = .019) and .572 (p = .083), respectively. After omission one estimate remains, .634 (p = .060 against zero). These exploratory nominal contrasts cannot rank clinical approaches.
* The [preceding synthesis audit](https://github.com/mi-rae-lab/lien-2025-audit/tree/8c95f8023fe909b08cac3cce9bb4c40d3da36144) addresses cross-study selection, small-study effects and related reports. This audit adds no independent publication-bias test based on one paper.

## Minimal evidence that could change the conclusions

1. Which ears entered each Friedman and post hoc comparison, and was the immediate CNC .023 raw or adjusted? An anonymized condition table with ear clusters, test-list sizes, missing codes, SNR, tied ranks, correction family and test output could resolve the discrepancies.
2. What do the group error bars represent? Plotting formulas and the list-based critical limits would distinguish visualization choices from inferential uncertainty.
3. What digitized pairs and SD divisor underlie Lien row 31? The extraction vector with its rounding convention would identify the standardized effect exactly.
4. A dated plan and a study-level link to the earlier presentations could clarify intended endpoints. A concurrent control condition would require additional design evidence. Arithmetic alone cannot establish a causal effect of selective deactivation.

These questions are documented for reproducibility. No external outreach took place.
