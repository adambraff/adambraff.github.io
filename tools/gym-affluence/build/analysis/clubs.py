"""Clean club list, measure surroundings, decompose affluence, match markets and retail sites. Writes out/clubs.parquet and out/geo.json."""
import pandas as pd,numpy as np,json,os
from scipy.spatial import cKDTree
from collections import Counter
bg=pd.read_parquet('out/bg.parquet');NAT=100*bg.h200.sum()/bg.hh.sum()
def xyz(la,lo):
    la,lo=np.radians(np.asarray(la,float)),np.radians(np.asarray(lo,float));return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]*3958.8
X=xyz(bg.lat,bg.lon);T=cKDTree(X);V=bg[['hh','h150','h200','adults','work','jobs','hi','odm','ods','hhm','h200m']].values.astype(float);V[:,9:]**=2
O={}
# ---------- replication of the published tract-based table ----------
old=pd.read_pickle('clubs.pkl');rep={}
for c in('Equinox','Life Time','24 Hour Fitness','Planet Fitness'):
    g=old[old.chain==c];rep[c]=[round(100*g.ms.mean()-13.36,1),round(100*(g.s3-g.ms).mean(),1),round(100*g.s3.mean(),1),int(old[old.chain==c].cbsa.isna().sum())]
b=pd.read_pickle('B.pkl').loc['Whole Foods'];rep['Whole Foods']=[round(100*b.ms-13.36,1),round(100*(b.s3-b.ms),1),round(100*b.s3,1),None];O['replication']=rep
# ---------- club list ----------
C=old[['chain','name','city','stt','lat','lon']].rename(columns=dict(stt='st')).copy();C['src']=np.where(C.chain=='Planet Fitness','Overture Maps 2026-12-16','chain locator via All the Places 2026-12-12')
log=[('Clubs in the original list',len(C))]
cr=pd.DataFrame(json.load(open('prices/crunch.json')));f=[x for x in json.load(open('atp/crunch_fitness.geojson'))['features']];pos={x['properties']['ref']:x['geometry']['coordinates'] for x in f if x.get('geometry')}
cr['lon']=cr.ref.map(lambda r:pos.get(r,[np.nan]*2)[0]);cr['lat']=cr.ref.map(lambda r:pos.get(r,[np.nan]*2)[1])
notopen=cr[(cr.status.notna()&(cr.status!='open'))|cr.error.notna()] if 'error' in cr else cr[cr.status!='open']
k=lambda d:d.lat.round(5).astype(str)+d.lon.round(5).astype(str);m=(C.chain=='Crunch Fitness')&k(C).isin(k(notopen));C=C[~m];log.append(('Crunch clubs not yet open, removed',-int(m.sum())))
ol=pd.DataFrame(json.load(open('prices/onelife.json')));ol['soonflag']=ol.soon.fillna(False).astype(bool)
ol=ol[ol.lat.notna()].copy();ol['has']=ol.plans.map(lambda p:bool(p) if isinstance(p,list) else False);drop=ol[~ol.has];ol=ol[ol.has]
C=pd.concat([C,pd.DataFrame(dict(chain='Onelife Fitness',name=ol.url.str.split('/').str[-1].str.replace('-',' ').str.title(),city=ol.addressLocality,st=ol.addressRegion,lat=ol.lat,lon=ol.lon,src='club pages 2026-12-27'))]);log+= [('Onelife clubs added (clubs with a published price)',len(ol)),('Onelife pages without a price, left out',-len(drop))]
r=pd.read_parquet('overture_retail.parquet');R=[]
for s,n in {'whole_foods':'Whole Foods','trader_joes_us':"Trader Joe's",'starbucks_us':'Starbucks','target_us':'Target','dollar_general':'Dollar General','costco_ca_gb_us':'Costco','lululemon_ca_us':'Lululemon','aldi_sud_us':'Aldi','kroger_us':'Kroger','petsmart':'PetSmart','best_buy':'Best Buy'}.items():
    for z in json.load(open(f'atp/{s}.geojson'))['features']:
        q=z.get('geometry');p=z['properties']
        if q and p.get('addr:country') in('US',None) and str(p.get('shop','')) not in('fuel','optician','pharmacy') and p.get('amenity') not in('fuel','pharmacy','charging_station'): R.append((n,q['coordinates'][1],q['coordinates'][0]))
