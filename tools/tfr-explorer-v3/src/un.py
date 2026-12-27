import pandas as pd,json,numpy as np
E=pd.read_pickle('ed.pkl');C=json.load(open('countries_raw.json'))
def act(c,a):
    v=c['t'][a-1950:min(a+5,2024)-1950];return np.mean(v)
rows=[]
for ed in(2000,2002):
  d=E[ed]
  for k,c in C.items():
    x=d[(d.LocID==c['id'])]
    g=lambda v:[x[(x.Variant==v)&(x.Time==f'{s}-{s+5}')].TFR for s in(1995,2000,2005,2010,2015,2020)]
    M=g('Medium')
    if any(len(q)==0 for q in M):continue
    M=[float(q.iloc[0]) for q in M];A=[act(c,s) for s in(1995,2000,2005,2010,2015,2020)]
    lo=[float(q.iloc[0]) if len(q) else None for q in g('Low')];hi=[float(q.iloc[0]) if len(q) else None for q in g('High')]
    rows.append((ed,k,c['n'],M,A,lo,hi))
  R=[r for r in rows if r[0]==ed and r[1]!='WLD'];e=np.array([r[3][5]-r[4][5] for r in R]);print(ed,len(R),'2020-23 err: mean',e.mean().round(2),'median',np.median(e).round(2),'too high',(e>0).mean().round(2),'mae',abs(e).mean().round(2),'below low',np.mean([r[4][5]<r[5][5] for r in R]),'above high',np.mean([r[4][5]>r[6][5] for r in R]))
for r in rows:
  if r[0]==2000 and r[1] in 'KOR IRN USA ISR CHN BRA ETH SWE THA TUR CHL COL POL IND NGA HUN JPN GEO MEX BGD KAZ NER DEU ITA UZB EGY TUN DZA PHL JAM WLD ARE NLD FRA RUS SAU VNM'.split(): print(r[1],[round(z,2) for z in r[3]],[round(z,2) for z in r[4]],'mae',round(np.mean(np.abs(np.array(r[3][1:])-np.array(r[4][1:]))),2),'base',round(r[3][0]-r[4][0],2))
pd.to_pickle(rows,'unrows.pkl')
