"""Match identity and reported numbers across the dated reference copies."""
from pathlib import Path
from hashlib import sha256
import re,csv,html,subprocess,sys
base=Path(sys.argv[1])
z=list(csv.DictReader(open('data/sources.csv')))
for row in z:
    f=base/row['file']
    assert sha256(f.read_bytes()).hexdigest()==row['sha256']
    if row['role'] not in ('full','abstract'):continue
    if f.suffix=='.pdf':
        t=subprocess.check_output(['pdftotext','-layout',f,'-']).decode()
    else:
        t=html.unescape(re.sub('<[^>]+>','',f.read_text()))
    t=re.sub(r'\s','',t)
    targets=['10.3389/fnhum.2023.1157673','p=0.006','p=0.020']
    if row['role']=='full':targets+=['205194','S3/S10','S11/S15','p=0.023','p=0.004','p=0.003','p=0.010','0.89']
    for k in targets:assert k in t,(row['file'],k)
    print(row['file'],len(targets),'matched fields')
print(len(z),'input hashes verified.')
