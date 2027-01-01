"""Builds price bases for 2010 to 22 Oct 2016 from two public GitHub sets (see PROTOCOL_P4.md). Usage: old_build.py <folder with the two clones> <out folder>
Also writes old_common_*.sqlite with the symbols found in both sets."""
import sys,glob,os,sqlite3,numpy as np,pandas as pd
G,O=sys.argv[1:3]
syms=lambda p:{os.path.basename(f)[:-4].replace('_history','').upper() for f in glob.glob(os.path.join(G,p))}
SRC=dict(yahoo='*georgesmichael1*/data/stocks/daily/*.csv',investing='*BasmalaAboElhamed*/csv_output/*_history.csv')
num=lambda x:pd.to_numeric(x.astype(str).str.replace(',',''),errors='coerce')
BOTH=set.intersection(*map(syms,SRC.values()))
for n,p,common in[(n,p,k) for k in(0,1) for n,p in SRC.items()]:
    o=[];n=('common_' if common else '')+n
    for f in glob.glob(os.path.join(G,p)):
        if common and os.path.basename(f)[:-4].replace('_history','').upper() not in BOTH:continue
        d=pd.read_csv(f);d.columns=[c.lower() for c in d.columns]
        d=pd.DataFrame(dict(symbol=os.path.basename(f)[:-4].replace('_history','').upper(),date=d.date.astype(str).str[:10],**{c:num(d[c]) for c in('high','low','close','volume')}))
        d=d[(d.date>='2010-01-01')&(d.date<'2016-10-23')&(d.close>0)].drop_duplicates('date').sort_values('date');d['volume']=d.volume.fillna(0)
        d=d[(d.volume>0)|(d.close.pct_change().abs()>1e-9)]     # a row with neither volume nor a new price is not a session for the stock
        if len(d)<2:continue
        d['high']=d[['high','close']].max(axis=1);d['low']=d.low.where(d.low>0,d.close);d['low']=d[['low','close']].min(axis=1)
        g=d.close/d.close.shift();k=g.where((g-1).abs()>.21,1.).fillna(1.)   # beyond the daily limit: capital action, return set to zero
        d['adj']=k[::-1].cumprod()[::-1]/k                                    # factor of all later actions
        o.append(d)
    b=pd.concat(o);s=b.groupby('date').size();s=s[s>=20].index;b=b[b.date.isin(s)]
    out=os.path.join(O,f'old_{n}.sqlite')
    if os.path.exists(out):os.remove(out)
    c=sqlite3.connect(out);b.to_sql('bars',c,index=False);pd.DataFrame(dict(date=sorted(s))).to_sql('sessions',c,index=False)
    pd.DataFrame(dict(symbol=sorted(b.symbol.unique()),sector=None)).to_sql('symbols',c,index=False)
    pd.DataFrame(columns=['symbol','date','flag','value']).to_sql('event_flags',c,index=False);pd.DataFrame(columns=['symbol','ex_date','evidence']).to_sql('adjustment_factors',c,index=False);c.commit()
    q=b.sort_values(['symbol','date']);a=q.close*q.adj;rr=a.groupby(q.symbol).pct_change();print(n,'symbols',q.symbol.nunique(),'sessions',len(s),'rows',len(q),'capital actions',int((q.groupby('symbol').adj.nunique()-1).sum()),'largest move left',round(float(rr.abs().max()),3))
