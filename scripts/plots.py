"""Generate vector and raster figures from release tables."""
import os,sys
os.environ['SOURCE_DATE_EPOCH']='1704067200'
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
import pandas as pd
from pathlib import Path
ink='#112f43';blue='#225fa5';sea='#007968';rust='#ab4810';muted='#4d6573';pale='#e0e9eb'
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.hashsalt':'warren-audit','svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#b8c7d0','axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'font.size':10})
dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
def read(x):return pd.read_csv(Path(sys.argv[2])/(x+'.csv'))
names={'CNC':'CNC words','Noise':'AzBio in noise','Quiet':'AzBio in quiet'}
def note(x,y,t,s=10,c=ink,b=False,align='left'):
    fig.text(x,y,t,fontsize=s,color=c,weight='bold' if b else 'normal',ha=align,va='center')
def start(n,cat,title,sub):
    global fig
    fig=plt.figure(figsize=(11,6.8),dpi=100)
    note(.055,.94,cat.upper(),10,sea,True)
    note(.944,.94,'WARREN & ATCHERSON    /    2023                                     '+str(n)+'    /    5',9,muted,True,'right')
    note(.055,.863,title,19,ink,True)
    note(.055,.8,sub,11,muted)
def finish(key,data,f1,f2):
    fig.add_artist(Line2D([.055,.944],[.138,.138],color=pale,transform=fig.transFigure))
    note(.055,.096,f1,9.5,ink,True);note(.055,.053,f2,9.2,muted)
    fig.canvas.draw()
    for tx in fig.texts:
        bb=tx.get_window_extent(fig.canvas.get_renderer())
        assert bb.x0>0 and bb.x1<1099 and bb.y0>0 and bb.y1<679,tx.get_text()
    data.to_csv(dest/(key+'.csv'),index=False,float_format='%.11g')
    for ext in ['svg','pdf','png']:fig.savefig(dest/(key+'.'+ext),dpi=600)
    pdf.savefig(fig)
    plt.close(fig)
def forest(left,width,n,lim,xticks,lab):
    ax=fig.add_axes([left,.247,width,.47]);ax.set(xlim=lim,ylim=(n-.5,-.5),yticks=[],xticks=xticks)
    ax.grid(axis='x',color=pale,lw=.8);ax.axvline(0,color=muted,lw=1.2,ls='--')
    ax.set_xlabel(lab,labelpad=6)
    return ax,lambda i:.247+.47*(1-(i+.5)/n)
def bar(ax,r,y,mark,color):
    ax.plot([r.lo,r.hi],[y,y],color=color,lw=2)
    ax.plot([r.lo,r.hi],[y,y],ls='',marker='|',color=color,ms=8)
    ax.plot(r.change,y,mark,color=color,ms=7,mec='white',mew=.6)
def plate_a():
    start(1,'Speech recognition','Listeners gained most on words and sentences in noise','After 3–6 weeks minus baseline   /   Positive values favor the experimental program')
    a=read('contrasts').query('contrast=="late" and unit=="listener"').set_index('outcome').loc[list(names)]
    t=pd.read_csv('data/reported.csv').set_index('outcome')
    a['printed_gap']=t.late_mean-t.base_mean
    ax,Y=forest(.255,.396,3,(-3,23),[0,5,10,15,20],'Change in percentage points')
    note(.055,.74,'Test',10,muted,True);note(.686,.74,'Mean   [95% CI]',10,muted,True);note(.938,.74,'Holm p',10,muted,True,'right')
    for j,(o,r) in enumerate(a.iterrows()):
        note(.055,Y(j)+.012,names[o],12,ink,True);note(.055,Y(j)-.025,f'{int(r.n)} listeners',10,muted)
        ax.plot(r.printed_gap,j+.134,marker='D',mfc='white',mec=rust,mew=1.6,ms=6)
        bar(ax,r,j-.06,'o',sea)
        note(.686,Y(j),f'{r.change:.2f}   [{r.lo:.2f}, {r.hi:.2f}]',10.2,ink,True)
        note(.938,Y(j),f'{r.exact_holm9:.4f}',11,sea if r.exact_holm9<.05 else muted,True,'right')
    finish('A_speech',a.reset_index(),'Circles show listener means with nominal paired t intervals. Open diamonds show differences of printed ear means.',
           'Figure 2 estimates. Exact signed ranks use Holm across nine listener contrasts. Intervals exclude readout uncertainty.')
