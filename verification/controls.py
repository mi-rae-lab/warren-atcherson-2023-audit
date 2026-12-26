"""Exercise rejection paths without touching any distributed file."""
import sys,shutil,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,'scripts')
from analyze import read,validate
p=read('points.csv');a=read('axes.csv')
validate(p.sample(frac=1,random_state=7),a)
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    (t/'data').mkdir()
    for f in ['axes.csv','r_table2.csv','r_lien.csv']:shutil.copyfile(Path('data')/f,t/'data'/f)
    for k,v in [('unit','fraction'),('visit','unknown'),('id','S3'),('outcome','Wrong'),('score',.5031),('x',6000),('score',None)]:
        x=p.copy()
        x.loc[0,k]=v
        try:validate(x,a)
        except AssertionError:pass
        else:raise AssertionError(k)
        if k=='score':continue
        x.to_csv(t/'data/points.csv',index=False)
        r=subprocess.run(['Rscript','--vanilla',Path('scripts/check.R').resolve(),'reject.csv'],cwd=t,capture_output=True)
        assert r.returncode and b'Error' in r.stderr,(k,r.stderr)
print('Reordered rows accepted. Rejected 7 altered Python inputs and 5 altered R inputs.')
