"""P2 surge study (PROTOCOL_P2.md). Usage: surge.py design | test. EGX_DB and EGX_WORK as for bt.py."""
from bt import *
from sklearn.linear_model import LogisticRegression
from numpy.lib.stride_tricks import sliding_window_view as swv
CO=.0075;SCO=.0125;HUR=.22;SURGE=.30;HZ=40;MINV=2e6;T0=2023
cst=lambda g,k=CO:(1+g)*(1-k)/(1+k)-1  # one buy and one sell, k a side
E2=(vol>0)&C.notna()&(adv>=MINV)&(C.notna().rolling(70,min_periods=60).sum()>=60)&~(r.abs().rolling(20,min_periods=1).max()>.21)
if os.environ.get('EGX_ONLY'):E2=E2.mul(np.isin(S,open(os.environ['EGX_ONLY']).read().split()),axis=1).astype(bool)
br=((C>ma50)&E2).sum(axis=1)/E2.sum(axis=1).where(lambda x:x>=15);BR=(br>.5).to_numpy()
ew2=r.clip(-.21,.21).where(E2.shift().fillna(False).astype(bool)).mean(axis=1).fillna(0);MW=(1+ew2).cumprod().to_numpy()
el=E2.to_numpy()
vr=val/val.where(vol>0).shift().rolling(20,min_periods=15).median()
hh=H.shift().rolling(20,min_periods=15).max();rng20=hh/l20-1
h120=H.shift().rolling(120,min_periods=90).max();r120=CF/CF.shift(120)-1
rk=r120.where(E2).rank(axis=1,pct=True)
s1=(C>h55)&(vr>=3)&(r>=.03)&E2;s2=s1&(rng20<=.15);s3=(rk>=.9)&(C>=.95*h120)&(C>ma50)&E2
def entries():
    ok=np.zeros((n,m),bool);ok[:-1]=el[:-1]&tr[1:]&(c[1:]<=1.05*c[:-1])&~(ret[1:]>=.095);return ok
OK=entries()
# surge label: best close of sessions e+1..e+40 against the entry close e=i+1; NaN when the window is not complete
cc=np.where(np.isnan(c),-np.inf,c);mx=np.full((n,m),np.nan)
w=swv(cc,HZ,axis=0).max(-1);mx[:n-HZ-1]=w[2:n-HZ+1]/c[1:n-HZ]-1
SU=np.where(np.isfinite(mx)&OK,mx>=SURGE,np.nan)
def feats():
    F=[CF/CF.shift(5)-1,CF/CF.shift(20)-1,CF/CF.shift(60)-1,r120,C/h120-1,rng20,r.rolling(20,min_periods=15).std(),np.log(vr.clip(.05,50)),np.log(adv),pd.DataFrame(np.repeat(br.to_numpy()[:,None],m,1),C.index,C.columns)]
    A=np.stack([np.asarray(x,float) for x in F],-1);A[~np.isfinite(A)]=np.nan;return A
FN='r5 r20 r60 r120 to_high120 range20 vol20 value_ratio log_value breadth'.split()
def s4(y1):
    A=feats();good=el&~np.isnan(A).any(-1);P=np.full((n,m),np.nan);sig=np.zeros((n,m),bool);co={}
    for y in range(2019,y1+1):
        t0=np.flatnonzero(Y==y)[0];I,J=np.nonzero(good[:t0-HZ-1]&~np.isnan(SU[:t0-HZ-1]))
        X=A[I,J];mu,sd=X.mean(0),X.std(0);Z=lambda a:np.clip((a-mu)/sd,-4,4)
        g=LogisticRegression(C=.1,max_iter=500).fit(Z(X),SU[I,J]);th=np.quantile(g.predict_proba(Z(X))[:,1],.95)
        a,b=np.nonzero(good&(Y==y)[:,None]);p=g.predict_proba(Z(A[a,b]))[:,1];P[a,b]=p;sig[a,b]=p>=th;co[y]=dict(zip(FN,g.coef_[0].round(2)))
    return pd.DataFrame(sig,C.index,C.columns),P,co
def ex_rule(x):
    def f(k,j,p,e,pk):
        h=k-e
        if x=='X2':return p<L20[k,j] or h>=60
        b=c[e,j]
        if p<=.9*b or h>=60:return True
        return p<=.85*pk if x=='X1' else p>=1.4*b
    return f
def simx(i,j,rule):
    e=i+1;pk=c[e,j];stale=0;lastp=pk
    for k in range(e+1,n):
        p=c[k,j]
        if np.isnan(p):
            stale+=1
            if stale<30:continue
            return e,min(k+60,n-1),lastp*(1-WRITE)/c[e,j]-1,True
        stale=0;lastp=p;pk=max(pk,p)
        if rule(k,j,p,e,pk):
            for q in range(k+1,min(k+16,n)):
                if tr[q,j] and not ret[q,j]<=-.095:return e,q,c[q,j]/c[e,j]-1,False
            if k+16>=n:return None
            z=c[:k+16,j];return e,min(k+60,n-1),z[~np.isnan(z)][-1]*(1-WRITE)/c[e,j]-1,True
    return None
