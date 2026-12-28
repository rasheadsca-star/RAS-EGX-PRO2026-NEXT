from model import *
import pickle,time
def go(name):
    if name=='T1':t=run((C>h55)&(C>ma50)&elig,trend)
    if name=='T2':t=run(((C>h55)&(C>ma50)&elig).mul(breadth>.5,axis=0).astype(bool),trend)
    if name=='B1':
        vr=vol/vol.shift().rolling(10,min_periods=8).mean();g=C/h20-1
        t=run(elig&(r>0)&(C>ma20)&(g>=-.03)&(g<=0)&vr.notna(),ts(.08,.05,15),vr,3)
    if name=='H1':t=run(elig,ts(.03,.10,60))
    if name=='P1':
        names,A,p=panel();w=walk(names,A,p,range(2020,2027));w.to_pickle(WORK+'/p1_all.pkl')
        w=w.sort_values('ev',ascending=False).drop_duplicates(['i','j']);w=w[w.ev>0].sort_values(['i','ev'],ascending=[True,False]).groupby('i').head(3)
        busy={};keep=[]
        for z in w.itertuples():
            if busy.get(z.j,-1)>z.i:continue
            busy[z.j]=z.x;keep.append(z.Index)
        t=w.loc[keep].copy();t['why']=t.o.map({1:'target',2:'stop',0:'time'});t['date']=D[t.i];t['sym']=S[t.j]
    return finish(t.reset_index(drop=True))
if __name__=='__main__':
    n=sys.argv[1];t=go(n);t.to_pickle(f'{WORK}/{n}.pkl')
    s=summ(t,n);json.dump(s,open(f'{WORK}/{n}.json','w'));print(json.dumps(s))
