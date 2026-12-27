// Cohort-component projection in 5-year steps from July 1, 2025 (thousands of people).
// opts: {tfr, ramp:'now'|'2040', mode:'un'|'rate', rate: net migrants a year per 1,000 residents, path: optional TFR by step, frozen: hold survival at today's level}
const MIGAGE=[8,7,8,16,24,16,9,5,2,1,1,.8,.6,.5,.4,.3,.2,.1,0,0,0].map((x,i,a)=>x/a.reduce((p,q)=>p+q)/2),NA=21;
const sum=a=>a.reduce((x,y)=>x+y,0),pop=s=>sum(s.m)+sum(s.f),old=s=>(sum(s.m.slice(13))+sum(s.f.slice(13)))/pop(s);
function spread(m,f,M){ // adds M net migrants by age; emigrants leave in proportion to age profile x residents, never below zero
  if(M>=0){for(let i=0;i<NA;i++){m[i]+=M*MIGAGE[i];f[i]+=M*MIGAGE[i]}return M}
  let left=-M;for(let it=0;it<60&&left>1e-9;it++){let W=0;for(let i=0;i<NA;i++)W+=(m[i]+f[i])*MIGAGE[i];if(W<1e-9)break;const L=left;for(let i=0;i<NA;i++)for(const a of[m,f]){const t=Math.min(a[i],L*a[i]*MIGAGE[i]/W);a[i]-=t;left-=t}}
  return M+left}
function project(c,o){
  const start=c.t[75],world=!!o.world,T=k=>o.path?o.path[k]:o.ramp=='now'?o.tfr:k>=3?o.tfr:start+(o.tfr-start)*(k+.5)/3.5;
  let m=c.m.slice(),f=c.f.slice();const out=[{y:2025,m,f,births:null,deaths:null,net:null,ok:true}];
  for(let k=0;k<15;k++){
    const S=x=>c.s0[x].map((v,i)=>o.frozen?v:v+(c.s1[x][i]-v)*k/14),sm=S(0),sf=S(1),t=T(k),P0=sum(m)+sum(f);
    const base=(M)=>{const a=Array(NA).fill(0),b=Array(NA).fill(0);for(let i=1;i<NA;i++){a[i]=m[i-1]*sm[i];b[i]=f[i-1]*sf[i]}a[NA-1]+=m[NA-1]*.1;b[NA-1]+=f[NA-1]*.15;
      let net=0,clip=0;if(world){}else if(o.mode=='rate')net=spread(a,b,M);else{const w=k<5?0:2;for(let i=1;i<NA;i++)for(const[z,g]of[[a,c.g[w][i]],[b,c.g[w+1][i]]]){const v=z[i]+g*5,u=Math.max(0,v);net+=u-z[i];z[i]=u}}
      let B=0;for(let j=0;j<9;j++)B+=t*c.a[j]*(f[j+2]+b[j+2])/2;const bm=B*c.srb/(1+c.srb),bf=B/(1+c.srb);a[0]+=bm*sm[0];b[0]+=bf*sf[0];return{a,b,B,net,P:sum(a)+sum(b)}};
    let r=base(0),M=0;if(o.mode=='rate'&&!world&&o.rate){for(let it=0;it<40;it++){const M2=o.rate*(P0+r.P)/2*5/1000;if(Math.abs(M2-M)<1e-9)break;M=M2;r=base(M)}} // five-year flow = rate x mid-period residents x 5 / 1,000
    out.push({y:2030+5*k,m:r.a,f:r.b,births:r.B/5,deaths:(P0+r.B+r.net-r.P)/5,net:r.net/5,tfr:t,ok:Math.abs(r.net-M)<1e-6||o.mode!='rate',exposure:(P0+r.P)/2});m=r.a;f=r.b}
  return out}
// daughters who are born per newborn girl: age-specific birth rates x share of births that are girls x female survival from birth
function nrr(c,tfr){let l=c.s0[1][0],r=0;for(let i=1;i<=10;i++){const prev=l;l*=c.s0[1][i];if(i>=2)r+=tfr*c.a[i-2]/(1+c.srb)*l}return r}
if(typeof module!=='undefined')module.exports={project,pop,old,sum,nrr,spread};
