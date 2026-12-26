#!/usr/bin/env bash
# Run from the project root. Pass an optional external source directory.
set -euo pipefail
python3 -BS verification/check_inputs.py "$@"
cd formal
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
lean --version | grep -q '^Lean (version 4\.36\.0,'
if grep -Enw 'sorry|admit|axiom|unsafe|native_decide|sorryAx|implemented_by|run_tac' Audit.lean Check.lean; then
  exit 1
fi
python3 -BS - <<'PY'
import json,subprocess
from pathlib import Path
for item in json.loads(Path('lake-manifest.json').read_text())['packages']:
    repo = Path('.lake/packages') / item['name']
    rev = subprocess.check_output(['git','-C',repo,'rev-parse','HEAD'], text=True).strip()
    if rev != item['rev']:
        raise SystemExit('Unexpected dependency revision for ' + item['name'])
print('Lean 4.36.0 and pinned dependency revisions confirmed.')
PY
awk '/^theorem /{print $2}' Audit.lean > "$tmp/names"
test "$(sort -u "$tmp/names" | wc -l)" -eq 23
test "$(wc -l < "$tmp/names")" -eq 23
{ echo 'import Audit'; sed 's/^/#print axioms Audit./' "$tmp/names"; } | cmp - Check.lean
lake build > "$tmp/build" 2>&1 || { cat "$tmp/build" >&2; exit 1; }
echo 'Lake build passed.'
lake env lean Check.lean > "$tmp/report"
python3 -BS - "$tmp/names" "$tmp/report" <<'PY'
import sys
from pathlib import Path
names = Path(sys.argv[1]).read_text().splitlines()
expected = []
for name in names:
    dependencies = 'propext' if name in ('witnessNoise','witnessQuiet') else 'propext, Classical.choice, Quot.sound'
    expected.append(f"'Audit.{name}' depends on axioms: [{dependencies}]")
if Path(sys.argv[2]).read_text().splitlines() != expected:
    raise SystemExit('Unexpected proof dependencies.')
PY
cat "$tmp/report"
cat > "$tmp/True.lean" <<'LEAN'
import Audit
open Audit
example : close 17 noise nw = true := by decide +kernel
LEAN
lake env lean "$tmp/True.lean"
sed 's/close 17/close 16/' "$tmp/True.lean" > "$tmp/False.lean"
if lake env lean "$tmp/False.lean" > "$tmp/error" 2>&1; then
  echo 'The negative control passed unexpectedly.' >&2
  exit 1
fi
grep -qi 'decide' "$tmp/error" && grep -q 'close 16 noise nw' "$tmp/error" || {
  cat "$tmp/error" >&2; exit 1;
}
echo 'All 23 theorem dependencies checked. Radius 17 accepted and false radius 16 rejected.'
