"""Combine analysis output with template.html. Every number in the prose is filled from the same data the charts use."""
import sys,json,pathlib,re,shutil,pandas as pd,numpy as np
B=pathlib.Path(__file__).resolve().parent;T=B.parent;O=pathlib.Path(sys.argv[1])/'out';J=lambda f:json.load(open(O/f))
ce,geo,pr,su,ix,at=J('ce.json'),J('geo.json'),J('prices.json'),J('supply.json'),J('index.json'),J('atus.json')
K={c['c']:c for c in geo['chains']};pair={(p['a'],p['b']):p for p in geo['pairs']};S={s['c']:s for s in geo['sites']}
D=pd.read_parquet(O/'clubs_priced.parquet');P=D[D.base.notna()]
sh=lambda n:{'Minneapolis-St. Paul-Bloomington':'Minneapolis–St. Paul','Dallas-Fort Worth-Arlington':'Dallas–Fort Worth'}.get(n.split(',')[0],n.split(',')[0].split('-')[0].split('/')[0])
DV={k:v for k,v in ce['dec'].items()}
data=dict(ce={k:ce[k] for k in('il','pl','views','spend','dec','six','adj','check','flow','broad')},at=at['rows'],
 geo=dict(nat=geo['nat'],chains=geo['chains'],pairs=geo['pairs'],matrix=geo['matrix'],order=geo['order'],overlap=geo['overlap'],sites=geo['sites'],nsites=geo['nsites']),
 pr=dict(cov=pr['coverage'],lt=pr['lt_models'],const=pr['lt_const'],slopes=[{**r,'m':sh(r['m'])} for r in pr['metro_slopes']],other=pr['other'],pool=pr['pool']),
 dots=[[c,sorted(P[P.chain==c].base.round(2).tolist())] for c in('Life Time','Onelife Fitness','Crunch Fitness','VASA Fitness','EoS Fitness')],
 ltc=[[round(r.s3,1),int(r.base),r['name'],r.cbsa] for _,r in P[P.chain=='Life Time'].iterrows()],
 dist=[[c,D[D.chain==c].s3.round(1).tolist()] for c in('Equinox','Life Time','24 Hour Fitness','Onelife Fitness','LA Fitness')],
 su=dict(models=su['models'],n=su['n'],corr=su['corr_cbp']),ix=ix)
# prose values and the claims they must support
a=ce['views']['all'];E,L,H=K['Equinox'],K['Life Time'],K['24 Hour Fitness'];m3=pair[('Equinox','Life Time')]['by']['3'];nat=pair[('Equinox','Life Time')]['national'];lp=pair[('Life Time','Planet Fitness')];d07=ce['dec']['all']['0-7'];sp=ce['spend']['all_pay']
hi=round(a['col'][8][7]);tail=round(a['row'][8][6]);u60=round(sum(a['row'][8][:3]));cov={c['c']:c for c in pr['coverage']};lt0=pr['lt_models'][2];lta=pr['lt_models'][4]
idx={r[1].split(',')[0].split('-')[0]:r for r in ix['idx'] if r[16]};stl=idx['St. Louis'];stl_e=pd.read_csv(O/'market_estimates.csv').query("name=='St. Louis, MO-IL'").iloc[0]
assert u60>2*tail and hi>50;assert m3['equal']<=0 and nat>3;assert lp['by']['1']['wins']==lp['by']['1']['metros'];assert d07[6]>50;assert stl[14]=='fewer' and stl_e.cbp_2023_establishments_713940>stl_e.expected_establishments
assert S['Life Time']['gap']==max(s['gap'] for s in geo['sites']) and su['models']['clubs']['mae_model']>=su['models']['clubs']['mae_simple']-.1
small=['zero','one','two','three','four','five','six','seven','eight','nine'];w=lambda n:small[n] if n<10 else str(n)
crb=P[(P.chain=='Crunch Fitness')&(P['product']=='Base')];V=dict(hi=hi,tail=tail,u60=u60,nmet=w(m3['metros']),nat=f'{nat:.1f}',eq=f"{abs(m3['equal']):.1f}",raw=f"{abs(m3['shared_market_raw']):.1f}",
 pr0=round(sp[0]['p']),pr7=round(sp[7]['p']),m0=round(sp[0]['m']),m7=round(sp[7]['m']),a0=f"{sp[0]['a']:.2f}",a7=round(sp[7]['a']),dgap=round(d07[4]),dpart=round(d07[0]),dpay=round(d07[2]),dshare=round(d07[6]),
 Elocal=f"{E['gap']:.1f}",Llocal=f"{L['gap']:.1f}",Emet=f"{E['metro']-geo['nat']:.1f}",Lmet=f"{L['metro']-geo['nat']:.1f}",Hmet=f"{H['metro']-geo['nat']:.1f}",Hgap=f"{H['gap']:.1f}",
 Esite=f"{S['Equinox']['gap']:.1f}",Lsite=f"{S['Life Time']['gap']:.1f}",lpw=lp['by']['1']['wins'],lpm=f"{lp['by']['1']['median']:.0f}",
 b=round(lt0['b']),blo=round(lt0['lo']),bhi=round(lt0['hi']),bn=lt0['n'],bg=lt0['g'],bage=round(lta['b']),age=round(-10*pr['age_coef']),ltlo=int(cov['Life Time']['lo']),lthi=int(cov['Life Time']['hi']),ltn=cov['Life Time']['priced'],eosm=cov['EoS Fitness']['modal'],vasam=cov['VASA Fitness']['modal'],oln=cov['Onelife Fitness']['priced'],
 stl=stl[7] and int(stl_e.clubs),stle=round(stl_e.expected_covered_clubs),stlc=int(stl_e.cbp_2023_establishments_713940),stlce=round(stl_e.expected_establishments),nclub=f"{len(D):,}",nmk=len(ix['idx']),nhh=f"{ce['flow'][1][1]:,}",nint=f"{ce['flow'][0][1]:,}",nsite=f"{geo['nsites']:,}",natl=f"{geo['nat']:.1f}",
 s1=round(ce['check']['one_lt35']['v']),s2=round(ce['check']['one_250']['v']),s2n=ce['check']['one_250']['n'],s2c=ce['check']['one_250']['cu'],adjhi=round(ce['adj']['all'][0][6]),br1=f"{ce['broad']['p_rec']:.1f}",br2=f"{ce['broad']['p_any']:.1f}",brhi=round(ce['broad']['rich250_any']['v']),
 maem=su['models']['clubs']['mae_model'],maes=su['models']['clubs']['mae_simple'],pfn=f"{K['Planet Fitness']['n']:,}",natn=n if (n:=su['n']) else 0,atn=f"{at['n']:,}",loo0=round(pr['loo'][0]),loo1=round(pr['loo'][1]))
