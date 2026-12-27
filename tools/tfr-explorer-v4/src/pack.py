"""Collects every estimate into one compressed blob, writes public CSVs and generated claims."""
from paths import *
import json,gzip,base64,pandas as pd,numpy as np,csv
B=OUT;O=OUT;D=PUBLIC
C=json.load(open(B+'countries_raw.json'));P=pd.read_pickle(O+'panel.pkl');NM={k:v['n'] for k,v in C.items()};names=json.load(open(O+'names.json'));M=json.load(open(O+'models.json'));U=json.load(open(O+'unfc.json'));SV=json.load(open(O+'survey.json'));MO=json.load(open(O+'monthly.json'));CK=json.load(open(O+'checks.json'));BF=json.load(open(O+'best.json'))
from models import OECD,DEF,CT
co={k:dict(n=c['n'],m=c['m'],f=c['f'],b=c['b'],t=c['t'],mac=[c['mac'][63],c['mac'][73]],P=c['P'],o50=c['o50'][0],o00=c['o00'][0],mm=c['mm'],srb=c['srb'],a=c['a'],g=c['g'],s0=c['s0'],s1=c['s1']) for k,c in C.items()}
def measure():
    f=OUT+'measure.json'
    if os.path.exists(f):return json.load(open(f))
    rd=lambda n,c,q:pd.concat([q(x) for x in pd.read_csv(WPP+f'WPP2024_{n}.csv.gz',usecols=['LocID','Time']+c,chunksize=10**6,low_memory=False)]);ids={c['id']:k for k,c in C.items()}
    F=rd('Fertility_by_Age5',['Variant','AgeGrpStart','ASFR'],lambda x:x[(x.Variant=='Medium')&(x.Time==2023)&x.LocID.isin(ids)&x.AgeGrpStart.between(10,50)]);W=rd('PopulationByAge5GroupSex_Medium',['AgeGrpStart','PopFemale','PopTotal'],lambda x:x[(x.Time==2023)&x.LocID.isin(ids)]);W=W[W.LocID.isin([32,250])];o=dict(a={},p={})
    for i,g in F.groupby('LocID'):
        v=g.sort_values('AgeGrpStart').ASFR.values;v=np.r_[v[0]+v[1],v[2:7],v[7]+v[8]];o['a'][ids[i]]=[round(float(z),1) for z in v]
    for i,g in W.groupby('LocID'):o['p'][ids[i]]=[round(float(g.PopTotal.sum())),round(float(g[g.AgeGrpStart.isin([20,25,30])].PopFemale.sum()/g.PopTotal.sum()*100),1)]
    json.dump(o,open(f,'w'));return o
ME=measure();print('measure',ME['p'],ME['a']['USA'],sum(ME['a']['USA'])*5/1000)
w=C['WLD'];R={k:c for k,c in C.items() if k!='WLD'}
def first(c):return next((i for i,x in enumerate(c['t'][:74]) if x<1.5),None)
lo=[(k,first(c)) for k,c in R.items() if first(c) is not None and first(c)<=60];reb=[];five=0
for k,i in lo:
    t=C[k]['t'][:74];j=min(range(i,74),key=lambda z:t[z]);tr=t[i:];mn=i+int(np.argmin(tr));mxa=max(t[mn:]);reb.append(mxa-t[mn]);five+=any(all(x>=1.5 for x in t[z:z+5]) for z in range(i,70))
cl=dict(below_n=sum(c['t'][73]<2.1 for c in R.values()),n=len(R),below_pop=round(100*sum(c['P'][0] for c in R.values() if c['t'][73]<2.1)/sum(c['P'][0] for c in R.values())),peak=1950+int(np.argmax(w['b'][:74])),low=len(lo),back=sum(any(x>=1.5 for x in C[k]['t'][i:74]) for k,i in lo),five=int(five),now=sum(C[k]['t'][73]>=1.5 for k,i in lo),gain=round(float(np.median(reb)),2));print(cl)
# size test: slope x average change in the factor, against the average change in fertility
mag={}
for key,F in M['fam'].items():
    f,s=key.split('|')
    if f=='rel':continue
    q=P[P.c.isin(OECD)] if s=='oecd' else P;L=q[['c','y',f]].copy();L['y']+=1;q=q[['c','y','tfr']].merge(L,on=['c','y']).dropna();a,b=2008,2023;z=q[q.y==a].merge(q[q.y==b],on='c')
    if len(z)<8:continue
    st=F['steps']['start'];dx=float((z[f+'_y']-z[f+'_x']).mean());mag[key]=dict(n=len(z),dx=round(dx,3),act=round(float((z.tfr_y-z.tfr_x).mean()),3),fit=round(st['b']*dx,3),lo=round(min(st['lo']*dx,st['hi']*dx),3),hi=round(max(st['lo']*dx,st['hi']*dx),3))
