"""Opens the test years for the variant frozen by surge_design.py."""
from surge import *
ch=json.load(open(WORK+'/surge_choice.json'));a,x,f=ch['variant'].split('-');sz=ch['size'];src=sys.argv[1] if len(sys.argv)>1 else 'R26'
ye=2026;SG={a:s4(ye)[0] if a=='S4' else dict(S1=s1,S2=s2,S3=s3)[a]}
if src!='R26':
    t=runx(SG[a],x,f=='F',2023,ye);t=t[(t.date<='2026-07-31')]
    print(src,ch['variant'],{k:round(float(v),4) for k,v in stat(t).items()});sys.exit()
t=runx(SG[a],x,f=='F',T0,ye);print('CHOSEN',ch,'signals',t.date.min(),t.date.max());st=stat(t)
print({k:round(float(v),4) for k,v in st.items()});print('by year',t.groupby('year')[['net','xb','xm']].mean().round(3).to_dict(),t.groupby('year').size().to_dict())
Q=(Y>=T0);b0=np.nanmean(SU[Q]);print('surge base',round(b0,3),'signal',round(st['surge'],3),'lift all',round(st['surge']/b0,2),'lift same days',round(st['surge']/st['same_day'],2))
for lab,kw in (('main',{}),('stress',dict(k=SCO)),('idle cash 0',dict(cash_rate=0)),('no top5',None)):
    if kw is None:
        tk=port2(t,sz,T0,ye)[2];kw=dict(drop={(q[0],q[1]) for q in sorted(tk,key=lambda q:-q[2])[:5]})
    tt=t if lab!='stress' else t;s,e,tk=port2(tt,sz,T0,ye,**kw);print(lab,sz,{k:(round(float(v),3) if not isinstance(v,dict) else v) for k,v in s.items()})
    if lab=='main':E0=e;TK=tk
for L,n_ in((242,'1y'),(len(E0),'full')):
    d,rr=ddsim(E0,L);print('resampled',n_,'dd p50/75/95',np.quantile(d,[.5,.75,.95]).round(3),'P(dd>10%)',(d>.10).mean().round(3),'P(return<0)',(rr<0).mean().round(3),'P(return<22%/yr)',(rr<1.22**(L/242)-1).mean().round(3),'P(>=40%/yr)',(rr>=1.4**(L/242)-1).mean().round(3))
pr=np.sort([q[2] for q in TK])[::-1];print('trades',len(pr),'top 5 share of summed profit',(pr[:5].sum()/pr.sum()).round(2))
print('FRONTIER slot size -> return, drawdown, 1y dd median/95%')
def fr(t,lab,y0):
    for w_ in(.01,.025,.05,.075,.1,.125,.15,.2,.25):
        for sl in((8,) if w_<=.125 else (int(1/w_),)):
            s,e,_=port2(t,w_,y0,ye,slots=sl);d,_r=ddsim(e,242,1500);print(lab,f'{w_:.3f}x{sl}','cagr %.3f mdd %.3f 1y p50 %.3f p95 %.3f inv %.2f'%(s['cagr'],s['mdd'],*np.quantile(d,[.5,.95]),s['invested']))
fr(t,'chosen test',T0)
q=MW[np.flatnonzero(Y>=T0)[0]-1:];print('market equal weight 2023+ cagr',(q[-1]/q[0])**(242/len(q))-1,'mdd',(1-q/np.maximum.accumulate(q)).max())
