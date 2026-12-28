from port import *
path=[('2017-01-01',.1475),('2017-05-22',.1675),('2017-07-07',.1875),('2018-02-15',.1775),('2018-03-29',.1675),('2019-02-14',.1575),('2019-08-22',.1425),('2019-09-26',.1325),('2019-11-14',.1225),('2020-03-16',.0925),('2020-09-24',.0875),('2020-11-12',.0825),('2022-03-21',.0925),('2022-05-19',.1125),('2022-10-27',.1325),('2022-12-22',.1625),('2023-03-30',.1825),('2023-08-03',.1925),('2024-02-01',.2125),('2024-03-06',.2725),('2025-04-17',.25),('2025-05-22',.24),('2025-08-28',.22),('2025-10-02',.21),('2025-12-25',.20),('2026-02-12',.19),('2026-10-29',.20)]
rate=pd.Series(0.,index=D)
for d,v in path:rate[rate.index>=d]=v
import port as P
def port_cash(t,rk,mult,**kw):
    s,e,tk=P.port(t,rk,**kw)
    # reconstruct cash weight per day from positions, then add interest on idle cash
    px=C.ffill().to_numpy();i0=np.flatnonzero(D==e.index[0])[0];inv=np.zeros(len(e))
    for i,x,j,net,w in tk:
        en=[z for z in t[(t.i==i)&(t.j==j)].e][0];inv[en-i0:x-i0]+=w*px[en:x,j]/px[en,j]
    inv=np.clip(inv,0,1);ret_=e.pct_change().fillna(e.iloc[0]-1).to_numpy()+np.r_[0,(1-inv[:-1])]*rate[e.index].to_numpy()*mult/242
    q=(1+ret_).cumprod();cq=(1+rate[e.index].to_numpy()*mult/242).cumprod()
    g=lambda z:z[-1]**(242/len(z))-1
    y=pd.Series(ret_-rate[e.index].to_numpy()*mult/242,index=[d[:4] for d in e.index]).groupby(level=0).sum()
    mon=pd.Series(ret_-rate[e.index].to_numpy()*mult/242,index=[d[:7] for d in e.index]).groupby(level=0).sum().to_numpy()
    rng=np.random.default_rng(3);N=len(mon);st=rng.integers(0,N,(10000,-(-N//3)));ix=((st[...,None]+np.arange(3))%N).reshape(10000,-1)[:,:N]
    return dict(mult=mult,avg_invested=round(inv.mean(),3),total_cagr=round(g(q),3),cash_cagr=round(g(cq),3),mdd=round((1-q/np.maximum.accumulate(q)).max(),3),excess_m=round(mon.mean(),4),lb05=round(np.quantile(mon[ix].mean(1),.05),4),P_neg=round((mon[ix].mean(1)<0).mean(),3),yrs=y.round(3).to_dict())
if __name__=='__main__':
    lad=adv.to_numpy()
    for nme in('T1','T2'):
        t=pd.read_pickle(WORK+'/'+nme+'.pkl');rk=pd.Series([lad[i,j] for i,j in zip(t.i,t.j)],t.index)
        for mu in(1,.75):print(nme,port_cash(t,rk,mu))
    # trade level: excess over cash for same holding days
    t=pd.read_pickle(WORK+'/T1.pkl');t=t[t.year>=2020].copy();cr=np.cumsum(rate.to_numpy()/242);t['xc']=t.net-(cr[t.x]-cr[t.e]);print('T1 trade net minus cash',t.xc.mean(),'lb',boot(t,'xc',.0125), 'P75/P90/median hold gains', t.net.quantile([.1,.25,.5,.75,.9]).round(3).to_dict())
    print('avg win',t.net[t.net>0].mean(),'avg loss',t.net[t.net<=0].mean())
    # truly unseen window: signals after 2026-11-05, marked to last close
    s=(C>h55)&(C>ma50)&elig;px=C.ffill().to_numpy();out=[];held={}
    for i in range(int(np.searchsorted(D,'2026-11-05',side='right')),n):
        for j in np.flatnonzero(s.to_numpy()[i]):
            if held.get(j,-1)>i:continue
            e=entry(i,j)
            if e is None:continue
            z=sim(i,j,trend);x,g=(z[1],z[2]) if z else (n-1,px[-1,j]/c[e,j]-1);held[j]=x if z else 10**6;out.append((D[i],S[j],bool(z),cost(g),cost(EW[x]/EW[e]-1)))
    f=pd.DataFrame(out,columns='sig sym closed net bench'.split());print('unseen window',len(f),'closed',f.closed.sum(),'mean',f.net.mean(),'bench',f.bench.mean(),'win',(f.net>0).mean())
    print('EW since 11-05',EW[-1]/EW[np.searchsorted(D,'2026-11-05')]-1)
    print('current T1 signals 12-28',list(S[np.flatnonzero(s.to_numpy()[-1])]))
