"""Fast route: an unseen pre-2017 test plus a short paper run. Pass rates by size of the historical sample."""
from surge_gate import *
# time to n closed trades, starting on each month of 2023-2025, actual signal rate
x=np.sort(T.x.to_numpy());st=[np.flatnonzero(D>=a)[0] for a in months if '2023-01'<=a<='2025-12']
for n_ in(30,50,100,200):
    q=[]
    for i in st:
        z=np.sort(T[T.i>=i].x.to_numpy())
        if len(z)>=n_:q.append((z[n_-1]-i)/242*12)
    print('closed',n_,'months p50 %.1f range %.1f-%.1f n %d'%(np.median(q),min(q),max(q),len(q)) if q else 'n/a')
def hist(B,n_,sb,sm,seed):
    r_=np.random.default_rng(seed);o=[]
    for _ in range(B):
        ix=(r_.integers(0,M,(40,1))+np.arange(3)).ravel()%M;a=[tr_[k] for k in ix];g=np.repeat(np.arange(120),[len(z) for z in a]);v=(np.concatenate(a)-[sb,sm])
        q=v[:n_];gg=g[:n_];p=[1-TT.cdf(mu/se,G-1) for mu,se,G in(cl(q[:,0],gg),cl(q[:,1],gg))];w=v[n_:n_+30]
        o.append((p[0]<.05 and p[1]<.05,p[0]<.05 and q[:,1].mean()>0,w[:,0].mean()>0,w[:,0].mean()>0 and w[:,1].mean()>0))
    return np.array(o,float)
for n_ in(150,200,250,300):
    for lab,sb,sm in(('history',0,0),('half edge',T.xb.mean()/2,T.xm.mean()/2),('no edge',T.xb.mean(),T.xm.mean())):
        o=hist(2500,n_,sb,sm,5);print(n_,lab,'both proven %.3f | bank proven, market positive %.3f | then 30 paper above bank %.3f'%(o[:,0].mean(),o[:,1].mean(),(o[:,1]*o[:,2]).mean()))
# paper route when only half the measured edge is real
A=paths(3000,T.xb.mean()/2,T.xm.mean()/2,21)
for looks,al in(((100,200),.023),((100,200,300),.0179)):
    ks=[LK.index(q) for q in looks];P=A[:,ks];print('paper half edge',looks,((P[:,:,1]<al)&(P[:,:,2]>0)&(P[:,:,6]<.15)).any(1).mean().round(3))
