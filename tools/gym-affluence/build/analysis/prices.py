"""Standardize first-party prices, replicate and extend the Life Time price model. Writes out/prices.csv, out/prices.json."""
import pandas as pd,numpy as np,json,scipy.stats as st
C=pd.read_parquet('out/clubs.parquet');k=lambda la,lo:pd.Series(la).round(4).astype(str)+'|'+pd.Series(lo).round(4).astype(str);C['k']=k(C.lat,C.lon).values
pos={}
for s in('crunch_fitness','eos_fitness_us','vasa_fitness_us','life_time'):
    for f in json.load(open(f'atp/{s}.geojson'))['features']:
        if f.get('geometry'): pos[(s,f['properties']['ref'])]=f['geometry']['coordinates']
CH={'crunch':('Crunch Fitness','crunch_fitness'),'eos':('EoS Fitness','eos_fitness_us'),'vasa':('VASA Fitness','vasa_fitness_us'),'lifetime':('Life Time','life_time'),'onelife':('Onelife Fitness',None)}
P=[];Q=[]
for f,(n,s) in CH.items():
    for x in json.load(open(f'prices/{f}.json')):
        lo,la=(x.get('lon'),x.get('lat')) if f=='onelife' else pos.get((s,x['ref']),(None,None))
        if la is None: continue
        o=dict(chain=n,location_id=str(x['ref'])[-80:],url=x['url'],observed=x['date'],k=k([la],[lo])[0],opened=x.get('opened'),level=x.get('level'),sqft=x.get('sqft'))
        am=' | '.join(x.get('amen') or [])+' | '+' | '.join(x.get('nav') or [])
        if f in('vasa','crunch'): o['pool']='pool' in am.lower() and 'opening' not in am.lower()
        if f=='lifetime' and x.get('nav'): o['outpool']=None
        O=x.get('plans') or [];
        for p in O:
            a,e,d=p.get('annual'),p.get('enroll'),p['dues'];Q.append(dict(**{z:o[z] for z in('chain','location_id','url','observed','k')},product=p['plan'],term=p.get('term'),monthly_dues=d,annual_fee=a,enrollment_fee=e,recurring_processing_fee=p.get('processing'),steady_monthly=None if a is None else round(d+a/12,2),first_year_monthly=None if a is None or e is None else round(d+(a+e)/12,2)))
        # comparable product: cheapest adult, open-ended (or only) single-club plan
        def pick(names,term=None):
            z=[p for p in O if any(p['plan'].lower().startswith(q) for q in names) and (term is None or p.get('term')==term)];return min(z,key=lambda p:p['dues']) if z else None
        b={'crunch':lambda:pick(['base','one crunch'],'Monthly'),'eos':lambda:pick(['will do','will power landmark']),'vasa':lambda:pick(['basic']) or pick(['fitness']),'lifetime':lambda:pick(['starting']),'onelife':lambda:pick(['basic'])}[f]()
        t={'crunch':lambda:pick(['peak results','all crunch'],'Monthly'),'eos':lambda:pick(['will power']),'vasa':lambda:pick(['studio']),'lifetime':lambda:None,'onelife':lambda:pick(['strike'])}[f]()
        if b: o.update(base=b['dues'],annual=b.get('annual'),enroll=b.get('enroll'),product=b['plan'],top=t['dues'] if t else None)
        P.append(o)
P=pd.DataFrame(P).drop_duplicates(['chain','k']);Q=pd.DataFrame(Q)
D=C.merge(P.drop(columns=['chain']).assign(chain=P.chain),on=['chain','k'],how='left');assert len(D)==len(C)
D['steady']=D.base+D.annual/12;D['first']=D.steady+D.enroll/12
Q=Q.merge(C[['chain','k','name','city','st','cbn','s3']],on=['chain','k'],how='inner').drop(columns='k');Q.to_csv('out/prices.csv',index=False)
J={'coverage':[],'dist':{}}
for n in CH.values():
    g=D[D.chain==n[0]];h=g[g.base.notna()];m=g[g.base.isna()]
    J['coverage'].append(dict(c=n[0],clubs=len(g),priced=len(h),fees=int(h.annual.notna().sum()),s_priced=round(h.s3.mean(),1),s_missing=round(m.s3.mean(),1) if len(m) else None,lo=float(h.base.min()),q1=float(h.base.quantile(.25)),med=float(h.base.median()),q3=float(h.base.quantile(.75)),hi=float(h.base.max()),modal=round(100*h.base.value_counts(normalize=True).iloc[0]),sd=round(float(h.base.std()),2)))
