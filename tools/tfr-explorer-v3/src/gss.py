import pandas as pd,numpy as np,base64,json
d=pd.read_csv('/home/claude/site/tools/fertility-explorer/gss_children_demographics.csv')
n0=len(d);d=d[(d.CHILDS>=0)&(d.AGE>=18)].copy()
yrs=sorted(d.YEAR.unique());print(len(yrs),n0,len(d))
ideal=np.where((d.CHLDIDEL>=0)&(d.CHLDIDEL<=7),d.CHLDIDEL,15).astype(int);A=lambda x:np.asarray(x).astype(int)
mar=np.select([d.MARITAL==1,d.MARITAL.isin([2,3,4]),d.MARITAL==5],[1,2,3],0)
ed=np.select([(d.EDUC<0),d.EDUC<12,d.EDUC==12,d.EDUC<16],[0,1,2,3],4)
rel=np.select([d.RELIG<0,d.RELIG==4],[0,2],1)
v=(np.searchsorted(np.array(yrs),d.YEAR.to_numpy()).astype(int)|(A(d.SEX==2)<<6)|(A(d.AGE.clip(upper=89)-18)<<7)|(A(d.CHILDS)<<14)|(ideal<<18)|(mar<<22)|(ed<<24)|(rel<<27)).astype('uint32')
print(d.SEX.value_counts().to_dict())
import gzip;z=gzip.compress(v.tobytes(),9);print(len(v)*4,len(z))
json.dump(dict(y=[int(y) for y in yrs],b=base64.b64encode(z).decode()),open('gss.json','w'))
d['ed']=ed;d['mar']=mar;d['rel']=rel;d['dec']=d.YEAR//10*10
w=d[(d.SEX==2)&d.AGE.between(40,55)&(mar>0)&(ed>0)&(rel>0)];print(w.groupby('dec').size().to_dict(),w.groupby('dec').CHILDS.mean().round(2).to_dict())
def rake(x,cols):
    b=w[w.dec==1970];W=np.ones(len(x))
    for _ in range(200):
        for c in cols:
            t=b[c].value_counts(normalize=True);W/=W.sum();s=pd.Series(W,index=x.index).groupby(x[c]).sum();W=W*x[c].map(t/s).fillna(0).values
    return W/W.sum()
for dec in range(1980,2030,10):
    x=w[w.dec==dec];print(dec,'actual',round(x.CHILDS.mean(),2),{ '+'.join(c):round((rake(x,c)*x.CHILDS).sum(),2) for c in(['mar'],['ed'],['rel'],['mar','ed','rel'])},{c:x[c].value_counts(normalize=True).round(2).sort_index().tolist() for c in('mar','ed','rel')})
b=w[w.dec==1970];print('70s',{c:b[c].value_counts(normalize=True).round(2).sort_index().tolist() for c in('mar','ed','rel')},b.CHILDS.std())
import itertools
rng=np.random.default_rng(7);w=w.reset_index(drop=True)
code={c:w[c].to_numpy() for c in('mar','ed','rel')};ch=w.CHILDS.to_numpy(float);dec=w.dec.to_numpy()
def rk(ix,b,cols):
    W=np.ones(len(ix))/len(ix)
    for _ in range(25 if len(cols)>1 else 1):
        for c in cols:
            K=6;t=np.bincount(code[c][b],minlength=K)/len(b);s=np.bincount(code[c][ix],W,minlength=K);W=W*np.divide(t,s,out=np.zeros(K),where=s>0)[code[c][ix]];W/=W.sum()
    return W@ch[ix]
F={};D=range(1970,2030,10);I={x:np.where(dec==x)[0] for x in D}
for r_ in range(0,4):
  for cols in itertools.combinations(('mar','ed','rel'),r_):
    line=[round(rk(I[x],I[1970],cols),3) if cols else round(ch[I[x]].mean(),3) for x in D];B=[]
    if cols:
      for _ in range(1000):
        b=rng.choice(I[1970],len(I[1970]));z=rng.choice(I[2020],len(I[2020]));a0,a1=ch[b].mean(),ch[z].mean();B.append((rk(z,b,cols)-a1)/(a0-a1))
    a0,a1=ch[I[1970]].mean(),ch[I[2020]].mean()
    F['+'.join(cols)]=dict(l=line,s=round(100*(line[-1]-a1)/(a0-a1),1),ci=[round(100*x,1) for x in np.percentile(B,[2.5,97.5])] if B else None)
mix={c:{str(x):[round(100*float((code[c][I[x]]==v).mean()),1) for v in range(1,n+1)] for x in(1970,2020)} for c,n in(('mar',3),('ed',4),('rel',2))}
json.dump(dict(F=F,mix=mix,n=[len(I[x]) for x in D]),open('freeze.json','w'));print({k:(v['s'],v['ci']) for k,v in F.items()},mix)
