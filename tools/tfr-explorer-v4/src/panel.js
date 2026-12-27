// Builds one frozen set of country-years per explanation, exactly as models.py does.
const CT=['gdp','mort','urb','unemp','educ','net','wui'],DEFC=['gdp','mort','urb'];
function familyRows(D,f,s,lag){const p=D.pan;
  if(f=='rel'){const r=D.rel.filter(z=>s!='oecd'||p.oecd.includes(z[0])),cs=[...new Set(r.map(z=>z[0]))],ys=[...new Set(r.map(z=>z[1]))];return{n:r.length,ctl:DEFC,y:r.map(z=>z[3]),x:r.map(z=>z[2]),C:{gdp:r.map(z=>z[4]),mort:r.map(z=>z[5]),urb:r.map(z=>z[6])},ci:r.map(z=>cs.indexOf(z[0])),yi:r.map(z=>ys.indexOf(z[1])),c:r.map(z=>z[0]),yr:r.map(z=>z[1])}}
  const ctl=CT.filter(c=>c!=f),need=[f,...ctl],K=[];p.c.forEach((c,i)=>{if(s=='oecd'&&!p.oecd.includes(c))return;const t=[];for(let y=1991;y<=2023;y++){const j=y-p.y0;if(p.d.tfr[i][j]==null)continue;if(need.every(v=>p.d[v][i][j]!=null&&p.d[v][i][j-1]!=null))t.push([i,j])}if(t.length>=5)K.push(...t)});
  const cs=[...new Set(K.map(k=>k[0]))],ys=[...new Set(K.map(k=>k[1]))].sort((a,b)=>a-b),C={};for(const v of ctl)C[v]=K.map(([i,j])=>p.d[v][i][j-lag]);
  return{n:K.length,ctl,y:K.map(([i,j])=>p.d.tfr[i][j]),x:K.map(([i,j])=>p.d[f][i][j-lag]),C,ci:K.map(k=>cs.indexOf(k[0])),yi:K.map(k=>ys.indexOf(k[1])),c:K.map(k=>p.c[k[0]]),yr:K.map(k=>p.y0+k[1])}}
if(typeof module!=='undefined')module.exports={familyRows,CT,DEFC};
