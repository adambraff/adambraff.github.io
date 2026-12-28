import pandas as pd,numpy as np,json
rng=np.random.default_rng(7);out={}
F=pd.read_pickle('ce.pkl');F['cu']=F.NEWID.str[:7];w='FINLWT21'
def boot(d,v,B=800):
    cu,k=np.unique(d.cu,return_inverse=True);N=np.bincount(k,d[w]*v);D=np.bincount(k,d[w]);r=[]
    for _ in range(B): s=rng.integers(0,len(cu),len(cu));r.append(N[s].sum()/D[s].sum())
    return [round(100*x,1) for x in np.percentile(r,[2.5,97.5])]
P=F[F['sum']>0].copy();avg=lambda g,v:round(100*np.average(v,weights=g[w]),1)
ib=[-1e12,5e4,1e5,2e5,1e12]
def row(l,g):
    c=pd.cut(g.FINCBTXM,ib,right=False,labels=False);return dict(l=l,n=int(g.cu.nunique()),cls=[avg(g,c==i) for i in range(4)],ci=boot(g,(g.FINCBTXM>=2e5).astype(float)))
b=[0,20,35,60,100,150,250,1e9];L=['Under $20','$20–34','$35–59','$60–99','$100–149','$150–249','$250 or more']
P['pb']=pd.cut(P['sum'],b,right=False,labels=L)
out['stack']=[row('No gym',F[~F['any']])]+[row(l,P[P.pb==l]) for l in L]
out['all']=row('All',F)
P['p5']=pd.cut(P['sum'],[0,35,60,100,250,1e9],right=False,labels=False)
bb=[-1e12,3e4,5e4,75e3,1e5,1.5e5,2e5,3e5,1e12];bl=['Under $30K','$30–50K','$50–75K','$75–100K','$100–150K','$150–200K','$200–300K','$300K or more']
def wmed(v,ww):
    o=np.argsort(v.values);c=np.cumsum(ww.values[o])/ww.sum();return float(v.values[o][np.searchsorted(c,.5)])
out['pay']=[];out['join']=[]
for i,l in enumerate(bl):
    g=F[(F.FINCBTXM>=bb[i])&(F.FINCBTXM<bb[i+1])];p=P[(P.FINCBTXM>=bb[i])&(P.FINCBTXM<bb[i+1])]
    out['pay'].append(dict(l=l,n=int(p.cu.nunique()),med=wmed(p['sum'],p[w]),seg=[avg(p,p.p5==j) for j in range(5)]))
    out['join'].append(dict(l=l,n=int(g.cu.nunique()),v=avg(g,g['any']),ci=boot(g,g['any'].astype(float))))
R=P[P.FINCBTXM>=2e5];out['rich']=[avg(R,R.p5==j) for j in range(5)]
r=pd.read_pickle('atus.pkl');x=r[r.TUYEAR.between(2022,2025)&(r.inc>0)];out['diary']=[]
for lo,hi,l in[(1,8,'Under $30K'),(9,11,'$30–50K'),(12,13,'$50–75K'),(14,14,'$75–100K'),(15,15,'$100–150K'),(16,16,'$150K or more')]:
    d=x[x.inc.between(lo,hi)];p=np.average(d.gym,weights=d.w);n=d.w.sum()**2/(d.w**2).sum();e=1.96*np.sqrt(p*(1-p)/n);out['diary'].append(dict(l=l,n=len(d),v=round(100*p,1),ci=[round(100*(p-e),1),round(100*(p+e),1)]))
A=pd.read_pickle('A.pkl');B=pd.read_pickle('B.pkl');t=pd.read_pickle('t.pkl');out['nat']=round(100*t.h200.sum()/t.hh.sum(),1)
f=lambda A,k:[dict(c=c,n=int(v.n),st=int(v.states),v=[round(100*v[q],1) for q in('ss','ms','s3','s1')],b=k) for c,v in A.iterrows()]
out['chains']=sorted(f(A,0)+f(B,1),key=lambda d:-d['v'][2])
price={'Planet Fitness':(15,25),'Crunch Fitness':(10,37),'Anytime Fitness':(35,50),'LA Fitness':(30,50),'24 Hour Fitness':(25,65),"Gold's Gym":(30,120),'Life Time':(160,350),'Equinox':(200,350),'Orangetheory':(59,169),'F45':(60,200),'Pure Barre':(69,309)}
out['price']=[dict(c=c,lo=a,hi=b,x=round(100*A.s3[c],1)) for c,(a,b) in price.items()]
q=[(np.log((p['lo']*p['hi'])**.5),p['x']) for p in out['price']];print('r log price vs affluence',np.corrcoef(*zip(*q))[0,1]);import scipy.stats as s;print(s.spearmanr(*zip(*q)))
C=pd.read_pickle('clubs.pkl')
Mt={'35620':'New York','31080':'Los Angeles','16980':'Chicago','19100':'Dallas–Fort Worth','26420':'Houston','47900':'Washington','12060':'Atlanta','37980':'Philadelphia','14460':'Boston','33460':'Minneapolis–St. Paul','19740':'Denver','38060':'Phoenix','33100':'Miami','41860':'San Francisco–Oakland','42660':'Seattle'}
S=['Planet Fitness','Crunch Fitness','Anytime Fitness','LA Fitness','24 Hour Fitness','Orangetheory','Club Pilates','Life Time','Equinox']
out['mc']=S;out['metros']={}
for k,n in Mt.items():
    z=t[(t.cbsa==k)&(t.hh>0)];c=C[(C.cbsa==k)&C.chain.isin(S)]
    share=z.h200.sum()/z.hh.sum()
    out['metros'][n]=dict(s=round(100*share,1),t=[[round(a,3),round(b,3),int(h),int(round(100*g/h))] for a,b,h,g in zip(z.INTPTLAT,z.INTPTLONG,z.hh,z.h200)],c=[[round(a,4),round(b,4),S.index(ch),round(100*s3,1),str(nm)] for a,b,ch,s3,nm in zip(c.lat,c.lon,c.chain,c.s3,c.name)],m={ch:[int(len(q)),round(100*q.s3.mean(),1)] for ch,q in c.groupby('chain')})
    print(n,len(z),out['metros'][n]['s'],out['metros'][n]['m'])
s=json.dumps(out,ensure_ascii=False,separators=(',',':'));open('data.json','w').write(s);print(len(s))
for k in('all','stack','pay','rich','join','diary','nat','chains'): print(k,out[k])
C[['chain','name','city','st','lat','lon','s1','s3','ms','ss']].round(4).rename(columns=dict(s1='share_200k_1mi',s3='share_200k_3mi',ms='share_200k_metro',ss='share_200k_state')).to_csv('clubs.csv',index=False)
