"""Download public inputs into the cache folder (run from it). BLS asks automated users to identify themselves:
pass a contact address of your choice as the first argument. Club price pages are collected separately by collect_prices.py."""
import os,subprocess,sys,zipfile,json,hashlib,datetime
ua=f'research script ({sys.argv[1]})' if len(sys.argv)>1 else None
for d in('atp','acs','bls','lodes','prices','out'): os.makedirs(d,exist_ok=True)
def get(url,path,agent='Mozilla/5.0'):
    if not os.path.exists(path): subprocess.run(['curl','-fsSL','--retry','2','-A',agent,'-o',path,url],check=True)
C='https://www2.census.gov/'
for t in('b19001','b01001'): get(f'{C}programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-{t}.dat',f'acs/acsdt5y2024-{t}.dat')
get(C+'geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_tracts_national.zip','acs/2024_Gaz_tracts_national.zip')
get(C+'programs-surveys/metro-micro/geographies/reference-files/2023/delineation-files/list1_2023.xlsx','acs/cbsa.xlsx')
get(C+'geo/docs/reference/cenpop2020/blkgrp/CenPop2020_Mean_BG.txt','acs/cenpop_bg.txt');get(C+'programs-surveys/cbp/datasets/2023/cbp23msa.zip','acs/cbp23msa.zip')
R='https://alltheplaces-data.openaddresses.io/runs/2026-12-12-13-32-53/output/'
for s in 'anytime_fitness barrys club_pilates corepower_yoga_us crunch_fitness eos_fitness_us equinox f45_training golds_gym la_fitness life_time orangetheory_fitness pure_barre_us snap_fitness soulcycle twenty_four_hour_fitness_us vasa_fitness_us whole_foods trader_joes_us starbucks_us target_us dollar_general costco_ca_gb_us lululemon_ca_us aldi_sud_us kroger_us petsmart best_buy'.split(): get(R+s+'.geojson',f'atp/{s}.geojson')
if ua:
    B='https://www.bls.gov/'
    for y in(23,24,25):
        get(f'{B}cex/pumd/data/csv/intrvw{y}.zip',f'bls/intrvw{y}.zip',ua)
        if not os.path.isdir(f'bls/intrvw{y}'): zipfile.ZipFile(f'bls/intrvw{y}.zip').extractall('bls')
    for f in('atusresp','atusact','atuscps'):
        get(f'{B}tus/datafiles/{f}-0325.zip',f'bls/{f}-0325.zip',ua)
        if not os.path.exists(f'bls/{f}_0325.dat'): zipfile.ZipFile(f'bls/{f}-0325.zip').extractall('bls')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lodes.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'overture.py')).read())