wm=r[r.name.isin(['Walmart','Walmart Supercenter','Walmart Neighborhood Market'])&(r.cf>=.7)&(r.os.isna()|(r.os=='open'))];R+=[('Walmart',a,b) for a,b in zip(wm.lat,wm.lon)]
R=pd.DataFrame(R,columns=['chain','lat','lon']);R=R[R.lat.between(18,72)&R.lon.between(-180,-65)]
def dedupe(d,lim):
    P=xyz(d.lat,d.lon);dead=set()
    for a,b in sorted(cKDTree(P).query_pairs(lim)):
        if a not in dead: dead.add(b)
    return d.iloc[[i for i in range(len(d)) if i not in dead]]
R=pd.concat([dedupe(g,.2) for _,g in R.groupby('chain')]).reset_index(drop=True);C=C.reset_index(drop=True)
Cn=len(C);C=pd.concat([dedupe(g,.3 if n=='Planet Fitness' else .01 if n=='Equinox' else .1) for n,g in C.groupby('chain')]).reset_index(drop=True);log+=[('Duplicate locations removed',len(C)-Cn),('Clubs used',len(C))];O['exclusions']=log
def measure(D):
    P=xyz(D.lat,D.lon);d,nn=T.query(P);D=D[d<25].copy().reset_index(drop=True);P=xyz(D.lat,D.lon);d,nn=T.query(P)
    for q in(1,3,5):
        S=np.zeros((len(P),V.shape[1]));fb=np.zeros(len(P),bool)
        for i,j in enumerate(T.query_ball_point(P,q)):
            S[i]=V[j].sum(0) if j else 0
            if S[i,0]<50: S[i]=V[nn[i]];fb[i]=True
        D[f's{q}']=100*S[:,2]/np.maximum(S[:,0],1);D[f'hh{q}']=S[:,0];D[f'n200_{q}']=S[:,2];D[f'fb{q}']=fb
        if q==3:
            D['s150']=100*S[:,1]/np.maximum(S[:,0],1);D['n150']=S[:,1];D['adults']=S[:,3];D['jobs']=S[:,5];D['hijobs']=S[:,6];D['jpw']=S[:,5]/np.maximum(S[:,4],1);D['cs']=100*S[:,8]/np.maximum(S[:,7],1)
            p=S[:,2]/np.maximum(S[:,0],1);D['moe']=100*np.sqrt(np.maximum(S[:,10]-p**2*S[:,9],S[:,10]*.25))/np.maximum(S[:,0],1)
    for c in('cbsa','cbn','county','kind'): D[c]=bg[c].values[nn]
    return D
C=measure(C);R=measure(R)
M=bg.dropna(subset=['cbsa']).groupby('cbsa')[['hh','h150','h200','adults','jobs','ods','odm']].sum();ms=100*M.h200/M.hh;mc=100*M.ods/M.odm
Co=bg.groupby('county')[['hh','h200']].sum();cs=100*Co.h200/Co.hh
for D in(C,R): D['ms']=D.cbsa.map(ms);D['mcs']=D.cbsa.map(mc);D['cos']=D.county.map(cs)
# percentile of the club's three-mile share among its metro's households
S3=np.array([V[j][:,[0,2]].sum(0) for j in T.query_ball_point(X,3)]);bg['s3']=100*S3[:,1]/np.maximum(S3[:,0],1)
C['pct']=np.nan
for m,g in C.dropna(subset=['cbsa']).groupby('cbsa'):
    z=bg[bg.cbsa==m];o=np.argsort(z.s3.values);w=np.cumsum(z.hh.values[o])/z.hh.sum();C.loc[g.index,'pct']=100*np.interp(g.s3,z.s3.values[o],w)
bg[['cbsa','s3']].to_parquet('out/bgs3.parquet')
def dec(g,q='s3'):
    m=g[g.ms.notna()];n=len(m);L=m[q].mean();Mm=m.ms.mean();d=m[q]-m.ms;se=d.groupby(m.cbsa).agg(['sum','size']);k=len(se);r=se['sum']-d.mean()*se['size'];cl=np.sqrt((r**2).sum()*k/max(k-1,1))/n
    x=g[g.ms.isna()];return dict(n=len(g),nm=n,out=len(x),metros=k,metro=round(Mm,2),local=round(L,2),gap=round(d.mean(),2),gapse=round(cl,2),med=round(m[q].median(),1),p25=round(m[q].quantile(.25),1),p75=round(m[q].quantile(.75),1),p5=round(m[q].quantile(.05),1),p95=round(m[q].quantile(.95),1),gapc=round(float(pd.concat([d,x[q]-x.cos]).mean()),2))
