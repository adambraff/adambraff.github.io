"""Expected demand by metro, count model of covered clubs, and per-market files for the explorer."""
import pandas as pd,numpy as np,json,zipfile,io,os,shutil,warnings
import statsmodels.api as sm
from scipy import stats
warnings.filterwarnings('ignore')
bg=pd.read_parquet('out/bg.parquet');bg['s3']=pd.read_parquet('out/bgs3.parquet').s3.values;C=pd.read_parquet('out/clubs_priced.parquet');ce=json.load(open('out/ce.json'))
sp=ce['spend']['all_pay'];p=np.array([sp[i]['p'] for i in(0,1,2,3,4,5,8)])/100;pse=np.array([sp[i]['pse'] for i in(0,1,2,3,4,5,8)])/100;m=np.array([sp[i]['m'] for i in(0,1,2,3,4,5,8)])
e=lambda i:bg[f'B19001_E{i:03d}'].values
BD=np.column_stack([sum(e(i) for i in range(2,7)),sum(e(i) for i in range(7,11)),e(11)+e(12),e(13),e(14)+e(15),bg.h150.values,bg.h200.values]);assert abs(BD.sum()-bg.hh.sum())<1
bg['payers']=BD@p;bg['spend']=BD@(p*m);print('national share paying: ACS mix',bg.payers.sum()/bg.hh.sum(),'CE direct',ce['broad']['p_rec'])
bg['den']=bg.hh*0;from scipy.spatial import cKDTree
la,lo=np.radians(bg.lat),np.radians(bg.lon);X=np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]*3958.8;h=bg.hh.values
bg['den']=[h[j].sum() for j in cKDTree(X).query_ball_point(X,3)];bg['dw']=np.log(bg.den.clip(lower=50))*bg.hh
g=bg.dropna(subset=['cbsa']).groupby('cbsa');M=g[['hh','h150','h200','pop','adults','work','jobs','payers','spend','dw']].sum();M['name']=g.cbn.first();M['kind']=g.kind.first()
M['ld']=M.dw/M.hh;M['lj']=np.log(M.jobs/M.work);M['s200']=100*M.h200/M.hh;M['lp']=np.log(M.payers)
F=['Full-size','Low-price','Small 24-hour','Studio']
for f in F: M[f]=C[C.fmt==f].groupby('cbsa').size()
M[F]=M[F].fillna(0).astype(int);M['clubs']=M[F].sum(axis=1)
REG={'VASA Fitness','EoS Fitness','Onelife Fitness','24 Hour Fitness'};M['national']=C[~C.chain.isin(REG)].groupby('cbsa').size();M['national']=M.national.fillna(0).astype(int)
# County Business Patterns 2023, NAICS 713940
z=zipfile.ZipFile('acs/cbp23msa.zip');cb=pd.read_csv(z.open(z.namelist()[0]),dtype=str,encoding='latin1');cb.columns=cb.columns.str.lower();cb=cb[cb.naics=='713940'];M['cbp']=cb.set_index('msa').est.astype(float);print('CBP matched',M.cbp.notna().sum(),'columns',list(cb.columns)[:8])
T=M[M.kind.str.startswith('Metropolitan')].copy();xs=['lp','ld','lj','s200']
def fit(D,y,xs):
    X=sm.add_constant(D[xs]);P=sm.GLM(D[y],X,family=sm.families.Poisson()).fit();r=sm.NegativeBinomial(D[y],X).fit(disp=0,maxiter=200,start_params=list(P.params)+[.1]);return r,P
rng=np.random.default_rng(4);out={'n':len(T)};fold=rng.permutation(len(T))%10;R={}
def cv(y,xs):
    pr=np.zeros(len(T));ba=np.zeros(len(T))
    for k in range(10):
        a,b=T[fold!=k],T[fold==k];r,_=fit(a,y,xs);pr[fold==k]=r.predict(sm.add_constant(b[xs],has_constant='add'));ba[fold==k]=b.payers*a[y].sum()/a.payers.sum()
    yv=T[y].values;dev=lambda q:2*np.mean(np.where(yv>0,yv*np.log(np.maximum(yv,1e-9)/q),0)-(yv-q));return pr,ba,[round(float(np.mean(abs(yv-q))),2) for q in(pr,ba)],[round(float(dev(q)),2) for q in(pr,ba)]
for y in['clubs','national']+F+['cbp']:
    if y=='cbp': T['cbp']=T.cbp.fillna(0)
    r,P=fit(T,y,xs);pr,ba,mae,dv=cv(y,xs);T['e_'+y]=pr;al=max(r.params['alpha'],1e-6)
    R[y]=dict(coef={k:[round(float(r.params[k]),3),round(float(r.bse[k]),3)] for k in xs},alpha=round(float(al),3),pois_disp=round(float(P.pearson_chi2/P.df_resid),2),mae_model=mae[0],mae_simple=mae[1],dev_model=dv[0],dev_simple=dv[1])
    s=1/al;T['lo_'+y]=stats.nbinom.ppf(.1,s,s/(s+pr));T['hi_'+y]=stats.nbinom.ppf(.9,s,s/(s+pr));T['cover_'+y]=((T[y]>=T['lo_'+y])&(T[y]<=T['hi_'+y]))
    R[y]['cover80']=round(100*T['cover_'+y].mean())
