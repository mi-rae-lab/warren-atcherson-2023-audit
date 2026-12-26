"""Compare formal inputs with chart readings and, optionally, the original Lien spreadsheet."""
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Enable Python assertions.")

def rows(name):
    with Path(name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def tables(source):
    cells = {r['cell']:r['value'] for r in rows('data/r_lien.csv')}
    assert len(cells) == 8
    if source:
        book = source / '41598_2025_9610_MOESM1_ESM.xlsx'
        assert sha256(book.read_bytes()).hexdigest() == '10140aadaaa25b307f3ec4ad3fa1482f3de7d2c95c952af6c679be9f30bb0900'
        with ZipFile(book) as z:
            s = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        row = {c.get('r'):c for c in s.findall('.//{*}row[@r="31"]/{*}c')}
        assert row['N31'].findtext('{*}f') == 'O31/P31' and row['R31'].findtext('{*}f') == 'S31/T31'
        assert all(row[name].findtext('{*}v') == val for name,val in cells.items())
    expected = {key: cells[c+'31'] for key,c in zip('nm ns nn qm qs qn'.split(), 'OPQSTU')}
    bars = {r['outcome']:r for r in rows('data/reported.csv')}
    expected.update(noiseB=bars['Noise']['base_mean'], noiseE=bars['Noise']['late_mean'],
                    earlyCNC=bars['CNC']['early_p'], eps='0.000000000001')
    pts = rows('data/points.csv')
    witness = rows('results/witness.csv')
    for outcome,tag,rad in [('Noise','n',17), ('Quiet','q',8)]:
        v = sorted((D(r['score'])-D(r['baseline']))*100 for r in pts
                   if r['outcome']==outcome and r['visit']=='late' and r['unit']=='pct')
        assert len(v)==int(expected[tag+'n'])
        records = [r for r in witness if r['outcome']==outcome and r['example']=='synthetic_1']
        assert v==[int(r['chart_hundredths_pp']) for r in records]
        w = [int(r['synthetic_hundredths_pp']) for r in records]
        assert max(abs(x-y) for x,y in zip(v,w))==rad
        assert all(int(r['target_sum'])==sum(w) and int(r['target_sumsq'])==sum(x*x for x in w)
                   and int(r['minimum_radius_hundredths_pp'])==rad for r in records)
        expected[outcome.lower()]='['+','.join(str(int(x)) for x in v)+']'
        expected[tag+'w']='['+','.join(map(str,w))+']'
    return expected

def check(text, expected):
    fields = re.findall(r'^def (\w+) : (?:ℚ|ℕ|List ℤ) := (.*)$', text, flags=re.M)
    assert len(fields)==len(expected)==14
    assert dict(fields)==expected

if __name__=='__main__':
    assert len(sys.argv)<=2
    data=tables(Path(sys.argv[1]) if len(sys.argv)==2 else None)
    src=Path('formal/Audit.lean').read_text(encoding='utf-8')
    check(src,data)
    for label in data:
        corrupted=dict(data)
        s=data[label]
        corrupted[label]=s.replace('[','[1,',1) if s.startswith('[') else str(D(s)+1)
        try:
            check(src,corrupted)
        except AssertionError:
            continue
        raise RuntimeError('Did not detect a changed input')
    print('Formal input check passed for 10 scalar fields and 4 vectors (50 integers). Detected 14 altered inputs.')
    if len(sys.argv)==2:
        print('Original Lien spreadsheet digest, two formulas and eight stored values matched.')
