# Verification records

[Pre-release checkout](replay.txt) records the scientific payload and the commit on which the complete process ran. It includes source-file hashes, rank and pooling checks, the negative tests, recalculation and plate comparisons. The next commit adds release records and the final file manifest. Each final clone must pass the same process with the corresponding updated inventory. The external distribution record captures those checks without changing the public commit under test.

* [Formal verification](lean.txt) and [caller](formal.sh). The dependency cache can be shared. The project build is fresh.
* [Workbook testing](../workbook/checks.log). The report is from a live LibreOffice recalculation of temporary copies with cached results removed.
* [Cross-language results](../results/comparison.csv). All 88 numerical checks passed. Largest absolute difference below 5 × 10⁻¹⁴ outside the four large second moments, and below 8 × 10⁻⁹ overall.
* [Environment](environment.txt) and [public-file checksums](../SHA256SUMS). The result and chart rebuild compares file content, including all chart CSVs, PDFs, SVGs and 600 dpi PNGs. A change to one computed mean must fail.
* [Distribution review](privacy.py). This scans the index and reachable commit history, extracted PDF text and metadata, PNG density, SVG inclusions, workbook contents, hidden sheets and allowed source links. Automated checks complement review of publication rights, data minimization and visual inspection. Scientific table inputs and public ear labels are retained. No personal contact information or full source publications are required inside this project.
