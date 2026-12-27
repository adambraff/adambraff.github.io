"""Scores the race, fits the published formula at every origin, adds births, ranges and the archived-edition check."""
from best import *
P=pd.read_pickle(OUT+'best_race.pkl');O1=range(1985,2000);O2=range(2005,2023);rng=np.random.default_rng(3);out={}
ae=lambda k,Os:np.array([[np.nanmean([abs(P[o,h][k][i]-(TF[i,yi(o+h)]-TF[i,yi(o)])) for o in Os if (o,h) in P]) for h in H] for i in range(nC)])
Kk=['same','trend','damped','r_own','r_ages','r_near','r_eco','g_near','g_eco','mix'];T1={k:ae(k,O1) for k in Kk};T2={k:ae(k,O2) for k in Kk}
def ci(T,a,b):
    d=(T[a]-T[b]).mean(1);return [round(float(z),4) for z in(d.mean(),*np.percentile([d[rng.integers(0,nC,nC)].mean() for _ in range(4000)],[2.5,97.5]))]
for nm,T in(('sel',T1),('test',T2)):
    out[nm]={k:[round(float(T[k].mean()),4)]+[round(float(z),4) for z in T[k].mean(0)] for k in Kk};out[nm+'_ci']={f'{a}-{b}':ci(T,a,b) for a,b in(('g_near','r_own'),('mix','r_own'),('g_eco','g_near'),('r_eco','r_near'),('r_own','trend'),('r_own','damped'),('r_own','same'))};print(nm,out[nm+'_ci'])
lowm=TF[:,yi(2005)]<2.5;print('test low/high',{k:(round(T2[k][lowm].mean(),3),round(T2[k][~lowm].mean(),3)) for k in Kk})
# published formula at every origin
OR=range(1970,2024);CO={};FC={}
for o in OR:
    for h in H:
        if o-h-1960<5:continue
        p,b,c=fitr('own',h,o,True);CO[o,h]=[c]+list(b);FC[o,h]=p
E={(o,h):FC[o,h]-(TF[:,yi(o+h)]-TF[:,yi(o)]) for (o,h) in FC if o+h<=2023}
band=lambda x:np.digitize(x,[1.8,3.0])    # ranges are set separately for low, middle and high starting rates
QT={};cov=[]
for o in range(1985,2024):
    for h in H:
        q=[]
        for g_ in range(3):
            z=np.concatenate([np.abs(E[a,h])[band(TF[:,yi(a)])==g_] for a in range(max(1970,o-h-14),o-h+1) if (a,h) in E]);q.append(float(np.quantile(z,.8)) if len(z)>=30 else np.nan)
        for g_ in(1,0,2):
            if np.isnan(q[g_]):q[g_]=np.nanmax(q)
        QT[o,h]=q
        if o+h<=2023 and o>=2005:
            G=band(TF[:,yi(o)]);hit=np.abs(E[o,h])<=np.array(q)[G];cov+= [(h,g,x) for g,x in zip(G,hit)]
cv=pd.DataFrame(cov,columns=['h','g','x']);print('coverage',cv.x.mean().round(3),cv.groupby('g').x.mean().round(3).to_dict(),cv.groupby('h').x.mean().round(2).to_dict())
out['cov']=[round(100*cv.x.mean())]+[round(100*z) for z in cv.groupby('g').x.mean()]
# births
def women(o):
    j=yi(o);c5=np.clip(WO[:,j,1:]/WO[:,j-5,:-1],.8,1.25);w0=WO[:,j];w5=np.hstack([w0[:,:1],w0[:,:-1]*c5]);w10=np.hstack([w5[:,:1],w5[:,:-1]*c5]);return w0,w5,w10
RT={}
for o in range(1985,2024):
    a=AS[:,yi(o)];w=[(a*z[:,2:]).sum(1) for z in women(o)];RT[o]=(w[1]/w[0],w[2]/w[0])
def rat(o,h):
    a,b=RT[o];return a**(h/5) if h<=5 else a**(1-(h-5)/5)*b**((h-5)/5)
B2={k:[] for k in('same','trend','rate','formula','women')};qb=[]
for o in O2:
    for h in H:
        if o+h>2023:continue
        j,t=yi(o),yi(o+h);b0=BI[:,j];tr=BI[:,j]*(BI[:,j]/BI[:,j-5])**(h/5);tf=np.maximum(.4,TF[:,j]+FC[o,h]);f=b0*tf/TF[:,j]*rat(o,h);r1=b0*tf/TF[:,j];r2=b0*rat(o,h)
        for k,v in(('same',b0),('trend',tr),('rate',r1),('women',r2),('formula',f)):B2[k].append((h,100*np.abs(v/BI[:,t]-1)))
out['births']={k:[round(float(np.mean([z for _,z in v])),2)]+[round(float(np.mean([z for hh,z in v if hh==h])),2) for h in H] for k,v in B2.items()};print('births % miss',{k:(v[0],v[5],v[10]) for k,v in out['births'].items()})
# ranges for births: 80% of earlier absolute log errors, same bands
EB={}
for o in range(1985,2023):
    for h in H:
        if o+h<=2023:EB[o,h]=np.abs(np.log(BI[:,yi(o)]*np.maximum(.4,TF[:,yi(o)]+FC[o,h])/TF[:,yi(o)]*rat(o,h)/BI[:,yi(o+h)]))
QB={};cb=[]
for o in range(1996,2024):
    for h in H:
        q=[]
        for g_ in range(3):
            z=[EB[a,h][band(TF[:,yi(a)])==g_] for a in range(max(1985,o-h-14),o-h+1) if (a,h) in EB];z=np.concatenate(z) if z else np.array([]);q.append(float(np.quantile(z,.8)) if len(z)>=30 else np.nan)
        QB[o,h]=q
        if o>=2005 and o+h<=2023:cb+=list(EB[o,h]<=np.array(q)[band(TF[:,yi(o)])])
