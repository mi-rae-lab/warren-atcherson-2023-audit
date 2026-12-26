# Independent implementation in R

Run from the repository root, choosing a destination outside the worktree. The second form reads two original source files directly.

```sh
Rscript --vanilla scripts/check.R ../warren-mirror.csv
Rscript --vanilla scripts/check.R ../warren-source.csv "$SOURCE_FOLDER"
cmp ../warren-mirror.csv ../warren-source.csv
```

R 4.5.2 with standard packages was used. The source directory must contain `PMC10101326.1.xml` and `41598_2025_9610_MOESM1_ESM.xlsx`. The parser targets these exact editions. It reads the Table 2 headings and symbols, strips spaces from double signs, and represents a typographic minus as an ASCII minus. It reads Excel shared strings, cell references, formula text and values on worksheet 1. It verifies the row identifier and the two quotient formulas and checks the results against the cached values. The R code uses the extracted source fields for calculations in this mode and compares them with the [table](data/r_table2.csv) and [workbook](data/r_lien.csv) mirrors. Both mirrors were extracted directly in R. The first command uses the mirrors alone for these two inputs.

The figure inputs are common physical readings, [point locations](data/points.csv) and [axis ends](data/axes.csv). R discards the two supplied percentage columns. It calibrates each pixel axis linearly, rounds to integer hundredths of a percentage point by adding half and taking the floor with a floating-point guard, and checks the study labels against the records tested in Table 2. Thus the computational check is independent of Python. It shares the identification of symbols and axes. An AI implementation cannot serve as independent human verification of digitization.

## Interpreting the 88 values

- Each of three outcomes has early and late comparisons against the corresponding panel's baseline. The third contrast, `shift`, compares late against early on the common labels. Here `baseline` denotes the early mean. Each contrast contributes pair count, comparator and test means, mean change, sample SD of changes, the ratio of these last two, and two raw two-sided signed-rank probabilities.
- R uses `wilcox.test` on nonzero changes with continuity correction disabled for the asymptotic probability. For the exact probability it constructs the distribution of all doubled positive rank sums by polynomial multiplication. Each nonzero change with absolute midrank r adds a factor of 1 + x^(2r). Coefficients at least as far from the center as observed are summed and divided by the number of sign assignments. Exactness assumes independent fair signs conditional on magnitudes. Bilateral clustering could invalidate that assumption.
- Each outcome contributes a Friedman statistic and chi-squared tail from `friedman.test`, using the late panel baseline and both experimental scores on common records. Noise has 11 triples and 12 late pairs.
- Four Table 2 counts track any positive test and positive preference at each visit. A missing outcome cannot supply positive evidence and is excluded from the corresponding speech analysis. Counts describe published entries.
- Six workbook checks give two ratios as stored (field suffix `dz` is a key, with the SD divisor still open) and two implied sums of squares per endpoint. `moment` uses divisor n, and `sampleMoment` uses n − 1. Units are squared hundredths of a percentage point. [Compatibility examples](WITNESS.md) show why the divisor question matters.

The 88 fields agree byte for byte between the two R runs. See the release comparison for the separate Python check. The nominal tolerance is 1e-8 in ordinary units and 1e-4 for the four scaled sums of squares. These are numerical validation tolerances, separate from figure-reading uncertainty.
