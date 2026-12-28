"""Block-group table: households by income, adults, jobs and where workers live. Writes out/bg.parquet."""
import pandas as pd,numpy as np,duckdb,openpyxl,glob,json
use=lambda f,c:pd.read_csv(f,sep='|',usecols=['GEO_ID']+c)
b=use('acs/acsdt5y2024-b19001.dat',[f'B19001_{k}{i:03d}' for i in(1,16,17) for k in 'EM']+[f'B19001_E{i:03d}' for i in range(2,16)])
def lev(d,p,n): d=d[d.GEO_ID.str.startswith(p)].copy();d['g']=d.GEO_ID.str[-n:];return d.drop(columns='GEO_ID')
nat=b[b.GEO_ID=='0100000US'].iloc[0];tr=lev(b,'1400000US',11);bg=lev(b,'1500000US',12);bg=bg[~bg.g.str.startswith('72')];tr=tr[~tr.g.str.startswith('72')]
a=use('acs/acsdt5y2024-b01001.dat',[f'B01001_E{i:03d}' for i in range(1,50)]);a=lev(a,'1500000US',12)
s=lambda r:sum(a[f'B01001_E{i:03d}'] for i in r);a['pop']=a.B01001_E001;a['adults']=s(range(7,26))+s(range(31,50));a['work']=s(range(7,20))+s(range(31,44))
bg=bg.merge(a[['g','pop','adults','work']],on='g',how='left')
c=pd.read_csv('acs/cenpop_bg.txt',dtype=str,encoding='utf-8-sig');c['old']=c.STATEFP+c.COUNTYFP+c.TRACTCE+c.BLKGRPCE;c['lat']=c.LATITUDE.astype(float);c['lon']=c.LONGITUDE.astype(float)
# Connecticut switched from counties to planning regions; tract and block-group numbers are unchanged, so match on state + tract + block group
key=lambda g:np.where(g.str[:2]=='09',g.str[:2]+'000'+g.str[5:],g)
c['k']=key(c.old);bg['k']=key(bg.g);
c['P']=c.POPULATION.astype(int);dc=c[c.k.duplicated(keep=False)];db=bg[bg.k.duplicated(keep=False)];print('CT ambiguous',len(dc),dc.P.sum(),len(db),db.B19001_E001.sum())
c=c.sort_values('P',ascending=False).drop_duplicates('k');bg=bg.sort_values('B19001_E001',ascending=False).drop_duplicates('k')
bg=bg.merge(c[['k','old','lat','lon']],on='k',how='outer',indicator=True);print(bg._merge.value_counts().to_dict(),'households lost to missing center',bg[bg._merge=='left_only'].B19001_E001.sum())
bg=bg[bg._merge!='left_only'].drop(columns='_merge');bg=bg[~bg.old.str.startswith('72')]
# jobs (2020 blocks -> block groups) and homes of workers
tr['tk']=np.where(tr.g.str[:2]=='09','09000'+tr.g.str[5:],tr.g);tr['sh']=tr.B19001_E017/tr.B19001_E001.replace(0,np.nan);tr=tr.sort_values('B19001_E001',ascending=False).drop_duplicates('tk')
con=duckdb.connect();con.execute("set memory_limit='5GB';set threads=2");con.register('tr',tr[['tk','sh']].dropna())
con.execute("create table w as select substr(w_geocode,1,12) g,sum(C000) jobs,sum(CE03) hi from read_csv('lodes/*_wac_*.csv.gz',types={'w_geocode':'VARCHAR'}) group by 1")
con.execute("create table od(g varchar,j double,jm double,js double)")
for f in sorted(glob.glob('lodes/*_od_*.csv.gz')):
    con.execute(f"""insert into od select g,sum(n),sum(case when sh is not null then n end),sum(n*sh) from (select substr(w_geocode,1,12) g, case when substr(h_geocode,1,2)='09' then '09000'||substr(h_geocode,6,6) else substr(h_geocode,1,11) end tk, sum(S000) n from read_csv('{f}',types={{'w_geocode':'VARCHAR','h_geocode':'VARCHAR'}}) group by 1,2) left join tr using(tk) group by 1""")
o=con.execute("select g old,sum(j) odj,sum(jm) odm,sum(js) ods from od group by 1").df();w=con.execute("select g old,jobs,hi from w").df()
bg=bg.merge(w,on='old',how='left').merge(o,on='old',how='left')
print('jobs WAC',w.jobs.sum(),'matched',bg.jobs.sum(),'OD jobs',o.odj.sum(),'home income known',o.odm.sum()/o.odj.sum())
ws=openpyxl.load_workbook('acs/cbsa.xlsx').active;cb={}
for r in ws.iter_rows(min_row=4,values_only=True):
    if r[0] and r[9]: cb[r[9]+r[10]]=(r[0],r[3],r[4])
co=bg.g.fillna(bg.old).str[:5];bg['county']=co;bg['cbsa']=co.map(lambda x:cb.get(x,(None,)*3)[0]);bg['cbn']=co.map(lambda x:cb.get(x,(None,)*3)[1]);bg['kind']=co.map(lambda x:cb.get(x,(None,)*3)[2])
num=[x for x in bg.columns if x.startswith('B19001') or x in('pop','adults','work','jobs','hi','odj','odm','ods')];bg[num]=bg[num].fillna(0)
bg=bg.rename(columns=dict(B19001_E001='hh',B19001_M001='hhm',B19001_E016='h150',B19001_M016='h150m',B19001_E017='h200',B19001_M017='h200m'))
bg.reset_index(drop=True).to_parquet('out/bg.parquet')
print('national B19001',nat.B19001_E001,nat.B19001_E017/nat.B19001_E001,'block-group sum',bg.hh.sum(),bg.h200.sum()/bg.hh.sum());print(bg[bg.county.str[:2]=='09'].groupby('cbn')[['hh','jobs']].sum())
tr.to_parquet('out/tr.parquet')
