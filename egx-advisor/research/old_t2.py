"""P4 addendum: the frozen main rule T2 on 2010-2016 prices. 'count' prints signals only."""
import os
from bt import *
from scipy.stats import t as TT
B0='2010-07-01';B1='2016-07-14'
sig=(C>h55)&(C>ma50)&elig&pd.DataFrame(np.repeat((breadth>.5).to_numpy()[:,None],m,1),C.index,C.columns)
q=(D>=B0)&(D<=B1);print('raw signals',int(sig.to_numpy()[q].sum()),'days with breadth known %.2f'%breadth[q].notna().mean())
if 'count' in sys.argv:sys.exit()
T=finish(run(sig,trend));T=T[(T.date>=B0)&(T.date<=B1)];T['xb']=T.net-(1.14**((T.x-T.e)/242)-1);aj=adj.ffill();jp=((aj/aj.shift()-1).abs()>1e-9).to_numpy()
span=np.array([jp[e+1:x+1,j].any() for e,x,j in zip(T.e,T.x,T.j)]);print('spanning a move above 21%:',span.sum())
if 'nospan' in sys.argv:T=T[~span]
g=pd.factorize(T.date.str[:7])[0];G=g.max()+1
print('trades',len(T),'winners %.3f mean net %.4f median %.4f'%((T.net>0).mean(),T.net.mean(),T.net.median()))
for k,l in(('xb','over 14%'),('ex','over the market')):
    v=T[k].to_numpy();mu=v.mean();s=np.bincount(g,v-mu);se=np.sqrt(G/(G-1)*(s**2).sum())/len(v);print(l,'mean %.4f lower bound %.4f p %.3f months %d'%(mu,mu-TT.ppf(.95,G-1)*se,1-TT.cdf(mu/se,G-1),G))
print(T.groupby('year')[['net','xb','ex']].mean().round(3).assign(n=T.groupby('year').size()).T.to_string())
