import sys,json,hashlib,numpy as np,pandas as pd,warnings
warnings.filterwarnings('ignore'); sys.path.insert(0,__import__('os').path.dirname(__file__))
from lib import *
raw,adj,vol,hi,sec=load()
import sqlite3
db=sqlite3.connect(f'file:{DB}?mode=ro',uri=True)
lo=pd.read_sql("select date,symbol,low from bars",db).pivot(index='date',columns='symbol',values='low').reindex(raw.index)
D=raw.index.to_numpy();S=raw.columns.to_numpy();Y=np.array([int(x[:4]) for x in D])
C=(raw*adj);H=hi*adj;L=lo*adj
val=(raw*vol)
CF=C.ffill(limit=10)
r=(CF/CF.shift()-1).where(C.notna())
adv=val.where(vol>0).rolling(20,min_periods=15).median()
elig=(vol>0)&C.notna()&(adv>=5e6)&(C.notna().rolling(70,min_periods=60).sum()>=60)&~(r.abs().rolling(20,min_periods=1).max()>.21)
ma=lambda n,m:C.rolling(n,min_periods=m).mean()
ma20,ma50=ma(20,15),ma(50,38)
breadth=((C>ma50)&elig).sum(axis=1)/elig.sum(axis=1).where(lambda x:x>=15)
h20=H.shift().rolling(20,min_periods=15).max();h55=H.shift().rolling(55,min_periods=42).max();l20=L.shift().rolling(20,min_periods=15).min()
c=C.to_numpy();tr=(vol>0).to_numpy()&~np.isnan(c);ret=r.to_numpy();n,m=c.shape
WRITE=.20
def cost(g,k=.0025):return (1+g)*((1-k)/(1+k))**2-1
def entry(i,j):
    e=i+1
    if e>=n or not tr[e,j]:return None
    if c[e,j]>1.05*c[i,j] or ret[e,j]>=.095:return None
    return e
def nextfill(k,j):
    for q in range(k+1,min(k+16,n)):
        if tr[q,j]:return q,c[q,j]
    if k+16>=n:return None
    last=c[:k+1,j];return min(k+16,n-1),last[~np.isnan(last)][-1]*(1-WRITE)
def sim(i,j,rule):
    e=entry(i,j)
    if e is None:return None
    b=c[e,j];stale=0
    for k in range(e+1,n):
        p=c[k,j]
        if np.isnan(p):
            stale+=1
            if stale<30:continue
            last=c[e:k,j];x=last[~np.isnan(last)][-1]*(1-WRITE);return e,k,x/b-1,'lost'
        stale=0
        why=rule(k,j,p/b-1,k-e)
        if why:
            f=nextfill(k,j)
            return None if f is None else (e,f[0],f[1]/b-1,why)
    return None
L20=l20.to_numpy()
def trend(k,j,g,h):return 'channel' if c[k,j]<L20[k,j] else ('time' if h>=60 else None)
def ts(t,s,mx):
    return lambda k,j,g,h:'target' if g>=t else('stop' if g<=-s else('time' if h>=mx else None))
def run(sig,rule,rank=None,top=None):
    out=[];busy=np.full(m,-1);sg=sig.to_numpy()
    for i in range(n):
        js=np.flatnonzero(sg[i])
        if top and len(js)>top:js=js[np.argsort(-rank.to_numpy()[i,js])[:top]]
        for j in js:
            if i<busy[j]:continue
            z=sim(i,j,rule)
            if z:busy[j]=z[1];out.append((i,j,z[0],z[1],z[2],z[3]))
    t=pd.DataFrame(out,columns='i j e x gross why'.split());t['year']=Y[t.i];t['date']=D[t.i];t['sym']=S[t.j]
    return t
# equal-weight universe index: next-day return of names eligible the day before
ew=r.clip(-.21,.21).where(elig.shift().fillna(False).astype(bool)).mean(axis=1).fillna(0);EW=(1+ew).cumprod().to_numpy()
fl=pd.concat([pd.read_sql("select symbol,date from event_flags",db),pd.read_sql("select symbol,ex_date date from adjustment_factors where evidence like 'PENDING24%'",db)])
FL={s:np.sort(np.searchsorted(D,g.date.to_numpy())) for s,g in fl.groupby('symbol')}
def finish(t):
    t['flag']=[bool(s in FL and ((FL[s]>e)&(FL[s]<=x)).any()) for s,e,x in zip(t.sym,t.e,t.x)]
    t['n3']=[cost(c[e+3,j]/c[e,j]-1) if e+3<n else np.nan for e,j in zip(t.e,t.j)]
    t['net']=cost(t.gross);t['stress']=cost(t.gross,.00375);t['bench']=EW[t.x]/EW[t.e]-1;t['ex']=t.net-cost(t.bench);return t
def boot(t,col,alpha,B=10000,seed=20261228):
    g=t.groupby(t.date.str[:7])[col].agg(['sum','count']).to_numpy();rng=np.random.default_rng(seed)
    N=len(g);L3=3;st=rng.integers(0,N,(B,-(-N//L3)));ix=((st[...,None]+np.arange(L3))%N).reshape(B,-1)[:,:N]
    q=g[ix].sum(1);return float(np.quantile(q[:,0]/q[:,1],alpha))
def summ(t,name,y0=2020):
    a=t[t.year>=y0];yr=a.groupby('year').net.mean()
    return dict(name=name,n=len(a),hit=(a.why=='target').mean(),win=(a.net>0).mean(),gross=a.gross.mean(),net=a.net.mean(),median=a.net.median(),lb=boot(a,'net',.05/4),stress=a.stress.mean(),excess=a.ex.mean(),ex_lb=boot(a,'ex',.05/4),pos_years=int((yr>0).sum()),hit3=(a.n3>=.03).sum()/a.n3.notna().sum(),net_noflag=a[~a.flag].net.mean(),flagged=int(a.flag.sum()),hold=(a.x-a.e).mean(),years=yr.round(4).to_dict())
