"""Gym visits on the diary day: American Time Use Survey, 2022-2025. Writes out/atus.json."""
import pandas as pd,numpy as np,json
r=pd.read_csv('bls/atusresp_0325.dat',usecols=['TUCASEID','TUYEAR','TUFNWGTP']);a=pd.read_csv('bls/atusact_0325.dat',usecols=['TUCASEID','TEWHERE'])
c=pd.read_csv('bls/atuscps_0325.dat',usecols=['TUCASEID','TULINENO','HEFAMINC']);c=c[c.TULINENO==1];assert c.TUCASEID.is_unique and r.TUCASEID.is_unique
r=r[r.TUYEAR.between(2022,2025)].merge(c,on='TUCASEID');r['gym']=r.TUCASEID.isin(a[a.TEWHERE==31].TUCASEID);miss=int((r.HEFAMINC<=0).sum());r=r[r.HEFAMINC>0];o=[]
for lo,hi,l in[(1,8,'Under $30K'),(9,11,'$30–50K'),(12,13,'$50–75K'),(14,14,'$75–100K'),(15,15,'$100–150K'),(16,16,'$150K or more')]:
    d=r[r.HEFAMINC.between(lo,hi)];p=np.average(d.gym,weights=d.TUFNWGTP);n=d.TUFNWGTP.sum()**2/(d.TUFNWGTP**2).sum();o.append(dict(l=l,n=len(d),v=round(100*p,2),se=round(100*np.sqrt(p*(1-p)/n),2)))
json.dump(dict(rows=o,n=len(r),missing_income=miss),open('out/atus.json','w'));print(o,len(r),miss)
