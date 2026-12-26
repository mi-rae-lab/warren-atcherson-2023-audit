"""Selected synthetic examples and a joint display test. No inferred patient scores."""
import math
import numpy as np
import pandas as pd
from scipy import stats

points = pd.read_csv('data/points.csv')
reports = pd.read_csv('data/reported.csv').set_index('outcome')
def read(o):
    p = points[points.outcome == o]
    a,b = [p[p.visit == v].set_index('id') for v in ['early', 'late']]
    return pd.DataFrame({'B': b.baseline, 'E': a.score, 'L': b.score}).reindex(b.index), a.baseline

def test(o,x,limit):
    m,early_x = read(o)
    assert x.isna().equals(m.isna())
    assert (x-m).abs().max().max() <= limit+1e-9
    assert (x.B-early_x).abs().max() <= limit+1e-9
    r = reports.loc[o]
    assert np.max(abs(x.mean().values-r[['base_mean','early_mean','late_mean']].astype(float).values))<.005
    p = [stats.friedmanchisquare(*x.dropna().values.T).pvalue]
    for change in [x.E-x.B,x.L-x.B,x.L-x.E]:
        p.append(stats.wilcoxon(change.dropna().round(8),method='asymptotic',correction=False).pvalue)
    target = r[['friedman_p','early_p','late_p','shift_p']].astype(float).values
    assert (abs(target-np.array(p))<.0005).tolist() == [True,True,True,o=='CNC']
    print('Synthetic',o,'means and p values',x.mean().round(5).tolist(),np.round(p,8).tolist())

# Hypothetical fractional scores, selected after inspecting the labels.
# Minimize maximum axis movement with column means fixed. Constrain the
# three negative rank sums to 13, 4 and 24 with a zero S11 shift.
m,_ = read('CNC')
assert list(m.index) == ['S'+str(i) for i in [1,3,8,9,10,11,12,13,15,17,18,21,24]]
x = pd.DataFrame([
    [36.355,51.065,37.905], [36.945,39.945,33.595], [54.395,65.355,82.005],
    [26.285,47.765,52.975], [57.385,53.195,59.555], [25.200,28.560,28.560],
    [32.495,45.875,40.675], [44.335,60.865,55.865], [32.495,22.195,41.855],
    [38.425,55.295,55.685], [64.975,81.525,77.515], [44.255,39.385,45.985],
    [18.395,28.685,41.855]], index=m.index, columns=m.columns)
test('CNC',x,.755)
early = reports.loc['CNC','early_mean']
assert 619 < 13*(early-.005) < 13*(early+.01) < 620

# A deliberately wider stress test. Reverse one nearly coincident visit pair.
m,_ = read('Noise')
x = m-m.mean()+[46.29,52.62,58.74]
x.loc['S18',['E','L']] = [72.78,72.77]
x.loc[~x.index.isin(['S18','S3']),'E'] += (52.62*11-x.E.sum())/10
x.loc[x.index!='S18','L'] += (58.74*12-x.L.sum())/11
x.loc['S8','E'] += .6
x.loc['S9','E'] -= .6
test('Noise',x,1.31)

# Joint display diagnostic. Nearest or truncation, endpoints conservatively included.
def fits(v,target):
    return target-.0005 <= v <= target+.001
def candidates(n,target):
    total = n*(n+1)//2
    denom = math.sqrt(sum(i*i for i in range(1,n+1)))
    # Consider only positive-direction results, with no ties, zeros or correction.
    return [w for w in range(total//2+1) if fits(2*stats.norm.sf((total-2*w)/denom),target)]
r = reports.loc['Noise']
late = candidates(12,r.late_p)
shift = candidates(11,r.shift_p)
assert late == [1,2] and shift == [4]
allowed = []
for a in range(11,34):
    for b in range(a,34):
        c = 66-a-b
        if b<=c<=33:
            q = (a*a+b*b+c*c)/11-132
            if fits(math.exp(-q/2),float(r.friedman_p)):
                allowed.append((a,b,c))
assert allowed == [(15,23,28),(16,21,29)]
def losses(weights):
    return max(i for i in range(13) if i*(i+1)//2 <= max(weights))
assert 33-losses(late)-losses(shift)>max(c for a,b,c in allowed)
print('Noise joint display check passed under the tie-free raw asymptotic model.')

# Check deterministic margins before applying conditional sign arguments.
def listener_changes(o):
    m,_ = read(o)
    d = m.L-m.B
    return d.groupby(d.index.to_series().replace({'S10':'S3','S15':'S11'})).mean().sort_values()
cnc, noise = map(listener_changes,['CNC','Noise'])
assert len(noise)==10 and noise.min()>2
assert len(cnc)==11 and cnc.iloc[0]<0 and abs(cnc.iloc[0])+1<cnc.iloc[1]-1
assert 9*max(2/2**len(noise),4/2**len(cnc),2/2**(len(cnc)-1))<.05
print('Listener margins for conditional sign checks passed.')