print({k:(v['act'],v['fit'],v['lo'],v['hi'],v['n']) for k,v in mag.items()})
cols=['tfr','gdp','mort','urb','unemp','educ','net','wui','epu','house','marry','par'];dg=dict(tfr=3,gdp=3,mort=3,urb=1,unemp=2,educ=1,net=1,wui=3,epu=1,house=1,marry=1,par=2);cs=sorted(P.c.unique());Q=P[P.y>=1990].set_index(['c','y']).sort_index()
pan=dict(c=cs,n=[NM.get(c,names[c]) for c in cs],y0=1990,y1=2023,oecd=OECD,cols=cols,d={v:[[None if pd.isna(z) else round(float(z),dg[v]) for z in Q.loc[c][v].reindex(range(1990,2024))] for c in cs] for v in cols})
rr=pd.read_pickle(O+'relpanel.pkl');rel=[[r.c,int(r.y),round(r.rel,1),round(r.tfr,3),round(r.gdp,3),round(r.mort,3),round(r.urb,1)] for r in rr.itertuples()]
sg=lambda v:None if v is None else float(f'{v:.3g}')
for F in M['fam'].values():F['curve']=[z[:3]+[sg(v) for v in z[3:]] for z in F['curve']]
blob=dict(C=co,pan=pan,rel=rel,M=M,mag=mag,U=U,SV=SV,MO=MO,CK=CK,BF={k:v for k,v in BF.items()},ME=ME,cl=cl,bench=json.load(open(O+'bench.json')),build='2026-12-27')
j=json.dumps(blob,separators=(',',':'),default=float).replace('NaN','null');z=base64.b64encode(gzip.compress(j.encode(),9)).decode();open(OUT+'blob.js','w').write(f'const DATA_GZ="{z}";');open(OUT+'blob.json','w').write(j);print('blob',len(z))
def out(n,h,rows):
    with open(D+n,'w',newline='') as f:x=csv.writer(f);x.writerow(h);x.writerows(rows)
Q2=Q.reset_index();Q2.insert(1,'country',Q2.c.map(lambda c:NM.get(c,names[c])));Q2[['c','country','y']+cols].rename(columns=dict(c='iso3',y='year',gdp='log_gdp_ppp',mort='log_under5_mortality',urb='urban_pct',unemp='unemployment_pct',educ='female_tertiary_enrollment_pct',net='internet_users_pct',wui='world_uncertainty_index',epu='policy_uncertainty_index',house='price_to_income_index_2015_100',marry='female_mean_age_first_marriage',par='tfr_28_years_earlier')).to_csv(D+'country_panel.csv',index=False,float_format='%.4g')
sp=[]
for key,F in M['fam'].items():
    f,s=key.split('|');ids=F"{f}-{s}-{F['n']}"
    for z in F['curve']:sp.append([f,s,ids,F['n'],F['nc'],F['y0'],F['y1'],z[0],'country and year' if z[1] else 'country','+'.join(c for i,c in enumerate(CT) if z[2]>>i&1)]+z[3:]+['' if z[3] is not None else 'not identified'])
out('model_specifications.csv','focal sample rows_id rows countries first_year last_year lag_years fixed_effects controls slope low95 high95 share_of_variation_left reason_missing'.split(),sp)
s=MO['series'];ym=[f'{1968+i//12}-{i%12+1:02d}' for i in range(len(s['all']))];out('us_monthly_births.csv',['month','births','rate_per_1000_women_15_44','first','second','third_plus','under_25','25_34','35_plus','baa_treasury_spread','spread_innovation','unemployment'],[[ym[i],s['counts'][i]]+[s[k][i] for k in('all','first','second','third','u25','25-34','35+','spread','innov','unemp')] for i in range(len(ym))])
out('us_birth_response.csv',['exposure','months_after','percent_change_in_birth_rate','low95','high95'],[[k]+r for k,v in MO['path'].items() for r in v])
out('un_forecast_scores.csv',['iso3','country','start_1995_99_as_published','un_2000_04','un_2005_09','un_2010_14','un_2015_19','later_2000_04','later_2005_09','later_2010_14','later_2015_19','trend_2015_19'],[[r['c'],r['n'],r['start']]+r['un']+r['act']+[r['trend'][3]] for r in U['rows']])
out('gss_reweighting.csv',['held','late_at_1970s_mix','early_at_2020s_mix','share_late_pct','share_early_pct','share_average_pct','eff_n_late','eff_n_early'],[[k,v['late'],v['early']]+v['s']+v['ess'] for k,v in SV['combo'].items()])

nm=dict(same='no change',trend='repeat the last five years',damped='recent change, faded',r_own='formula: own level and recent changes',r_ages="formula plus mothers' ages",r_near='formula plus ages and similar countries',r_eco='formula plus everything, including income and jobs',g_near='decision trees: own past, ages, similar countries',g_eco='decision trees with everything',mix='average of formula and trees');rows=[[p,nm[k],q]+BF[t][k] for t,p,q in(('sel','1985-1999','children per woman'),('test','2005-2022','children per woman')) for k in nm]+[['2005-2022',dict(same='no change',trend='repeat the last five years',rate='rate forecast only',women='count of women only',formula='formula: rate and women')[k],'percent of births']+v for k,v in BF['births'].items()]
out('best_model_scores.csv',['forecast_made','model','unit','average_1_to_10_years']+[f'{h}_years_ahead' for h in range(1,11)],rows)
