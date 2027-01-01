"""Go-live gate candidates for the frozen surge rule S3-X3-N: time needed, chance to pass if 2017-2026 repeats, chance to pass with no edge."""
from surge_trade import *
from scipy.stats import t as TT
T=go(s3,2017,2026);T['mo']=T.date.str[:7];months=sorted({d[:7] for d in D if d>='2017'});M=len(months);mi={a:k for k,a in enumerate(months)}
_,eq,_=port2(T,.05,2017,2026);lr=np.log(eq).diff().fillna(np.log(eq.iloc[0]));pm=lr.groupby(lr.index.str[:7]).apply(np.array).reindex(months)
tr_=[T[T.mo==a][['xb','xm']].to_numpy() for a in months]
print('trades',len(T),'per year',T.groupby('year').size().to_dict(),'sd xb %.3f xm %.3f'%(T.xb.std(),T.xm.std()),'mean xb %.4f xm %.4f'%(T.xb.mean(),T.xm.mean()),'hold',(T.x-T.e).mean())
def cl(v,g):  # mean and clustered one-sided t statistic
    mu=v.mean();s=np.bincount(g,v-mu);s=s[np.bincount(g,minlength=len(s))>0];G=len(s)
    return mu,(np.sqrt(G/(G-1)*(s**2).sum())/len(v)),G
LK=(50,75,100,125,150,200,300)
def paths(B,shift_b=0,shift_m=0,seed=11,H=84):
    r_=np.random.default_rng(seed);res=[]
    for _ in range(B):
        ix=(r_.integers(0,M,(H//3,1))+np.arange(3)).ravel()%M
        a=[tr_[k] for k in ix];g=np.repeat(np.arange(H),[len(x) for x in a]);v=np.concatenate(a)-[shift_b,shift_m]
        e=np.exp(np.cumsum(np.concatenate([pm.iloc[k] for k in ix])));me=np.cumsum([len(pm.iloc[k]) for k in ix]);dd=np.maximum.accumulate(1-e/np.maximum(np.maximum.accumulate(e),1))
        row=[]
        for n_ in LK:
            if len(v)<n_:row.append([np.nan]*7);continue
            q=v[:n_];gg=g[:n_];z=[]
            for c_ in(0,1):
                mu,se,G=cl(q[:,c_],gg);z+=[mu,1-TT.cdf(mu/se,G-1)]
            k=min(gg[-1]+3,H-1);row.append(z+[(k+1)/12,e[me[k]-1]**(12/(k+1))-1,dd[me[k]-1]])
        res.append(row)
    return np.array(res,float)
if __name__=='__main__':
    B=4000;A=paths(B);N0=paths(B,T.xb.mean(),0,12);N1=paths(B,T.xb.mean(),T.xm.mean(),13)
    for k,n_ in enumerate(LK):
        f=lambda P,al=.05:np.nanmean(P[:,k,1]<al)
        a=A[:,k];bp=a[:,1]<.05
        print(n_,'years %.1f [%.1f-%.1f]'%tuple(np.nanquantile(a[:,4],[.5,.1,.9])),'| pass bank %.3f no-edge %.3f | bank + market mean>0 %.3f null %.3f | both sig %.3f | mean xb>0 %.2f'%(bp.mean(),f(N0),(bp&(a[:,2]>0)).mean(),((N1[:,k,1]<.05)&(N1[:,k,2]>0)).mean(),(bp&(a[:,3]<.05)).mean(),(a[:,0]>0).mean()),
          '| port>22 %.2f >30 %.2f dd>10 %.2f dd>15 %.2f'%((a[:,5]>.22).mean(),(a[:,5]>.3).mean(),(a[:,6]>.10).mean(),(a[:,6]>.15).mean()))
    # group sequential: looks at 50/100/150/200 (and 100/150/200), constant nominal level calibrated on the no-edge paths
    for looks in((50,100,150,200),(100,150,200),(100,200),(100,200,300)):
        ks=[LK.index(x) for x in looks];mp=np.nanmin(N0[:,ks,1],1);al=np.quantile(mp,.05)
        P=A[:,ks];ok=(P[:,:,1]<al)&(P[:,:,2]>0)&(P[:,:,5]>.22)&(P[:,:,6]<.15);b=P[:,:,1]<al
        fst=np.where(b.any(1),b.argmax(1),-1);print('looks',looks,'nominal %.4f'%al,'pass bank only %.3f by look'%b.any(1).mean(),[round((fst==q).mean(),3) for q in range(len(ks))],'| all conditions %.3f'%ok.any(1).mean(),'null all %.4f'%(((N0[:,ks,1]<al)&(N0[:,ks,2]>0)).any(1).mean()))
        fu=(1-P[:,:,1]<.05).any(1).mean();fn=(1-N0[:,ks,1]<.05).any(1).mean();print('   dropped for surely below bank: history %.3f, no edge %.3f'%(fu,fn))
