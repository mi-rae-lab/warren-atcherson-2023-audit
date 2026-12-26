# Reproduce the audit

Use an unmodified checkout from the repository root. Keep downloads, environments, temporary outputs and logs outside it. Do not disable assertions. The default numerical replay is offline. It operates on the released chart readings and coded outcomes. It cannot retrieve unshared trial data.

## Public checks

~~~bash
python3 -BS verify.py --core
~~~

This needs standard Python 3.12 or later. It checks SHA-256 and inventory, local document links, claim evidence, precedent records, the registry ledger, proof inputs, the workbook structure and saved results, and the integer and continuous reconstructions. It does not compile Lean or rerun the statistical implementations.

## Rebuild the results and graphics

Use the [reference environment](verification/environment.txt), [Python lock](requirements.txt) and R 4.5.2 with standard packages. The host used a local R launcher equivalent to a vanilla R session with the named file and trailing arguments. A normal Rscript supports these commands. Use the pinned tools and platform for binary matches.

~~~bash
python3.14 -m venv ../warren-env
. ../warren-env/bin/activate
python -m pip install -r requirements.txt
python -B verify.py
~~~

The verifier uses temporary output directories, compares all result tables and figure assets byte for byte, and checks a deliberately perturbed result. It checks corrupted keys, units, labels and values in Python and R. [Python](scripts/analyze.py) and [R](scripts/check.R) use separate calibrations and signed-rank algorithms, sharing the six visual readings of axes and 75 marker positions. [All 88 comparisons](results/comparison.csv) pass at 1e-8 absolute tolerance or 1e-4 for four large scaled moments. Numerical agreement of two programs cannot validate the shared readings. [R notes](R.md) · [Exploratory code](scripts/sensitivity.py) · [Alternative models](scripts/counterexample.py).

## Reopen the public sources

Provide the original four files from the [source ledger](data/sources.csv). Poppler pdfimages must be available. Review the source notebook before running. Only the pinned digest is accepted. It is run in a temporary directory with its original data path redirected. The PDF checks target the original embedded JPEG, including color, outlined markers and axis lines. Position selection and the bar labels still involve human-readable visual judgments.

~~~bash
mkdir -p ../warren-input
export SOURCE_FOLDER="$(realpath ../warren-input)"
base=https://pmc-oa-opendata.s3.amazonaws.com
curl -LfS "$base/PMC10101326.1/PMC10101326.1.pdf" -o "$SOURCE_FOLDER/publisher.pdf"
curl -LfS "$base/PMC10101326.1/PMC10101326.1.xml" -o "$SOURCE_FOLDER/PMC10101326.1.xml"
for file in 41598_2025_9610_MOESM1_ESM.xlsx 41598_2025_9610_MOESM5_ESM.ipynb
do
  curl -LfS "$base/PMC12310961.1/$file" -o "$SOURCE_FOLDER/$file"
done
python -B verify.py --source "$SOURCE_FOLDER"
~~~

## Recheck proofs, history and spreadsheets

Use a Git clone, Git, Bash, Poppler, LibreOffice with soffice, Lean 4.36.0 and the pinned [mathlib project](formal/lake-manifest.json). First provision Lake dependencies and the corresponding cache. The reference clones share only dependency checkouts and their compiled library caches. Each project starts with no local proof build. The first command below is for provisioning a new environment.

~~~bash
(cd formal && lake exe cache get)
python -B verify.py --source "$SOURCE_FOLDER" --engines
~~~

The [formal runner](verification/formal.sh) checks revisions, the real build, permitted axiom dependencies and passing and failing controls. [Input checks](verification/check_inputs.py) cover all 14 scalar or vector declarations. [Spreadsheet tests](workbook/WORKBOOK.md) clear formula caches, recalculate 14 variants with LibreOffice, and compare changed, missing and restored inputs. Native Excel was not tested. Only rebuilding the workbook design requires the separate authoring package. Neither viewing nor verifying it requires that package.

## Evidence archive and release

For a historical evidence replay add `--archive` to the preceding command. This requires the other snapshots in [sources](data/sources.csv), including the extracted image named img-001.jpg, plus the [registry files](data/registry.csv) in the registry subfolder. This optional archival layer uses dated hashes. Mutable web responses can change. The external archive was checked on the audit host and is excluded from distribution. All numerical checks work without the mutable archive. The public clone was tested with the original external files supplied separately.

Use `git archive` for a ZIP at the verified commit and `git bundle create` for main. The ZIP lacks Git history. Recheck history with a clone or bundle. Independently compare the revision and all tracked bytes after restoration. A post-publication record lives alongside the distribution, outside the commit it verifies. The [recorded run](verification/replay.txt) inside this release is from a pre-release checkout. The history and inventory counts can therefore differ. The checksum file excludes itself, version-control internals and ignored build caches.

## AI contribution and review status

Codex coordinated extraction, source comparison, modeling, programming, graphics, documentation and release checks. Separate AI contexts handled the two initial readings, registration and precedent research, R implementation, alternative constructions, Excel, mathematical proofs and a challenge review. They shared the workspace after initial transcription. There was no blinded human replication. No claim about researcher intent is made.
