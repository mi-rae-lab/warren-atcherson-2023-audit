"""Check the public workbook against the audit inputs. No Excel SDK required."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

if not __debug__:
    raise ValueError("Run with Python assertions enabled")

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'workbook/Independent_Verification.xlsx'
NAMES = ['Summary', 'Pairs', 'Lien', 'Categories']
TABS = {'xl/worksheets/sheet%d.xml' % i: name for i, name in enumerate(NAMES, 1)}
ARTICLE = 'https://doi.org/10.3389/fnhum.2023.1157673'
LINKS = {'Summary!B30': ARTICLE, 'Pairs!B5': ARTICLE, 'Categories!B5': ARTICLE,
         'Lien!B5': 'https://pmc-oa-opendata.s3.amazonaws.com/PMC12310961.1/41598_2025_9610_MOESM1_ESM.xlsx',
         'Lien!B18': 'https://doi.org/10.1038/s41598-025-09610-x'}
LIMIT = 1e-8
KEYS = ['cnc1', 'cnc2', 'quiet1', 'quiet2', 'noise1', 'noise2', 'pref1', 'pref2']
LABELS = ['AzBio in noise', 'AzBio in quiet', 'CNC words']
OUTCOMES = ['Noise', 'Quiet', 'CNC']


def compare(actual, expected, key):
    if isinstance(expected, float):
        tol = 1e-7 if abs(expected) > 1e6 else LIMIT
        assert isinstance(actual, (int, float)) and abs(actual - expected) <= tol, (key, actual, expected)
    else:
        assert actual == expected, (key, actual, expected)


def records(name):
    with (ROOT / 'data' / (name + '.csv')).open(encoding='utf8') as source:
        return list(csv.DictReader(source))


def strings(z):
    return [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]


def read_xlsx(path, public=False):
    values, formulas = {}, {}
    with ZipFile(path) as z:
        book = ET.fromstring(z.read('xl/workbook.xml'))
        sheets = book.findall('.//{*}sheet')
        assert [s.get('name') for s in sheets] == NAMES
        assert all(s.get('state', 'visible') == 'visible' for s in sheets)
        if public:
            assert len(z.namelist()) == len(set(z.namelist()))
            assert set(z.namelist()) == set(TABS) | {
                '[Content_Types].xml', '_rels/.rels', 'xl/_rels/workbook.xml.rels', 'xl/workbook.xml',
                'xl/styles.xml', 'xl/sharedStrings.xml', 'xl/theme/theme1.xml'}
            assert book.find('{*}calcPr').get('calcMode') == 'auto'
            assert all(b'TargetMode="External"' not in z.read(name) for name in z.namelist())
            style = ET.fromstring(z.read('xl/styles.xml'))
            fonts = style.find('{*}fonts')
            xfs = style.find('{*}cellXfs')
        shared = strings(z)
        for file, tab in TABS.items():
            root = ET.fromstring(z.read(file))
            if public:
                assert root.find('.//{*}col').get('width') == '2'
                assert not any(x.get('hidden') in ('true', '1') for x in root.iter())
                pane = root.findall('.//{*}pane')
                assert [p.get('topLeftCell') for p in pane] == {'Pairs': ['C8'], 'Categories': ['C9']}.get(tab, [])
                allowed = ['sheetViews', 'sheetFormatPr', 'cols', 'sheetData', 'conditionalFormatting']
                tags = [e.tag.split('}')[-1] for e in root]
                assert tags == sorted(tags, key=allowed.index)
                assert all(tags.count(t) == 1 for t in allowed[:-1])
            for cell in root.findall('.//{*}c'):
                addr = cell.get('r')
                key = tab + '!' + addr
                assert key not in values
                kind = cell.get('t', 'n')
                val = cell.findtext('{*}v')
                if cell.find('{*}f') is not None:
                    assert val is not None and val != '', key
                    formulas[key] = cell.findtext('{*}f')
                assert kind != 'e', (key, val)
                if val is None:
                    continue
                if public:
                    font = fonts[int(xfs[int(cell.get('s', '0'))].get('fontId', '0'))]
                    assert font.find('{*}name').get('val') == 'Helvetica Neue', key
                    assert float(font.find('{*}sz').get('val')) == (14 if addr == 'B2' else 10), key
                if kind == 's':
                    val = shared[int(val)]
                elif kind == 'n':
                    val = float(val)
                    assert math.isfinite(val)
                else:
                    assert kind == 'str', (key, kind)
                values[key] = val
            assert values[tab + '!B3'] == tab
    if public:
        urls = {}
        for key, text in formulas.items():
            if 'HYPERLINK' in text:
                target, label = re.fullmatch(r'HYPERLINK\("([^"]+)","([^"]+)"\)', text).groups()
                assert label == values[key]
                urls[key] = target
            else:
                assert not re.search(r'://|\[|WEBSERVICE|DDE\(|#REF!|ISNUMBER|INDIRECT|IMPORTXML', text, re.I), key
        assert urls == LINKS
    return values, formulas


def row_references(values, formulas):
    """Predict every numeric result and category with Python, including all readiness flags."""
    checked = set()

    def expect(tab, row, columns, expected):
        assert len(columns) == len(expected)
        for col, v in zip(columns, expected):
            key = f'{tab}!{col}{row}'
            assert key not in checked
            compare(values[key], v, key)
            checked.add(key)

    raw = records('r_lien')
    assert [x['cell'] for x in raw] == [c + '31' for c in 'NOPQRSTU']
    targets = []
    for i, label in enumerate(LABELS[:2]):
        d, diff, sd, n = [float(x['value']) for x in raw[i*4:i*4+4]]
        assert n == i + 12 and sd > 0
        ratio = diff / sd
        targets.append((ratio, sd))
        qn = (100*diff)**2*n + n*(100*sd)**2
        qs = qn - (100*sd)**2
        expect('Lien', 23+i, 'BCDEFGH', [label, 100*n*diff, qn, abs(qn-round(qn)), qs,
                                       abs(qs-round(qs)), diff/(sd*math.sqrt(n/(n-1)))])
        expect('Lien', i + 9, 'BCDEFGH', [label, n, diff, sd, d, ratio, 'Ready'])
        expect('Summary', i + 8, 'BCDEFGHI',
               [label, n, d, ratio, ratio - d, LIMIT, 'Match', raw[i*4]['cell']])
        assert abs(values[f'Summary!G{i+8}'] - LIMIT) < 1e-15
    points = [x for x in records('points') if x['visit'] == 'late']
    assert len(points) == 38 and all(x['unit'] == 'pct' for x in points)
    row = 8
    for i, name in enumerate(OUTCOMES):
        subset = sorted([a for a in points if a['outcome'] == name], key=lambda a: int(a['id'][1:]))
        n = len(subset)
        assert len(set(x['id'] for x in subset)) == n == [12,13,13][i]
        changes = []
        for x in subset:
            b, y = float(x['baseline']), float(x['score'])
            assert 0 <= b <= 100 and 0 <= y <= 100
            changes.append(y-b)
            expect('Pairs', row, 'BCDEFG', [LABELS[i], x['id'], b, y, y-b, 'Ready'])
            row += 1
        diff = statistics.mean(changes)
        sample, pop = statistics.stdev(changes), statistics.pstdev(changes)
        d, alternate = diff / sample, diff / pop
        if i < 2:
            target, sd = targets[i]
            gap = d - target
            display = 'Yes' if round(d, 3) == round(target, 3) else 'No'
            expect('Summary', 37+i, 'BCDEFGHI', [
                LABELS[i], sd, pop, pop - sd, alternate, alternate-target,
                'Yes' if round(alternate,3) == round(target,3) else 'No',
                'Yes' if abs(alternate-target) < abs(gap) else 'No'])
        else:
            gap, display = 'n.a.', 'No target'
        expect('Summary', 15+i, 'BCDEFGHI', [LABELS[i], n, diff, sample, d, gap, display, alternate])

    codes = records('r_table2')
    assert len(set(r['id'] for r in codes)) == len(codes) == 13
    counts = [[0, 0] for _ in range(4)]
    for i, entry in enumerate(codes):
        raw = [entry[k] for k in KEYS]
        any_gain = [int('+' in raw[j:6:2]) for j in range(2)]
        numeric = [{'o':0, '+':1, '++':2, '-':-1, '--':-2, 'x':'x'}[x] for x in raw]
        expect('Categories', i+9, 'BCDEFGHIJKLM', [entry['id'], *numeric, *any_gain, 'Ready'])
        for j in (0, 1):
            counts[0][j] += any_gain[j]
            counts[1][j] += numeric[6+j] > 0
            counts[2][j] += raw[4+j] == '+'
            counts[3][j] += raw[2+j] == '-'
    for i, (pre, post) in enumerate([(4,10),(10,11),(3,8),(1,1)]):
        a,b = counts[i]
        expect('Summary', 25+i, 'CDEFGHI', [pre,a,post,b,a-pre,b-post,'Match' if (a,b)==(pre,post) else 'Review'])
    assert set(formulas) - checked == set(LINKS), set(formulas) - checked
    blocks = [('Pairs', 8, 45, 'FG'), ('Categories',9,21,'KLM'), ('Lien',9,10,'GH'), ('Lien',23,24,'CDEFGH'),
              ('Summary',8,9,'CDEFH'), ('Summary',15,17,'CDEFI'), ('Summary',25,28,'DFGHI'),
              ('Summary',37,38,'CDEFGHI')]
    for tab, lo, hi, cols in blocks:
        for i in range(lo, hi+1):
            for col in cols:
                assert f'{tab}!{col}{i}' in formulas
    return len(checked)


def source_xlsx(path):
    assert sha256(path.read_bytes()).hexdigest() == '10140aadaaa25b307f3ec4ad3fa1482f3de7d2c95c952af6c679be9f30bb0900'
    with ZipFile(path) as z:
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        shared = strings(z)
        cells = {el.get('r'):el for el in sheet.findall('.//{*}c')}
        assert shared[int(cells['A31'].findtext('{*}v'))] == 'Warren & Atcherson (2023)'
        for record in records('r_lien'):
            name = record['cell']
            assert record['field'] == shared[int(cells[name[0]+'1'].findtext('{*}v'))]
            assert float(cells[name].findtext('{*}v')) == float(record['value'])
        assert cells['N31'].findtext('{*}f') == 'O31/P31'
        assert cells['R31'].findtext('{*}f') == 'S31/T31'
    print('Lien input hash, headers, N31:U31 and both source formulas passed.')


def source_xml(path):
    assert sha256(path.read_bytes()).hexdigest() == 'bb1c4f0bb83e2b1940ba7145a035dc1f56c03e8343e793d84d276069fa18fd3b'
    rows = ET.parse(path).findall('.//table-wrap')[1].findall('.//tr')[2:]
    assert len(rows) == 13
    for x,r in zip(records('r_table2'), rows):
        cells = [''.join(e.itertext()).replace(' ', '').replace('−', '-') for e in r]
        assert x['id'] == cells[0] and [x[k] for k in KEYS] == cells[4:]
    print('Article input hash and 104 Table 2 codes passed.')


def disposable(source, target, edits):
    """Only ephemeral negative controls and cache-free test copies are modified."""
    changed, cleared = set(), set()
    with ZipFile(source) as src, ZipFile(target, 'w', ZIP_DEFLATED) as out:
        for path in src.namelist():
            data = src.read(path)
            if path in TABS:
                tree = ET.fromstring(data)
                for c in tree.findall('.//{*}c'):
                    k = TABS[path] + '!' + c.get('r')
                    val = c.find('{*}v')
                    if c.find('{*}f') is not None:
                        if val is not None:
                            c.remove(val)
                        c.attrib.pop('t',None)
                        cleared.add(k)
                    elif k in edits:
                        changed.add(k)
                        if edits[k] is None:
                            c.remove(val)
                            c.attrib.pop('t',None)
                        else:
                            if val is None:
                                val = ET.SubElement(c, '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
                            val.text = str(edits[k])
                assert all(x.find('{*}v') is None for x in tree.findall('.//{*}c') if x.find('{*}f') is not None)
                data = ET.tostring(tree, encoding='utf-8', xml_declaration=True)
            out.writestr(path, data)
    assert changed == edits.keys()
    return cleared


def replay(v, fx):
    print(subprocess.check_output(['soffice', '--version'], text=True).strip())
    deltas = [float(x['score'])-float(x['baseline']) for x in records('points')
              if x['outcome']=='Noise' and x['visit']=='late' and x['id']!='S1']

    def dz(d):
        nums = [d]+deltas
        return statistics.mean(nums) / statistics.stdev(nums)

    inputs = ['Pairs!D8','Lien!D9','Categories!H9']
    cases = {
        'original': ({}, {}),
        'pair_change': ({'Pairs!E8':v['Pairs!E8']+5}, {'Summary!F15':dz(v['Pairs!F8']+5)}),
        'pair_zero': ({'Pairs!D8':0}, {'Summary!F15':dz(v['Pairs!E8'])}),
        'pair_invalid': ({'Pairs!D8':101}, {'Summary!F15':'n.a.', 'Summary!I15':'n.a.', 'Summary!C15':11}),
        'lien_sign': ({'Lien!D9':-v['Lien!D9']}, {'Summary!E8':-v['Summary!E8'],'Summary!H8':'Review'}),
        'lien_zero': ({'Lien!D9':0}, {'Summary!E8':0,'Summary!H8':'Review'}),
        'lien_sd': ({'Lien!E9':0}, {'Summary!E8':'n.a.', 'Summary!H8':'Check inputs'}),
        'pair_blank': ({'Pairs!E8':None}, {'Summary!F15':'n.a.', 'Summary!F37':'n.a.', 'Summary!H8':'Match'}),
        'lien_blank': ({'Lien!E9':None}, {'Summary!E8':'n.a.', 'Summary!H8':'Check inputs', 'Lien!H23':'n.a.', 'Summary!F15':v['Summary!F15']}),
        'lien_size': ({'Lien!C9':13}, {'Summary!E8':'n.a.', 'Summary!H8':'Check inputs'}),
        'label_blank': ({'Pairs!C8':None}, {'Summary!F15':'n.a.', 'Pairs!G8':'Check inputs'}),
        'code': ({'Categories!H9':0}, {'Summary!F27':7,'Summary!I27':'Review'}),
        'blank': (dict.fromkeys(inputs), {'Summary!E8':'n.a.', 'Summary!F15':'n.a.', 'Summary!D25':'n.a.',
                                          'Summary!I25':'Check inputs','Summary!H15':'Check inputs','Summary!G37':'n.a.'}),
        'restore': ({k:v[k] for k in inputs}, {}),
    }
    with TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        result = base / 'out'
        result.mkdir()
        for name, (edits, _) in cases.items():
            source = base/'blank.xlsx' if name=='restore' else BOOK
            assert disposable(source,base/(name+'.xlsx'),edits) == fx.keys()

        def run(name):
            home = base/name
            profile = home/'profile'
            (profile/'user').mkdir(parents=True)
            (profile/'user/registrymodifications.xcu').write_text(
                '<oor:items xmlns:oor="http://openoffice.org/2001/registry">'
                '<item oor:path="/org.openoffice.Office.Calc/Formula/Load">'
                '<prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop>'
                '</item></oor:items>', encoding='utf-8')
            subprocess.run(['soffice','-env:UserInstallation='+profile.as_uri(),'--headless',
                            '--convert-to','xlsx:Calc MS Excel 2007 XML','--outdir',result,
                            base/(name+'.xlsx')], env=dict(os.environ,HOME=str(home),TMPDIR=str(home)),
                           capture_output=True,check=True,timeout=240,cwd=home)
        with ThreadPoolExecutor(max_workers=int(os.environ.get('OFFICE_WORKERS','7'))) as pool:
            list(pool.map(run,cases))
        for name,(edits,targets) in cases.items():
            assert (result/(name+'.xlsx')).is_file(),name
            a, b = read_xlsx(result/(name+'.xlsx'))
            assert b.keys()==fx.keys(),(name,b.keys()^fx.keys())
            if name in ('original','restore'):
                row_references(a,b)
                for key in fx:
                    compare(a[key],v[key],(name,key))
            for key,expected in targets.items():
                compare(a[key],expected,(name,key))
            for key in ['Summary!E9','Summary!F16','Summary!F17']:
                compare(a[key],v[key],(name,key))
            print(name, '(Summary E8, F15, F27)', a['Summary!E8'], a['Summary!F15'], a['Summary!F27'])
    print('All cache-free cases passed, including restoration on the blank-input copy.')


if __name__ == '__main__':
    args = ArgumentParser()
    args.add_argument('--source', type=Path, help='Original Lien Supplement 1 XLSX')
    args.add_argument('--article', type=Path, help='Original PMC10101326.1.xml')
    args.add_argument('--office',action='store_true',help='Run LibreOffice against disposable copies')
    opt = args.parse_args()
    before = sha256(BOOK.read_bytes()).digest()
    values, formulas = read_xlsx(BOOK, True)
    count = row_references(values, formulas)
    print(f'{len(NAMES)} sheets, {len(formulas)} formulas including {len(LINKS)} citation links, {count} input and result checks passed.')
    if opt.source:
        source_xlsx(opt.source)
    if opt.article:
        source_xml(opt.article)
    if opt.office:
        replay(values, formulas)
    assert before == sha256(BOOK.read_bytes()).digest()
    print('Published workbook unchanged.')