FMT={'Equinox':'Full-size','Life Time':'Full-size','24 Hour Fitness':'Full-size','LA Fitness':'Full-size',"Gold's Gym":'Full-size','Onelife Fitness':'Full-size','Planet Fitness':'Low-price','Crunch Fitness':'Low-price','EoS Fitness':'Low-price','VASA Fitness':'Low-price','Anytime Fitness':'Small 24-hour','Snap Fitness':'Small 24-hour'}
C['fmt']=C.chain.map(FMT).fillna('Studio');O['nat']=round(NAT,2)
rows=[]
for D,b in((C,0),(R[~R.chain.isin(['Aldi','Kroger','PetSmart','Best Buy'])],1)):
    for c,g in D.groupby('chain'):
        e=dict(c=c,b=b,f=FMT.get(c,'Studio') if not b else 'Retailer',**dec(g));e['r1']=[dec(g,'s1')[k] for k in('local','gap')];e['r5']=[dec(g,'s5')[k] for k in('local','gap')];e['com']=round(g.cs.mean(),2);e['jpw']=round(g.jpw.median(),2);e['fb']=int(g.fb3.sum());rows.append(e)
O['chains']=sorted(rows,key=lambda r:-r['gap'])
pd.DataFrame([{k:(v if not isinstance(v,list) else json.dumps(v)) for k,v in r.items()} for r in O['chains']]).to_csv('out/chain_benchmarks.csv',index=False)
# ---------- same-market comparisons ----------
def pair(D,a,b,k,q='s3'):
    g=D[D.cbsa.notna()&D.chain.isin([a,b])].groupby(['cbsa','chain'])[q].agg(['mean','size']).unstack()
    g=g.dropna();g=g[(g['size'][a]>=k)&(g['size'][b]>=k)];return g
rng=np.random.default_rng(3)
def match(a,b,D=C):
    na,nb=D[(D.chain==a)&D.ms.notna()],D[(D.chain==b)&D.ms.notna()];out=dict(a=a,b=b,na=len(na),nb=len(nb),national=round(na.s3.mean()-nb.s3.mean(),2),by={})
    for k in(1,3,5):
        g=pair(D,a,b,k)
        if not len(g): continue
        d=(g['mean'][a]-g['mean'][b]);w=(g['size'][a]+g['size'][b]).astype(float);na2=na[na.cbsa.isin(g.index)];nb2=nb[nb.cbsa.isin(g.index)]
        kept=na2.s3.mean()-nb2.s3.mean();bs=[d.values[i].mean() for i in(rng.integers(0,len(d),len(d)) for _ in range(2000))]
        out['by'][k]=dict(metros=len(d),sa=len(na2),sb=len(nb2),equal=round(d.mean(),2),lo=round(np.percentile(bs,2.5),2),hi=round(np.percentile(bs,97.5),2),pooled=round(np.average(d,weights=w),2),shared_market_raw=round(kept,2),median=round(d.median(),2),wins=int((d>0).sum()),rows=[[bg.cbn[bg.cbsa==m].iloc[0],round(x,2),int(g['size'][a][m]),int(g['size'][b][m]),round(g['mean'][a][m],1),round(g['mean'][b][m],1)] for m,x in d.sort_values(ascending=False).items()])
    return out
prs=[('Equinox','Life Time'),('Life Time','Planet Fitness'),('Club Pilates','Orangetheory'),('Crunch Fitness','Planet Fitness'),('Onelife Fitness','Life Time'),('Onelife Fitness','Planet Fitness')]
O['pairs']=[match(a,b) for a,b in prs]
mm=[]
for p in O['pairs']:
    for k,v in p['by'].items(): mm.append(dict(chain_a=p['a'],chain_b=p['b'],national_difference=p['national'],minimum_clubs=k,**{x:y for x,y in v.items() if x!='rows'}))
pd.DataFrame(mm).to_csv('out/matched_comparisons.csv',index=False)
# probability that a club of chain A has a richer neighborhood than a club of chain B in the same metro
ch=[r['c'] for r in O['chains'] if not r['b']];MX={}
from itertools import combinations
for a,b in combinations(ch,2):
    vals=[];n=0
    A=C[(C.chain==a)&C.cbsa.notna()].groupby('cbsa').s3.apply(np.array);Bq=C[(C.chain==b)&C.cbsa.notna()].groupby('cbsa').s3.apply(np.array)
    for m in A.index.intersection(Bq.index):
        if len(A[m])>=3 and len(Bq[m])>=3: d=A[m][:,None]-Bq[m][None];vals.append(((d>0)+.5*(d==0)).mean())
    if len(vals)>=3: bs=[np.mean(np.array(vals)[rng.integers(0,len(vals),len(vals))]) for _ in range(500)];MX[f'{a}|{b}']=[round(100*float(np.mean(vals)),1),len(vals),round(100*np.percentile(bs,2.5)),round(100*np.percentile(bs,97.5))]