def plate_b():
    start(2,'Noise   /   individual pairs','Eleven of twelve ear scores rose in noise','AzBio sentences   /   Baseline and follow-up percentages read from Figure 2F')
    p=pd.read_csv('data/points.csv').query('outcome=="Noise" and visit=="late"').copy()
    p['change']=p.score-p.baseline;p=p.sort_values('baseline')
    p['pair']=p.id.map({'S3':'A','S10':'A','S11':'B','S15':'B'}).fillna('single')
    ax=fig.add_axes([.076,.251,.555,.465])
    for j,r in enumerate(p.itertuples()):
        c=sea if r.change>0 else rust
        ax.plot([j,j],[r.baseline,r.score],color=c,lw=2.2)
        ax.scatter(j,r.baseline,marker='s',s=42,facecolor='white',edgecolor=ink,lw=1.4,zorder=3)
        ax.scatter(j,r.score,marker='o',s=57,color=c,edgecolor='white',lw=.7,zorder=4)
    ax.set(xticks=range(12),xticklabels=p.id,ylabel='Correct (%)',ylim=(10,90),yticks=[20,40,60,80],xlim=(-.6,11.6))
    ax.set_axisbelow(True);ax.grid(axis='y',color=pale)
    ax.set_xlabel('Published ear label, ordered by baseline score',labelpad=6)
    note(.69,.682,'Ear-level change',11,muted,True);note(.69,.61,'+13.23 pp',22,sea,True)
    note(.69,.529,'SD of changes    7.14 pp',10.6);note(.69,.48,'Sample divisor    11',10.6)
    note(.69,.376,'After averaging paired ears',10.7,muted,True);note(.69,.31,'10 of 10',18,ink,True);note(.69,.253,'listener averages rose.',11)
    finish('B_noise',p,'Open squares show baseline scores. Filled circles show follow-up scores. S3/S10 and S11/S15 are bilateral pairs.',
           'A ±0.5 percentage point (pp) reading scenario on each axis allows ±1 pp per change. No sampling bars.')
def plate_c():
    start(3,'Study contribution   /   Lien et al. (2025)','The pooled noise estimate changes little across SD choices','Site selection   /   Only Warren & Atcherson varies   /   Higher standardized change favors the experimental map')
    a=read('pools').query('outcome=="Noise" and group=="site"').copy()
    ax,Y=forest(.417,.323,6,(-.05,1.11),[0,.25,.5,.75,1],'Pooled standardized change')
    for x,label in zip([.055,.275,.346,.763,.94],['Input','n','Study d','Pooled [95% CI]','Weight']):
        note(x,.746,label,9.5,muted,True,'right' if label in ['n','Study d','Weight'] else 'left')
    for j,(_,r) in enumerate(a.iterrows()):
        title=['Lien row 31','If converted to n − 1','Plot, divisor n','Plot, divisor n − 1','Listener averages','Study omitted'][j]
        c=blue if j==0 else rust if j==5 else sea
        note(.055,Y(j),title,10.4,c,j in [0,5]);note(.275,Y(j),str(int(r.row_n)) if j!=5 else '–',10,ink,False,'right')
        note(.346,Y(j),f'{r.row_d:.3f}' if j!=5 else '–',10,ink,False,'right')
        r['change']=r.d;bar(ax,r,j,'D' if j==0 else 's' if j==5 else 'o',c)
        note(.763,Y(j),f'{r.d:.3f} [{r.lo:.2f}, {r.hi:.2f}]',10,ink,j in [0,5])
        note(.94,Y(j),f'{100*r.share:.1f}%',10,ink,False,'right')
    finish('C_pool',a,'Nominal 95% normal intervals use the notebook variance and refitted random effects. Pooled rows number 14, or 13 after omission.',
           'The second row assumes the workbook SD used divisor n. The plot cannot establish that convention. Rows are alternative analyses.')
