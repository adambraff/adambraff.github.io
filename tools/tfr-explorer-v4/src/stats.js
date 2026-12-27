// Fixed-effects regression by partialling out, with two-way clustered errors. Checked against models.py.
const t975=n=>{const z=1.959964;return z+(z**3+z)/(4*n)+(5*z**5+16*z**3+3*z)/(96*n*n)+(3*z**7+19*z**5+17*z**3-15*z)/(384*n**3)};
function demean(V,ids){for(const v of V){const n=v.length;if(!ids.length){let m=0;for(const z of v)m+=z;m/=n;for(let i=0;i<n;i++)v[i]-=m;continue}
  const B=ids.map(d=>{const K=Math.max(...d)+1,c=new Float64Array(K);for(const g of d)c[g]++;return{d,K,c}});
  for(let it=0;it<3000;it++){let mx=0;for(const{d,K,c}of B){const s=new Float64Array(K);for(let i=0;i<n;i++)s[d[i]]+=v[i];for(let k=0;k<K;k++){if(c[k])s[k]/=c[k];mx=Math.max(mx,Math.abs(s[k]))}for(let i=0;i<n;i++)v[i]-=s[d[i]]}if(ids.length==1||mx<1e-11)break}}return V}
const dot=(a,b)=>{let s=0;for(let i=0;i<a.length;i++)s+=a[i]*b[i];return s};
function resid(x,Q){const r=Float64Array.from(x);for(let p=0;p<2;p++)for(const q of Q){const b=dot(r,q);for(let i=0;i<r.length;i++)r[i]-=b*q[i]}return r}
function fwl(y,x,C,ci,yi,fe){const ids=fe=='cy'?[ci,yi]:fe=='c'?[ci]:fe=='y'?[yi]:[],Z=demean([y,x,...C].map(v=>Float64Array.from(v)),ids),raw=demean([Float64Array.from(x)],[])[0],y0=Z[0],x0=Z[1],Vr=dot(raw,raw),V0=dot(x0,x0);
  if(V0<1e-10*Math.max(1,Vr))return{none:'absorbed',fe:0,rem:0};
  const Q=[];for(let k=2;k<Z.length;k++){const n0=dot(Z[k],Z[k]),r=resid(Z[k],Q),n1=dot(r,r);if(n1>1e-12*n0&&n1>0){const s=Math.sqrt(n1);Q.push(r.map(v=>v/s))}}
  const xs=resid(x0,Q),ys=resid(y0,Q),V=dot(xs,xs);if(V<1e-9*V0)return{none:'collinear',fe:V0/Vr,rem:0};
  const b=dot(xs,ys)/V,e=ys.map((v,i)=>v-b*xs[i]),cl=id=>{const s={};for(let i=0;i<e.length;i++)s[id(i)]=(s[id(i)]||0)+e[i]*xs[i];return Object.values(s).reduce((p,q)=>p+q*q,0)},gc=new Set(ci).size,gy=new Set(yi).size;
  const A=cl(i=>ci[i])*gc/(gc-1),B=cl(i=>yi[i])*gy/(gy-1);let v=A+B-cl(i=>ci[i]*1e4+yi[i]);if(v<=0)v=Math.max(A,B);const se=Math.sqrt(v)/V,t=t975(Math.min(gc,gy)-1);
  return{b,se,lo:b-t*se,hi:b+t*se,n:y.length,gc,gy,rem:V/V0,fe:V0/Vr,r2w:1-dot(e,e)/dot(y0,y0),xs,ys}}
function ols(x,y){const n=x.length,mx=x.reduce((a,b)=>a+b)/n,my=y.reduce((a,b)=>a+b)/n,xs=x.map(v=>v-mx),ys=y.map(v=>v-my),V=dot(xs,xs),b=dot(xs,ys)/V,e=ys.map((v,i)=>v-b*xs[i]),se=Math.sqrt(dot(e,e)/(n-2)/V),t=t975(n-2);return{b,se,lo:b-t*se,hi:b+t*se,n,gc:n,gy:null,rem:1,fe:1,xs,ys,mx,my}}
if(typeof module!=='undefined')module.exports={fwl,ols,t975,demean,dot};
