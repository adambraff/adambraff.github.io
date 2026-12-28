"""Rebuild every number and the page from cached inputs:  python3 build/rebuild.py --cache /path/to/cache
Inputs come from analysis/fetch.py and analysis/collect_prices.py. No network access is needed here."""
import argparse,subprocess,sys,pathlib,hashlib,csv,os
a=argparse.ArgumentParser();a.add_argument('--cache',required=True);a.add_argument('--page-only',action='store_true');a=a.parse_args()
B=pathlib.Path(__file__).resolve().parent;c=pathlib.Path(a.cache).resolve();(c/'out').mkdir(exist_ok=True)
if not a.page_only:
    for s in('tracts','ce','atus','areas','clubs','prices','markets'): print('==',s,flush=True);subprocess.run([sys.executable,str(B/'analysis'/f'{s}.py')],cwd=c,check=True,stdout=open(c/'out'/f'{s}.log','w'))
subprocess.run([sys.executable,str(B/'make_page.py'),str(c)],check=True)
subprocess.run([sys.executable,str(B/'checks.py')],check=True)