out['models']=R
T['res']=T.clubs-T.e_clubs;T['resn']=T.national-T.e_national;T['rescbp']=T.cbp-T.e_cbp
lr=lambda a,b:np.log((T[a]+1)/(T[b]+1));out['rank_all_vs_national']=round(float(stats.spearmanr(lr('clubs','e_clubs'),lr('national','e_national'))[0]),2);out['corr_cbp']=round(float(stats.spearmanr(lr('clubs','e_clubs'),lr('cbp','e_cbp'))[0]),2)
T['flag']=np.where(T.clubs<T.lo_clubs,'fewer',np.where(T.clubs>T.hi_clubs,'more',''));out['fewer']=int((T.flag=='fewer').sum());out['more']=int((T.flag=='more').sum())
print(json.dumps(out,default=float,indent=0));big=T[T.hh>4e5];print(big.assign(r=big.clubs/big.e_clubs).sort_values('r')[['name','payers','clubs','e_clubs','lo_clubs','hi_clubs','national','e_national','cbp','e_cbp','flag']].round(1).to_string())
Mx=M.join(T[[c for c in T if c.startswith(('e_','lo_','hi_'))]+['flag']]);Mx['flag']=Mx.flag.fillna('')
Mx[['name','kind','hh','h150','h200','s200','adults','jobs','payers','spend','clubs']+F+['cbp','e_clubs','lo_clubs','hi_clubs','e_cbp']].rename(columns=dict(hh='households',h150='households_150_200k',h200='households_200k_plus',s200='share_200k',payers='estimated_paying_households',spend='estimated_monthly_spending',cbp='cbp_2023_establishments_713940',e_clubs='expected_covered_clubs',lo_clubs='expected_p10',hi_clubs='expected_p90',e_cbp='expected_establishments')).round(2).to_csv('out/market_estimates.csv')
json.dump(out,open('out/supply.json','w'),default=float)
# ---------- explorer files ----------
if os.path.exists('out/markets'): shutil.rmtree('out/markets')
os.makedirs('out/markets');ch=sorted(C.chain.unique(),key=lambda c:-len(C[C.chain==c]))
bg['tr']=bg.old.str[:11];bg['wla']=bg.lat*bg.hh.clip(lower=1);bg['wlo']=bg.lon*bg.hh.clip(lower=1);bg['w']=bg.hh.clip(lower=1)
t=bg[bg.cbsa.notna()].groupby(['cbsa','tr'])[['hh','h200','wla','wlo','w']].sum().reset_index();t=t[t.hh>0];t['lat']=(t.wla/t.w).round(3);t['lon']=(t.wlo/t.w).round(3);t['s']=(100*t.h200/t.hh).round().astype(int)
sub=bg[bg.cbsa.notna()].groupby(['cbsa','county'])[['hh','h200','payers']].sum().reset_index()
import re;names=pd.read_csv('acs/cenpop_bg.txt',dtype=str,encoding='utf-8-sig',nrows=1)
import openpyxl
cn={}
for r in openpyxl.load_workbook('acs/cbsa.xlsx').active.iter_rows(min_row=4,values_only=True):
    if r[0] and r[9]: cn[r[9]+r[10]]=(r[7],r[8])
cc=C.groupby(['cbsa','county']).size();n=lambda x,d=1:None if x is None or pd.isna(x) else round(float(x),d)
order=[m for m in M.sort_values('hh',ascending=False).index if M.clubs[m]>0];idx=[];shards={}
T_=lambda v:v if isinstance(v,str) else None
for i,m in enumerate(order):
    r=Mx.loc[m];q=C[C.cbsa==m].sort_values('s3',ascending=False);sh=f'm{i:02d}' if i<70 else f's{i%30:02d}'
    d=dict(t=t[t.cbsa==m][['lat','lon','hh','s']].values.tolist(),c=[[round(x.lat,4),round(x.lon,4),ch.index(x.chain),T_(x['name']),T_(x.city),round(x.s3,1),int(x.n200_3),int(round(x.pct)) if pd.notna(x.pct) else None,n(x.near),T_(x.rival),int(x.jobs),n(x.base,2),n(x.steady,2),x.url if isinstance(x.url,str) else None,round(x.cs,1)] for _,x in q.iterrows()],
      k=[[f"{cn.get(a.county,(a.county,''))[0]}, {cn.get(a.county,('',''))[1]}",int(a.hh),int(a.h200),int(a.payers),int(cc.get((m,a.county),0))] for a in sub[sub.cbsa==m].sort_values('payers',ascending=False).itertuples()])
    d['t']=[[a,b,int(c_),int(s)] for a,b,c_,s in d['t']];shards.setdefault(sh,{})[m]=d
    idx.append([m,r['name'],sh,int(r.hh),int(r.h200),int(r.h150),round(r.s200,1),int(r.payers),int(r.spend),[int(r[f]) for f in F],n(r.cbp,0),n(r.e_clubs),n(r.lo_clubs,0),n(r.hi_clubs,0),r.flag,sorted({ch.index(c) for c in q.chain}),1 if r.kind.startswith('Metro') else 0])
tot=0
for s,d in shards.items(): x=json.dumps(d,ensure_ascii=False,separators=(',',':'),default=float,allow_nan=False);tot+=len(x);open(f'out/markets/{s}.json','w').write(x)
json.dump(dict(ch=ch,fmt={c:C[C.chain==c].fmt.iloc[0] for c in ch},idx=idx),open('out/index.json','w'),ensure_ascii=False,separators=(',',':'));print(len(order),'markets',len(shards),'files',tot/1e6,'MB; index',os.path.getsize('out/index.json')/1e3)