def plate_d():
    start(4,'Response and preference','Preference and measured benefit can diverge','Published Table 2   /   Counts before and after acclimation   /   A positive classification on any test counts as benefit')
    a=read('categories').query('rule=="ear"').set_index('endpoint').loc[['benefit','harm','net','preference','strong']]
    ax,Y=forest(.315,.405,5,(-.3,13.3),[0,2,4,6,8,10,12,13],'Ear records out of 13')
    note(.055,.744,'Classification',10,muted,True)
    note(.765,.744,'Early',10,muted,True);note(.838,.744,'Late',10,muted,True)
    for i,(_,r) in enumerate(a.iterrows()):
        note(.055,Y(i),['Any benefit','Any decline','Benefit without decline','Prefers experimental','Strongly prefers it'][i],11,ink,True)
        ax.plot([r.early,r.late],[i+.07,i-.07],color=muted,lw=1.3)
        ax.plot(r.early,i+.07,'s',ms=7,mfc='white',mec=blue,mew=1.5)
        ax.plot(r.late,i-.07,'o',ms=8,mec='white',mfc=sea)
        note(.786,Y(i),str(int(r.early)),12,blue,True,'center');note(.856,Y(i),str(int(r.late)),12,sea,True,'center')
    finish('D_response',a.reset_index(),'Squares show immediate results. Circles show follow-up. One ear improved in noise and declined in quiet at both visits.',
           'These are counts, without sampling intervals. The 13 records represent 11 listeners. At follow-up, 9 listeners had a benefit flag.')
def plate_e():
    start(5,'Precision   /   Friedman test','The reported noise p value needs a wider reading tolerance','Three-condition omnibus tests   /   Possible rank orders within ±1 percentage point on each Figure 2 axis')
    a=read('rank_states').query('axis_radius==1 and extra==False').copy()
    a['published']=a.outcome.map({'CNC':'.006','Quiet':'>.05','Noise':'.020'})
    ax=fig.add_axes([.243,.25,.526,.46]);ax.set_xscale('log');ax.set(xlim=(.00042,.6),ylim=(2.5,-.5),yticks=[])
    ax.set_xticks([.001,.005,.01,.05,.1,.5],['.001','.005','.01','.05','.1','.5'])
    ax.set_xlabel('Upper-tail probability (log scale)',labelpad=6)
    ax.grid(axis='x',color=pale);ax.axvline(.05,ls='--',lw=1.25,color=ink)
    note(.055,.744,'Test',10,muted,True);note(.815,.744,'Published p',10,muted,True)
    for j,o in enumerate(names):
        b=a[a.outcome==o];y=.25+.46*(1-(j+.5)/3)
        note(.055,y+.01,names[o],11.4,ink,True);note(.055,y-.025,str(b.n.iloc[0])+' complete triples',9.6,muted)
        ax.scatter(b.p,[j]*len(b),marker='|',s=135,color=sea,linewidths=1.5)
        if o!='Quiet':ax.plot(float(b.published.iloc[0]),j+.185,'D',mfc='white',mec=rust,mew=1.6,ms=6)
        note(.815,y,b.published.iloc[0],12,rust,True)
    finish('E_ranks',a,'Ticks show attainable asymptotic p values in this error model. Diamonds mark numeric reports. The dashed line marks .05.',
           'Tie-corrected ranks, complete ears and a shared baseline. A wider ±1.31 pp scenario can recover the reported noise value.')
with PdfPages(dest/'atlas.pdf',metadata={'Title':'Selective electrode deactivation | Audit figures','Author':''}) as pdf:
    for plot in [plate_a,plate_b,plate_c,plate_d,plate_e]:plot()
