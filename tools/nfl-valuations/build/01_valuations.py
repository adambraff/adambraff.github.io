"""Forbes lists 1998-2026 -> work/valuations.csv, with internal and external consistency checks.
1998-2023: Rodney Fort's public Sports Business Data (one workbook per Forbes edition). 2024-26: Forbes, typed from the articles."""
import os,sys,glob,re; sys.path.insert(0,os.path.dirname(__file__))
import pandas as pd; from forbes_parse import *
RAW=os.environ.get('NFL_RAW','raw'); OUT=os.environ.get('NFL_OUT','work')
TV=RAW+'/fort/NFLTeamValues/Financial World-Forbes-CNBC NFL Team Valuations/'; FI=RAW+'/fort/NFLIncomeExpense/FinancesFromForbes90-2022/'
rows=[]
for y in range(1998,2024):
    # The 1998 "TeamValues" workbook was back-calculated from growth rates, so the printed figures in Finances97 are used.
    p=FI+'NFL Finances97.xls' if y==1998 else glob.glob(TV+f'NFLTeamValues{y%100:02d}F.xls*')[0]
    d=pd.read_excel(p,sheet_name=0,header=None)
    tc=max(range(d.shape[1]),key=lambda c:len({team(v) for v in d[c]}-{None}))
    hdr=[' '.join(str(v) for v in d[c].tolist()[:next(i for i,v in enumerate(d[tc]) if team(v))] if v==v).lower() for c in range(d.shape[1])]
    def col(pat,skip=''):
        c=[i for i,h in enumerate(hdr) if i>tc and re.search(pat,h) and not(skip and re.search(skip,h))]
        return c[0] if c else None
    ce=col(r'current'); cr=col(r'revenue',r'gate|media|other'); co=col(r'op.*income|operating'); cg=col(r'(1|one)[- ]?(yr|year)',r'current')
    if y==1998: cg=None
    seen=set()
    for r in d.values.tolist():
        t=team(r[tc]) if r[tc]==r[tc] else None
        if not t: continue
        ev=money(r[ce])
        if ev is None: continue
        if y==2018: ev*=1000
        if t in seen: raise SystemExit(f'duplicate {y} {t} {r}')
        seen.add(t); g=money(r[cg]) if cg is not None else None
        rows.append((y,t,ev,g,money(r[cr]) if cr is not None else None,money(r[co]) if co is not None else None))
    print(y,len(seen),'cols',ce,cg,cr,co)
v=pd.DataFrame(rows,columns='release team ev chg revenue oi'.split())
v=pd.concat([v,pd.read_csv(os.path.dirname(__file__)+'/forbes_recent.csv')]).sort_values(['team','release'])
# Fort's 2019 file has Seattle at 2,755; CBS News and 24/7 Wall St. both reported Forbes's figure as $2.775 billion, which also matches Forbes's printed +8%.
v.loc[(v.team=='SEA')&(v.release==2019),'ev']=2775
v['prev']=v.groupby('team').ev.shift(); v['prevy']=v.groupby('team').release.shift()
bad=0
for r in v.itertuples():
    if r.prev==r.prev and r.chg==r.chg and r.chg is not None and r.prevy==r.release-1:
        g=(r.ev/r.prev-1)*100; c=[r.chg,r.chg*100] if abs(r.chg)<1.5 else [r.chg]
        if min(abs(g-x) for x in c)>1.01: print(f'CHG {r.release} {r.team} {r.prev}->{r.ev} calc {g:.1f} printed {r.chg}'); bad+=1
print('mismatches',bad,'of',len(v))
for f in ('revenue','oi'): print(f,'missing by year',v[v[f].isna()].groupby('release').size().to_dict())
v[['release','team','ev','chg','revenue','oi']].to_csv(OUT+'/valuations.csv',index=False)
print(v.groupby('release').agg(n=('ev','size'),mean=('ev','mean'),mn=('ev','min'),mx=('ev','max'),rev=('revenue','mean'),oi=('oi','mean')).round(1))
