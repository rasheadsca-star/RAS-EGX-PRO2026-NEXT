import sqlite3,pandas as pd,numpy as np
import os
DB=os.environ['EGX_DB'];WORK=os.environ.get('EGX_WORK','.')
def load():
    db=sqlite3.connect(f'file:{DB}?mode=ro',uri=True)
    b=pd.read_sql("select * from bars",db); s=pd.read_sql("select date from sessions order by date",db).date.tolist()
    sym=pd.read_sql("select symbol,sector from symbols",db).set_index('symbol').sector
    b['adj']=b.adj.fillna(1.0)   # 3 rows on 2026-12-28
    P=lambda c:b.pivot(index='date',columns='symbol',values=c).reindex(s)
    raw=P('close');adj=P('adj');vol=P('volume').fillna(0);hi=P('high')
    return raw,adj,vol,hi,sym
