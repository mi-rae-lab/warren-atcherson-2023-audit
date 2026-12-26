# What arithmetic can settle

The [Lean file](formal/Audit.lean) checks exact statements. The [reconstruction](WITNESS.md) gives the statistical context and continuous counterexamples. The strongest result depends on a grid assumption. The public data leave the original digitizer's precision unknown.

## Results that do not require the grid

* **Workbook arithmetic.** `ratioNoise` and `ratioQuiet` divide the stored decimals exactly as rational numbers. Noise falls strictly between 1.94915 and 1.94916, quiet between 0.67301 and 0.67302.
* **Noise means.** `pairedIdentity` proves the mean of paired changes equals the difference of the two means when both average the same indexed scores equally. Figure 5 displays 46.29% at baseline and 58.74% later. The mean change in Lien is 13.375833… percentage points. `bars` proves a gap larger than 0.91 percentage points, allowing a baseline as low as 46.285, a later mean as high as 58.75 and a workbook mean lower by up to 10⁻¹². This covers rounding to the nearest hundredth or truncation for each positive label. It excludes a common set of equally weighted numerical inputs at this precision. It leaves open remeasurement from the scatterplot, different subsets and other sources.
* **Immediate CNC.** If .023 is the raw p, `bonferroni` proves the three-test adjusted p exceeds .05 throughout [.0225, .024]. This interval covers both nearest rounding and truncation. The proof cannot tell whether the original number was already adjusted or how the family was defined.

## What follows if every change is on a 0.01 percentage point grid

Write the changes as integers divided by 100. Allow independent errors up to 10⁻¹² in each stored mean and SD, in percentage points. `expansion` and `necessary` derive the required integer sum of squares from the mean and centered sum of squares. `increasing` and `exclude` bound this requirement over the full real intervals. With variance divisor n − 1, it lies strictly between consecutive integers in both outcomes. `noiseSampleImpossible` and `quietSampleImpossible` rule out every integer vector of the required length under these assumptions.

With divisor n, the first synthetic vector for each outcome in [witness.csv](results/witness.csv) fits both intervals. The `witnessIntervals` theorems use the real square root of the centered second moment. The `witnessNoise` and `witnessQuiet` checks verify lengths, integer totals, squared totals and componentwise distances to the sorted [chart changes](data/points.csv).

| Outcome | Achieved maximum absolute movement per change | Smaller radius ruled out |
|---|---:|---:|
| Noise | 0.17 percentage points | 0.16 |
| Quiet | 0.08 percentage points | 0.07 |

For noise, `cap` bounds any candidate sum of squares by expanding around the chart vector shifted upward by the proposed radius. Every component deficit from this upper envelope is nonnegative. Their total controls both linear and quadratic terms. `noiseMinRadius` applies that bound to the integer totals forced by the workbook intervals. For quiet, `quietMinRadius` uses the mean constraint alone. These are minima relative to the fixed readings in hundredths. The examples have no status as recovered observations. Relaxing the grid allows both variance divisors within the chosen readout sensitivity.

## Recheck

Use Lean 4.36.0 and the revisions in [lake-manifest.json](formal/lake-manifest.json). After provisioning the packages, run from the repository root.

~~~bash
(cd formal && lake exe cache get)
bash verification/formal.sh
~~~

To include the pinned external workbook, supply the directory containing the original file as the sole argument to the shell script. The [independent input check](verification/check_inputs.py) compares all six workbook parameters, three [figure transcriptions](data/reported.csv), the tolerance, 25 chart changes and 25 constructed changes. With the source directory it checks the SHA-256, all eight cell decimals and two formulas in the original spreadsheet XML. The checker rejects mutations to each of the 14 scalar or vector fields.

The [runner](verification/formal.sh) checks package revisions, compiles the project, verifies [dependency reports](formal/Check.lean) against the theorem list, accepts a witness within 17 hundredths and requires the same claim at 16 to fail. See the [run log](verification/lean.txt). The only reported foundational dependencies are propositional extensionality, classical choice and quotient soundness, with some proofs using a subset.

Manual label assignment, physical score resolution, input extraction, test selection, tail probabilities, continuous alternatives and clinical interpretation remain outside the kernel. The statements apply to the supplied numbers and stated assumptions.
