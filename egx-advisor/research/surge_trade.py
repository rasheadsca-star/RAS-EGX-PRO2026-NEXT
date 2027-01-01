"""Amendment A2: 10% stop against a 40% target per trade."""
from surge import *
LO=L.to_numpy();HI=H.to_numpy()
def sim3(i,j,cap=60,run_=False,rest=False,stop=.10):
    e=i+1;b=c[e,j];pk=lastp=b;stale=0;hit=False;why=None
    def fill(k,why):
        for q in range(k+1,min(k+16,n)):
            if tr[q,j] and not ret[q,j]<=-.095:return e,q,c[q,j]/b-1,False,why
        if k+16>=n:return None
        z=c[:k+16,j];return e,min(k+60,n-1),z[~np.isnan(z)][-1]*(1-WRITE)/b-1,True,why
    for k in range(e+1,n):
        p=c[k,j]
        if np.isnan(p):
            stale+=1
            if stale>=30:return e,min(k+60,n-1),lastp*(1-WRITE)/b-1,True,'lost'
            continue
        stale=0;lastp=p;pk=max(pk,p)
        if rest and tr[k,j] and LO[k,j]==LO[k,j] and HI[k,j]==HI[k,j]:
            lock=HI[k,j]<=LO[k,j]*1.0001 and ret[k,j]<=-.095
            if LO[k,j]<=.9*b and not lock:return e,k,(.9 if HI[k,j]>=.9*b else LO[k,j]/b)-1,False,'stop'
            if HI[k,j]>=1.4*b:return e,k,.4,False,'target'
        if p<=(1-stop)*b and not hit:return fill(k,'stop')
        if p>=1.4*b:
            if not run_:return fill(k,'target')
            hit=True
        if hit and p<=.85*pk:return fill(k,'target')
        if k-e>=cap:return fill(k,'target' if hit else 'time')
    return None
def go(sig,y0,y1,overlap=False,filt=False,**kw):
    out=[];busy=np.full(m,-1);sg=np.asarray(sig)&OK;sk=0
    for i in np.flatnonzero((Y>=y0)&(Y<=y1)):
        if filt and not BR[i]:continue
        for j in np.flatnonzero(sg[i]):
            if i<busy[j]:continue
            z=sim3(i,j,**kw)
            if z is None:sk+=1;continue
            if not overlap:busy[j]=z[1]
            out.append((i,j,*z))
    t=pd.DataFrame(out,columns='i j e x gross stuck why'.split());t['year']=Y[t.i];t['date']=D[t.i];t['sym']=S[t.j];t['net']=cst(t.gross);t['stress']=cst(t.gross,SCO)
    h=1.22**((t.x-t.e)/242)-1;t['xb']=t.net-h;t['sxb']=t.stress-h;t['xm']=t.net-cst(MW[t.x]/MW[t.e]-1);t['su']=SU[t.i,t.j];t.attrs['open']=sk;return t
def show(lab,t):
    g=t.groupby('why');p=g.size()/len(t);mn=g.net.mean();q=lambda w,f:f(t[t.why==w]) if (t.why==w).any() else np.nan
    a,b=mn.get('target',np.nan),mn.get('stop',np.nan)
    print(f"{lab:26s} n {len(t):5d} open {t.attrs['open']:3d} | target {p.get('target',0):.3f} stop {p.get('stop',0):.3f} time {p.get('time',0):.3f} | net: target {a:+.3f} stop {b:+.3f} time {mn.get('time',np.nan):+.3f} | sessions to target {q('target',lambda z:(z.x-z.e).median()):.0f} | mean {t.net.mean():+.4f} med {t.net.median():+.3f} | bank {t.xb.mean():+.4f} lb {bb(t,'xb')[0]:+.4f} | mkt {t.xm.mean():+.4f} lb {bb(t,'xm')[0]:+.4f} | stress {t.sxb.mean():+.4f}")
if __name__=='__main__':
    src=sys.argv[1] if len(sys.argv)>1 else ''
    X0=np.flatnonzero(Y==2023)
    if src:show(src,go(s3,2023,2026).query("date<='2026-07-31'").pipe(lambda z:(z.attrs.update(open=0),z)[1]));sys.exit()
    for lab,y0,y1 in(('design',2017,2022),('test',2023,2026),('all',2017,2026)):
        T=go(s3,y0,y1)
        if lab=='design':T=T[T.x<X0[0]];T.attrs['open']=0
        show(lab+' MAIN S3-X3-N',T)
        for nme,kw in(('a 240 sessions',dict(cap=240)),('b let run',dict(run_=True)),('c resting orders',dict(rest=True))):show(lab+' '+nme,go(s3,y0,y1,**kw))
        z=T[T.why=='stop'].gross;print('   stop losses gross: median %.3f p90 %.3f worst %.3f, beyond -12%%: %.2f, beyond -15%%: %.2f'%(z.median(),z.quantile(.1),z.min(),(z<-.12).mean(),(z<-.15).mean()),'| all trades net<=-15%%: %.3f'%(T.net<=-.15).mean(),'| by year target rate',T.groupby('year').why.apply(lambda s:round((s=='target').mean(),2)).to_dict(),'net',T.groupby('year').net.mean().round(3).to_dict())
        for w_ in(.05,.125):
            for nk,kw in(('main',{}),('stress',dict(k=SCO))):
                s,e,tk=port2(T,w_,y0,y1,**kw);dd,rr=ddsim(e,242);print('   port',w_,nk,'cagr %.3f mdd %.3f'%(s['cagr'],s['mdd']),s['years'],'1y dd p50/95',np.quantile(dd,[.5,.95]).round(3),'P(year<0) %.2f P(year<22%%) %.2f'%((rr<0).mean(),(rr<.22).mean()))
            dr={(q[0],q[1]) for q in sorted(tk,key=lambda q:-q[2])[:5]};print('   without best 5: cagr %.3f'%port2(T,w_,y0,y1,drop=dr)[0]['cagr'])
        rng=np.random.default_rng(3);R=np.asarray(E2)&(rng.random((n,m))<.15);show(lab+' any stock (15% sample)',go(R,y0,y1,overlap=True))
    T=go(s3,2017,2026);json.dump([[a,b,D[e],D[x],float(g),w_] for a,b,e,x,g,w_ in zip(T.sym,T.date,T.e,T.x,T.net,T.why)],open(WORK+'/surge_trades.json','w'))
