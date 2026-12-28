import pandas as pd,numpy as np
r=pd.read_csv('bls/atusresp_0325.dat',usecols=lambda c:c in('TUCASEID','TUYEAR','TUFNWGTP','TU20FWGT'))
a=pd.read_csv('bls/atusact_0325.dat',usecols=['TUCASEID','TEWHERE','TUACTDUR24','TRCODEP'])
c=pd.read_csv('bls/atuscps_0325.dat',usecols=['TUCASEID','TULINENO','HEFAMINC','HUFAMINC','HXFAMINC','PRTAGE'])
c=c[c.TULINENO==1]
g=a[a.TEWHERE==31];print(len(g),g.TRCODEP.value_counts().head(5).to_dict())
r=r.merge(c,on='TUCASEID');r['gym']=r.TUCASEID.isin(g.TUCASEID)
r['w']=np.where(r.TUYEAR==2020,r.TU20FWGT,r.TUFNWGTP)
r['inc']=np.where(r.TUYEAR>=2010,r.HEFAMINC,r.HUFAMINC)
r.to_pickle('atus.pkl')
print(r.groupby('TUYEAR').apply(lambda d:round(100*np.average(d.gym,weights=d.w),1)).to_dict())
x=r[r.TUYEAR.between(2022,2025)&(r.inc>0)]
for lo,hi,l in[(1,8,'<30'),(9,11,'30-50'),(12,13,'50-75'),(14,14,'75-100'),(15,15,'100-150'),(16,16,'150+')]:
    d=x[x.inc.between(lo,hi)];p=np.average(d.gym,weights=d.w);neff=d.w.sum()**2/(d.w**2).sum();print(l,len(d),int(d.gym.sum()),round(100*p,2),'+/-',round(196*np.sqrt(p*(1-p)/neff),2))
