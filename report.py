from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
o=Path('output')
d=pd.read_csv(o/'predictions.csv')
d['acc']=(d.y==d.pred).astype(float)
d['uf']=d.t/60
d['loss']=1-d.acc+.1*d.uf
d['fp']=((d.y==0)&(d.pred==1)).astype(float)
d['fn']=((d.y==1)&(d.pred==0)).astype(float)
p=d[d.method!='Sweep']
metrics=['acc','uf','loss','fp','fn']
def save(a,name):
    a.to_csv(o/(name+'.csv'))
    return a
g=save(p.groupby('method')[metrics].mean(),'summary')
save(p.groupby(['stock','year','method'])[metrics].mean(),'folds')
save(p.groupby(['year','method'])[metrics].mean(),'years')
save(p.groupby(['stock','year','method','y','pred']).size().rename('count'),'confusions')
save(p.groupby(['method','t']).size().unstack(fill_value=0),'times')
save(pd.DataFrame({w:1-g.acc+w*g.uf for w in [0,.025,.05,.1,.2,.4]}),'sensitivity')
s=save(d[d.method=='Sweep'].groupby('param')[metrics].mean(),'sweep')
print(g.round(5),s.round(5))
f=pd.read_csv(o/'probabilities.csv')
fig,axes=plt.subplots(2,3,figsize=(10.5,6),sharex=True,sharey=True,layout='constrained')
# Separate adjacent 1.00 and 0.00 labels in Figure 5.
fig.get_layout_engine().set(wspace=0.12)
bins=[];stat=[]
for ax,(t,b) in zip(axes.flat,f.groupby('t')):
    ax.plot([0,1],[0,1],ls=':',color='0.45')
    for col,c,marker in [('raw','#b54016','s'),('cal','#005b81','o')]:
        q=b.groupby(np.minimum((b[col]*10).astype(int),9)).agg(score=(col,'mean'),outcome=('y','mean'),n=('y','size'))
        bins.append(q.rename_axis('bin').reset_index().assign(t=t,kind=col))
        e=((q.score-q.outcome).abs()*q.n).sum()/len(b)
        stat.append([t,col,len(b),e,((b[col]-b.y)**2).mean(),b[col].std()])
        ax.scatter(q.score,q.outcome,s=12+q.n/20,marker=marker,label=col,color=c,alpha=.8)
        ax.plot(q.score,q.outcome,color=c,lw=1)
    ax.set(title=f'Day {t}',xlim=(0,1),ylim=(0,1),xticks=[0,.25,.5,.75,1])
    ax.grid(alpha=.18)
axes[0,0].legend()
fig.supxlabel('Mean probability of a non-decrease')
fig.supylabel('Observed share of non-decreases')
fig.savefig(o/'reliability.png', dpi=180)
pd.concat(bins).to_csv(o/'bins.csv',index=False)
e=save(pd.DataFrame(stat,columns=['t','kind','n','ece','brier','sd']).set_index(['t','kind']),'calibration')
print(e.round(4))
fig,axes=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
for ax,col,title in zip(axes,['acc','loss'],['Accuracy (higher is better)','Loss at 0.10 (lower is better)']):
    r=s.sort_values('uf')
    perf=r[col]*(1 if col=='acc' else -1)
    front=r[perf>perf.cummax().shift(fill_value=-np.inf)]
    ax.plot(front.uf,front[col],color='#00736b',lw=1.6,zorder=1)
    ax.scatter(r.uf,r[col],color='#31466d')
    ax.scatter(front.uf,front[col],color='#00736b',marker='D',zorder=3)
    ax.set(xlabel='Used fraction (lower is earlier)',ylabel=title)
    ax.grid(alpha=.18)
    ax.margins(.14,.16)
    for i,(a,b) in enumerate(s.iterrows()):
        offsets=[(12,-14),(-23,7),(-14,12),(0,9),(0,-15),(0,10),(8,9),(18,1),(-13,-14),(-10,12)] if col=='acc' else [(12,8),(-20,12),(0,-14),(0,10),(0,-14),(0,9),(10,-14),(0,14),(-22,4),(0,-15)]
        offset=offsets[i]
        ax.annotate(f'{a:g}',(b.uf,b[col]),xytext=offset,textcoords='offset points',ha='center',fontsize=10,arrowprops=dict(arrowstyle='-',lw=.55,color='.45'))
fig.savefig(o/'front.png', dpi=180)
fig,ax=plt.subplots(figsize=(9,3.5),layout='constrained')
counts=pd.crosstab(p.method,p.t,normalize='index')
counts.plot.bar(stacked=True,ax=ax,width=.72,color=['#123654','#147889','#53aba1','#ead396','#d88c49','#94371a'])
ax.legend(title='Day',bbox_to_anchor=(1.01,1),loc='upper left')
ax.tick_params(axis='x',rotation=0)
ax.set(xlabel='',ylabel='Share of decisions',ylim=(0,1))
ax.yaxis.set_major_formatter(PercentFormatter(1))
fig.savefig(o/'times.png', dpi=180)
# Resample calendar dates jointly across assets within each year.
rng=np.random.default_rng(42)
intervals=[]
for h in [20,60]:
    totals=[]
    for year,b in p.groupby('year'):
        a=b.pivot_table(index='date',columns='method',values='loss',aggfunc='sum').fillna(0)
        a['N']=b[b.method=='CALIMERA'].groupby('date').size()
        n=len(a)
        ix=(rng.integers(n,size=(2000,(n+h-1)//h,1))+np.arange(h))%n
        totals.append(a.values[ix.reshape(2000,-1)[:,:n]].sum(axis=1))
    z=pd.DataFrame(sum(totals),columns=a.columns)
    for key in g.index:
        diff=(z.CALIMERA-z[key])/z.N
        intervals.append([h,key,g.loss.CALIMERA-g.loss[key],*np.quantile(diff,[.025,.975])])
pd.DataFrame(intervals,columns=['length','method','delta','lo','hi']).to_csv(o/'intervals.csv',index=False)
