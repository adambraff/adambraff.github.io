// Cohort-component projection in 5-year steps from July 1, 2025 (thousands of people).
// c: country record; path(k): TFR in step k (0 = 2025-30); extra: net migrants a year (thousands) above or below the UN's assumption
const EX=[8,7,8,16,24,16,9,5,2,1,1,.8,.6,.5,.4,.3,.2,.1,0,0,0].map((x,i,a)=>x/a.reduce((p,q)=>p+q)/2);
function project(c,path,extra=0){
  let m=c.m.slice(),f=c.f.slice();const n=21,out=[{y:2025,m,f,births:c.b[75]}];
  for(let k=0;k<15;k++){
    const S=x=>c.s0[x].map((v,i)=>v+(c.s1[x][i]-v)*k/14),sm=S(0),sf=S(1),w=k<5?0:2,gm=c.g[w],gf=c.g[w+1];
    const m2=Array(n).fill(0),f2=Array(n).fill(0),ex=extra*5;
    for(let i=1;i<n;i++){m2[i]=m[i-1]*sm[i];f2[i]=f[i-1]*sf[i]}
    m2[n-1]+=m[n-1]*.1;f2[n-1]+=f[n-1]*.15; // the few who stay past 100
    for(let i=1;i<n;i++){m2[i]=Math.max(0,m2[i]+gm[i]*5+ex*EX[i]);f2[i]=Math.max(0,f2[i]+gf[i]*5+ex*EX[i])}
    let b=0;const t=path(k);
    for(let j=0;j<9;j++)b+=t*c.a[j]*(f[j+2]+f2[j+2])/2;
    m2[0]=Math.max(0,b*c.srb/(1+c.srb)*sm[0]+ex*EX[0]);f2[0]=Math.max(0,b/(1+c.srb)*sf[0]+ex*EX[0]);
    m=m2;f=f2;out.push({y:2030+5*k,m,f,births:b/5,tfr:t});
  }
  return out}
const sum=a=>a.reduce((x,y)=>x+y,0),pop=s=>sum(s.m)+sum(s.f),old=s=>(sum(s.m.slice(13))+sum(s.f.slice(13)))/pop(s);
if(typeof module!=='undefined')module.exports={project,pop,old,sum};
