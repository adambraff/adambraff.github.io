"""Tract-center version of club surroundings, kept as a replication check and as the source club list."""
import pandas as pd,numpy as np,json,glob,zipfile,io,openpyxl
from scipy.spatial import cKDTree
b=pd.read_csv('acs/acsdt5y2024-b19001.dat',sep='|',usecols=['GEO_ID']+[f'B19001_E{i:03d}' for i in range(1,18)])
b=b[b.GEO_ID.str.startswith('1400000US')];b['GEOID']=b.GEO_ID.str[-11:]
g=pd.read_csv(io.BytesIO(zipfile.ZipFile('acs/2024_Gaz_tracts_national.zip').read('2024_Gaz_tracts_national.txt')),sep='\t',dtype={'GEOID':str});g.columns=g.columns.str.strip()
t=g.merge(b,on='GEOID');print(len(b),len(g),len(t))
t=t[~t.USPS.isin(['PR'])]
t['hh']=t.B19001_E001;t['h200']=t.B19001_E017
ws=openpyxl.load_workbook('acs/cbsa.xlsx').active
cb={}
for r in ws.iter_rows(min_row=4,values_only=True):
    if r[0] and r[9]: cb[r[9]+r[10]]=(r[0],r[3],r[4])
t['cbsa']=t.GEOID.str[:5].map(lambda x:cb.get(x,(None,))[0]);t['cbn']=t.GEOID.str[:5].map(lambda x:cb.get(x,(None,None))[1])
def xyz(lat,lon):
    la,lo=np.radians(lat),np.radians(lon);return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]*3958.8
X=xyz(t.INTPTLAT.values,t.INTPTLONG.values);T=cKDTree(X);hh=t.hh.values.astype(float);h2=t.h200.values.astype(float)
br=t[[f'B19001_E{i:03d}' for i in range(2,18)]].values.astype(float)
def ring(P,r):
    idx=T.query_ball_point(P,r);d,nn=T.query(P)
    o=np.zeros((len(P),2));B=np.zeros((len(P),16))
    for i,j in enumerate(idx):
        if not j or hh[j].sum()==0: j=[nn[i]]
        o[i]=hh[j].sum(),h2[j].sum();B[i]=br[j].sum(0)
    return o[:,1]/np.maximum(o[:,0],1),o[:,0],nn,B
edges=[0,10,15,20,25,30,35,40,45,50,60,75,100,125,150,200]
def med(B):
    c=B.cumsum(1);h=c[:,-1:]/2;k=(c>=h).argmax(1);r=[]
    for i,kk in enumerate(k):
        if kk==15: r.append(200.);continue
        lo=c[i,kk-1] if kk else 0;r.append(edges[kk]+(h[i,0]-lo)/max(B[i,kk],1)*(edges[kk+1]-edges[kk]))
    return np.array(r)
R=[]
S={'equinox':'Equinox','life_time':'Life Time','crunch_fitness':'Crunch Fitness','la_fitness':'LA Fitness','eos_fitness_us':'EoS Fitness','anytime_fitness':'Anytime Fitness','snap_fitness':'Snap Fitness','orangetheory_fitness':'Orangetheory','club_pilates':'Club Pilates','barrys':"Barry's",'soulcycle':'SoulCycle','corepower_yoga_us':'CorePower Yoga','pure_barre_us':'Pure Barre','f45_training':'F45','twenty_four_hour_fitness_us':'24 Hour Fitness','vasa_fitness_us':'VASA Fitness','golds_gym':"Gold's Gym"}
for s,n in S.items():
    F=json.load(open(f'atp/{s}.geojson'))['features'];k=0
    from collections import Counter
    if s in('la_fitness','equinox','golds_gym','crunch_fitness'): print(s,Counter((f['properties'].get('brand'),f['properties'].get('addr:country')) for f in F).most_common(6))
    for f in F:
        p=f['properties'];q=f.get('geometry')
        if not q: continue
        if p.get('addr:country') not in('US',None): continue
        lo,la=q['coordinates'][:2];R.append((n,p.get('branch') or p.get('name'),p.get('addr:city'),p.get('addr:state'),p.get('addr:street_address'),la,lo,str(p.get('opening_hours',''))[:20]))
