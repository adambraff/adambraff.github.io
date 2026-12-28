import subprocess,re,json,os
from concurrent.futures import ThreadPoolExecutor
S='al ak az ar ca co ct de dc fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy'.split()
B='https://lehd.ces.census.gov/data/lodes/LODES8/'
def go(s):
    r={}
    for k,pat in(('wac',rf'{s}_wac_S000_JT00_(20\d\d)\.csv\.gz"'),('main',rf'{s}_od_main_JT00_(20\d\d)\.csv\.gz"'),('aux',rf'{s}_od_aux_JT00_(20\d\d)\.csv\.gz"')):
        d='wac' if k=='wac' else 'od'
        h=subprocess.run(['curl','-sL','-m','60',f'{B}{s}/{d}/'],capture_output=True,text=True).stdout
        y=max(re.findall(pat,h),default=None);r[k]=y
        if not y: continue
        f=f'{s}_wac_S000_JT00_{y}.csv.gz' if k=='wac' else f'{s}_od_{k}_JT00_{y}.csv.gz'
        if not os.path.exists('lodes/'+f): subprocess.run(['curl','-sL','-m','900','--retry','2','-o','lodes/'+f,f'{B}{s}/{d}/{f}'])
    return s,r
with ThreadPoolExecutor(3) as e: R=dict(e.map(go,S))
json.dump(R,open('lodes/years.json','w'));print(R)
