"""For information only: return against drawdown for the frozen variant, with the pick order randomised when slots are full."""
from surge import *
ch=json.load(open(WORK+'/surge_choice.json'));a,x,f=ch['variant'].split('-');assert a=='S3'
t=runx(s3,x,f=='F',2017,2026);rng=np.random.default_rng(1);A0=AD.copy()
import surge
for lab,y0,y1 in(('design',2017,2022),('test',2023,2026),('all',2017,2026)):
    for w_,sl in((.025,8),(.05,8),(.075,8),(.1,8),(.125,8),(.15,6),(.2,5),(.25,4)):
        o=[]
        for q in range(25):
            surge.AD=rng.random(A0.shape);s,e,_=port2(t,w_,y0,y1,slots=sl);o.append((s['cagr'],s['mdd'],min(s['years'].values())))
        o=np.array(o);print(f'{lab:6s} {w_:.3f}x{sl} cagr p10/50/90',np.quantile(o[:,0],[.1,.5,.9]).round(3),'mdd p10/50/90',np.quantile(o[:,1],[.1,.5,.9]).round(3),'worst year p50',np.median(o[:,2]).round(3),'share meeting 40%/10%',((o[:,0]>=.4)&(o[:,1]<=.1)).mean())