L=D[(D.chain=='Life Time')&D.cbsa.notna()&D.base.notna()].copy()
L['age']=2026.99-pd.to_datetime(L.opened).dt.year-pd.to_datetime(L.opened).dt.dayofyear/365;L['lhh']=np.log(L.hh3);L['ljob']=np.log(L.jobs+1);L['lpw']=np.log(L.jpw+.05);L['lsq']=np.log(L.sqft);L['lnear']=np.log1p(L['c_Full-size']);L['lsame']=np.log(np.minimum(L.same,50));L['x']=L.s3/10
def fe(d,xs,y='base'):
    d=d.dropna(subset=xs+[y]);d=d[d.groupby('cbsa').cbsa.transform('size')>=2];g=d.cbsa.values;G=len(set(g))
    w=lambda c:(d[c]-d.groupby('cbsa')[c].transform('mean')).values
    X=np.column_stack([w(c) for c in xs]);Y=w(y);A=np.linalg.inv(X.T@X);b=A@X.T@Y;e=Y-X@b
    S=pd.DataFrame(X*e[:,None]).groupby(g).sum().values;V=A@S.T@S@A*G/(G-1)*(len(d)-1)/(len(d)-X.shape[1]);se=np.sqrt(V[0,0]);tc=st.t.ppf(.975,G-1)
    # wild cluster bootstrap (null imposed), t statistic for first coefficient
    rng=np.random.default_rng(1);Xr=X[:,1:];br=np.linalg.lstsq(Xr,Y,rcond=None)[0] if Xr.shape[1] else None;fr=Xr@br if br is not None else 0*Y;er=Y-fr;ix=pd.factorize(g)[0];t0=abs(b[0]/se);c=0
    for _ in range(999):
        s=rng.choice([-1,1],G)[ix];ys=fr+er*s;bb=A@X.T@ys;ee=ys-X@bb;S=np.zeros((G,X.shape[1]));np.add.at(S,ix,X*ee[:,None]);vv=(A@S.T@S@A*G/(G-1))[0,0];c+=abs(bb[0]/np.sqrt(vv))>=t0
    return dict(b=round(b[0],1),se=round(se,1),lo=round(b[0]-tc*se,1),hi=round(b[0]+tc*se,1),n=len(d),g=G,wild_p=round((c+1)/1000,3)),b
old=L.copy();o=pd.read_pickle('clubs.pkl');o['k']=k(o.lat,o.lon).values;old=old.merge(o[o.chain=='Life Time'][['k','s3','hh3']].rename(columns=dict(s3='os3',hh3='z')) if 'hh3' in o else o[o.chain=='Life Time'][['k','s3','n3']].rename(columns=dict(s3='os3',n3='z')),on='k');old['ox']=old.os3*10;old['lz']=np.log(old.z)
M=[('Neighborhood income only, by census tract',fe(old,['ox'])[0]),('+ household density, by census tract',fe(old,['ox','lz'])[0])]
full=['x','lhh','lpw','age','lsq','lnear','lsame']
sam=L.dropna(subset=full+['base'])
steps=[('Neighborhood income only, by block group',['x']),('+ household density and jobs',['x','lhh','lpw']),('+ club age',['x','lhh','lpw','age']),('+ nearby full-size rivals and own clubs',['x','lhh','lpw','age','lnear','lsame'])]
for n,xs in steps: M.append((n,fe(L,xs)[0]))
M2=[(n,fe(sam,xs)[0]) for n,xs in steps]+[('+ building size',fe(sam,full)[0])]
J['lt_models']=[dict(l=n,**r) for n,r in M];J['lt_const']=[dict(l=n,**r) for n,r in M2]
# leave one metro out
J['loo']=[min((fe(L[L.cbsa!=m],['x'])[0]['b'],m) for m in L.cbsa.value_counts().index[:26])[0],max((fe(L[L.cbsa!=m],['x'])[0]['b'],m) for m in L.cbsa.value_counts().index[:26])[0]]
b=fe(L,['x','age'])[1];J['age_coef']=round(b[1],2)
# metro slopes with partial pooling; richer half minus poorer half
R=[]
for m,g in L.groupby('cbsa'):
    if len(g)<4: continue
    x=g.x-g.x.mean();y=g.base-g.base.mean();s=(x*y).sum()/(x**2).sum();e=y-s*x;se=np.sqrt((e**2).sum()/(len(g)-2)/(x**2).sum());z=g.sort_values('s3');h=len(g)//2
    R.append(dict(cbsa=m,m=g.cbn.iloc[0],n=len(g),lo=int(g.base.min()),hi=int(g.base.max()),s=s,se=se,half=round(z.base.iloc[-h:].mean()-z.base.iloc[:h].mean(),0),mid=len(g)%2))