o=pd.read_csv('overture.csv');pf=o[(o.name.isin(['Planet Fitness','Planet Fitness Club']))&(o.confidence>=.7)&(o.os.isna()|(o.os=='open'))]
print('PF raw',len(pf),pf.os.value_counts().to_dict())
for r in pf.itertuples(): R.append(('Planet Fitness',r.city,r.city,r.st,r.addr,r.lat,r.lon,''))
import csv as _c
eq={int(r[0]):r for r in _c.reader(open('eqg.csv'))};src={int(r[0]):r for r in _c.reader(open('eq.csv'))}
fix={116:(40.7465,-73.9818),19:(32.7129,-117.1724),125:(40.7268,-73.9939),23:(38.9355,-77.0745),33:(40.7546,-74.0010),42:(41.8998,-87.6245),51:(40.7546,-74.0010),56:(33.6556,-117.9990),58:(34.0153,-118.4969)}
names=[f['properties'] for f in json.load(open('atp/equinox.geojson'))['features'] if f['properties'].get('addr:country')=='US']
for i,p in enumerate(names):
    if eq[i][2]=='Match': lo,la=map(float,eq[i][5].split(','))
    else: la,lo=fix[i]
    R.append(('Equinox',p['branch'],p['addr:city'],p['addr:state'],p['addr:street_address'],la,lo,''))
C=pd.DataFrame(R,columns='chain name city st addr lat lon oh'.split())
C=C[C.lat.between(18,72)&C.lon.between(-180,-65)]
# dedupe within chain within 0.15 mi
keep=[]
for n,d in C.groupby('chain'):
    P=xyz(d.lat.values,d.lon.values);k=cKDTree(P);dead=set()
    lim={'Equinox':.01,'Planet Fitness':.3}.get(n,.15)
    for a,bb in sorted(k.query_pairs(lim)): 
        if a not in dead: dead.add(bb)
    keep+=[ix for i,ix in enumerate(d.index) if i not in dead]
C=C.loc[keep].reset_index(drop=True)
P=xyz(C.lat.values,C.lon.values);d,nn=T.query(P);C=C[d<40].reset_index(drop=True);P=xyz(C.lat.values,C.lon.values)
# tract surroundings
for r in (1,3,5):
    t[f's{r}'],t[f'n{r}'],_,B=ring(X,r)
    C[f's{r}'],C[f'n{r}'],nn,B2=ring(P,r)
    if r==3: t['m3']=med(B);C['m3']=med(B2)
C['tract']=t.GEOID.values[nn];C['cbsa']=t.cbsa.values[nn];C['cbn']=t.cbn.values[nn];C['stt']=t.USPS.values[nn]
t.to_pickle('t.pkl')
w=t.hh
nat=h2.sum()/hh.sum();print('nat share200',nat,'mean ring3',np.average(t.s3,weights=w))
t['ss']=t.USPS.map(t.groupby('USPS').h200.sum()/t.groupby('USPS').hh.sum())
mm=t.dropna(subset=['cbsa']).groupby('cbsa')[['hh','h200']].sum();ms=mm.h200/mm.hh
def add(C): C['ms']=C.cbsa.map(ms);C['ss']=C.stt.map(t.drop_duplicates('USPS').set_index('USPS').ss);return C
C=add(C);C=C[~((C.chain=='Life Time')&C.name.str.contains('Work'))]
BM=[]
for s,n in {'whole_foods':'Whole Foods','trader_joes_us':"Trader Joe's",'starbucks_us':'Starbucks','target_us':'Target','dollar_general':'Dollar General'}.items():
    for f in json.load(open(f'atp/{s}.geojson'))['features']:
        q=f.get('geometry')
        if q and f['properties'].get('addr:country') in('US',None): BM.append((n,q['coordinates'][1],q['coordinates'][0]))
D=pd.DataFrame(BM,columns=['chain','lat','lon']).drop_duplicates();D=D[D.lat.between(18,72)&D.lon.between(-180,-65)].reset_index(drop=True)
P=xyz(D.lat.values,D.lon.values);d,nn=T.query(P);D=D[d<40].reset_index(drop=True);P=xyz(D.lat.values,D.lon.values)
for r in (1,3): D[f's{r}'],_,nn,_=ring(P,r)
D['cbsa']=t.cbsa.values[nn];D['stt']=t.USPS.values[nn];D=add(D)
def agg(C): return C.groupby('chain').agg(n=('s3','size'),states=('stt','nunique'),s1=('s1','mean'),s3=('s3','mean'),se=('s3','sem'),ss=('ss','mean'),ms=('ms','mean'))
# clubs outside metros: metro -> state value
C['ms']=C.ms.fillna(C.ss);D['ms']=D.ms.fillna(D.ss)
A=agg(C);B=agg(D);print(A.sort_values('s3').round(3).to_string());print(B.round(3).to_string())
C.to_pickle('clubs.pkl');A.to_pickle('A.pkl');B.to_pickle('B.pkl');t.to_pickle('t.pkl')
