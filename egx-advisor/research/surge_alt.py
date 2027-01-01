"""Amendment A3: eight stop / target / time designs on entry S3. arg design|test"""
from surge_trade import *
src=sys.argv[1];rows=[];TT={}
for st in(.10,.15):
    for ru in(False,True):
        for cap in(60,240):
            k=f"stop{st*100:.0f} {'run' if ru else 'sell40'} {cap}";kw=dict(stop=st,run_=ru,cap=cap)
            if src=='design':t=go(s3,2017,2022,**kw);t=t[t.x<np.flatnonzero(Y==2023)[0]];y=(2017,2022)
            else:
                t=go(s3,2023,2026,**kw);y=(2023,2026)
                if src!='test':t=t[t.date<='2026-07-31']
            d=dict(v=k,n=len(t),target=(t.why=='target').mean(),stop=(t.why=='stop').mean(),win=(t.net>0).mean(),net=t.net.mean(),stopnet=t.net[t.why=='stop'].mean(),hold=(t.x-t.e).mean(),bank=t.xb.mean(),bank_lb=bb(t,'xb')[0],p=bb(t,'xb')[1],mkt=t.xm.mean(),mkt_lb=bb(t,'xm')[0],stress=t.sxb.mean())
            if src in('design','test'):
                for w_ in(.05,.10):
                    s,e,_=port2(t,w_,*y);d[f'cagr{w_}']=s['cagr'];d[f'mdd{w_}']=s['mdd']
            rows.append(d)
pd.set_option('display.width',260,'display.max_columns',30);R=pd.DataFrame(rows);print(src);print(R.round(3).to_string())
if src=='design':b=R.loc[R.bank_lb.idxmax()];print('PICK',b.v,'p',b.p,'x32',min(1,32*b.p))
