# Does selective electrode deactivation improve speech recognition?

An independent post-publication audit of [Warren & Atcherson (2023)](https://doi.org/10.3389/fnhum.2023.1157673), *Frontiers in Human Neuroscience* 17, 1157673. [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10101326/) · [Figure readings](data/points.csv) · [Lien spreadsheet](https://pmc-oa-opendata.s3.amazonaws.com/PMC12310961.1/41598_2025_9610_MOESM1_ESM.xlsx) · [Lien notebook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12310961.1/41598_2025_9610_MOESM5_ESM.ipynb)

**After 3–6 weeks, the selected listeners scored higher on words and sentences in noise. The gains persist when each person gets one vote.** The 13 ear records represent 11 listeners. In noise, all 10 listeners with late data improved on average across their tested ears. The baseline map was never retested at follow-up. The design cannot separate map effects from time, practice and adaptation.

**Lien's 1.949 is reproducible as spreadsheet arithmetic.** The independent figure estimate is 1.854 using the sample SD or 1.937 using divisor n. Either convention can fit the spreadsheet with small continuous changes to the readings. Original unrounded scores and extraction files were unavailable. [Check the reasoning](WITNESS.md) · [Run locally](REPRODUCIBILITY.md) · [Excel verification](workbook/Independent_Verification.xlsx) · [Five figures](plates/atlas.pdf)

![Estimated gains and nominal intervals, with nine-test adjusted signed-rank probabilities](plates/A_speech.png)

## Three results that need different denominators

| Question | Published result | Audit result |
|---|---|---|
| Did speech recognition change across all three conditions? | Friedman p = .006 for words, .020 for noise and > .05 for quiet | Complete ear triples give .00578, .00562 and .116. All three decisions agree. The exact noise value remains open. |
| How many showed any benefit? | 4/13 immediately and 10/13 later | Table 2 agrees. Counting listeners gives 4/11 and 9/11. One record also declined on another test. |
| How many preferred the new program? | 10/13 then 11/13 | The counts agree. At follow-up 9/11 listeners preferred it for every tested ear and 10/11 for at least one. |

The p values above test any condition difference. The plot tests **late minus baseline**. Its paired mean intervals are unadjusted. The p values come from exact signed ranks with Holm adjustment across nine contrasts. The interval and test ask different questions. Quiet remains uncertain. [All contrasts](results/contrasts.csv) · [Reading precision](results/uncertainty.csv)

## What changes in the meta-analysis?

| Noise estimate | Warren study d | Lien site-selection d [95% CI] |
|---|---:|---:|
| Workbook as released | 1.949 | 0.587 [0.178, 0.996] |
| Figure 2F, sample SD | 1.854 | 0.581 [0.176, 0.986] |
| Equal weight per listener | 2.210 | 0.594 [0.180, 1.007] |
| Study omitted | — | 0.481 [0.095, 0.867] |

Figure 5 implies a mean difference of **12.45 percentage points**, compared with **13.376** in Lien row 31. Rounding of the bar labels cannot explain that gap for identical inputs. Lien specifies figure extraction. Our reading yields **13.23**. The broad noise finding is stable. The electrode-discrimination category has just two reports and depends more on this one. [Impact](IMPACT.md) · [Detailed pools](results/pools.csv) · [Prior Lien audit](https://github.com/mi-rae-lab/lien-2025-audit)

## Inspect and reproduce

Run `python3 -BS verify.py --core` for public-file checks. The [full replay](REPRODUCIBILITY.md) also runs R, the source notebook, Lean, LibreOffice, image checks and chart regeneration.

| Investigation | Evidence |
|---|---|
| Scope and history | [Protocol](PROTOCOL.md) · [Changes](AMENDMENTS.md) · [Precedents](PRECEDENTS.md) · [Readings](readings/README.md) |
| Evidence and interpretation | [Sources](SOURCES.md) · [Registration](REGISTRATION.md) · [Claim ledger](claims.csv) · [Counterreview](COUNTERREVIEW.md) |
| Analysis | [Methods and results](METHODS.md) · [R check](R.md) · [Comparison](results/comparison.csv) · [Formal results](PROOFS.md) |
| Files | [Plate guide](PLATES.md) · [Workbook guide](workbook/WORKBOOK.md) · [Checksums](SHA256SUMS) · [References](references.bib) |

AI-assisted work using public evidence. Two separate AI contexts read the article. No independent human review is claimed. These findings apply to the selected sample and do not establish who should change clinical programs.
