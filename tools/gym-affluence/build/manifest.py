"""List every cached input with size and SHA-256. Run from the cache folder: python3 manifest.py > sources.csv"""
import hashlib,os,sys,csv
S=[('acs/acsdt','Census ACS 2020-2024 5-year, table-based summary file','https://www2.census.gov/programs-surveys/acs/summary_file/2024/','Public domain'),('acs/2024_Gaz','Census 2024 tract gazetteer','https://www2.census.gov/geo/docs/maps-data/data/gazetteer/','Public domain'),('acs/cbsa','OMB/Census metro delineations, July 2023','https://www2.census.gov/programs-surveys/metro-micro/','Public domain'),('acs/cenpop','Census 2020 block-group centers of population','https://www2.census.gov/geo/docs/reference/cenpop2020/','Public domain'),('acs/cbp23msa','County Business Patterns 2023, metro file','https://www2.census.gov/programs-surveys/cbp/datasets/2023/','Public domain'),('bls/intrvw','BLS Consumer Expenditure interview microdata','https://www.bls.gov/cex/pumd_data.htm','Public domain'),('bls/atus','BLS American Time Use Survey 2003-2025','https://www.bls.gov/tus/data.htm','Public domain'),('lodes/','Census LODES 8 workplace and origin-destination files','https://lehd.ces.census.gov/data/lodes/LODES8/','Public domain'),('atp/','All the Places run 2026-12-12-13-32-53','https://alltheplaces.xyz','CC0'),('overture','Overture Maps Places 2026-12-16.0','https://overturemaps.org','CDLA Permissive 2.0, with some sources under other terms'),('prices/','Chains\' public club pages, 2026-12-27','see url field','Facts from public pages'),('eq','Equinox addresses and Census geocoder output','https://geocoding.geo.census.gov','CC0 / public domain')]
w=csv.writer(sys.stdout);w.writerow(['file','bytes','sha256','source','url','license'])
for r,_,F in sorted(os.walk('.')):
    for f in sorted(F):
        p=os.path.relpath(os.path.join(r,f));m=next((s for s in S if p.startswith(s[0])),None)
        if m and p.endswith(('.zip','.dat','.txt','.xlsx','.gz','.geojson','.csv','.parquet','.json')) and not p.startswith('bls/intrvw2') or (m and p.startswith('bls/intrvw') and p.endswith('.zip')):
            h=hashlib.sha256()
            with open(p,'rb') as q:
                while b:=q.read(1<<20): h.update(b)
            w.writerow([p,os.path.getsize(p),h.hexdigest(),*m[1:]])