print('birth coverage',np.mean(cb),'missing q',sum(np.isnan(q).any() for q in QB.values()));out['covb']=round(100*float(np.mean(cb)))
# archived editions, five-year periods
V=DATA+'/vint/';ID={CR[c]['id']:c for c in CR};per=lambda s:f'{s}-{s+5}';ed=pd.read_pickle(OUT+'ed.pkl');rows=[]
def edition(y):
    if y in(2000,2002,2004):
        e=ed[y];e=e[e.Variant=='Medium'];d=e.pivot_table(index='LocID',columns=e.Time.str[:4].astype(int),values='TFR');last={2000:1995,2002:1995,2004:2000}[y];return d,last
    r=lambda f:pd.read_csv(f'{V}x{y}/data/{f}.txt',sep='\t',encoding='latin-1').set_index('country_code')
    d=r('tfr');c=[k for k in d.columns if k[:4].isdigit()];d=d[c]
    if y in(2012,2015,2017,2019):
        p=r('tfrprojMed');p=p[[k for k in p.columns if k[:4].isdigit()]].apply(pd.to_numeric,errors='coerce');d=d.apply(pd.to_numeric,errors='coerce').combine_first(p)
    d.columns=[int(k[:4]) for k in d.columns];return d.apply(pd.to_numeric,errors='coerce'),{2008:2005,2010:2005,2012:2005,2015:2010,2017:2010,2019:2015}[y]
for y in(2000,2004,2008,2012,2015,2017,2019):   # the archived 2010 package has no projections
    d,L=edition(y);d=d[d.index.isin([k for k,c in ID.items() if c in big])];hist=[s for s in range(1950,L+1,5)]
    M=d[hist].values.astype(float);X_=[];Y_=[]
    f=lambda j:np.c_[M[:,j],M[:,j]**2/10,M[:,j]-M[:,j-1],M[:,j-1]-M[:,j-2]]
    for j in range(2,len(hist)-1):X_.append(f(j));Y_.append(M[:,j+1]-M[:,j])
    A=np.vstack(X_);yy=np.concatenate(Y_);k=~np.isnan(A).any(1)&~np.isnan(yy);j=len(hist)-1;p=ridge(A[k],yy[k],f(j),.001)
    act=np.array([np.mean(TF[cs.index(ID[i]),yi(L+5):yi(L+5)+5]) for i in d.index]);now=np.array([np.mean(TF[cs.index(ID[i]),yi(L):yi(L)+5]) for i in d.index])
    for i,c in enumerate(d.index):rows.append(dict(ed=y,c=ID[c],start=M[i,j],now=now[i],same=abs(M[i,j]-act[i]),trend=abs(2*M[i,j]-M[i,j-1]-act[i]),formula=abs(M[i,j]+p[i]-act[i]),un=abs(d[L+5].values[i]-act[i])))
R_=pd.DataFrame(rows).dropna();m=['same','trend','formula','un'];print(R_.groupby('ed')[m].mean().round(3).assign(n=R_.groupby('ed').size(),revision=(R_.start-R_.now).abs().groupby(R_.ed).mean().round(3)));print(R_[m].mean().round(4));lo=R_[R_.start<2.5];hi=R_[R_.start>=2.5];print('low',lo[m].mean().round(4).to_dict(),'high',hi[m].mean().round(4).to_dict())
bc=lambda q,a,b:(lambda g:[round(float(z),4) for z in((q[a]-q[b]).mean(),*np.percentile([(lambda s:g['s'].values[s].sum()/g['n'].values[s].sum())(rng.integers(0,len(g),len(g))) for _ in range(4000)],[2.5,97.5]))])((q[a]-q[b]).groupby(q.c).agg(s='sum',n='count'))
out['vint']=dict(all=R_[m].mean().round(4).to_dict(),low=lo[m].mean().round(4).to_dict(),high=hi[m].mean().round(4).to_dict(),n=len(R_),ci={k:bc(q,'formula','un') for k,q in(('all',R_),('low',lo),('high',hi))},cit=bc(R_,'formula','same'),ed={int(y):g[m].mean().round(4).to_dict() for y,g in R_.groupby('ed')},rev=round(float((R_.start-R_.now).abs().mean()),3));print(out['vint'])
s4=lambda v:[float(f'{x:.5g}') for x in v]
out['co']={o:[s4(CO[o,h]) for h in H] for o in range(1985,2024)};out['q']={o:[[round(x,3) for x in QT[o,h]] for h in H] for o in range(1985,2024)};out['qb']={o:[[round(x,3) for x in QB[o,h]] for h in H] for o in range(1996,2024)}
out['c']={c:dict(t=[round(float(x),3) for x in TF[i]],r=[[round(float(RT[o][z][i]),3) for z in(0,1)] for o in range(1985,2024)]) for i,c in enumerate(cs)};out['n']=nC
json.dump(out,open(OUT+'best.json','w'));print(os.path.getsize(OUT+'best.json')//1024,'KB')
for c in('KOR','USA','NER','SWE','FRA','ISR'):
    i=cs.index(c);print(c,{(o,h):(round(float(TF[i,yi(o)]),2),round(float(TF[i,yi(o)]+FC[o,h][i]),2),round(float(TF[i,yi(o+h)]),2) if o+h<=2023 else None) for o,h in((2007,10),(2013,10),(2018,5),(2023,5),(2023,10))})
