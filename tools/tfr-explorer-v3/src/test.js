const {project,pop,old}=require('./engine.js');const C=JSON.parse(require('fs').readFileSync('countries_raw.json'));
const er=[],eo=[];const show='KOR USA JPN CHN IND NGA ITA ISR DEU ARE WLD'.split(' ');
for(const k in C){const c=C[k];
const o=project(c,k=>c.T[k],0);const p50=pop(o[5]),p00=pop(o[15]);const e=[p50/c.P[5]-1,p00/c.P[15]-1];er.push([k,...e,c.P[0]]);eo.push(old(o[15])-c.o00[0]/c.P[15]);
 if(show.includes(k))console.log(k,'2025',pop(o[0])|0,c.P[0],'2050 err%',(e[0]*100).toFixed(1),'2100 err%',(e[1]*100).toFixed(1),'65+ 2100',(old(o[15])*100).toFixed(1),(c.o00[0]/c.P[15]*100).toFixed(1))}
const q=(a,p)=>a.sort((x,y)=>x-y)[Math.floor(a.length*p)];
for(const i of[1,2])console.log(['','2050','2100'][i],'median abs err',(100*q(er.map(e=>Math.abs(e[i])),.5)).toFixed(1),'p90',(100*q(er.map(e=>Math.abs(e[i])),.9)).toFixed(1));
console.log('old med abs pts',(100*q(eo.map(Math.abs),.5)).toFixed(1),er.sort((a,b)=>Math.abs(b[2])-Math.abs(a[2])).slice(0,8).map(e=>e[0]+(e[2]*100).toFixed(0)).join(' '));
