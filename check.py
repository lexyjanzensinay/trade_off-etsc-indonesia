"""Audit released outputs without fitting models. Run with Python assertions enabled."""
from pathlib import Path
import hashlib,json
import pandas as pd
import numpy as np
assert __debug__
o=Path('output')
def read(name):
    return pd.read_csv(o/(name+'.csv'))
d=read('predictions')
f=read('probabilities')
g=read('summary').set_index('method')
s=read('splits')
t=read('tuning')
assert len(s)==105 and len(d)==3507*18 and len(f)==3507*6
assert set(s.stock)==set('TLKM BBCA ANTM ASII ICBP KLBF UNTR'.split())
assert not f.duplicated(['stock','date','t']).any()
assert f[['raw','cal']].apply(lambda c:c.between(0,1).all()).all()
assert d.t.isin([10,20,30,40,50,60]).all()
for (stock,year),b in s.groupby(['stock','year']):
    assert list(b.block)==['fit','cal','trigger','val','test']
    assert all(b.end.values[:-1]<b.start.values[1:]) and all(b.n==b.rows-60)
    selected=t[(t.stock==stock)&(t.year==year)]
    for k,r in selected.groupby('method'):
        assert r.chosen.sum()==1 and r[r.chosen].loss.iloc[0]==r.loss.min()
        assert d[(d.stock==stock)&(d.year==year)&(d.method==k)].param.eq(r[r.chosen].param.iloc[0]).all()
    z=d[(d.stock==stock)&(d.year==year)]
    assert z.groupby('date').size().eq(18).all() and z.groupby('date').y.nunique().eq(1).all()
    assert z.date.min()==b.iloc[-1].first_target and z.date.max()==b.iloc[-1].end
    assert z.y.sum()==18*b.iloc[-1].positive
    for k in ['CALIMERA','Raw','ECEC','TEASER','Full','Fixed']:
        pred=z[z.method==k]
        matched=pred.merge(f,on=['stock','year','date','t','y'],validate='1:1')
        assert len(matched)==b.iloc[-1].n and (matched.pred==(matched.raw>=.5)).all()
    chosen=z[z.method=='CALIMERA']
    sweep=z[(z.method=='Sweep')&(z.param==chosen.param.iloc[0])]
    assert (chosen[['date','t','pred']].values==sweep[['date','t','pred']].values).all()
    if Path('data',stock+'.json').exists():
        r=json.loads(Path('data',stock+('_26' if year==2026 else '')+'.json').read_bytes())['chart']['result'][0]
        rows=r['indicators']['quote'][0]
        quotes={str((pd.Timestamp(dt,unit='s')+pd.Timedelta(hours=7)).date()):rows['close'][i] for i,dt in enumerate(r['timestamp']) if all(col[i] is not None for col in rows.values())}
        vals=[v for date,v in sorted(quotes.items()) if b.iloc[-1].start<=date<=b.iloc[-1].end]
        assert np.array_equal(chosen.y.to_numpy(),np.diff(vals)[59:]>=0)
for k,b in d.groupby('method'):
    if k=='Sweep':continue
    assert len(b)==3507
    err=(b.pred!=b.y).mean()
    assert np.allclose([1-err,b.t.mean()/60,err+b.t.mean()/600],g.loc[k,['acc','uf','loss']])
    assert (pd.crosstab(b.y,b.pred).values.sum()==3507)
for r in read('calibration').itertuples():
    b=f[f.t==r.t]
    p=b[r.kind]
    e=sum(abs((p-b.y)[(p>=j/10)&(p<((j+1)/10 if j<9 else 2))].sum()) for j in range(10))/len(p)
    assert np.allclose([e,np.mean((p-b.y)**2)],[r.ece,r.brier])
print('PASS: 21 folds, 105 blocks, 3507 target episodes, 63126 decisions and 21042 probability pairs.')

