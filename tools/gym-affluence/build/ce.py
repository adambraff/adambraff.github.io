import pandas as pd,numpy as np,glob
F=[];S=[]
fs=[f for y in (23,24,25) for f in sorted(glob.glob(f'bls/intrvw{y}/fmli*.csv'))]
seen={}
for f in fs:
    q=f.split('fmli')[1][:3]
    seen[q]=f   # later file (non-x) for overlapping quarter? keep one per quarter
print(seen)
for q,f in seen.items():
    d=pd.read_csv(f,usecols=['NEWID','FINLWT21','FINCBTXM','FAM_SIZE','AGE_REF','QINTRVYR','QINTRVMO','BLS_URBN','EDUC_REF'],dtype={'NEWID':str});d['q']=q;F.append(d)
for y in (23,24,25):
    s=pd.read_csv(f'bls/intrvw{y}/expn{y}/sub{y}.csv',dtype={'NEWID':str,'QYEAR':str});S.append(s)
F=pd.concat(F);S=pd.concat(S).drop_duplicates()
F['NEWID']=F.NEWID.str.zfill(8);S['NEWID']=S.NEWID.str.zfill(8)
print(len(F),F.NEWID.duplicated().sum(),S.QYEAR.unique(),S.S17CODEA.dtype)
F=F.drop_duplicates('NEWID')
h=S[(S.S17CODEA.astype(float)==830)].copy()
print(h.S17GFTCA.value_counts().to_dict(),h.SUBEXPX_.value_counts().to_dict(),h.SUBMO.astype(str).value_counts().head(8).to_dict())
h=h[h.S17GFTCA.astype(float)==1]
m=h[h.SUBMO.astype(float)==13].groupby('NEWID').SUBEXPX.agg(['sum','count','max'])
F['any']=F.NEWID.isin(h.NEWID); F=F.merge(m,left_on='NEWID',right_index=True,how='left')
F.to_pickle('ce.pkl')
w=F.FINLWT21
def wq(v,w,q):
    o=np.argsort(v.values);v=v.values[o];w=w.values[o];c=np.cumsum(w)/w.sum();return v[np.searchsorted(c,q)]
b=[-1e9,30e3,50e3,75e3,100e3,150e3,200e3,300e3,1e12];lab=['<30','30-50','50-75','75-100','100-150','150-200','200-300','300+']
F['inc']=pd.cut(F.FINCBTXM,b,labels=lab,right=False)
for l,g in F.groupby('inc',observed=True):
    p=g[g['sum'].notna()&(g['sum']>0)]
    print(l,len(g),'any%',round(100*np.average(g['any'],weights=g.FINLWT21),1),'n_monthly',len(p),'q25/50/75/90',[wq(p['sum'],p.FINLWT21,q) for q in(.25,.5,.75,.9)], '%>=100',round(100*np.average(p['sum']>=100,weights=p.FINLWT21),1),'mean',round(np.average(p['sum'],weights=p.FINLWT21)))
P=F[F['sum']>0].copy();P['pb']=pd.cut(P['sum'],[0,20,35,60,100,150,250,1e9],right=False)
print('all median inc',wq(F.FINCBTXM,w,.5),'share200',np.average(F.FINCBTXM>=2e5,weights=w))
n=F[~F['any']];print('nonpayers',wq(n.FINCBTXM,n.FINLWT21,.5),np.average(n.FINCBTXM>=2e5,weights=n.FINLWT21))
for l,g in P.groupby('pb',observed=True): print(l,len(g),'med inc',round(wq(g.FINCBTXM,g.FINLWT21,.5)),'q25,75',[round(wq(g.FINCBTXM,g.FINLWT21,q)) for q in(.25,.75)],'>=200K',round(100*np.average(g.FINCBTXM>=2e5,weights=g.FINLWT21),1),'<75K',round(100*np.average(g.FINCBTXM<75e3,weights=g.FINLWT21),1),'fam',round(np.average(g.FAM_SIZE,weights=g.FINLWT21),2))
