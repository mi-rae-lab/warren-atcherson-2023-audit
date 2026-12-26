# From plotted speech scores to statistical claims

## Who entered the comparison?

The flow in §§2.2 and 2.5 and Figure 1 balances. Of 24 initially enrolled, two could not rank pitch reliably and eight had no qualifying pair. One further withdrawal left 13 experimental records. Screening yield is 14/22 of reliable rankings, 63.64% (63.6% at one decimal, compared with 63.7% in the discussion). These exclusions narrow the target to users able to complete ranking who had a candidate pair. They are not eleven treatment failures. Recruitment counts by unique person are unclear.

Table 1 has 13 rows with mean age 54.46 at the record level, consistent with the printed 54. Device counts are 7, 5 and 1. Section 2.2 identifies S3/S10 and S11/S15 as two bilateral pairs tested in separate sessions. Therefore 13 ear records represent **11 people**. A person-level result averages both eligible ear changes before testing. Noise excludes S24 for a floor effect. Table 2 and Figure 2E also lack S3 immediately. That leaves 11 complete ear triples and 12 late pairs, representing 10 listeners in either analysis. Early S10 alone represents one listener when comparing visits. The same-ear shift omits S3 at both times.

## What changed?

The clinical map retained previously inactive electrodes and underwent loudness balancing. Repeated pitch comparisons identified indistinguishable or reversed adjacent pairs. Three of four such responses qualified, with extra comparisons for a split. Preference between versions with one or the other electrode off helped select the experimental program. Selection and frequency reassignment formed one intervention. The method can be used with routine programming equipment. These data cannot attribute the scores to a particular electrode mechanism.

Speech testing was unilateral at 60 dB SPL from 1 m at 0° azimuth. Contralateral devices were removed and residual hearing plugged. CNC words and AzBio sentences were scored in quiet. Noise used multitalker babble at +5 dB SNR, changed to +10 for floor performance below 10%, then consistent within user. Between-person SNR, test lists, item counts and list allocation cannot be reconstructed from the scores. The results are percentage points (pp), not changes in SNR.

Participants were blinded to program identity and preference presentation order was randomized. Do not infer random allocation of follow-up use. The new map was used exclusively for 3–6 weeks with use checked by logging. Section 4.4 explicitly states there was no baseline speech retest. Familiarity may reveal map identity. A concurrent baseline retest or randomized comparison would address a different question. Preference helped design the map and may therefore also favor it on evaluation.

## Direct reconstruction

| Outcome | Printed B / early / late (%) | Figure 2 B / early / late (%) | Friedman Q(2), asymptotic p | Published p |
|---|---|---|---|---|
| Words | 39.38 / 47.67 / 50.31 | 39.01 / 47.52 / 50.85 | 10.308, .00578 | .006 |
| Quiet | 62.93 / 64.72 / 66.90 | 62.93 / 64.72 / 66.89 | 4.308, .11604 | > .05 |
| Noise | 46.29 / 52.62 / 58.74 | 45.98 / 53.04 / 59.21 | 10.364, .00562 | .020 |

B is the late-panel baseline across all available records. Noise columns here have 12, 11 and 12 observations. The [means](results/means.csv) are computed before inference. The largest absolute difference from a printed mean is .537 pp. [Friedman tests](results/omnibus.csv) rank the three conditions within each complete record, average ties and correct for them. At three conditions the statistic is the sum of squared column rank totals divided by n, minus 12n, divided by 1 minus the sum of tie terms (t³ − t) over 24n. The chi-square reference is approximate. An [exact conditional calculation](results/permutation.csv) accumulates all six permutations per triple, including multiplicities under ties, via rank-sum counts. For words, quiet and noise the resulting tails are .00410, .12861 and .00422. Exchangeability under a sharp null is a sensitivity assumption given the fixed chronology. Both ear calculations ignore bilateral dependence.

| Comparison | Figure label | Raw asymptotic | Exact | Exact × 3, capped |
|---|---:|---:|---:|---:|
| CNC early − B | .023 | .01922 | .01709 | .05127 |
| CNC late − B | .004 | .00465 | .00244 | .00732 |
| CNC late − early | .239 | .27871 | .30542 | .91626 |
| Quiet early − B | .929 | .80677 | .83936 | 1 |
| Quiet late − B | .110 | .03924 | .03979 | .11938 |
| Quiet late − early | .110 | .19591 | .20996 | .62988 |
| Noise early − B | .110 | .05046 | .05371 | .16113 |
| Noise late − B | .003 | .00287 | .00098 | .00293 |
| Noise late − early | .010 | .01279 | .00977 | .02930 |

These are available ear pairs using B from the same panel. In [grid checks](results/grids.csv) a common late-panel baseline gives .75315 for early quiet. A shift subtracts early from late on matched records. Rank the absolute nonzero differences with midranks. Wplus sums positive ranks. The normal z divides the positive minus negative rank sum by the square root of the sum of squared ranks. The primary approximation has no continuity correction. The [contrast table](results/contrasts.csv) adds corrected and one-sided tails, exact conditional two-sided tails by sign enumeration, sign tests, paired mean t tests, nominal 95% t intervals and standardized changes. Exact signed ranks require independent fair signs conditional on magnitude, as under symmetric independent changes about zero. The mean intervals assume independent approximately normal changes. Ear-level uncertainty is descriptive given dependence. The sign test uses only nonzero directions. Calculations on estimated coordinates have no guarantee of matching the original ranks.

