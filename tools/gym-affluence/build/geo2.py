exec(open('geo.py').read().split("o=np.argsort(t.s3.values)")[0].replace("(\"Gold's","(\"Gold's"))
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
