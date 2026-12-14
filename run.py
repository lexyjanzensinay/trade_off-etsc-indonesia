"""Run from repository root. Every stock-year has its own training pipeline."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.spatial.distance import cdist
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform
from sklearn.svm import OneClassSVM
from sklearn.linear_model import RidgeClassifier, LogisticRegression
from sklearn.kernel_ridge import KernelRidge
from sklearn.preprocessing import StandardScaler
from sktime.transformations.panel.rocket import MiniRocketMultivariate
import json
OUT=Path('output')
OUT.mkdir(exist_ok=True)
T=np.arange(10,61,10)
A=[0,.005,.01,.025,.05,.10,.20,.40,.80,1.6]
W=.1

def source(stock,suffix):
    r=json.loads(Path(f'data/{stock}{suffix}.json').read_bytes())['chart']['result'][0]
    assert r['meta']['symbol']==stock+'.JK'
    df=pd.DataFrame(r['indicators']['quote'][0],index=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert('Asia/Jakarta').tz_localize(None).normalize())
    df=df[['open','high','low','close','volume']].sort_index().dropna()
    assert df.index.is_unique and (df.iloc[:,:4]>0).all().all()
    return df

def load(stock):
    return pd.concat([source(stock,'').loc['2015':'2025'],source(stock,'_26').loc['2026-01-20':'2026-11-30']])

def block(df):
    x=np.lib.stride_tricks.sliding_window_view(df.values,60,axis=0)[:-1].copy()
    x[:,:4]=np.log(x[:,:4]/x[:,3:4,:1])
    x[:,4]=np.log1p(x[:,4])-np.log1p(x[:,4,:1])
    return x,(np.diff(df.close.values)[59:]>=0).astype(int),df.index[60:]

def ects(x,y,z):
    # Single linkage, minimum support of two members, checkpoint MPL.
    near=[]; query=[]
    for t in T:
        a=x[:,:,:t].reshape(len(x),-1)
        dist=cdist(a,a,'sqeuclidean')
        np.fill_diagonal(dist,np.inf)
        near.append(dist.argmin(1))
        query.append(cdist(z[:,:,:t].reshape(len(z),-1),a,'sqeuclidean').argmin(1))
    np.fill_diagonal(dist,0)
    groups={i:[i] for i in range(len(x))}
    mpl=np.full(len(x),len(T)-1)
    for i,(a,b,_,_) in enumerate(linkage(squareform(dist,checks=False),'single')):
        g=groups.pop(int(a))+groups.pop(int(b))
        groups[len(x)+i]=g
        if len(g)>max(np.bincount(y)) or np.ptp(y[g]):continue
        inside=np.zeros(len(x),bool);inside[g]=True
        full=inside[near[-1]]
        for j in reversed(range(len(T))):
            now=inside[near[j]]
            if not now[g].all() or not np.array_equal(now,full):break
            mpl[g]=np.minimum(mpl[g],j)
    q=np.array(query).T
    stop=(mpl[q]<=np.arange(len(T))).argmax(1)
    return stop,y[q[np.arange(len(z)),stop]]

def policy(scores,probs,y,a):
    # Future realised policy cost is propagated on the trigger-fit block.
    n=len(y)
    costs=np.where(scores[:n]>=0,1-probs[:n],probs[:n])+a*T/60
    future=costs[:,-1].copy()
    stop=np.full(len(scores),len(T)-1)
    for j in range(len(T)-2,-1,-1):
        x=scores[:,j,None]
        delta=KernelRidge(kernel='rbf',alpha=1).fit(x[:n],future-costs[:,j]).predict(x)
        stop[delta>=0]=j
        future=np.where(delta[:n]>=0,costs[:,j],future)
    return stop[n:]

def fold(stock,year):
    df=load(stock)
    parts=[df.loc[:str(year-4)]]+[df.loc[str(i)] for i in range(year-3,year+1)]
    (x,y,_),(xc,yc,_),(xh,yh,_),(xv,yv,_),(xt,yt,dt)=map(block,parts)
    for name,d in zip(['fit','cal','trigger','val','test'],parts):
        _,label,dates=block(d)
        splits.append([stock,year,name,str(d.index[0].date()),str(d.index[-1].date()),str(dates[0].date()),len(d),len(label),label.sum()])
    z=np.concatenate([xh,xv,xt])
    scores=[];cal=[]
    for t in T:
        rocket=MiniRocketMultivariate(num_kernels=336,random_state=42,n_jobs=1)
        f=rocket.fit_transform(x[:,:,:t])
        sc=StandardScaler().fit(f)
        model=RidgeClassifier(alpha=10).fit(sc.transform(f),y)
        vals=model.decision_function(sc.transform(rocket.transform(np.concatenate([xc,z])[:,:,:t])))
        platt=LogisticRegression(C=1).fit(vals[:len(yc),None],yc)
        s=vals[len(yc):]
        scores.append(s);cal.append(platt.predict_proba(s[:,None])[:,1])
    S=np.array(scores).T;P=np.array(cal).T;R=expit(2*S)
    n=len(yh);v=len(yv);m=len(yt);rows=np.arange(v+m)
    H=(S>=0).astype(int);D=H[n:]
    for j,t in enumerate(T):
        checkpoints.append(pd.DataFrame(dict(stock=stock,year=year,date=dt,t=t,y=yt,raw=R[-m:,j],cal=P[-m:,j])))
    def emit(method,k,pred=None,param=''):
        if pred is None:pred=D[rows,k]
        results.append(pd.DataFrame(dict(stock=stock,year=year,date=dt,method=method,param=param,y=yt,pred=pred[-m:],t=T[k[-m:]])))
    def risk(k):
        return np.mean((D[:v][rows[:v],k[:v]]!=yv)+W*T[k[:v]]/60)
    def first(ok):
        ok[:,-1]=True
        return ok.argmax(1)
    def choose(name,candidates):
        key=min(candidates,key=lambda a:risk(candidates[a]))
        for a,k in candidates.items():
            tune.append([stock,year,name,a,risk(k),a==key])
        emit(name,candidates[key],param=key)
        return key
    ks={a:policy(S,P,yh,a) for a in A}
    a=choose('CALIMERA',ks)
    for b,k in ks.items():emit('Sweep',k,param=b)
    emit('Raw',policy(S,R,yh,a),param=a)
    emit('Fixed',np.full(v+m,2))
    emit('Full',np.full(v+m,5))
    emit('Majority',np.zeros(v+m,int),np.full(v+m,int(y.mean()>=.5)))
    # ECEC conditional class frequencies fused over decision histories.
    conf=np.zeros_like(D,float)
    for j in range(len(T)):
        residual=np.ones(len(D))
        for i in range(j+1):
            table=np.zeros((2,2))
            for c in (0,1):
                mask=H[:n,i]==c
                if mask.any():table[:,c]=np.bincount(yh[mask],minlength=2)/mask.sum()
            residual*=1-table[D[:,j],D[:,i]]
        conf[:,j]=1-residual
    choose('ECEC',{q:first(conf>=q) for q in [.5,.6,.7,.8,.9,.95,.975,.99,1.]})
    accept=[]
    for j in range(len(T)):
        p=R[:,j]
        features=np.c_[1-p,p,abs(2*p-1)]
        good=features[:n][H[:n,j]==yh]
        svm=OneClassSVM(nu=.05,gamma='scale').fit(good)
        accept.append(svm.predict(features[n:])==1)
    ok=np.array(accept).T
    candidates={}
    for count in range(1,6):
        valid=np.zeros_like(ok)
        for j in range(count-1,len(T)):
            sl=slice(j-count+1,j+1)
            valid[:,j]=ok[:,sl].all(1)&(np.ptp(D[:,sl],axis=1)==0)
        candidates[count]=first(valid)
    choose('TEASER',candidates)
    k,p=ects(x,y,xt)
    emit('ECTS',k,p)
    print(stock,year,a,flush=True)

if __name__=='__main__':
    splits=[];results=[];checkpoints=[];tune=[]
    for stock in 'TLKM BBCA ANTM ASII ICBP KLBF UNTR'.split():
        for year in (2024,2025,2026):fold(stock,year)
    pd.DataFrame(splits,columns='stock year block start end first_target rows n positive'.split()).to_csv(OUT/'splits.csv',index=False)
    pd.DataFrame(tune,columns='stock year method param loss chosen'.split()).to_csv(OUT/'tuning.csv',index=False)
    pd.concat(results).to_csv(OUT/'predictions.csv',index=False)
    pd.concat(checkpoints).to_csv(OUT/'probabilities.csv',index=False)
