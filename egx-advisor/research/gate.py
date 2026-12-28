# Reliability of the go-live gate: resamples T2 trades in 6-month blocks and counts how often each confidence method passes. Needs T2.pkl in EGX_WORK.
from port import *
from scipy.stats import t as T
t=pd.read_pickle(WORK+'/T2.pkl');t=t[t.year>=2020].sort_values(['x','i']).reset_index(drop=True)
t['xd']=t.net-.30*(t.x-t.e).clip(lower=1)/242
mo=sorted(t.date.str[:7].unique());allm=pd.period_range(mo[0],mo[-1],freq='M').astype(str);mi={m:k for k,m in enumerate(allm)}
x=t.xd.to_numpy();m=t.date.str[:7].map(mi).to_numpy();xo=t.x.to_numpy()
def bounds(v,g):
    n=len(v);mu=v.mean();r=v-mu;iid=1.645*v.std(ddof=1)/n**.5
    s=np.bincount(g-g.min(),r);G=(np.bincount(g-g.min())>0).sum()
    if G<3:return mu,iid,9,9,9
    c=G/(G-1);h=T.ppf(.95,G-1);a=(s@s)
    nw=a+2*sum((1-k/3)*(s[k:]@s[:-k]) for k in(1,2) if len(s)>k)
    nw=max(nw,a)
    q=np.bincount((g-g.min())//3,r);Q=(np.bincount((g-g.min())//3)>0).sum()
    q3=T.ppf(.95,Q-1)*(Q/(Q-1)*(q@q))**.5/n if Q>1 else 9
    return mu,iid,h*(c*a)**.5/n,h*(c*nw)**.5/n,q3
def sim(mean,N,R=3000,seed=5,L=6):
    z=x-x.mean()+mean;rng=np.random.default_rng(seed);M=len(allm);by=[np.flatnonzero(m==k) for k in range(M)];o=[]
    mstart=np.array([t.i[b].min() if len(b) else -1 for b in by])
    for _ in range(R):
        v=[];g=[];cl=[];cnt=0;k0=0
        while cnt<N*1.6+60:
            s=rng.integers(0,M)
            for j in range(L):
                b=by[(s+j)%M];v.append(z[b]);g.append(np.full(len(b),k0));cl.append(k0*21+(xo[b]-t.i.to_numpy()[b]));cnt+=len(b);k0+=1
        v=np.concatenate(v);g=np.concatenate(g);od=np.argsort(np.concatenate(cl),kind='stable')[:N]
        mu,*w=bounds(v[od],g[od]);o.append([mu>q for q in w]+[mu+w[1]<0])
    return np.mean(o,0).round(3)
print('mean over 30%',x.mean().round(4),'columns: iid, month cluster t, month+lag2 t, 3-month cluster t, 95% upper bound<0')
for N in(100,200):
    print(N,'true edge 0  ',sim(0,N));print(N,'as history   ',sim(x.mean(),N));print(N,'true edge -5%',sim(-.05,N))
rk=pd.Series([adv.to_numpy()[i,j] for i,j in zip(t.i,t.j)],t.index);s_,e,tk=port(t,rk);v=e.to_numpy()
y=v[242:]/v[:-242]-1;print('portfolio 242-session return max',y.max().round(3),'share>=30%',(y>=.3).mean().round(3),'share>=20%',(y>=.2).mean().round(3))
print('portfolio closed trades',len(tk),'mean net',np.mean([k[3] for k in tk]).round(4))
