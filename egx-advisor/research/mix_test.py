"""P5: fixed mixes of cash, equity funds and gold against cash. Usage: mix_test.py <fund dir> <clones dir>"""
import sys,glob,os,numpy as np,pandas as pd
F,I=sys.argv[1:3];P=pd.Period
def nav(f):
    d=pd.read_csv(f);s=pd.Series(d.nav.astype(str).str.replace(',','').astype(float).values,pd.to_datetime(d.date).dt.to_period('M'));return s[~s.index.duplicated(keep='last')]
N=pd.DataFrame({os.path.basename(f)[:-4]:nav(f) for f in glob.glob(F+'/*.csv')}).sort_index().ffill(limit=2)
def ix(p,fmt):
    d=pd.read_csv(p);return pd.Series(d.iloc[:,1].astype(str).str.replace(',','').astype(float).values,pd.to_datetime(d.iloc[:,0],format=fmt)).sort_index()
e=pd.concat([ix(I+'/r_czajkowskijan_wheat-markets/EGX30.csv','%d/%m/%Y')[:'2021'],ix(I+'/r_markraouf10_EGX30-Analysis/data/EGX_30_Historical_Data.csv','%m/%d/%Y')['2022':]])
x=pd.read_csv(I+'/r_mekaweey_egx-data/data/09_indices/EGX30_daily.csv');x=pd.Series(x.close.values,pd.to_datetime(x.datetime_utc));e=pd.concat([e,x[x.index>e.index[-1]]])
g2=pd.read_csv(F+'/../../indices.csv');g2=pd.Series(g2.egx30.values,pd.to_datetime(g2.date));e=pd.concat([e,g2[g2.index>e.index[-1]]])
E=e.groupby(e.index.to_period('M')).last()
E=E.reindex(pd.period_range(E.index[0],E.index[-1],freq='M')).interpolate();r=N.pct_change(fill_method=None)
eq=[k for k in r if r[k].count()>=24 and r[k].std()>=.05 and r[k].corr(E.pct_change())>=.75]
fx=pd.read_csv(I+'/r_mekaweey_egx-data/data/_fx/USDEGP_daily_tv.csv');fx=pd.Series(fx.close.values,pd.to_datetime(fx.datetime_utc));fx=fx.groupby(fx.index.to_period('M')).last()
g=pd.read_csv(I+'/gold_m.csv');g=pd.Series(g.Price.values,pd.PeriodIndex(g.Date,freq='M'))
M=pd.period_range('2005-09','2026-10',freq='M');fx=fx.reindex(pd.period_range('2005-01','2026-12',freq='M')).ffill();g=g.reindex(fx.index).ffill()
A=pd.DataFrame({'cash':r[['COF','MYY']].mean(axis=1),'eq':r[eq].mean(axis=1),'gold':(g*fx).pct_change()-.015/12,'idx':E.pct_change()}).reindex(M)
L,K=[pd.read_csv(f'{I}/{n}.csv').query("`Country Code`=='EGY'").iloc[0] for n in('FR.INR.LEND','FR.INR.RISK')]
b=pd.read_csv(I+'/r_elsheraey_poc-marsa-planner/backend/data/ebe_money_market_fund.csv');b=pd.Series(b.nav.values,pd.to_datetime(b.date).dt.to_period('M')).pct_change()
TB=lambda y:{2013:14.21,2014:10.64}.get(y) or L[str(y)]-K[str(y)]  # 2013-14: June readings in central bank bulletins
bill=pd.Series([(TB(p.year)/100+1)**(1/12)-1 if p.year<2015 else b.get(p,np.nan) for p in M],M).ffill()*[1 if p.year<2009 else .8 for p in M]
on=(E>E.rolling(10).mean()).shift(2).reindex(M).fillna(False).astype(bool)
dev=[P(p,'M') for p in('2016-11','2022-03','2022-10','2023-01','2024-03')];C=.0225
def port(w,A,sw=False):
    w=np.array(w,float);h=None;v=1.;out=[]
    for p,(c,q,z) in zip(A.index,A[['cash','eq','gold']].to_numpy()):
        v0=v
        t=np.array([w[0]+(w[1] if sw and not on[p] else 0),0 if sw and not on[p] else w[1],w[2]])
        if h is None or p.month==1 or (sw and (h[1]>0)!=(t[1]>0)):
            if h is not None and p.month!=1:t=np.array([h[0]+h[1],0,h[2]])/v if t[1]==0 else np.array([h[0]-w[1]*v,w[1]*v,h[2]])/v
            old=np.zeros(3) if h is None else h;buy=np.maximum(t*v-old,0)[1:].sum();v-=C*buy;h=t*v
        h=h*(1+np.array([c,q,z]));v=h.sum();out.append(v/v0-1)
    return pd.Series(out,A.index)
