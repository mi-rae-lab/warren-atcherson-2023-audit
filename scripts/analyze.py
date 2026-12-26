"""Reconstruct the charts, compare repeated outcomes and propagate row 31."""
import itertools as it, math, sys, csv, json, io, subprocess, tempfile, hashlib, contextlib
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
import pandas as pd
from scipy import stats, optimize
from PIL import Image
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'data'
XLS='41598_2025_9610_MOESM1_ESM.xlsx'
NB='41598_2025_9610_MOESM5_ESM.ipynb'
XML='PMC10101326.1.xml'
OUTCOMES=['CNC','Quiet','Noise']
VIS=['early','late','shift']
ALL=['S'+str(i) for i in [1,3,8,9,10,11,12,13,15,17,18,21,24]]
link={'S10':'S3','S15':'S11'}
def people(a):
    return a.groupby([link.get(i,i) for i in a.index],sort=False).mean()
def export(path,rows):
    pd.DataFrame(rows).to_csv(path,index=False,float_format='%.13g',lineterminator='\n')
def read(p):
    return pd.read_csv(D/p)
def validate(p,a):
    assert list(p)==['outcome','id','visit','x','y','baseline','score','unit']
    assert set(p.unit)=={'pct'} and len(p)==75 and not p.isna().any().any()
    assert len(a)==6 and not a.duplicated(['outcome','visit']).any()
    keys={(o,i,v) for o,i,v in it.product(OUTCOMES,ALL,VIS[:2]) if o!='Noise' or (i!='S24' and (i!='S3' or v=='late'))}
    assert set(zip(p.outcome,p.id,p.visit))==keys
    z=p.merge(a,validate='m:1')
    assert len(z)==75
    for f,x,l,h in [('baseline','x','x0','x100'),('score','y','y0','y100')]:
        assert z[f].between(0,100).all() and (z[f]==(100*(z[x]-z[l])/(z[h]-z[l])).round(2)).all()
    return p
def check_sources(src,p):
    for name,h in [(XLS,'10140aadaaa25b307f3ec4ad3fa1482f3de7d2c95c952af6c679be9f30bb0900'),(NB,'1e60182b014e1c951e06b99e47060dd6932e8385be291d34a4dcc9c9bcd834b7'),(XML,'bb1c4f0bb83e2b1940ba7145a035dc1f56c03e8343e793d84d276069fa18fd3b'),('publisher.pdf','3919bcca5723d8cef6bb6a5cbd843a1b7a0df4b986b820581b435f8a755aef79')]:
        assert hashlib.sha256((src/name).read_bytes()).hexdigest()==h,name
    x=ET.parse(src/XML)
    def body(t):return ''.join(t.itertext()).replace('−','-').replace(' ','')
    assert 'S3/S10andS11/S15' in body(x.find('.//body'))
    t1,t2=x.findall('.//table-wrap')
    a=[[body(i) for i in row] for row in t1.findall('.//tr')[1:]]
    assert sorted(r[0] for r in a)==sorted(ALL)
    print('Table 1 records',len(a),'age mean',np.mean([int(r[2]) for r in a]),'arm counts',pd.Series([r[3] for r in a]).value_counts().tolist())
    tab=[]
    for r in t2.findall('.//tr')[2:]:
        u=[body(i) for i in r]
        tab.append([u[0],*u[4:]])
    f=read('r_table2.csv')
    assert tab==f.values.tolist()
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['pdfimages','-j',src/'publisher.pdf',tmp+'/im'],check=True)
        q=Path(tmp)/'im-001.jpg'
        assert hashlib.sha256(q.read_bytes()).hexdigest()=='65c470802f82dd6e104af94b6027420a09ddb858cf35340dbd88b8a521f80a2f'
        rgb=np.array(Image.open(q),int)
        assert rgb.shape==(4657,3159,3)
        for r in p.itertuples():
            block=rgb[r.y-6:r.y+7,r.x-6:r.x+7]
            crop=rgb[r.y-16:r.y+17,r.x-16:r.x+17]
            disk=((np.indices((33,33))-16)**2).sum(0)<17**2
            outlined=(f.set_index('id').loc[r.id,r.outcome.lower()+str(1+VIS.index(r.visit))]!='o')
            assert all((((crop.max(2)<level)&disk).sum()>100)==outlined for level in [80,85,90])
            red,green,blue=block.mean((0,1))
            assert (red-blue>65 and red-green>60 if r.id=='S9' else red-blue>60 and green-blue>60 if r.id in ['S11','S12','S13','S15','S24'] else blue-red>32),r
        for r in read('axes.csv').itertuples():
            for v in [r.x0,r.x100]:
                assert (rgb[int(r.y100):int(r.y0),int(v)-2:int(v)+3].mean(2).min(1)<248).mean()>.8
            for v in [r.y0,r.y100]:
                assert (rgb[int(v)-2:int(v)+3,int(r.x0):int(r.x100)].mean(2).min(0)<248).mean()>.8
        for cap in read('caps.csv').itertuples():
            img=np.array(Image.open(Path(tmp)/f'im-{cap.image:03d}.jpg'),int)
            for y in (cap.top,cap.bottom):
                center=img[y,cap.x-4:cap.x+4].mean(0)
                side=img[y,cap.x+13:cap.x+19].mean(0)
                assert np.linalg.norm(center-side)>55
    print('Outlines on 75 points agreed with the table at three thresholds. Verified 18 cap positions.')
    print('Pinned XML, 13 Table 2 records, PDF, JPEG, 24 axis lines and 75 marker colors passed.')
    return pd.DataFrame(tab,columns=f.columns)