O['matrix']=MX;O['order']=ch
# rivals within three miles
P=xyz(C.lat,C.lon);tr=cKDTree(P);cc=C.chain.values;ff=C.fmt.values;near=np.full(len(C),np.nan);same=near.copy();rn=[None]*len(C);cnt=np.zeros((len(C),4),int);fi={f:i for i,f in enumerate(['Full-size','Low-price','Small 24-hour','Studio'])}
for i,(d,j) in enumerate(zip(*tr.query(P,60))):
    ok=[(x,y) for x,y in zip(d,j) if y!=i and np.isfinite(x)];o=next(((x,y) for x,y in ok if cc[y]!=cc[i]),None);s=next((x for x,y in ok if cc[y]==cc[i]),np.nan);same[i]=s
    if o: near[i],rn[i]=o[0],cc[o[1]]
for i,j in enumerate(tr.query_ball_point(P,3)):
    for y in j:
        if y!=i: cnt[i,fi[ff[y]]]+=1
C['near']=near;C['rival']=rn;C['same']=same
for f,i in fi.items(): C['c_'+f]=cnt[:,i]
def cover(a,b):
    A=C[C.chain==a];Bq=C[C.chain==b];x=np.isfinite(cKDTree(P[Bq.index]).query(P[A.index],distance_upper_bound=3)[0]).mean();return round(100*x,1)
O['overlap']={f'{a}|{b}':[cover(a,b),cover(b,a)] for a,b in prs}
# ---------- matched commercial sites ----------
site=dedupe(pd.concat([R[['lat','lon']]]).reset_index(drop=True),.25).reset_index(drop=True);site['chain']='site';site=measure(site);site['ms']=site.cbsa.map(ms);site=site[site.cbsa.notna()].reset_index(drop=True)
Q=lambda D:np.c_[np.log(D.hh3+100),np.log(D.jobs+100)]
bal=[]
C['mb']=np.nan;C['mj']=np.nan;C['mh']=np.nan
SG={m:(g,Q(g)) for m,g in site.groupby('cbsa')}
for i,r_ in C[C.cbsa.notna()].iterrows():
    if r_.cbsa not in SG: continue
    g,z=SG[r_.cbsa];q=Q(C.loc[[i]]);d=np.abs(z-q).max(1);far=np.linalg.norm(xyz(g.lat,g.lon)-P[i],axis=1)>.25;ok=np.where((d<.35)&far)[0]
    if len(ok)>=5: ok=ok[np.argsort(d[ok])[:20]];C.loc[i,['mb','mj','mh']]=[g.s3.values[ok].mean(),g.jobs.values[ok].mean(),g.hh3.values[ok].mean()]
sr=[]
for c,g in C.groupby('chain'):
    x=g[g.mb.notna()];n=g.cbsa.notna().sum();d=x.s3-x.mb;k=d.groupby(x.cbsa).agg(['sum','size']);r1=k['sum']-d.mean()*k['size'];se=np.sqrt((r1**2).sum())/max(len(x),1)
    sr.append(dict(c=c,n=int(n),matched=len(x),gap=round(d.mean(),2),se=round(se,2),metro_gap=round((x.s3-x.ms).mean(),2),jobs_ratio=round(float(np.exp((np.log(x.jobs+100)-np.log(x.mj+100)).mean())),2),hh_ratio=round(float(np.exp((np.log(x.hh3+100)-np.log(x.mh+100)).mean())),2)))
O['sites']=sr;O['nsites']=len(site);pd.DataFrame(sr).to_csv('out/matched_retail_sites.csv',index=False)
C.to_parquet('out/clubs.parquet');R.to_parquet('out/retail.parquet')
O['metro']={m:[round(float(ms[m]),2),int(M.hh[m]),int(M.h200[m]),int(M.h150[m])] for m in M.index}
json.dump(O,open('out/geo.json','w'),default=float)
print(rep);print(log);print(O['nat'],len(site))
for r in O['chains']: print(r['c'],r['n'],r['out'],r['metros'],'metro',r['metro'],'local',r['local'],'gap',r['gap'],'±',r['gapse'],'county-incl',r['gapc'],'1mi',r['r1'],'5mi',r['r5'],'com',r['com'],'jpw',r['jpw'],'fb',r['fb'])
for p in O['pairs']: print(p['a'],p['b'],p['national'],{k:{x:y for x,y in v.items() if x!='rows'} for k,v in p['by'].items()})
print(O['overlap']);print(pd.DataFrame(sr).to_string())
