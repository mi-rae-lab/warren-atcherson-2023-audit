# Checking the two standardized effects

Open [Independent_Verification.xlsx](Independent_Verification.xlsx) with automatic recalculation. **Summary E8 reproduces 1.949151** from the Lien inputs. **F15 gives 1.85408** from our readings of Warren & Atcherson’s Figure 2F with sample standard deviation. Using the number of records as divisor instead yields **1.93652** in I15. These are distinct calculations. Pixel readings are approximate and cannot establish which exact scores the review team used.

## Audit trail

| Cells | Interpretation |
|---|---|
| Lien C9:H10 | Input count, mean change, SD of the changes and stored ratio from [Lien et al. (2025)](https://doi.org/10.1038/s41598-025-09610-x), [Supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12310961.1/41598_2025_9610_MOESM1_ESM.xlsx), Sheet1 N31:U31. The new calculation divides the mean by its SD. Summary F8:H9 checks the signed difference against an absolute tolerance of 10⁻⁸. |
| Pairs B8:G45 | The late panels of [Warren & Atcherson (2023)](https://doi.org/10.3389/fnhum.2023.1157673), Figure 2, yield 38 pairs across three outcomes. Columns D and E contain [digitized scores](../data/points.csv) on the 0–100 scale. F subtracts baseline from the experimental score after 3–6 weeks. Published study labels identify ear records. Repeated ears and tests preclude treating all rows as independent observations. |
| Summary C15:I17, C37:I38 | Mean and sample SD use all available late pairs per test. Column F in the first block divides the mean by that SD. Column I multiplies this effect by √[n/(n − 1)] to show the effect of dividing the squared deviations by n. The second block compares that alternative SD and ratio with Lien. Three-decimal agreement is a display comparison, independent of digitization uncertainty. No CNC target is assigned. |
| Lien C23:H24 | Conditional on every input change being measured in hundredths, the sum and sum of squares of those integer changes must be integers. The worksheet tests the implied sums of squares for divisors n and n − 1. The latter fail this necessary condition under the stated precision assumption. Column H converts the Lien ratios to the sample convention if the review used n. See the [mathematical analysis](../WITNESS.md) for examples and the continuous alternative. |
| Categories B9:M21, Summary C25:I28 | Eight codes per ear from Table 2 distinguish positive and negative results and preferences. An x records an untested condition. Any gain uses at least one reported positive result among tested outcomes. The comparisons to sections 3.1 and 3.2 require exact counts. The spreadsheet recounts classifications, leaving clinical limit curves, rank tests and listener-level sensitivities to the accompanying analysis. |

Amber cells contain numerical inputs or source codes. Edit a copy if testing sensitivity. Label order, untested locations and outcome assignments are fixed. The two public articles and the supplement are credited above. The workbook adapts the figures, classifications and summary values under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It contains no private trial data or external calculation links. Five HYPERLINK formulas point to the public sources.

## Recalculate independently

From the repository root, run the first command for an offline check using only Python’s standard library. Add `--office` to recalculate temporary copies in LibreOffice. The two original-source checks are optional and independent of the office switch.

```sh
python -B workbook/check.py
python -B workbook/check.py --office --source "$LIEN_XLSX" --article "$WARREN_XML"
```

The original XML is the [PMC article](https://pmc-oa-opendata.s3.amazonaws.com/PMC10101326.1/PMC10101326.1.xml). The second command checks both file hashes and compares [the Lien transcription](../data/r_lien.csv) with the eight original values and their source formulas, and [the Table 2 transcription](../data/r_table2.csv) with 104 article codes. The figure coordinates are shared inputs. The workbook cannot independently validate the pixel locations.

The [recorded run](checks.log) used LibreOfficeDev 26.8.0.0.alpha0. Microsoft Excel was not available for a native test. Every formula cache was removed on disposable copies. The verifier predicts the numerical results in Python and checks every formula result on the original and restored controls, including valid links. Absolute tolerance is 10⁻⁸, relaxed to 10⁻⁷ for sums of squares above one million. Counts, codes and verdicts must agree exactly. The four tabs, pane settings, hyperlinks, hidden content and worksheet structure are included in the checks.

The 14 cases include altered, zero, invalid and missing graph readings, reversed and zero Lien changes, an invalid SD, missing SD, changed sample size, missing label and altered noise benefit. A combined blank case removes Pairs D8, Lien D9 and Categories H9. Reinstating those three inputs on that copy restores all original results. Quiet and CNC effect estimates remain unchanged in all tests. Use `OFFICE_WORKERS=1` for sequential conversions.

## Optional regeneration

[build.mjs](build.mjs) uses Node.js 24.24.0 and the private `@oai/artifact-tool` package from runtime bundle 26.1221.11919. These are only needed to regenerate the XLSX. The three inputs are the CSV files linked above. Resolve the package through Node’s module search path, run from the repository root and write to a separate folder.

```sh
AUDIT_PREVIEWS=../sheet-previews node workbook/build.mjs ../rebuilt
```

The builder reopens the export, inspects all sheets and tests live input changes in memory. The reference render used the host’s font fallback for Helvetica Neue. The worksheet values and formulas are the comparison targets across exports because internal relationship identifiers may change.