def signed(d):
    d=np.asarray(d); x=d[d!=0]; n=len(x)
    ranks=stats.rankdata(abs(x)); w=ranks[x>0].sum()
    diff=2*w-ranks.sum(); denom=np.linalg.norm(ranks)
    # All signs equally likely under the conditional null of independent symmetric changes.
    signs=2*((np.arange(2**n)[:,None]>>np.arange(n))&1)-1
    z=diff/denom
    return dict(positive=int(sum(d>0)),zeros=len(d)-n,tied=n-len(set(abs(x))),Wplus=w,z=z,
        p=2*stats.norm.sf(abs(z)),greater=stats.norm.sf(z),continuity=2*stats.norm.sf(max(0,abs(diff)-1)/denom),
        exact=np.mean(abs(signs@ranks)>=abs(diff)),sign=stats.binomtest(sum(x>0),n).pvalue)
def pair(frame):
    x,y=frame.to_numpy().T
    d=(y-x).round(6)
    n=len(d); m=d.mean(); s=d.std(ddof=1)
    h=s*stats.t.ppf(.975,n-1)/np.sqrt(n)
    return dict(n=n,baseline=x.mean(),mean=y.mean(),change=m,sd=s,lo=m-h,hi=m+h,dz=m/s,dN=m/d.std(),r=np.corrcoef(x,y)[0,1],
                t=m/s*np.sqrt(n),df=n-1,t_p=2*stats.t.sf(abs(m/s)*np.sqrt(n),n-1),**signed(d))
def holm(x):
    x=np.array(x);k=len(x);o=x.argsort()
    return np.minimum(1,np.maximum.accumulate(x[o]*np.arange(k,0,-1)))[o.argsort()]
def adjust(rows):
    for unit in set(r['unit'] for r in rows):
        g=[r for r in rows if r['unit']==unit]
        for field in ['p','exact']:
            for suffix,z in [('holm9',g),('holmLate',[r for r in g if r['contrast']=='late'])]:
                for r,v in zip(z,holm([r[field] for r in z])):r[field+'_'+suffix]=v
def assemble(p,o):
    sub=p[p.outcome==o]
    a,b=[sub[sub.visit==v].set_index('id')[['baseline','score']] for v in VIS[:2]]
    full=b.rename(columns={'score':'late'}).join(a.score.rename('early'))[['baseline','early','late']]
    return a,b,full