y=np.array([r['s'] for r in R]);v=np.array([max(r['se'],8)**2 for r in R])
w=1/v;mu=(w*y).sum()/w.sum();Qh=(w*(y-mu)**2).sum();tau=max(0,(Qh-(len(y)-1))/(w.sum()-(w**2).sum()/w.sum()));w=1/(v+tau);mu=(w*y).sum()/w.sum()
for r,a,b_ in zip(R,y,v): q=tau/(tau+b_);r['ps']=round(q*a+(1-q)*mu,1);r['pse']=round(np.sqrt(q*b_),1);r['s']=round(a,1);r['se']=round(r['se'],1)
J['metro_slopes']=sorted(R,key=lambda r:-r['ps']);J['pool']=[round(mu,1),round(np.sqrt(tau),1)]
# original tract ordering for the published half comparisons
H={}
for m,g in old.groupby('cbn'):
    if len(g)>=6: z=g.sort_values('os3');h=len(g)//2;H[m.split(',')[0]]=round(z.base.iloc[-h:].mean()-z.base.iloc[:h].mean())
J['half_replication']=H
# other chains
J['other']=[]
for c in('Crunch Fitness','EoS Fitness'):
    g=D[(D.chain==c)&D.cbsa.notna()&D.base.notna()].copy();g['x']=g.s3/10
    for y_ in('base','steady'): J['other'].append(dict(c=c,y=y_,**fe(g,['x'],y_)[0]))
a=D[D.chain.isin([v[0] for v in CH.values()])&D.cbsa.notna()&D.base.notna()].copy();a['x']=a.s3/10;a['lb']=np.log(a.base);a['cbsa']=a.chain+a.cbsa
r=fe(a,['x'],'lb')[0];J['pooled_log']={**r,**{q:round(fe(a,['x'],'lb')[0][q],3) for q in('b','lo','hi')}}
json.dump(J,open('out/prices.json','w'),default=float);D.drop(columns=['k']).to_parquet('out/clubs_priced.parquet')
pd.DataFrame([dict(outcome='Life Time starting price ($)',sample='all available clubs',**r) for r in J['lt_models']]+[dict(outcome='Life Time starting price ($)',sample='same clubs in every row',**r) for r in J['lt_const']]+[dict(outcome=r['y'],sample=r['c'],l='Neighborhood income only',**{z:r[z] for z in('b','se','lo','hi','n','g','wild_p')}) for r in J['other']]).rename(columns=dict(l='model',b='per_10_points',g='metros')).to_csv('out/price_regressions.csv',index=False)
for z in('coverage','lt_models','lt_const','loo','age_coef','metro_slopes','pool','half_replication','other'): print(z,json.dumps(J[z],default=float))
print(L[['base','age','sqft','x','jpw']].corr().round(2).to_string());print(D[D.chain=='Crunch Fitness'][['base','s3']].corr())
