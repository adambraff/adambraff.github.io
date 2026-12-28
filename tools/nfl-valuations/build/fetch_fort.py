import re,html,os,urllib.request,sys
def get(u): return urllib.request.urlopen(u,timeout=60).read()
def ls(id):
    s=get(f'https://drive.google.com/embeddedfolderview?id={id}#list').decode()
    return [(re.search(r'(?:folders/|/d/)([\w-]+)',u).group(1),'folders/' in u,html.unescape(t)) for u,t in re.findall(r'href="(https://[^"]+)".*?flip-entry-title">([^<]+)<',s,flags=re.S)]
root='1KEUJIeLDZxYUJBWHwrRZ6hTUfTSuA_BT'
def child(id,name): return [i for i,f,t in ls(id) if t==name][0]
nfl=child(child(root,'NorthAmericanProLeagues'),'NFL')
want=['NFLTeamValues','NFLWinning','NFLIncomeExpense']
SKIP=('LATimes','taxes','Panthers11','quartiles')  # leaked or private-origin files are not used
def dl(id,path):
    for i,f,t in ls(id):
        p=path+'/'+t.replace('/','-')
        if any(k in p for k in SKIP): continue
        if f: dl(i,p); continue
        os.makedirs(path,exist_ok=True)
        if os.path.exists(p): continue
        try:
            d=get(f'https://drive.usercontent.google.com/download?id={i}&export=download&confirm=t'); open(p,'wb').write(d); print(len(d),p,i,flush=True)
        except Exception as e: print('ERR',p,e,flush=True)
for w in want: dl(child(nfl,w),w)
