from cashcmp import *
t=pd.read_pickle(WORK+'/T2.pkl');t=t[t.year>=2020].copy()
def reach(t,g):
    return np.mean([np.nanmax(c[e+1:x+1,j])/c[e,j]-1>=g for e,x,j in zip(t.e,t.x,t.j)])
def ci(f):
    rng=np.random.default_rng(5);ms=t.date.str[:7];g={k:v for k,v in t.groupby(ms)};ks=np.array(list(g));o=[]
    for _ in range(1500):o.append(f(pd.concat([g[k] for k in rng.choice(ks,len(ks))])))
    return [float(np.quantile(o,.05)),float(np.quantile(o,.95))]
t['mxg']=[np.nanmax(c[e+1:x+1,j])/c[e,j]-1 for e,x,j in zip(t.e,t.x,t.j)]
pr={f'reach{int(g*100)}':dict(p=float((t.mxg>=g).mean()),ci=ci(lambda q,g=g:(q.mxg>=g).mean())) for g in(.05,.1,.2)}
pr['win']=dict(p=float((t.net>0).mean()),ci=ci(lambda q:(q.net>0).mean()))
lad=adv.to_numpy();allr={}
for k in('T1','T2','B1','P1','H1'):
    a=json.load(open(WORK+'/'+k+'.json'));allr[k]={z:a[z] for z in('n','win','net','median','lb','stress','excess','ex_lb','pos_years','hit','hold','hit3')}
rk=lambda t:pd.Series([lad[i,j] for i,j in zip(t.i,t.j)],t.index);tt=pd.read_pickle(WORK+'/T2.pkl')
s,e,_=port(tt,rk(tt));cs=port_cash(tt,rk(tt),1);c75=port_cash(tt,rk(tt),.75)
i0=np.flatnonzero(Y>=2020)[0];q=EW[i0-1:]/EW[i0-1]
z=lambda d:{k:(float(v) if not isinstance(v,(dict,int)) else v) for k,v in d.items()}
out=dict(asOf=D[-1],db=hashlib.sha256(open(DB,'rb').read()).hexdigest(),strategies=allr,prob=pr,avgWin=float(t.net[t.net>0].mean()),avgLoss=float(t.net[t.net<=0].mean()),p10=float(t.net.quantile(.1)),meanNet=float(t.net.mean()),medianNet=float(t.net.median()),
 portfolio=z(s),withCash=z(cs),withCash75=z(c75),market=dict(cagr=float(q[-1]**(240/len(q))-1),mdd=float((1-q/np.maximum.accumulate(q)).max())))
json.dump(out,open(WORK+'/evidence.json','w'),indent=1);print(json.dumps({k:v for k,v in out.items() if k!='strategies'},indent=0)[:2600])
