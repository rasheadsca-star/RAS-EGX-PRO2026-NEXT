from model import *
t=pd.read_pickle(WORK+'/T1.pkl');a=t[t.year>=2020].copy()
print('exit reasons',a.why.value_counts().to_dict(),'| pre-2020 years',t[t.year<2020].groupby('year').net.agg(['mean','count']).round(3).to_dict())
# largest one-day moves inside each trade
R=ret
a['mx']=[np.nanmax(R[e+1:x+1,j]) for e,x,j in zip(a.e,a.x,a.j)];a['mn']=[np.nanmin(R[e+1:x+1,j]) for e,x,j in zip(a.e,a.x,a.j)]
print(a.nlargest(12,'net')[['date','sym','x','net','mx','why']].assign(x=lambda q:D[q.x]).to_string())
print('trades with a day >21%:',(a.mx>.21).sum(),' < -21%:',(a.mn<-.21).sum())
b=a[(a.mx<=.21)];print('drop those with >21% up day only (harsh):',b.net.mean(),'excess',b.ex.mean(),'lb',boot(b,'net',.0125),boot(b,'ex',.0125))
adjn=adj.to_numpy()
a['adjch']=[not np.isclose(np.nanmin(adjn[e:x+1,j]),np.nanmax(adjn[e:x+1,j])) for e,x,j in zip(a.e,a.x,a.j)]
print('trades crossing any adjustment',a.adjch.sum(),a[a.adjch].net.mean(),'| not crossing',a[~a.adjch].net.mean(),a[~a.adjch].ex.mean(),'lb ex',boot(a[~a.adjch],'ex',.0125))
for q in (.01,.02,.05):
    w=a.assign(net=a.net.clip(upper=a.net.quantile(1-q)));w['ex']=w.net-cost(w.bench);print('winsorise top',q,w.net.mean().round(4),w.ex.mean().round(4),'lb',round(boot(w,'net',.0125),4),round(boot(w,'ex',.0125),4))
print('strict alpha .001: net',boot(a,'net',.001),'ex',boot(a,'ex',.001),' alpha .05/25',boot(a,'ex',.002))
bys=a.groupby('sym').net.sum().sort_values(ascending=False);print('share of total from top10 symbols',bys.head(10).sum()/a.net.sum(),'symbols',len(bys),'positive',(bys>0).mean())
print('excess by year',a.groupby('year').ex.mean().round(3).to_dict())
mon=a.groupby(a.date.str[:7]).net.agg(['sum','count']);print('top5 months share',mon['sum'].nlargest(5).sum()/a.net.sum())
# placebo: random eligible names on the same dates, same exit rule
rng=np.random.default_rng(1);E=elig.to_numpy();pl=[]
for rep in range(5):
    for i in a.i:
        js=np.flatnonzero(E[i]);j=rng.choice(js);z=sim(i,j,trend)
        if z:pl.append(cost(z[2]))
print('placebo same dates, random name, same exit: net',np.mean(pl))
sigs=int(((C>h55)&(C>ma50)&elig)[np.array(Y)>=2020].sum().sum());print('raw signals',sigs)
for en in (20,40,55,80,120):
    hh=H.shift().rolling(en,min_periods=int(en*.75)).max()
    for exn in (10,20,40):
        LL=L.shift().rolling(exn,min_periods=int(exn*.7)).min().to_numpy()
        u=finish(run((C>hh)&(C>ma50)&elig,lambda k,j,g,h:'channel' if c[k,j]<LL[k,j] else('time' if h>=60 else None)));u=u[u.year>=2020]
        print('sens',en,exn,len(u),'net',u.net.mean().round(4),'ex',u.ex.mean().round(4),'posyrs',(u.groupby('year').net.mean()>0).sum())
