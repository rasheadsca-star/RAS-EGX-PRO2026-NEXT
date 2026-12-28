from bt import *
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
PAIRS=[(.05,.05),(.08,.05),(.10,.05),(.10,.07),(.15,.07)];MAX=20
def features():
    v20=r.rolling(20,min_periods=15).std()
    up=r.clip(lower=0).rolling(14,min_periods=10).mean();dn=(-r.clip(upper=0)).rolling(14,min_periods=10).mean()
    mk=pd.Series(EW,index=C.index);mk20=mk/mk.shift(20)-1
    F=dict(r5=CF/CF.shift(5)-1,r20=CF/CF.shift(20)-1,r60=CF/CF.shift(60)-1,gap20=C/h20-1,
      vr=np.log((vol.rolling(5,min_periods=3).mean()/vol.rolling(60,min_periods=40).mean()).clip(.05,20)),vol20=v20,
      rsi=up/(up+dn),ladv=np.log(adv),
      br=pd.DataFrame(np.repeat(breadth.to_numpy()[:,None],m,1),C.index,C.columns),mk20=pd.DataFrame(np.repeat(mk20.to_numpy()[:,None],m,1),C.index,C.columns))
    A=np.stack([x.to_numpy(float) for x in F.values()],-1);A[~np.isfinite(A)]=np.nan
    return list(F),A
def panel():
    """Outcome of every eligible (i,j) for each target/stop pair, with the same fills as sim()."""
    names,A=features();E=elig.to_numpy()&~np.isnan(A).any(-1);I,J=np.nonzero(E);rows=[]
    for i,j in zip(I,J):
        for q,(t,s) in enumerate(PAIRS):
            z=sim(i,j,ts(t,s,MAX))
            if z:rows.append((i,j,q,z[0],z[1],z[2],{'target':1,'stop':2}.get(z[3],0)))
    p=pd.DataFrame(rows,columns='i j q e x gross o'.split());return names,A,p
def walk(names,A,p,years):
    out=[];mods={}
    p=p.copy();p['net']=cost(p.gross);p['year']=Y[p.i];first={y:int(np.flatnonzero(Y==y)[0]) for y in years}
    for y in years:
        t0=first[y];cal0=int(np.flatnonzero(Y==y-1)[0])
        for q in range(len(PAIRS)):
            a=p[(p.q==q)&(p.x<t0)];fit=a[a.x<cal0];cal=a[a.i>=cal0];te=p[(p.q==q)&(p.year==y)]
            X=A[fit.i,fit.j];mu,sd=X.mean(0),X.std(0);Z=lambda d:np.clip((A[d.i,d.j]-mu)/sd,-4,4)
            pr={};pc=[]
            for o in (1,2):
                g=LogisticRegression(C=.1,max_iter=500).fit(Z(fit),fit.o==o)
                iso=IsotonicRegression(out_of_bounds='clip').fit(g.predict_proba(Z(cal))[:,1],cal.o==o)
                pr[o]=iso.predict(g.predict_proba(Z(te))[:,1])
            av=a.groupby('o').net.mean();rest=np.clip(1-pr[1]-pr[2],0,1)
            ev=(pr[1]*av[1]+pr[2]*av[2]+rest*av.get(0,0))/(pr[1]+pr[2]+rest)
            out.append(te.assign(pt=pr[1],ps=pr[2],ev=ev))
    return pd.concat(out)
