"""Builds the country panel and all cross-country estimates."""
from paths import *
import pandas as pd,numpy as np,json,itertools,os
from scipy import stats
R=RAW;O=OUT
meta=json.load(open(WB+'meta.json'))[1];real={m['id']:m['name'] for m in meta if m['region']['value']!='Aggregates'}
def wb(p):
    return {(r['countryiso3code'],int(r['date'])):float(r['value']) for r in json.load(open(p))[1] if r['value'] is not None and r['countryiso3code'] in real}
W=pd.concat([c[c.ISO3_code.notna()] for c in pd.read_csv(WPP+'WPP2024_Demographic_Indicators_Medium.csv.gz',usecols=['ISO3_code','Time','TFR','TPopulation1July','Location'],chunksize=100000,low_memory=False)])
W=W[W.Time<=2023];nm=dict(zip(W.ISO3_code,W.Location))
P=W.rename(columns={'ISO3_code':'c','Time':'y','TFR':'tfr','TPopulation1July':'pop'})[['c','y','tfr','pop']]
big=set(P[(P.y==2000)&(P['pop']>=1000)].c)&set(real);P=P[P.c.isin(big)]
def add(name,d):
    global P
    s=pd.Series(d,name=name);s.index=pd.MultiIndex.from_tuples(s.index,names=['c','y']);P=P.merge(s.reset_index(),how='left',on=['c','y'])
if not os.path.exists(R+'wb_mort.json'):
    os.system(f"curl -sS -m 200 -o {R}wb_mort.json 'https://api.worldbank.org/v2/country/all/indicator/SH.DYN.MORT?format=json&date=1960:2025&per_page=20000'")
V=WB
add('gdp',{k:np.log(v) for k,v in wb(V+'NY.GDP.PCAP.PP.KD.json').items()});add('mort',{k:np.log(v) for k,v in wb(R+'wb_mort.json').items()})
add('urb',wb(V+'SP.URB.TOTL.IN.ZS.json'));add('unemp',wb(R+'wb_SL.UEM.TOTL.ZS.json'));add('educ',wb(R+'wb_SE.TER.ENRR.FE.json'));add('net',wb(R+'wb_IT.NET.USER.ZS.json'))
w=pd.read_excel(R+'wui.xlsx','T2');w['y']=w.iloc[:,0].astype(str).str[:4].astype(int);w=w.drop(columns=w.columns[0]).apply(pd.to_numeric,errors='coerce').groupby('y').mean();s=w.stack();add('wui',{(c,int(y)):v for (y,c),v in s.items()})
e=pd.read_excel(R+'epu_country.xlsx');M=dict(Australia='AUS',Brazil='BRA',Canada='CAN',Chile='CHL',China='CHN',France='FRA',Germany='DEU',Greece='GRC',India='IND',Ireland='IRL',Italy='ITA',Japan='JPN',Korea='KOR',Mexico='MEX',Pakistan='PAK',Russia='RUS',Spain='ESP',Singapore='SGP',UK='GBR',US='USA')
e=e[pd.to_numeric(e.Month,errors='coerce').notna()];e['Year']=e.Year.astype(int);g=e.groupby('Year');epu={}
for k,c in M.items():
    col=pd.to_numeric(e[k],errors='coerce') if k in e else None
    if col is None: print('no EPU col',k);continue
    a=col.groupby(e.Year).agg(['mean','count'])
    for y,r in a.iterrows():
        if r['count']==12: epu[c,int(y)]=r['mean']
add('epu',epu)
h=pd.read_csv(R+'hpi.csv');add('house',{(r.REF_AREA,int(r.TIME_PERIOD)):r.OBS_VALUE for r in h.itertuples()})
j=json.load(open(R+'demo_nind.json'));geo=list(j['dimension']['geo']['category']['index']);tm=list(j['dimension']['time']['category']['index']);iso2={m['iso2Code']:m['id'] for m in meta};iso2.update(EL='GRC',UK='GBR')
mar={}
for k,v in j['value'].items():
    k=int(k);gg=geo[k//len(tm)];
    if gg in iso2: mar[iso2[gg],int(tm[k%len(tm)])]=v
add('marry',mar)
tf={(r.c,r.y):r.tfr for r in P.itertuples()};add('par',{(c,y+28):v for (c,y),v in tf.items() if y+28<=2023})
rel=pd.read_csv(R+'relimp.csv');rel['v']=rel['Very important']+rel['Rather important'];REL={(r.Code,int(r.Year)):r.v for r in rel.itertuples() if r.Code in big}
P=P.sort_values(['c','y']).reset_index(drop=True);P.to_pickle(O+'panel.pkl');json.dump({f'{c}|{y}':v for (c,y),v in REL.items()},open(O+'rel.json','w'));json.dump({c:nm[c] for c in big},open(O+'names.json','w'))
if __name__=='__main__':
    q=P[P.y>=1990];print(len(big),{c:(int(q[c].notna().sum()),q[q[c].notna()].c.nunique(),int(q[q[c].notna()].y.min()),int(q[q[c].notna()].y.max())) for c in q.columns[4:]});print('religion',len(REL),len({c for c,_ in REL}))
    print(P[P.c.eq('KOR')&P.y.isin([2000,2015,2022])].to_string())