def compute(p,tab,out):
    keys={};des=[];pairs=[];omni=[];influence=[];alts=[];power=[]
    reported=read('reported.csv').set_index('outcome')
    for n in (12,13):
        for sides in (1,2):
            crit=stats.t.ppf(1-.05/sides,n-1)
            def pwr(d):
                return stats.nct.sf(crit,n-1,d*np.sqrt(n))+(sides-1)*stats.nct.cdf(-crit,n-1,d*np.sqrt(n))
            power.append(dict(n=n,sides=sides,reported={12:.89,13:.85}[n],d80=optimize.brentq(lambda d:pwr(d)-.8,.01,1.25)))
    for o in OUTCOMES:
        a,b,full=assemble(p,o); comp=full.dropna()
        rep=reported.loc[o]
        for cond,values in [('base',b.baseline),('early',a.score),('late',b.score)]:
            target=rep[cond+'_mean']
            des.append(dict(outcome=o,condition=cond,n=len(values),reported=target,read=values.mean(),gap=values.mean()-target,sd=values.std(),se=values.sem(),max_x_gap=max(abs(a.baseline-b.baseline).dropna())))
        for u,trans in [('ear',lambda x:x),('listener',people)]:
            m=trans(comp)
            r=stats.friedmanchisquare(*m.to_numpy().round(6).T)
            omni.append(dict(outcome=o,unit=u,n=len(m),Q=r.statistic,df=2,p=r.pvalue,reported=rep.friedman_p))
            if u=='ear':keys.update({o+'.friedman':r.statistic,o+'.fp':r.pvalue})
            for cond,x in zip(VIS,[a,b,comp[['early','late']]]):
                y=trans(x)
                f=pair(y)
                row=dict(outcome=o,contrast=cond,unit=u,reported=rep[cond+'_p'],**f,bonf=min(1,3*f['p']),exact_bonf=min(1,3*f['exact']))
                pairs.append(row)
                if u=='ear':
                    for k in 'n baseline mean change sd dz p exact'.split():keys[o+'.'+cond+'.'+k]=f[k]
                if cond=='late':
                    for i in y.index:
                        vals=pair(y.drop(i))
                        influence.append(dict(outcome=o,unit=u,exclude=i,**vals))
        for i,j in it.product(['S3','S10'],['S11','S15']):
            alts.append(dict(outcome=o,excluded=i+' '+j,**pair(b.drop([i,j]))))
    adjust(pairs)
    for name,rs in [('means',des),('contrasts',pairs),('omnibus',omni),('influence',influence),('one_ear',alts),('power',power)]:export(out/(name+'.csv'),rs)
    caps=read('caps.csv').merge(pd.DataFrame(des),validate='1:1')
    caps['halfwidth']=50*(caps.bottom-caps.top)/caps.span
    caps['tolerance']=200/caps.span
    caps['across_means']=caps.groupby('outcome').reported.transform('std')/np.sqrt(3)
    caps['margin95']=stats.t.ppf(.975,caps.n-1)*caps.se
    export(out/'error_bars.csv',caps)
    cats=tab.set_index('id')
    kinds={};pref=[]
    for i,v in enumerate(VIS[:2],1):
        z=cats[[q+str(i) for q in ['cnc','quiet','noise']]]
        pr=cats['pref'+str(i)]
        for k in ('--','-','o','+','++'):pref.append(dict(visit=v,rating=k,count=sum(pr==k)))
        for k,a in dict(benefit=z.eq('+').any(axis=1),harm=z.eq('-').any(axis=1),preference=pr.isin(['+','++']),strong=pr=='++',net=z.eq('+').any(axis=1)&~z.eq('-').any(axis=1)).items():
            if k in ('preference','benefit'):keys['Table.'+v+'.'+k]=int(a.sum())
            for rule,q in [('ear',a),('any ear',people(a)>0),('both if bilateral',people(a)==1)]:
                kinds.setdefault((k,rule),[]).append(q)
    cat=[]
    for (k,rule),(a,b) in kinds.items():
        g=sum(~a&b);l=sum(a&~b)
        ci=stats.binomtest(b.sum(),len(b)).proportion_ci()
        cat.append(dict(endpoint=k,rule=rule,n=len(a),early=a.sum(),late=b.sum(),gained=g,lost=l,paired_p=stats.binomtest(g,g+l).pvalue if g+l else 1,late_lo=ci.low,late_hi=ci.high))
    export(out/'categories.csv',cat);export(out/'preferences.csv',pref)
    limits=read('critical.csv')
    checks=[]
    for r in p.itertuples():
        col=r.outcome.lower()+str(1+VIS.index(r.visit)); published=cats.loc[r.id,col]
        if r.outcome=='CNC':continue
        for j in '12':
            l,h=[np.interp(r.baseline,limits.score,limits[k+j]) for k in 'LU']
            mark='+' if r.score>h else '-' if r.score<l else 'o'
            xs=[r.baseline-.5,r.baseline+.5]+[v for v in limits.score if abs(v-r.baseline)<.5]
            poss=set()
            for x,y in it.product(xs,[r.score-.5,r.score+.5]):
                lo,hi=[np.interp(x,limits.score,limits[k+j]) for k in 'LU']
                poss.add('+' if y>hi else '-' if y<lo else 'o')
            checks.append(dict(outcome=r.outcome,visit=r.visit,id=r.id,lists=j,lower=l,upper=h,read=r.score,classification=mark,published=published,match=published==mark,within_half=published in poss))
    export(out/'critical.csv',checks)
    return keys