ann=lambda s:(1+s).prod()**(12/len(s))-1
def dd(s):
    c=np.r_[1,(1+s).cumprod()];return (1-c/np.maximum.accumulate(c)).max()
def boot(d,B=20000):
    d=d.to_numpy();n=len(d);k=int(np.ceil(n/12));R=np.random.default_rng(5);s=R.integers(0,n,(B,k));i=((s[:,:,None]+np.arange(12))%n).reshape(B,-1)[:,:n]
    return ((d-d.mean())[i].mean(1)>=d.mean()).mean()
def rep(n,s,c,full=True):
    y=(1+s).groupby(s.index.year).prod()-1;y=y[y.index>2005];r36=(1+s).rolling(36).apply(np.prod,raw=True)-(1+c).rolling(36).apply(np.prod,raw=True);r12=((1+s).rolling(12).apply(np.prod,raw=True)-1).min();k=~s.index.isin(dev);h=len(s)//2;d=s-c
    v=[ann(s)-ann(c),ann(s[k])-ann(c[k]),ann(s[:h])-ann(c[:h]),ann(s[h:])-ann(c[h:]),(r36.dropna()>0).mean(),dd(s),ann(s)-ann(bill)]
    ok=[v[0]>=.02,v[1]>0,v[2]>0 and v[3]>0,v[4]>=.7,v[5]<=.15,v[6]>0];p=boot(d)
    print(f'{n:12s} {ann(s):.3f} | over cash {v[0]:+.3f} no-deval {v[1]:+.3f} halves {v[2]:+.3f} {v[3]:+.3f} win36 {v[4]:.2f} dd {v[5]:.3f} over bills {v[6]:+.3f} p {p:.4f} | worst yr {y.min():+.3f} ({y.idxmin()}) worst 12m {r12:+.3f}',ok,'PASS' if all(ok) and p<.0125 else 'PROMISING' if all(ok) else 'FAIL')
if __name__=='__main__':
    print('equity funds',len(eq),'by start',{y:int((r[eq].loc[P(f'{y}-06','M')].notna()).sum()) for y in(2006,2010,2015,2020,2026)},'missing',A.isna().sum().to_dict())
    z=r['AZG'].dropna();q=pd.concat([z,A.gold],axis=1).dropna();print('AZG vs our gold',len(q),'corr %.2f annual %.3f %.3f'%(q.corr().iloc[0,1],ann(q.iloc[:,0]),ann(q.iloc[:,1])))
    if 'check' in sys.argv:sys.exit()
    print('cash %.3f bills after tax %.3f'%(ann(A.cash),ann(bill)))
    for k in('eq','gold','idx'):rep(k,A[k],A.cash)
    W={'A 80/10/10':(.8,.1,.1),'B 60/20/20':(.6,.2,.2),'C thirds':(1/3,1/3,1/3)}
    for n,w in W.items():rep(n,port(w,A),A.cash)
    rep('D 60 trend',port(W['B 60/20/20'],A,True),A.cash);print('months out of equity %.2f'%(~on).mean())
    print('gold return set to zero:');Z=A.assign(gold=0.)
    for n,w in W.items():rep(n,port(w,Z),A.cash)
    print('index without dividends instead of funds:');Z=A.assign(eq=A.idx)
    for n,w in W.items():rep(n,port(w,Z),A.cash)
    rep('D 60 trend',port(W['B 60/20/20'],Z,True),A.cash)
    print('last five years, a year:',{k:round(ann(s[-60:]),3) for k,s in [('cash',A.cash),('eq',A['eq']),('gold',A.gold)]+[(n,port(w,A)) for n,w in W.items()]})