## Precision and competing models

The [probability comparisons](results/p_models.csv) screen four tail constructions and multipliers 1, 2 and 3 for nearest display and truncation. They use the common baseline grid. [Adjustment scenarios](results/printed_adjustment.csv) use printed pairwise values as raw only for that calculation. A family of three matches the three brackets on each figure. Two is a possible family for comparisons against baseline. Nine protects against searching across the three speech outcomes. Holm orders raw values, multiplies by remaining family size and takes the running maximum capped at one. A separate late-only family addresses the three focal comparisons. All are audit choices. The exact original family and whether p values were already adjusted are unknown.

* The printed .023 would become .069 under three comparisons if raw. If already adjusted it stands. Two raw-to-adjusted comparisons yield .046. [Constructed examples](COUNTERREVIEW.md) show how close all four CNC probabilities can be under a single model.
* With a hypothetical two-point score grid, baseline and late CNC means round correctly. Early rounds to 46.92. Omitting S21 yields 47.67, but then the corresponding raw early signed-rank p is .01464. No omission is asserted. See [all 13 exclusions](results/cnc_masks.csv).
* [Rank enumeration](results/rank_states.csv) considers all weak orders, including ties. Each triple uses the intersection of the two admissible baseline intervals. A tied block needs a nonempty intersection. Each earlier block's lower endpoint must be below each later block's upper endpoint. Those conditions suffice on real intervals. The code accumulates doubled rank sums and tie terms. The auxiliary 12-row analysis allows the missing early score anywhere from 0 to 100. It supplies no imputed estimate. The .020 display is absent at ±1 pp in both analyses. A wider continuous scenario at ±1.31 pp recovers .020 with the bar means. A tie-free joint check still constrains possible post hoc results. Neither argument excludes all scoring or testing procedures.
* For radius h per coordinate the mean change moves at most 2h. Centering cannot increase Euclidean length, so the sample SD moves at most 2h√[n/(n−1)]. [Conservative bounds](results/uncertainty.csv) divide endpoint bounds with positive denominators. These are conditional error envelopes. The largest gap between chart and printed mean exceeds .5 pp for late CNC. The ±.5 scenario cannot cover every source feature at once.
* [Power checks](results/power.csv) invert noncentral t power at α = .05 and 80%. Two-sided paired tests give .84665 and .88865 for n = 13 and 12, matching .85 and .89. These are detectable effects under that model, separate from observed changes and from power for Friedman tests.

## Individual classifications and uncertainty

In the supplied [Table 2 codes](data/r_table2.csv), the early and late benefit counts by outcome are 1 then 4 (CNC), 2 then 1 (quiet) and 3 then 8 (noise). The union has 4 then 10 records. S1 also declines in quiet both times. Nine late records have at least one gain and no decline. The [source check](scripts/analyze.py) independently detects a dark outline at each marked improvement or decline across 75 marks. This exploratory visual check uses a 17-pixel disk and over 100 pixels whose largest RGB channel is below 80, 85 or 90. All three cutoffs give the same result. Visual coding is shared evidence with the table.

Linear interpolation of [Spahr Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4643855/) at each plotted baseline reproduces **49/49 AzBio classifications** for two lists per condition and 45/49 for one. The latter differs at late quiet S1 and late noise S1, S10 and S12. [Classification checks](results/critical.csv) compare scores strictly outside the limits. List numbers are hypotheses. Neither this fit nor the CNC marker outlines prove that the underlying lists were scored correctly. With three marginal 5% tests the union bound for any false flag under a complete null is 15% per visit if the individual tests are valid. Shared B, dependence and discrete limits prevent a direct global interpretation. Remaining within limits does not establish statistical equivalence.

The [counts](results/categories.csv) use exact two-sided binomial tails among discordant records and nominal Clopper–Pearson intervals for late proportions. Under equal transition probabilities, the change in any benefit gives .03125 at ear level but .0625 at listener level. Those are exploratory tests. Equal totals would not mean unchanged individual responses. [Preferences](results/preferences.csv) include three switches into positive preference and two out at the record level. All three records lacking a late benefit flag still preferred experimental. Quality of sound may matter independently of speech scores. There is no validated individual prediction test here.

## What do the error bars show?

The captions to Figures 3–5 identify group averages without defining the whiskers. Measured half-widths are 3.26–3.40 pp, 1.00–1.14 pp and 3.55–3.69 pp, respectively. A common standard error calculated from the **three printed means** in each chart gives 3.29, 1.15 and 3.59 pp, fitting every bar within ±2 pixels per cap. This is a plausible plotting convention. It cannot establish which software setting was used. The conventional between-ear SEs estimated separately for the three quiet conditions are 5.17, 5.99 and 4.93 pp. Neither these nor ordinary marginal 95% intervals resemble the quiet whiskers. No within-person covariance or confidence interval is inferred from those whiskers. [Measurements and alternatives](results/error_bars.csv).
