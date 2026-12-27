# Builds data for tfr-explorer-v3 from UN WPP 2024 and archived WPP editions.
import pandas as pd,numpy as np,json,sys,zipfile,io
from paths import WPP,OUT
U=WPP.rstrip('/');OUT=OUT.rstrip('/')
rd=lambda f,c:pd.concat([x[(x.LocTypeName=='Country/Area')|(x.LocID==900)] for x in pd.read_csv(f'{U}/{f}.csv.gz',usecols=['LocID','ISO3_code','LocTypeName','Location']+c,chunksize=500000,low_memory=False)])
I=rd('WPP2024_Demographic_Indicators_Medium',['Time','TPopulation1July','Births','TFR','MAC','SRB','CNMR','NetMigrations','LEx'])
P=rd('WPP2024_PopulationByAge5GroupSex_Medium',['Time','AgeGrpStart','PopMale','PopFemale']);P=P[(P.Time>=2025)&(P.Time%5==0)]
Fe=rd('WPP2024_Fertility_by_Age5',['Variant','Time','AgeGrpStart','ASFR']);Fe=Fe[(Fe.Time==2025)&(Fe.Variant=='Medium')]
L=rd('WPP2024_Life_Table_Abridged_Medium_2024-2100',['Time','Sex','AgeGrpStart','Lx','Tx','lx']);L=L[L.Time.isin([2027,2097])&(L.Sex!='Total')]
names={'Republic of Korea':'South Korea',"Dem. People's Republic of Korea":'North Korea','Iran (Islamic Republic of)':'Iran','Viet Nam':'Vietnam','United States of America':'United States','Russian Federation':'Russia','Türkiye':'Turkey','United Republic of Tanzania':'Tanzania','Venezuela (Bolivarian Republic of)':'Venezuela','Bolivia (Plurinational State of)':'Bolivia','Syrian Arab Republic':'Syria','Republic of Moldova':'Moldova',"Lao People's Democratic Republic":'Laos','Brunei Darussalam':'Brunei','China, Taiwan Province of China':'Taiwan','China, Hong Kong SAR':'Hong Kong','China, Macao SAR':'Macao','Democratic Republic of the Congo':'DR Congo','Micronesia (Fed. States of)':'Micronesia','State of Palestine':'Palestine','Kosovo (under UNSC res. 1244)':'Kosovo'}
C={}
gI=dict(tuple(I.groupby('LocID')));gP=dict(tuple(P.groupby('LocID')));gF=dict(tuple(Fe.groupby('LocID')));gL=dict(tuple(L.groupby('LocID')))
r=lambda a,n:[round(float(x),n) for x in a]
def surv(t):  # 5-year survivorship: [birth->0-4, 0-4->5-9, ..., 90-94->95-99, 95+->100+ , 100+->100+]
    t=t.sort_values('AgeGrpStart');Lx=t.Lx.values;Tx=t.Tx.values;a=t.AgeGrpStart.values
    L5=np.r_[Lx[0]+Lx[1],Lx[2:]];T=np.r_[Tx[0],Tx[2:]]  # groups 0-4,...,100+
    n=len(L5);s=[L5[0]/5e5]+[L5[i+1]/L5[i] for i in range(n-2)]
    s.append(T[n-1]/T[n-2]);return s  # last: 95+ -> 100+
for k,i in gI.items():
    i=i[i.Time<=2100].sort_values('Time');pop25=i[i.Time==2025].TPopulation1July.iloc[0]
    if pop25<1000:continue
    p=gP[k];q=lambda y,c:p[p.Time==y].sort_values('AgeGrpStart')[c].values
    l=gL[k];f=gF[k].sort_values('AgeGrpStart');f=f[(f.AgeGrpStart>=10)&(f.AgeGrpStart<55)].ASFR.values
    nm=i.Location.iloc[0];iso=i.ISO3_code.iloc[0] if k!=900 else 'WLD'
    s0=[np.array(surv(l[(l.Time==2027)&(l.Sex==x)])) for x in('Male','Female')];s1=[np.array(surv(l[(l.Time==2097)&(l.Sex==x)])) for x in('Male','Female')]
    G=[]
    for lo,hi in((0,5),(5,15)):
        for x,col in((0,'PopMale'),(1,'PopFemale')):
            R=[]
            for kk in range(lo,hi):
                S=s0[x]+(s1[x]-s0[x])*kk/14;A,B=q(2025+5*kk,col),q(2030+5*kk,col);z=np.zeros(21);z[1:13]=(B[1:13]-A[:12]*S[1:13])/5
                R.append(z)
            G.append(r(np.mean(R,0),2 if pop25<20000 else 1))
    C[iso]=dict(g=G,n=names.get(nm,nm),id=int(k),m=r(q(2025,'PopMale'),1),f=r(q(2025,'PopFemale'),1),
      b=r(i.Births,1)[:76] if pop25>20000 else r(i.Births,2)[:76],t=r(i.TFR,2)[:76],T=r(i.TFR[(i.Time>=2027)&((i.Time-2027)%5==0)],2),mac=r(i.MAC,2)[:76],
      P=r(i.TPopulation1July[(i.Time>=2025)&(i.Time%5==0)],0),srb=round(float(i[i.Time==2025].SRB.iloc[0])/100,3),
      a=r(f/f.sum(),4),s0=[r(surv(l[(l.Time==2027)&(l.Sex==x)]),4) for x in('Male','Female')],s1=[r(surv(l[(l.Time==2097)&(l.Sex==x)]),4) for x in('Male','Female')],
      mm=[round(float(np.mean(i.NetMigrations[(i.Time>=a)&(i.Time<b)])),1) for a,b in((2025,2050),(2050,2100))],o50=[float(q(2050,'PopMale')[13:].sum()+q(2050,'PopFemale')[13:].sum())],o00=[float(q(2100,'PopMale')[13:].sum()+q(2100,'PopFemale')[13:].sum())])
print(len(C),C['KOR']['s0'][1],C['KOR']['a'])
# archived forecasts
E={}
for y in(2000,2002,2004):
    z=zipfile.ZipFile(f'{U}/{y}.zip')
    for v in('Medium','OtherVariants'):
        d=pd.read_csv(z.open(f'WPP{y}_Period_Indicators_{v}.csv'),encoding='latin-1',low_memory=False)
        if y==2004 and v=='Medium':pass
        E[y,v]=d
    d=pd.concat([E[y,'Medium'],E[y,'OtherVariants']]);E[y]=d
json.dump(C,open(OUT+'/countries_raw.json','w'));pd.to_pickle({k:v for k,v in E.items() if isinstance(k,int)},OUT+'/ed.pkl')
