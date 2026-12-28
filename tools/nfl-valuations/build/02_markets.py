"""Metro population and per-capita income 1995-2025 (BEA CAINC1), high-income households (ACS 2025 1-yr) and large workplaces (CBP 2023).
Counties are grouped with the Census 2025-vintage CBSA delineation, held fixed for every year."""
import os,glob,re,zipfile,io; import pandas as pd
RAW=os.environ.get('NFL_RAW','raw')+'/census/'; OUT=os.environ.get('NFL_OUT','work')
CB={'38060':'Phoenix','12060':'Atlanta','12580':'Baltimore','15380':'Buffalo','16740':'Charlotte','16980':'Chicago','17140':'Cincinnati','17410':'Cleveland','19100':'Dallas-Fort Worth','19740':'Denver','19820':'Detroit','24580':'Green Bay','33340':'Milwaukee','26420':'Houston','26900':'Indianapolis','27260':'Jacksonville','28140':'Kansas City','31080':'Los Angeles','41740':'San Diego','41180':'St. Louis','41860':'San Francisco-Oakland','41940':'San Jose','29820':'Las Vegas','33100':'Miami','33460':'Minneapolis-St. Paul','14460':'Boston','35380':'New Orleans','35620':'New York','37980':'Philadelphia','38300':'Pittsburgh','42660':'Seattle','45300':'Tampa Bay','34980':'Nashville','47900':'Washington'}
d=pd.read_csv(RAW+'4ffbbc',encoding='latin1',dtype=str)
print([ (c,d[(d.CBSA==c)].NAME.iloc[0] if (d.CBSA==c).any() else 'MISSING') for c in CB if not (d.CBSA==c).any()])
m=d[d.STCOU.notna()&d.CBSA.isin(CB)][['CBSA','STCOU','NAME']].drop_duplicates('STCOU'); m=dict(zip(m.STCOU.str.zfill(5),m.CBSA))
b=pd.concat([pd.read_csv(f,encoding='latin1',dtype=str) for f in glob.glob(RAW+'x/CAINC1_??_1969_*.csv')]); b['F']=b.GeoFIPS.str.replace('"','').str.strip()
b=b[~b.F.str.endswith('000')&b.F.str.match(r'^\d{5}$')]
# BEA merges some Virginia independent cities with their county (519xx codes)
va={'51919':'47900','51942':'47900','51951':'47900'}
b['CB']=b.F.map(lambda f:m.get(f) or va.get(f))
yrs=[str(y) for y in range(1995,2026) if str(y) in b.columns]
got=set(b.F); miss={c:k for c,k in m.items() if c not in got}; print('counties absent from BEA (merged VA cities expected):',miss)
for y in yrs: b[y]=pd.to_numeric(b[y],errors='coerce')
P=b[b.LineCode=='2'].groupby('CB')[yrs].sum(); I=b[b.LineCode=='1'].groupby('CB')[yrs].sum()
r=[]
for c in CB:
    for y in yrs: r.append((c,CB[c],int(y),round(P.loc[c,y]),round(I.loc[c,y]*1000/P.loc[c,y])))
pd.DataFrame(r,columns='cbsa metro year pop pcinc'.split()).to_csv(OUT+'/metro_years.csv',index=False)
# population check against Census PEP
p=d[d.LSAD.eq('Metropolitan Statistical Area')].set_index('CBSA').POPESTIMATE2025.astype(float)
print('max gap BEA vs Census 2025 pop %',max(abs(P.loc[c,yrs[-1]]/p[c]-1)*100 for c in CB), 'last BEA year',yrs[-1])
a=pd.read_csv(RAW+'acsdt1y2025-b19001.dat',sep='|',dtype=str); a=a[a.GEO_ID.str.startswith('310')]; a['c']=a.GEO_ID.str[-5:]; a=a.set_index('c')
print([c for c in a.columns][:4],a.columns[-4:].tolist()); hh=a['B19001_E001'].astype(float); aff=a['B19001_E017'].astype(float)
z=zipfile.ZipFile(RAW+'cbp23msa.zip'); e=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),dtype=str); print(e.columns.tolist()); e=e[e.naics=='------'].set_index('msa')
big=[c for c in e.columns if c in ('n500_999','n1000')]; e['big']=e[big].apply(pd.to_numeric,errors='coerce').fillna(0).sum(axis=1)
x=pd.DataFrame([(c,CB[c],hh.get(c),aff.get(c),e.big.get(c)) for c in CB],columns='cbsa metro households hh200k workplaces500'.split()); x.to_csv(OUT+'/metro_static.csv',index=False); print(big,x.to_string())