t=(B/'template.html').read_text();miss=set(re.findall(r'\[\[(\w+)\]\]',t))-set(V);assert not miss,miss
t=re.sub(r'\[\[(\w+)\]\]',lambda m:str(V[m[1]]),t);t=t.replace('/*APP*/',(B/'app.js').read_text()).replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'),default=float,allow_nan=False));(T/'index.html').write_text(t)
Q=T/'data';(Q/'markets').mkdir(parents=True,exist_ok=True)
for f in(Q/'markets').glob('*.json'): f.unlink()
for f in(O/'markets').glob('*.json'): shutil.copy(f,Q/'markets')
for f in('joint_cells','sample_flow','spending_by_income','spending_decomposition','prices','chain_benchmarks','matched_comparisons','matched_retail_sites','price_regressions','market_estimates'): shutil.copy(O/f'{f}.csv',Q)
R=D.rename(columns=dict(s1='share_200k_1mi',s3='share_200k_3mi',s5='share_200k_5mi',s150='share_150_200k_3mi',moe='share_200k_3mi_moe90',ms='share_200k_metro',cos='share_200k_county',hh3='households_3mi',n200_3='households_200k_3mi',jobs='jobs_3mi',hijobs='jobs_over_3333_month_3mi',jpw='jobs_per_working_age_adult_3mi',cs='share_200k_workers_home_areas',pct='metro_percentile',near='miles_to_nearest_rival',rival='nearest_rival',same='miles_to_same_chain',cbn='metro',base='starting_dues',fmt='format',src='location_source',opened='opening_date',sqft='advertised_square_feet',fb3='nearest_block_group_fallback'))
R[['chain','format','name','city','st','lat','lon','metro','cbsa','county','location_source','share_200k_1mi','share_200k_3mi','share_200k_3mi_moe90','share_200k_5mi','share_150_200k_3mi','households_3mi','households_200k_3mi','share_200k_metro','share_200k_county','metro_percentile','jobs_3mi','jobs_over_3333_month_3mi','jobs_per_working_age_adult_3mi','share_200k_workers_home_areas','miles_to_nearest_rival','nearest_rival','miles_to_same_chain','starting_dues','annual','opening_date','advertised_square_feet','nearest_block_group_fallback']].round(4).to_csv(Q/'clubs.csv',index=False)
D[D.chain=='Life Time'][['name','city','st','lat','lon','base','s3','cbn']].rename(columns=dict(base='starting_price_2026_12_27',s3='share_200k_3mi',cbn='metro')).round(4).to_csv(Q/'lifetime_prices.csv',index=False)
print('page',len(t)//1000,'KB',V)
