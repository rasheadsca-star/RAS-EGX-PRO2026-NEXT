from model import *
K=.005
def port(t,rank,brake=True,risk=.01,cap=.125,mx=8,secmax=2,y0=2020,y1=2026,k=K,cash_rate=0.):
    """t: trades with signal i, entry e, exit x (fill index). Marks at CF closes. rank: value per trade, higher first."""
    t=t[(t.year>=y0)&(t.year<=y1)];by={}
    for z,q in zip(t.itertuples(),rank[t.index]):by.setdefault(z.e,[]).append((q,z))
    i0,i1=np.flatnonzero(Y>=y0)[0],np.flatnonzero(Y<=y1)[-1];px=C.ffill().to_numpy()
    cash=1.;pos={};eq=[];peak=1.;half=False;block=-1;taken=[];skipped=0;E0=1.
    for i in range(i0,i1+1):
        cash*=1+cash_rate/240
        for j in [j for j,p in pos.items() if p['x']==i]:
            p=pos.pop(j);cash+=p['u']*p['b']*(1+p['g'])*(1-k);taken.append((p['i'],i,j,cost(p['g']),p['w']))
        E0=cash+sum(p['u']*px[i,j] for j,p in pos.items());peak=max(peak,E0);dd=1-E0/peak
        if brake:
            if dd>.10 and not half:half=True;block=i+20
            if dd<.05:half=False
        for q,z in sorted(by.get(i,[]),key=lambda a:-a[0]):
            if (brake and i<=block) or len(pos)>=mx:skipped+=1;continue
            se=sec.get(z.sym);se=se if isinstance(se,str) else None
            if se and sum(p['s']==se for p in pos.values())>=secmax:skipped+=1;continue
            b=c[i,z.j];st=L20[z.i,z.j];dist=max(1-st/b,.02) if st==st else .15
            w=min(cap,risk/(dist+2*k))*(.5 if half else 1);amt=min(w*E0,cash/(1+k))
            if amt<.02*E0:skipped+=1;continue
            pos[z.j]=dict(u=amt/b,b=b,x=z.x,g=z.gross,s=se,w=w,i=z.i);cash-=amt*(1+k)
        eq.append(cash+sum(p['u']*px[i,j] for j,p in pos.items()))
    e=pd.Series(eq,index=D[i0:i1+1]);ye=e.groupby(e.index.str[:4]).last();yr=(ye/ye.shift().fillna(1)-1).round(3)
    return dict(cagr=e.iloc[-1]**(240/len(e))-1,total=e.iloc[-1]-1,mdd=(1-e/e.cummax().clip(lower=1)).max(),n=len(taken),skipped=skipped,win=np.mean([x[3]>0 for x in taken]),avgw=np.mean([x[4] for x in taken]),years=yr.to_dict()),e,taken
if __name__=='__main__':
    lad=adv.to_numpy()
    for n in ('T1','T2'):
        t=pd.read_pickle(WORK+'/'+n+'.pkl');rk=pd.Series([lad[i,j] for i,j in zip(t.i,t.j)],t.index)
        for lab,kw in [('base',{}),('stress',dict(k=.0075)),('nobrake',dict(brake=False)),('risk.5%',dict(risk=.005)),('from2017',dict(y0=2017))]:
            s,e,_=port(t,rk,**kw);print(n,lab,{a:(round(b,3) if isinstance(b,float) else b) for a,b in s.items()})
        rng=np.random.default_rng(0);res=[port(t,pd.Series(rng.random(len(t)),t.index))[0] for _ in range(60)]
        print(n,'random pick order: cagr pct10/50/90',np.percentile([x['cagr'] for x in res],[10,50,90]).round(3),'mdd',np.percentile([x['mdd'] for x in res],[10,50,90]).round(3))
    i0=np.flatnonzero(Y>=2020)[0];q=EW[i0-1:]/EW[i0-1];print('equal-weight index: cagr',q[-1]**(240/len(q))-1,'mdd',(1-q/np.maximum.accumulate(q)).max())
    ix=pd.read_sql("select date,close from index_levels where idx='EGX30' order by date",db);print('EGX30',ix[ix.date>='2019-12'].iloc[[0,-1]].to_string())
