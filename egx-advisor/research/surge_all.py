"""After the verdict, for information only: all 24 variants on the test years. Cannot pass a variant."""
from surge import *
sg4,_,_=s4(2026);rows=[]
for a,sg in dict(S1=s1,S2=s2,S3=s3,S4=sg4).items():
    for x in('X1','X2','X3'):
        for f in(0,1):
            t=runx(sg,x,f,T0,2026)
            if len(t)<20:continue
            d=dict(v=f'{a}-{x}-{"F" if f else "N"}',**{k:v for k,v in stat(t).items() if k in('n','win','net','xb','xb_lb','xm','xm_lb','surge','same_day')})
            for w_ in(.05,.125):s=port2(t,w_,T0,2026)[0];d[f'cagr{w_}']=s['cagr'];d[f'mdd{w_}']=s['mdd']
            rows.append(d)
pd.set_option('display.width',250,'display.max_columns',30);print(pd.DataFrame(rows).round(3).to_string())