def source_meta(src):
    book=openpyxl.load_workbook(src/XLS,data_only=False)
    sh=book.active
    assert book.sheetnames==['Sheet1'] and sh.max_row==34 and sh.max_column==22
    assert [sh[c+'31'].value for c in 'ABCMNR']==['Warren & Atcherson (2023)','RawFromFig','Raw',1,'=O31/P31','=S31/T31']
    g=pd.read_excel(src/XLS)
    g['row']=g.index+2
    vals=g.iloc[29]
    raw=read('r_lien.csv')
    for r in raw.itertuples():assert abs(r.value-vals[r.field])<1e-12
    # Independent Python read directly from XLSX. Other studies enter as released effects.
    t=g[g.CleanMA==1][['row','Intervention_Group','ENI_Measure','Noise_ES','Noise_N','Quiet_ES','Quiet_N']]
    return t.reset_index(drop=True),vals

def pooled(z):
    d=z.d.to_numpy(); n=z.N.to_numpy(); a=1/((2+d*d/4)/n)
    fixed=np.average(d,weights=a); q=a@((d-fixed)**2); df=len(z)-1
    tau=(q-df)/(a.sum()-a@a/a.sum())
    assert tau>0
    w=1/(1/a+tau); est=np.average(d,weights=w); se=1/np.sqrt(w.sum())
    flag=(z.row==31).to_numpy()
    return dict(k=len(z),d=est,lo=est-1.96*se,hi=est+1.96*se,se=se,p=2*stats.norm.sf(abs(est/se)),
                Q=q,Qp=stats.chi2.sf(q,df),tau2=tau,I2=max(0,100*(q-df)/q),fixed=fixed,share=w[flag].sum()/w.sum())
def regression(z):
    d=z.d.to_numpy();a=1/((2+d*d/4)/z.N.to_numpy())
    group=z.ENI_Measure.to_numpy(); mask=group=='Electrode_Discrimination'
    df=len(z)-len(set(group))
    fit=np.array([np.average(d[group==x],weights=a[group==x]) for x in group])
    mse=(a@(d-fit)**2)/df
    beta=fit[mask][0]; grand=np.average(d,weights=a)
    s=np.sqrt(mse/a[mask].sum()); sd=np.sqrt(mse*(1/a[mask].sum()-1/a.sum()))
    t=stats.t.ppf(.975,df)
    return dict(k=mask.sum(),df=df,estimate=beta,se=s,lo=beta-t*s,hi=beta+t*s,p=2*stats.t.sf(abs(beta/s),df),
                grand=grand,deviation=beta-grand,delta_se=sd,delta_lo=beta-grand-t*sd,delta_hi=beta-grand+t*sd,delta_p=2*stats.t.sf(abs((beta-grand)/sd),df))
