import pandas as pd,numpy as np,json,scipy.stats as st
p=pd.read_csv('lt_prices.csv',header=None,names='ref name city st lon lat price faq url'.split())
c=pd.read_pickle('clubs.pkl');c=c[c.chain=='Life Time'].copy()
c['k']=c.lat.round(5).astype(str)+c.lon.round(5).astype(str);p['k']=p.lat.round(5).astype(str)+p.lon.round(5).astype(str)
d=c.merge(p.drop_duplicates('k')[['k','ref','price','url']],on='k');print(len(c),len(d));d['price']=d.price.astype(float)
print('dropped as dup:',p[~p.k.isin(c.k)].name.tolist())
print(d.price.describe(),d.price.value_counts().head(12).to_dict());print(d.sort_values('price')[['name','cbn','price','s3','m3','n3']].iloc[[*range(8),*range(-14,0)]].to_string())
d['x']=d.s3*100;d['lp']=np.log(d.price);d['ld']=np.log(d.n3)
def ols(y,X,g):
    A=X.T@X;b=np.linalg.solve(A,X.T@y);e=y-X@b;S=pd.DataFrame(X*e[:,None]).groupby(np.asarray(g)).sum().values;G=len(S);V=np.linalg.inv(A);C=V@S.T@S@V*G/(G-1)*(len(y)-1)/(len(y)-X.shape[1]);return b,np.sqrt(np.diag(C)),1-(e**2).sum()/((y-y.mean())**2).sum()
one=np.ones(len(d));m=d.cbn.fillna(d.name)
for y,n in((d.price,'$'),(d.lp,'log')):
    for X,l in((np.c_[one,d.x],'share'),(np.c_[one,d.x,d.ld],'share+density'),(np.c_[one,d.x,d.ld,d.ms*100],'+metro')):
        b,s,r=ols(y.values,X,m);print(n,l,b.round(4),s.round(4),'r2',round(r,3))
print('pearson',st.pearsonr(d.x,d.price),'spearman',st.spearmanr(d.x,d.price))
w=d[d.groupby('cbsa').cbsa.transform('size')>=2].copy()
for v in('price','x','ld','lp'): w['d'+v]=w[v]-w.groupby('cbsa')[v].transform('mean')
print('within',len(w),w.cbsa.nunique(),'r',st.pearsonr(w.dx,w.dprice));k=w.cbsa.nunique()
b,s,r=ols(w.dprice.values,np.c_[w.dx],w.cbsa);print('within slope',b,s,r);b,s,r=ols(w.dprice.values,np.c_[w.dx,w.dld],w.cbsa);print('+density',b,s,r)
w2=w[~w.cbn.str.contains('New York')];b,s,r=ols(w2.dprice.values,np.c_[w2.dx],w2.cbsa);print('ex NY',len(w2),b,s,r)
for n,g in w.groupby('cbn'):
    if len(g)>=6: print(n,len(g),'r',round(np.corrcoef(g.x,g.price)[0,1],2),'price',g.price.min(),g.price.max())
fe=w.price.var();print('share of price variance between metros',1-(w.dprice**2).sum()/((w.price-w.price.mean())**2).sum())
q=pd.qcut(d.x,4);print(d.groupby(q,observed=True).agg(n=('price','size'),x=('x','mean'),p=('price','median'),mean=('price','mean')))
d.to_pickle('lt.pkl')
