"""Design years only: precursors of surges, the 24 variants, the choice. Nothing from the test years is printed or used."""
from surge import *
Q=(Y>=2017)&(Y<T0);Q[np.flatnonzero(Y==T0)[0]-HZ-1:]=False
base=np.nanmean(SU[Q]);print('design base rate of a surge',round(base,4),'stock-days',int((~np.isnan(SU[Q])).sum()),'surge days',int(np.nansum(SU[Q])))
B_={'breakout55':C>h55,'value>=3x':vr>=3,'value>=5x':vr>=5,'range20<=15%':rng20<=.15,'range20>40%':rng20>.4,'day>=3%':r>=.03,'day>=9.5%':r>=.095,'r120 top10%':rk>=.9,'r120 bottom10%':rk<=.1,'near120high':C>=.95*h120,'above MA50':C>ma50,'value 2-5m':adv<5e6,'breadth>50%':pd.DataFrame(np.repeat(BR[:,None],m,1),C.index,C.columns),'S1':s1,'S2':s2,'S3':s3}
sg4,PR,co=s4(2022);B_['S4 (2019+)']=sg4
for k,v in B_.items():
    x=SU[Q][np.asarray(v)[Q]];x=x[~np.isnan(x)];q=Q&(Y>=2019) if k.startswith('S4') else Q;b0=np.nanmean(SU[q])
    print(f'{k:16s} days {len(x):6d}  P(surge|sign) {x.mean():.3f}  lift {x.mean()/b0:.2f}  no surge after sign {1-x.mean():.1%}  share of surges caught {x.sum()/np.nansum(SU[q]):.1%}')
print('S4 weights 2022',co[2022]);rows=[]
for a,sg in dict(S1=s1,S2=s2,S3=s3,S4=sg4).items():
    for x in('X1','X2','X3'):
        for f in(0,1):
            t=runx(sg,x,f,2017,2022);t=t[t.x<np.flatnonzero(Y==T0)[0]]
            if len(t)>=20:rows.append(dict(v=f'{a}-{x}-{"F" if f else "N"}',**stat(t)))
R=pd.DataFrame(rows).set_index('v').sort_values('xb_lb',ascending=False);pd.set_option('display.width',250,'display.max_columns',30);print(R.round(3).to_string())
best=R[R.n>=60].index[0];a,x,f=best.split('-');t=runx(dict(S1=s1,S2=s2,S3=s3,S4=sg4)[a],x,f=='F',2017,2022)
y0=2019 if a=='S4' else 2017;sz=None
for w_ in(.025,.05,.075,.1,.125):
    s=port2(t,w_,y0,2022)[0];print('size',w_,{k:(round(v,3) if isinstance(v,float) else v) for k,v in s.items()})
    if s['mdd']<=.10:sz=w_
ch=dict(variant=best,size=sz,p=R.xb_p[best],p24=min(1,24*R.xb_p[best]));json.dump(ch,open(WORK+'/surge_choice.json','w'));print('CHOSEN',ch)
