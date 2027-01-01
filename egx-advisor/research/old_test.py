"""P4: the frozen S3-X3-N on 2010-2016 prices. EGX_DB=old_yahoo.sqlite or old_investing.sqlite. 'count' prints signals only."""
import os
from surge_trade import *
from scipy.stats import t as TT
B0='2010-07-01';B1='2016-07-14';RATE=float(os.environ.get('RATE','.14'))

def lb(v,g):
    g=pd.factorize(g)[0];mu=v.mean();s=np.bincount(g,v-mu);G=len(s);se=np.sqrt(G/(G-1)*(s**2).sum())/len(v);return mu,mu-TT.ppf(.95,G-1)*se,1-TT.cdf(mu/se,G-1),G
if __name__=='__main__':
    q=(D>=B0)&(D<=B1);print('eligible per day by year',pd.Series(el[q].sum(1)).groupby(Y[q]).median().to_dict(),'raw signals',int((np.asarray(s3)&OK)[q].sum()))
    if 'count' in sys.argv:sys.exit()
    T=go(s3,2010,2016);T.attrs['open']=T.attrs.get('open');T=T[(T.date>=B0)&(T.date<=B1)];h=(1+RATE)**((T.x-T.e)/242)-1;T['xb']=T.net-h;mo=T.date.str[:7]
    aj=adj.ffill();jp=((aj/aj.shift()-1).abs()>1e-9).to_numpy()
    span=np.array([jp[e+1:x+1,j].any() for e,x,j in zip(T.e,T.x,T.j)]);print('trades spanning a move above 21%:',span.sum())
    if 'nospan' in sys.argv:T=T[~span];mo=mo[~span]
    p=T.why.value_counts(normalize=True).round(3).to_dict();print('trades',len(T),'open',T.attrs.get('open'),p,'mean net %.4f median %.4f stop loss %.3f worst %.3f'%(T.net.mean(),T.net.median(),T[T.why=='stop'].net.mean(),T.net.min()))
    for k,l in(('xb','over the bank'),('xm','over the market')):print(l,'mean %.4f lower bound %.4f p %.3f months %d'%lb(T[k].to_numpy(),mo))
    print('by year',T.groupby('year')[['net','xb','xm']].mean().round(3).assign(n=T.groupby('year').size()).T.to_string())
    R=go(np.asarray(E2)&q[:,None],2010,2016,overlap=True);print('any eligible stock-day: target %.3f mean net %.4f n %d'%((R.why=='target').mean(),R.net.mean(),len(R)))
    for w_ in(.05,.125):
        s,e,tk=port2(T,w_,2010,2016,cash_rate=RATE);print('portfolio 8 x',w_,'%.3f a year, drawdown %.3f'%(s['cagr'],s['mdd']),s['years'])
