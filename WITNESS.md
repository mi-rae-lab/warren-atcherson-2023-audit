# How closely could the plotted changes match the Lien workbook?

This exploratory check was chosen after inspecting the moment pattern. All constructed values are synthetic. The exercise tests compatibility, not which values Lien actually read. The [figure coordinates](data/points.csv) were already fixed. The examples are never used as observations in hypothesis tests or pooled estimates.

## Two-decimal changes

Assume the input changes were integer hundredths of a percentage point. Call the integer changes v and let M and S denote the workbook mean and SD in percentage points. Then the sum of v must be 100nM. The sum of squares must be 10,000 times (nM² + kS²), where k is the variance divisor. An integer sum of squares is necessary, and actually producing a compatible vector is sufficient for the two moments.

| Input | Target sum | Target sum of squares if k = n | Implied sum of squares if k = n − 1 | Smallest possible maximum movement per change for k = n |
|---|---:|---:|---:|---:|
| Noise | 16,051 | 27,120,639 | 26,649,714.923611 | 0.17 pp |
| Quiet | 5,237 | 6,767,357 | 6,409,076.100592 | 0.08 pp |

The integer targets are within 1e-9 of the sums and 1e-6 of the sums of squares calculated with the stored cell decimals. Allowing even ±1e-12 per mean or SD changes either calculated sum of squares by less than 0.00001, since 10,000n times (2(|M|+|S|) × 1e-12 + 2 × 1e-24) is smaller than that bound here. This cannot bring either sample-divisor value to an integer. The assumption about two decimal places concerns every change going into the workbook, not how the final statistics were formatted.

## Lower bounds and witnesses

For noise let a be the integer changes read from Figure 2F. They sum to 15,876 and have minimum −139. If every change moves by at most 16 hundredths, r = a + 16 − v is nonnegative and sums to 17. Since a + 16 is at least −123 and the sum of squared deficits is at most 17², the sum of v² can be at most 27,115,934 + 246 × 17 + 17² = 27,120,405. That falls short by 234. For quiet, raising the sum by 92 requires more than seven hundredths on at least one of 13 entries.

The [search](scripts/witness.py) finds [two distinct examples per outcome](results/witness.csv) attaining the very next integer radius. Each search starts from the sorted late-panel changes a. With radius m, assigning a deficit r between zero and 2m reduces the candidate square (a + m)² by r(2(a + m) − r). The algorithm keeps track of both remaining totals, pruning states by conservative bounds on the reduction per unit of deficit. It stops after two solutions and verifies the exact sums and sums of squares by integer arithmetic. Holding the horizontal scores fixed would keep all resulting vertical scores between 0 and 100. The resulting means, SDs and ratios match the stored values to within 1e-12. These radius bounds concern this particular chart reading and assumed grid. They are neither measurement-error estimates nor simultaneous confidence bounds.

```sh
python scripts/witness.py ../witness.csv
cmp ../witness.csv results/witness.csv
```

## Allowing continuous changes reverses the exclusion

The workbook does not establish that the changes were quantized to hundredths. The same script verifies a counterexample for each divisor without this constraint. Let d be the digitized late changes and s their SD with divisor k. Transform every change to M + S(d − mean(d))/s. This matches the requested mean and SD for either k. For each record choose a common baseline halfway between the smallest and largest of the late baseline reading, the early baseline reading if available, and the late score minus the new change. The new late score is the chosen baseline plus the new change. This keeps the early experimental score unchanged.

| Largest axis movement in this construction | Noise | Quiet |
|---|---:|---:|
| Divisor n | 0.17000 pp | 0.13106 pp |
| Divisor n − 1 | 0.35283 pp | 0.39693 pp |

All four examples stay within 0.5 pp on each axis even with a shared baseline. These are achieved distances for a particular affine construction. They do not assert a global minimum over continuous vectors or demonstrate physically attainable item counts for a given test list. Thus the plot alone cannot identify the SD divisor at this resolution. On the two-decimal hypothesis the workbook is consistent with a divisor of n for both outcomes. If that hypothesis holds, using a sample SD on those same changes gives ratios of 1.86617 in noise and 0.64662 in quiet by multiplying each stored ratio by the square root of (n − 1)/n.
