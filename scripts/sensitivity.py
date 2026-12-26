"""Exploratory rank, display precision, study mask and score sensitivity."""
from analyze import OUTCOMES,VIS,assemble,export,read,signed,stats,np,pd,Path,it,sys
from collections import Counter

def patterns(lo,hi):
    # Every weak ordering of three intervals, including all ties.
    for idx in it.product(range(3),repeat=3):
        if set(idx)!=set(range(max(idx)+1)): continue
        groups=[[j for j in range(3) if idx[j]==i] for i in range(max(idx)+1)]
        a=[max(lo[i] for i in g) for g in groups]
        b=[min(hi[i] for i in g) for g in groups]
        if any(x>y for x,y in zip(a,b)) or any(a[i]>=b[j] for j in range(len(b)) for i in range(j)): continue
        yield tuple((stats.rankdata(idx)*2).astype(int))+ (sum(len(g)**3-len(g) for g in groups),)
def possible(o,g,half,extra):
    # Use integer hundredths. The same baseline must be possible in both panels.
    w=np.rint(g.to_numpy()*100)
    lo=w[:,:3]-half
    hi=w[:,:3]+half
    lo[:,0]=np.fmax(lo[:,0],w[:,3]-half)
    hi[:,0]=np.fmin(hi[:,0],w[:,3]+half)
    if extra:
        missing=np.isnan(w[:,1])
        assert missing.sum()==1
        lo[missing,1]=0;hi[missing,1]=10000
    assert (lo<=hi).all()
    states=Counter({(0,0,0,0):1})
    for a,b in zip(lo,hi):
        new=Counter()
        for r in patterns(a,b):
            for s,k in states.items():new[tuple(i+j for i,j in zip(s,r))]+=k
        states=new
    n=len(g)
    for (i,j,k,t),num in sorted(states.items()):
        q=((i*i+j*j+k*k)/(4*n)-12*n)/(1-t/(24*n))
        p=stats.chi2.sf(max(q,0),2)
        yield dict(outcome=o,n=n,extra=extra,axis_radius=half/100,B2=i,E12=j,E22=k,tie=t,orders=num,Q=q,p=p,noise_bin=o=='Noise' and .0195<=p<.0205)
def exact_cond(m):
    x=stats.rankdata(m,axis=1)*2
    a=Counter({(0,0):1})
    for row in x.astype(int):
        b=Counter()
        for (i,j),count in a.items():
            for u,v,_ in it.permutations(row):b[i+u,j+v]+=count
        a=b
    def sq(i,j):return i*i+j*j+(12*len(x)-i-j)**2
    threshold=sq(*x.sum(0)[:2])
    return sum(c for (i,j),c in a.items() if sq(i,j)>=threshold)/6**len(x)
def run(out):
    p=read('points.csv'); rep=read('reported.csv').set_index('outcome')
    bounds=[]; grids=[]; trials=[]; methods=[]; calibr=[]; conditional=[]
    for o in OUTCOMES:
        a,b,m=assemble(p,o)
        f=rep.loc[o];base=m.join(a.baseline.rename('early_x'))
        for h in [50,100]:
            bounds.extend(possible(o,base.dropna(),h,False))
            if o=='Noise':bounds.extend(possible(o,base,h,True))
        complete=m.dropna()
        x=complete.to_numpy()
        for mask in ['all']+list(complete.index):
            mat=(complete if mask=='all' else complete.drop(mask)).to_numpy()
            q,pv=stats.friedmanchisquare(*mat.T)
            conditional.append(dict(outcome=o,omitted=mask,n=len(mat),Q=q,asym=pv,conditional=exact_cond(mat)))
        target=f[['base_mean','early_mean','late_mean']].to_numpy(float)
        for label,matrix in [('chart',m),('use early x',m.assign(baseline=a.baseline.combine_first(b.baseline))),
          ('whole point',m.round()),('two point',(m/2).round()*2),('common baseline',(m.assign(baseline=(b.baseline+a.baseline.reindex(b.index).fillna(b.baseline))/2))),
          ('match bar means',m-m.mean()+target),('complete',complete)]:
            q,pf=stats.friedmanchisquare(*matrix.dropna().to_numpy().T)
            rd=dict(outcome=o,model=label,n=len(matrix.dropna()),Q=q,fp=pf)
            for key,val in zip(['B','E1','E2'],matrix.mean()):rd[key]=val
            for v,(i,j) in zip(VIS,[(0,1),(0,2),(1,2)]):
                y=matrix.iloc[:,[i,j]].dropna().to_numpy()
                d=np.round(y[:,1]-y[:,0],6); sr=signed(d)
                rd[v]=sr['p']; rd[v+'_exact']=sr['exact']
                if label=='chart':
                    for method in ['p','exact','continuity','greater']:
                        for k in [1,2,3]:
                            val=min(1,k*sr[method]);r=f[v+'_p']
                            methods.append(dict(outcome=o,contrast=v,method=method,multiplier=k,reported=r,value=val,nearest=r-.0005<=val<r+.0005,truncated=r<=val<r+.001))
            grids.append(rd)
        for v in VIS:
            r=f[v+'_p']
            for k in [1,2,3,9]:
                trials.append(dict(outcome=o,contrast=v,printed=r,family=k,adjusted=min(1,k*r),nearest_lo=min(1,k*(r-.0005)),nearest_hi=min(1,k*(r+.0005)),trunc_hi=min(1,k*(r+.001)),under_both=k*(r+.001)<=.05))
        # Conservative analytic norm bounds, not a sampling interval.
        d=(b.score-b.baseline).to_numpy(); n=len(d); sd=d.std(ddof=1)
        for h in [.25,.5,1]:
            e=2*h;u=e*np.sqrt(n/(n-1))
            calibr.append(dict(outcome=o,axis_radius=h,n=n,min_change=d.mean()-e,max_change=d.mean()+e,min_sd=sd-u,max_sd=sd+u,lower_d=(d.mean()-e)/(sd+u),upper_d=(d.mean()+e)/(sd-u)))
        if o=='CNC':
            # Hypothetical equal 50-word lists. Check denominators without imputing scores.
            q=(m/2).round()*2
            assert abs(q.early.mean()-target[1])>.005
            subsets=[]
            for i in q.index:
                sub=q.drop(i)
                v=sub.early.mean()
                subsets.append(dict(omitted=i,early=v,display=abs(v-target[1])<.005,
                    fp=stats.friedmanchisquare(*sub.values.T).pvalue,
                    early_p=signed((sub.early-sub.baseline).values)['p'],shift_p=signed((sub.late-sub.early).values)['p']))
            export(out/'cnc_masks.csv',subsets)
    for name,val in [('rank_states',bounds),('grids',grids),('printed_adjustment',trials),('p_models',methods),('uncertainty',calibr),('permutation',conditional)]:
        export(out/(name+'.csv'),val)
    print('Enumerated feasible Friedman states',len(bounds),'and conditional reference distributions',len(conditional))
if __name__=='__main__':run(Path(sys.argv[1]))