def meta(p,out,src,keys):
    if src:
        frame,val=source_meta(src)
        pd.testing.assert_frame_equal(frame,read('pool_inputs.csv'),atol=1e-14)
    else:
        frame=read('pool_inputs.csv'); val=read('r_lien.csv').set_index('field').value
    rows=[];regs=[];lien=[]
    for o in ['Noise','Quiet']:
        n,m,s,d=[val[o+'_'+k] for k in ['N','Diff','SD','ES']]
        assert abs(d-m/s)<1e-12
        pop=1e4*n*(m*m+s*s)
        for k,v in dict(dz=m/s,moment=pop,sampleMoment=pop-1e4*s*s).items():keys['Lien.'+o+'.'+k]=v
        a,b,g=assemble(p,o)
        ear=pair(b);person=pair(people(b))
        rep=read('reported.csv').set_index('outcome').loc[o]; gap=rep.late_mean-rep.base_mean
        lien.append(dict(outcome=o,n=n,mean=m,sd=s,d=d,conditional_sample=d*np.sqrt((n-1)/n),reported_gap=gap,
             gap_min=gap-.01,gap_max=gap+.01,chart_mean=ear['change'],chart_sd=ear['sd'],chart_d=ear['dz'],chart_dN=ear['dN'],chart_population_sd=ear['sd']*np.sqrt((n-1)/n),
             alternate_early_baseline=pair(pd.concat([a.baseline.combine_first(b.baseline),b.score],axis=1))['dz'],complete_only=pair(g.dropna()[['baseline','late']])['dz'],
             listener_d=person['dz'],listener_n=person['n'],sumsqN=pop,sumsqSample=pop-1e4*s*s))
        for label,e,N in [('workbook',d,n),('conditional sample',d*np.sqrt((n-1)/n),n),('chart n',ear['dN'],n),('chart sample',ear['dz'],n),('listener',person['dz'],person['n']),('omit',None,None)]:
            t=frame.rename(columns={o+'_ES':'d',o+'_N':'N'}).dropna(subset=['d','N']).copy()
            if e is None:t=t[t.row!=31]
            else:t.loc[t.row==31,['d','N']]=[e,N]
            for group,z in [('all',t),('site',t[t.Intervention_Group=='Site Selection'])]:
                rows.append(dict(outcome=o,group=group,scenario=label,row_d=e,row_n=N,**pooled(z)))
                if o=='Noise' and group=='site':regs.append(dict(scenario=label,**regression(z)))
    export(out/'lien.csv',lien);export(out/'pools.csv',rows);export(out/'moderator.csv',regs)
    if src:
        import matplotlib
        matplotlib.use('Agg')
        cells=json.loads((src/NB).read_bytes())['cells']
        env={'input_book':str(src/XLS)}
        root=Path.cwd()
        import os,warnings
        with tempfile.TemporaryDirectory() as td,contextlib.redirect_stdout(io.StringIO()),warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            os.chdir(td)
            try:
                for i,c in enumerate(cells):
                    code='df=pd.read_excel(input_book)' if i==5 else ''.join(c['source'])
                    exec(compile(code,f'cell {i}','exec'),env)
                for r in rows:
                    if r['scenario']=='workbook':
                        vals=env['mixed_effect_model'](env['df'],r['outcome'],'Site Selection' if r['group']=='site' else None)
                        np.testing.assert_allclose(vals[:7],[r[k] for k in ['d','hi','lo','se','p','Q','Qp']],rtol=1e-11,atol=1e-11)
                fit=env['results'];key='C(ENI_Measure)[Electrode_Discrimination]'
                np.testing.assert_allclose([fit.params[key],fit.bse[key],fit.pvalues[key]],[regs[0][k] for k in ['estimate','se','p']],atol=1e-11,rtol=1e-11)
                env['plt'].close('all')
            finally:os.chdir(root)
        print('Lien notebook',len(cells),'cells, XLSX path redirected. Four pools and WLS, 31 comparisons passed.')
def main(out,src=None):
    out.mkdir(exist_ok=True)
    p=validate(read('points.csv'),read('axes.csv'))
    tab=check_sources(src,p) if src else read('r_table2.csv')
    keys=compute(p,tab,out)
    meta(p,out,src,keys)
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'r.csv'
        subprocess.run(['Rscript','--vanilla','scripts/check.R',f]+([src] if src else []),check=True)
        r=pd.read_csv(f).set_index('key').value
        assert len(keys)==len(r)==88 and set(keys)==set(r.index)
        rows=[]
        for k,v in sorted(keys.items()):
            tol=1e-4 if k.lower().endswith('moment') else 1e-8
            gap=abs(v-r[k])
            rows.append(dict(key=k,python=v,R=r[k],gap=gap,tolerance=tol,passed=gap<=tol))
            assert gap<=tol,(k,gap)
        export(out/'comparison.csv',rows)
    print('Python and R agree on all',len(rows),'keys.')
if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None)