def runx(sig,x,filt,y0,y1):
    out=[];busy=np.full(m,-1);sg=np.asarray(sig)&OK;rule=ex_rule(x)
    for i in np.flatnonzero((Y>=y0)&(Y<=y1)):
        if filt and not BR[i]:continue
        for j in np.flatnonzero(sg[i]):
            if i<busy[j]:continue
            z=simx(i,j,rule)
            if z:busy[j]=z[1];out.append((i,j,*z))
    t=pd.DataFrame(out,columns='i j e x gross stuck'.split());t['year']=Y[t.i];t['date']=D[t.i];t['sym']=S[t.j]
    t['net']=cst(t.gross);t['stress']=cst(t.gross,SCO);h=1.22**((t.x-t.e)/242)-1;t['xb']=t.net-h;t['sxb']=t.stress-h
    t['xm']=t.net-cst(MW[t.x]/MW[t.e]-1);t['su']=SU[t.i,t.j];return t
def bb(t,col,qs=.05,B=5000,seed=20261229):
    g=t.groupby(t.date.str[:7])[col].agg(['sum','count']).to_numpy();N=len(g);r_=np.random.default_rng(seed);st=r_.integers(0,N,(B,-(-N//3)))
    ix=((st[...,None]+np.arange(3))%N).reshape(B,-1)[:,:N];q=g[ix].sum(1);q=q[:,0]/np.maximum(q[:,1],1);return float(np.quantile(q,qs)),float((q<=0).mean())
AD=adv.to_numpy();PX=C.ffill().to_numpy()
def port2(t,wt,y0,y1,slots=8,cash_rate=HUR,drop=(),k=CO,secmax=2):
    """Most liquid signal first. Positions are marked at the last close; stuck money stays locked until x."""
    by={}
    for z in t[(t.year>=y0)&(t.year<=y1)].itertuples():
        if (z.i,z.j) not in drop:by.setdefault(z.e,[]).append(z)
    i0,i1=np.flatnonzero(Y==y0)[0],np.flatnonzero(Y<=y1)[-1];cash=1.;pos={};eq=[];tk=[];dr=1+cash_rate;inv=0
    for i in range(i0,i1+1):
        cash*=dr**(1/242)
        for j in [j for j in pos if pos[j][2].x==i]:
            u,b,z,am=pos.pop(j);cash+=u*b*(1+z.gross)*(1-k);tk.append((z.i,z.j,am*z.net,z.net))
        V=cash+sum(u*PX[i,j] for j,(u,b,z,a) in pos.items())
        for z in sorted(by.get(i,[]),key=lambda z:-AD[z.i,z.j]):
            if len(pos)>=slots:break
            s=sec.get(z.sym);s=s if isinstance(s,str) else None
            if s and sum(sec.get(q[2].sym)==s for q in pos.values())>=secmax:continue
            am=min(wt*V,cash/(1+k))
            if am<.5*wt*V:continue
            pos[z.j]=(am/c[i,z.j],c[i,z.j],z,am/V);cash-=am*(1+k)
        q=cash+sum(u*PX[i,j] for j,(u,b,z,a) in pos.items());eq.append(q);inv+=1-cash/q
    e=pd.Series(eq,index=D[i0:i1+1]);ye=e.groupby(e.index.str[:4]).last()
    return dict(cagr=e.iloc[-1]**(242/len(e))-1,mdd=(1-e/e.cummax().clip(lower=1)).max(),n=len(tk),invested=inv/len(e),years=(ye/ye.shift().fillna(1)-1).round(3).to_dict()),e,tk
def ddsim(e,L,B=3000,seed=7):
    q=e.pct_change().fillna(e.iloc[0]-1).to_numpy();N=len(q);r_=np.random.default_rng(seed);st=r_.integers(0,N,(B,-(-L//63)));ix=((st[...,None]+np.arange(63))%N).reshape(B,-1)[:,:L]
    p=np.cumprod(1+q[ix],1);pk=np.maximum(np.maximum.accumulate(p,1),1);return (1-p/pk).max(1),p[:,-1]-1
def stat(t):
    a=t[~t.su.isna()];sd=a.i.value_counts();same=np.array([np.nanmean(SU[i]) for i in sd.index])@sd.to_numpy()/sd.sum() if len(a) else np.nan
    return dict(n=len(t),win=(t.net>0).mean(),net=t.net.mean(),med=t.net.median(),xb=t.xb.mean(),xb_lb=bb(t,'xb')[0],xb_p=bb(t,'xb')[1],xm=t.xm.mean(),xm_lb=bb(t,'xm')[0],sxb=t.sxb.mean(),surge=a.su.mean(),same_day=same,ge40=(t.net>=.4).mean(),hold=(t.x-t.e).mean(),stuck=int(t.stuck.sum()))
