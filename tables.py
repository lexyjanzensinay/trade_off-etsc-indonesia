import pandas as pd
from pathlib import Path
o=Path('output')
def read(name):return pd.read_csv(o/(name+'.csv'))
headers = {
    "balance": "year block n declines non_decreases positive_pct",
    "panel": "stock year n positive alpha acc uf CALIMERA ECEC TEASER ECTS Fixed Full Raw Majority",
    "summary": "method acc uf fp fn delay_cost loss",
    "sweep": "alpha acc uf loss",
    "calibration": "day raw_ece cal_ece raw_brier cal_brier raw_sd cal_sd",
    "sensitivity": "method w0 w0025 w005 w01 w02 w04",
    "intervals": "method delta lower20 upper20 lower60 upper60",
    "yearly": "method acc2024 acc2025 acc2026 loss2024 loss2025 loss2026",
}
def write(name,rows):
    dest = o / 'tables'
    dest.mkdir(exist_ok=True)
    pd.DataFrame(rows,columns=headers[name].split()).to_csv(dest/(name+'.csv'),index=False)
def nums(values):return [f'{x:.4f}' for x in values]
s=read('splits')
rows=[]
for year,b in s.groupby('year'):
 for block,c in b.groupby('block',sort=False):
    n=c.n.sum();a=c.positive.sum()
    rows.append([year,block,n,n-a,a,f'{100*a/n:.1f}'])
write('balance',rows)
f=read('folds')
t=read('tuning')
rows=[]
for (stock,year),b in f.groupby(['stock','year']):
    u=b.set_index('method')
    a=t[(t.stock==stock)&(t.year==year)&(t.method=='CALIMERA')&t.chosen].param.iloc[0]
    c=s[(s.stock==stock)&(s.year==year)&(s.block=='test')].iloc[0]
    rows.append([stock,year,c.n,c.positive,f'{a:g}',*nums(u.loc['CALIMERA',['acc','uf','loss']]),*nums(u.loc[['ECEC','TEASER','ECTS','Fixed','Full','Raw','Majority'],'loss'])])
write('panel',rows)
write('summary',[[r.method,*nums([r.acc,r.uf,r.fp,r.fn,.1*r.uf,r.loss])] for r in read('summary').itertuples()])
write('sweep',[[f'{r.param:g}',*nums([r.acc,r.uf,r.loss])] for r in read('sweep').itertuples()])
write('calibration',[[t,*nums(list(b.ece)+list(b.brier)+list(b.sd))] for t,b in read('calibration').groupby('t')])
write('sensitivity',[[r[0],*nums(r[1:])] for r in read('sensitivity').values])
write('intervals',[[k,*nums([b.delta.iloc[0],*b[['lo','hi']].values.flatten()])] for k,b in read('intervals').groupby('method') if k!='CALIMERA'])
write('yearly',[[k,*nums(b.acc),*nums(b.loss)] for k,b in read('years').groupby('method')])

