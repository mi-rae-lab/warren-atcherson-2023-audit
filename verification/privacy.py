"""Review all tracked blobs, earlier snapshots, metadata and formula link targets."""
from pathlib import Path
import re,subprocess,io,zipfile
from xml.etree import ElementTree as ET
def git(*args):return subprocess.check_output(['git',*args])
def scan(raw,label):
    flags=[b'/ho'+b'me/',b'/Us'+b'ers/',b'C:/Us'+b'ers/',b'file'+b'://',b'/t'+b'mp/',b'github' + b'_pat_',b'gh'+b'p_',b'-----BEGIN '+b'PRIVATE KEY']
    assert not any(t in raw for t in flags),label
    if not label.endswith(('.pdf','.png')):
        assert not re.search(rb'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',raw),label
        assert not re.search('[\uac00-\ud7a3]',raw.decode('utf-8',errors='ignore')),label
def check(raw,name):
    if name.endswith('.xlsx'):
        assert name=='workbook/Independent_Verification.xlsx'
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            found=[]
            for s in z.namelist():
                assert not any(k in s.lower() for k in ['externallinks','vbaproject','embeddings','comments','connections'])
                v=z.read(s);scan(v,s)
                assert b'TargetMode="External"' not in v and b'hidden="1"' not in v
                found.extend(re.findall(rb'HYPERLINK\("([^"]+)"',v))
            assert len(found)==5 and set(found)=={b'https://doi.org/10.3389/fnhum.2023.1157673',b'https://doi.org/10.1038/s41598-025-09610-x',b'https://pmc-oa-opendata.s3.amazonaws.com/PMC12310961.1/41598_2025_9610_MOESM1_ESM.xlsx'}
            assert all(x.get('state','visible')=='visible' for x in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet'))
        return
    scan(raw,name)
    if name.endswith('.pdf'):
        for cmd in [['pdfinfo','-'],['pdftotext','-','-']]:
            scan(subprocess.check_output(cmd,input=raw),name+' text')
        assert b'/JavaScript' not in raw and b'/EmbeddedFile' not in raw
    if name.endswith('.png'):
        assert raw.startswith(b'\x89PNG') and b'eXIf' not in raw
        pos=raw.index(b'pHYs')+4
        assert int.from_bytes(raw[pos:pos+4],'big')==23622
    if name.endswith('.svg'):
        assert b'<script' not in raw and b'<image' not in raw
def main():
    refs=git('rev-list','--all').decode().splitlines()
    assert refs
    seen=set()
    trees=[git('ls-files','-s')]+[git('ls-tree','-r',c) for c in refs]
    for c in refs:scan(git('cat-file','commit',c),'commit')
    for tree in trees:
        for line in tree.decode().splitlines():
            info,name=line.split('\t');mode,a,b=info.split()
            h=b if a=='blob' else a
            assert mode in ('100644','100755') and not name.endswith(('.ipynb','.docx','.html','.zip','.jpg','.pem','.xml','.key','.bundle'))
            if h in seen:continue
            seen.add(h);check(git('cat-file','blob',h),name)
    print('History and index checked.',len(refs),'commits,',len(seen),'distinct blobs. No flagged paths or credentials.')
if __name__=='__main__':main()
