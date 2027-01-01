from port import *
import math,json
def arr(x,nd=6):return [None if (v is None or not np.isfinite(v)) else float(f'{v:.7g}') for v in x]
hn,ln=H.to_numpy(),L.to_numpy();vv=val.fillna(0).to_numpy();rr=raw.to_numpy()
nm=pd.read_sql("select symbol,name from symbols",db).set_index('symbol').name
sh=pd.read_sql("select symbol,shares,max(date) d from official_bulletin_rows group by symbol",db).set_index('symbol')
def state(i0):
    s={}
    for j,y in enumerate(S):
        if not np.isfinite(rr[i0:,j]).any():continue
        se=sec.get(y);s[y]=dict(n=nm.get(y) or y,sec=se if isinstance(se,str) else None,sh=int(sh.shares[y]) if y in sh.index else None,
          C=arr(c[i0:,j]),H=arr(hn[i0:,j]),L=arr(ln[i0:,j]),V=[int(round(q)) for q in vv[i0:,j]],R=arr(rr[i0:,j]))
    return dict(dates=list(D[i0:]),s=s)
json.dump(state(0),open(WORK+'/full.json','w'));json.dump(state(n-160),open(WORK+'/state.json','w'),ensure_ascii=False,separators=(',',':'))
for k in('T1','T2'):
    t=pd.read_pickle(f'{WORK}/{k}.pkl');json.dump([[a.sym,a.date,D[a.e],D[a.x],a.net,a.why] for a in t.itertuples()],open(f'{WORK}/{k}_trades.json','w'))
