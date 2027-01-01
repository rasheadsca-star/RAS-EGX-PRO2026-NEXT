"""P6: official profit growth plus price strength. EARN=<private parsed events csv>. 'count' prints signals only."""
import os
from surge_trade import *
from old_test import lb
E=pd.read_csv(os.environ['EARN'],parse_dates=['start','end','cstart','cend']);E['pub']=pd.to_datetime(E.published_cairo.str[:19])
E=E[E.days.sub(pd.Series([0]*len(E),E.index)).pipe(lambda d:d.between(85,96)|d.between(178,186)|d.between(268,278)|d.between(360,372))]
E=E[(E.start-E.cstart).dt.days.between(364,367)&(E.end-E.cend).dt.days.between(364,367)&E.lag.between(1,150)]
# one event per company and period: the first notice; on the same day consolidated wins
E['d']=E.published_cairo.str[:10];E=E.sort_values(['d','cons','pub'],ascending=[True,False,True]).drop_duplicates(['symbol','end']).sort_values('pub')
E=E[(E.np>0)&(E['cmp']>0)];E['g']=E.np/E['cmp']-1
p=E['pub'].to_numpy();g=E.g.to_numpy();d0=p.astype('datetime64[D]')
top=np.full(len(E),np.nan)
for a in range(len(E)):
    w=(d0<d0[a])&(d0>=d0[a]-np.timedelta64(120,'D'))          # only notices published on earlier days
    if w.sum()>=60:top[a]=g[a]>=np.quantile(g[w],.7)
E['top']=top;E=E[E.top.notna()]
jx={s:k for k,s in enumerate(S)}
E['j']=E.symbol.map(jx);E['i']=np.searchsorted(D,E.d.to_numpy(),side='right') # first session after the publication day
E=E[E.j.notna()&(E.i<n)];E['j']=E.j.astype(int)
CX=C.ffill(limit=10);r120=(CX/CX.shift(120)-1).where(E2);strong=(r120.gt(r120.median(axis=1),axis=0)&(C>ma50)&E2).to_numpy()
def mat(x):
    M_=np.zeros((n,m),bool);M_[x.i.to_numpy(),x.j.to_numpy()]=True;return M_
TOP,LOW=mat(E[E.top==1]),mat(E[E.top==0]);SIG=TOP&strong;CTL=LOW&strong
if __name__=='__main__':
    print('events',len(E),'top',int(E.top.sum()),'growth cut median',round(float(E[E.top==1].g.min()),2),'| signals',int((SIG&OK).sum()),'control',int((CTL&OK).sum()),'| top not strong',int((TOP&~strong&el&OK).sum()))
    print('signals by year',pd.Series((SIG&OK).sum(1)).groupby(Y).sum().loc[2022:].to_dict(),'companies',int((SIG&OK).any(0).sum()))
    if 'count' in sys.argv:sys.exit()
    T=go(SIG,2022,2026);K=go(CTL,2022,2026);U=go(TOP&el,2022,2026)
    for nme,t in(('E1',T),('control: strong, other growth',K),('top growth, any price',U)):
        print(f'{nme:30s} n {len(t)} open {t.attrs["open"]} hit {(t.why=="target").mean():.3f} stop {(t.why=="stop").mean():.3f} net {t.net.mean():+.4f} median {t.net.median():+.4f}')
        for k in('xb','xm'):print('    ',k,'%.4f lower %.4f p %.4f months %d'%lb(t[k].to_numpy(),t.date.str[:7]))
    z=T.sort_values('net',ascending=False).iloc[5:];print('without best five: bank %.4f market %.4f'%(z.xb.mean(),z.xm.mean()),'largest company share %.2f'%T.sym.value_counts(normalize=True).iloc[0])
    print(T.groupby('year')[['net','xb','xm']].mean().round(3).assign(n=T.groupby('year').size()).T.to_string())
    h=D[T.i]<'2024-07-01';print('halves bank %.4f %.4f market %.4f %.4f'%(T.xb[h].mean(),T.xb[~h].mean(),T.xm[h].mean(),T.xm[~h].mean()))
    av=adv.to_numpy();md=np.nanmedian(np.where(el,av,np.nan),axis=1);hf=lambda t:av[t.i,t.j]>md[t.i]
    T['hf'],K['hf']=hf(T),hf(K);mt=np.array([K.net[(abs(K.i-i)<=15)&(K.hf==h_)].mean() for i,h_ in zip(T.i,T.hf)]);k_=~np.isnan(mt)
    print('matched control: trades matched %d, E1 minus control %.4f lower %.4f p %.4f months %d'%((k_.sum(),)+lb((T.net-mt)[k_].to_numpy(),T.date.str[:7][k_])))
    if 'MMF' in os.environ:
        f=pd.read_csv(os.environ['MMF']);f=pd.Series(np.interp(pd.to_datetime(D).astype('int64'),pd.to_datetime(f.date).astype('int64'),f.nav.astype(str).str.replace(',','').astype(float)),range(n));print('over a real money fund %.4f lower %.4f p %.4f months %d'%lb((T.net-(f.to_numpy()[T.x]/f.to_numpy()[T.e]-1)).to_numpy(),T.date.str[:7]))
    for w_ in(.05,.125):
        s,e,tk=port2(T,w_,2022,2026);print('portfolio 8 x',w_,'%.3f a year, drawdown %.3f'%(s['cagr'],s['mdd']),s['years'])
