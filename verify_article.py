"""Check the frozen manuscript claims. Use the archived snapshot, not refreshed quotes."""
from pathlib import Path
import numpy as np
import pandas as pd
assert __debug__
out = Path('output')
def read(name):
    return pd.read_csv(out / (name+'.csv'))

def display_table(name):
    return pd.read_csv(out / 'tables' / (name+'.csv'), dtype=str).values.tolist()

pred = read('predictions')
p = pred[pred.method=='CALIMERA']
assert p.groupby('year').size().tolist()==[1239,1232,1036]
assert p.groupby('year').y.sum().tolist()==[668,660,530]
assert p.groupby('year').date.min().tolist()==['2024-04-03','2025-04-10','2026-04-24']
assert p.groupby('year').date.max().tolist()==['2024-12-30','2025-12-30','2026-11-30']
assert round(p.t.mean(),2)==21.42
assert (p.t==10).sum()==1990
assert (pred[pred.method=='Raw'].t==10).sum()==581
assert (pred[pred.method=='ECTS'].t==60).sum()==3434
for name, vals in [('CALIMERA',[.5253,.5455,.5399]),('Full',[.5778,.6024,.5913])]:
    a=pred[pred.method==name]
    assert ((a.pred.ne(a.y)+a.t/600).groupby(a.year).mean().round(4).tolist()==vals)
table=read('summary').set_index('method')
lines=display_table('summary')
assert len(lines)==8
for line in lines:
    cells=line
    z=table.loc[cells[0]]
    assert cells[1:]==[f'{x:.4f}' for x in [z.acc,z.uf,z.fp,z.fn,.1*z.uf,z.loss]]
assert table.loss.idxmin()=='Majority'
C=read('calibration')
assert C[C.kind=='raw'].ece.round(4).tolist()==[.1656,.2104,.2051,.2364,.2550,.2710]
assert C[C.kind=='cal'].ece.round(4).tolist()==[.0455,.0452,.0469,.0451,.0366,.0448]
assert C[C.kind=='cal'].brier.agg(['min','max']).round(4).tolist()==[.2529,.2536]
I=read('intervals')
r=I[(I.length==60)&(I.method=='Raw')].iloc[0]
assert np.round([-r.delta,-r.hi,-r.lo],4).tolist()==[.0184,-.0008,.038]
S=read('sweep')
assert len(S)==10
for key,sign,expected in [('acc',1,[.2,1.6]),('loss',-1,[1.6])]:
    front=[]
    for a in S.itertuples():
        val=getattr(a,key)*sign
        better=(S.uf<=a.uf)&(S[key]*sign>=val)&((S.uf<a.uf)|(S[key]*sign>val))
        if not better.any():front.append(a.param)
    assert front==expected
print("PASS: Table IV, target counts, annual losses, paired interval, ECE, Brier range, stop counts and both frontiers.")


# Table V uses the selected alpha for each stock and fold, then losses for each policy.
tuning=read('tuning')
panel=display_table('panel')
assert len(panel)==21
seen=set()
for line in panel:
    cells=line
    ticker,yr=cells[0],int(cells[1])
    seen.add((ticker,yr))
    b=pred[(pred.stock==ticker)&(pred.year==yr)&(pred.method!='Sweep')].copy()
    a=b[b.method=='CALIMERA']
    assert [len(a),a.y.sum()]==[int(cells[2]),int(cells[3])]
    h=tuning[(tuning.stock==ticker)&(tuning.year==yr)&(tuning.method=='CALIMERA')&tuning.chosen]
    assert len(h)==1 and float(cells[4])==h.param.iloc[0]
    b['loss']=b.pred.ne(b.y).astype(float)+b.t/600
    loss=b.groupby('method').loss.mean()
    metrics=[(a.pred==a.y).mean(),a.t.mean()/60]+[loss[k] for k in ['CALIMERA','ECEC','TEASER','ECTS','Fixed','Full','Raw','Majority']]
    assert cells[5:]==[f'{x:.4f}' for x in metrics]
assert len(seen)==21
for name,values in [('CALIMERA',[.5010,.5724]),('Fixed',[.4853,.5853])]:
    b=pred[pred.method==name]
    assert np.round([(b.pred.ne(b.y).astype(float)+w*b.t/60).mean() for w in [0,.2]],4).tolist()==values
assert (p.t<30).mean()>.5
print('PASS: 21 Table V rows, midpoint statement and cost sensitivity.')

# Table VI. Recompute the six pairs of ECE, Brier score and probability SD.
prob=read('probabilities')
rows=display_table('calibration')
assert len(rows)==6
deltas={}
after={}
for t,line in zip(range(10,61,10),rows):
    b=prob[prob.t==t]
    assert len(b)==3507 and int(line[0])==t
    assert set(zip(b.stock,b.date,b.y))==set(zip(p.stock,p.date,p.y))
    metrics=[]
    for col in ('raw','cal'):
        forecasts=b[col].to_numpy()
        errors=forecasts-b.y.to_numpy()
        bins=np.searchsorted(np.arange(1,10)/10,forecasts,side='right')
        ece=np.abs(np.bincount(bins,weights=errors)).sum()/len(b)
        triple=[ece,(errors**2).mean(),forecasts.std(ddof=1)]
        stored=C[(C.t==t)&(C.kind==col)][['ece','brier','sd']].values[0]
        assert np.allclose(triple,stored,atol=1e-12,rtol=0)
        metrics.append(triple)
    cells=line[1:]
    assert cells==[f'{x:.4f}' for x in np.asarray(metrics).T.ravel()]
    assert all(a>c for a,c in zip(*metrics)) and metrics[1][1]>.25
    deltas[t]=metrics[0][0]-metrics[1][0]
    after[t]=metrics[1][0]
assert max(deltas,key=deltas.get)==60 and min(after,key=after.get)==50
print('PASS: all 36 estimates in Table VI and the checkpoint comparisons.')
