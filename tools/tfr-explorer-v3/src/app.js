const $=i=>document.getElementById(i),PINK='#D6336C',BLUE='#0080A3',INK='#12313F',LINE='#C5D3D8',SOFT='#4C6570';
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const people=k=>k>=1e6?(k/1e6).toFixed(1)+' billion':k>=1e4?Math.round(k/1e3)+' million':k>=1e3?(k/1e3).toFixed(1)+' million':Math.round(k*(k<10?100:1)/ (k<10?100:1)).toLocaleString('en-US')+',000';
const unz=async b=>new Response(new Blob([Uint8Array.from(atob(b),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const T=(x,y,t,o='')=>`<text x="${x}" y="${y}" ${o}>${esc(t)}</text>`,L=(x,y,X,Y,o='')=>`<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}" ${o}/>`;
const path=p=>'M'+p.map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L');
const nar=()=>innerWidth<=860,vb=(i,w,h)=>$(i).setAttribute('viewBox',`0 0 ${w} ${h}`);
let D,G,cur='KOR',tfr=.75,extra=0,S=[],births=[],mig0=0;
const the=k=>/^(United|Netherlands|Philippines|Gambia|DR |Dominican|Central African)/.test(D.C[k].n)?'the '+D.C[k].n:k=='WLD'?'the world':D.C[k].n;

/* ---------- blanket ---------- */
const N0=1950,NY=151;let gl,prog,tex,loc,amp=0,mx=.5,my=.5,t0=0,raf=0,group=1;
const VS='attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
const FS=`precision highp float;uniform vec2 R;uniform sampler2D W;uniform float N,A,T,D;uniform vec2 M;
float H(vec2 p){float a=p.x*5.2+p.y*2.6+.7*sin(p.y*2.3+p.x),b=p.x*3.4-p.y*4.4+1.2+.6*sin(p.x*2.1);float h=.016*pow(.5+.5*sin(a),3.)+.014*pow(.5+.5*sin(b),4.)+.004*sin(p.x*13.+p.y*5.);
 vec2 q=p-M;float r=length(q);h+=A*(.05*exp(-r*r*26.)+.016*sin(r*30.-T*9.)*exp(-r*3.6));return h;}
void main(){vec2 p=gl_FragCoord.xy/R.y;float e=.002;float h=H(p);vec2 g=vec2(H(p+vec2(e,0.))-h,H(p+vec2(0.,e))-h)/e;
 float asp=R.x/R.y;float x=(p.x+g.x*.034)/asp;float u=clamp(x,0.,.99999)*N;float i=floor(u);float w=texture2D(W,vec2((i+.5)/N,.5)).r;
 float d=abs(fract(u)-.5)*2.;float aa=N/R.x*2.2;float s=1.-smoothstep(w-aa,w+aa,d);s*=smoothstep(0.,aa,w);
 vec3 c=mod(i,2.)<1.?vec3(.875,.235,.455):vec3(.04,.53,.66);vec3 col=mix(vec3(.985,.99,.99),c,s);
 vec2 f=gl_FragCoord.xy/D*1.55;float wv=.5+.5*sin(f.x+3.14159*floor(mod(f.y/3.14159,2.)));float th=.5+.5*sin(f.y*2.);
 col*=.945+.055*wv+.03*th*wv;
 vec3 n=normalize(vec3(-g*1.7,1.));float l=dot(n,normalize(vec3(-.45,.6,.75)));float sd=clamp((l-.68)*2.3+.9,0.,1.12);col*=mix(vec3(.66,.78,.85),vec3(1.),min(sd,1.));col+=max(sd-1.,0.)*.35;
 gl_FragColor=vec4(min(col,1.),1.);}`;
function initCloth(){const c=$('cloth');gl=c.getContext('webgl',{antialias:false,preserveDrawingBuffer:true});if(!gl)return;
  const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o};
  try{prog=gl.createProgram();gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS));gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(prog);gl.useProgram(prog)}catch(e){console.warn(e);gl=null;return}
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const a=gl.getAttribLocation(prog,'a');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
  tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  loc={};for(const u of['R','N','A','T','D','M'])loc[u]=gl.getUniformLocation(prog,u)}
let widths=[];
function sizeCloth(){const c=$('cloth'),d=Math.min(devicePixelRatio||1,2),w=c.clientWidth,h=c.clientHeight;c.width=w*d;c.height=h*d;group=w<700?3:1;
  const n=NY/group|0,pos=y=>((y-N0)/group+.5)/(NY/group)*100;let s='';for(const y of w<700?[1975,2025,2075]:[1960,1980,2000,2025,2050,2075])s+=`<span style="left:${pos(y)}%">${y==2025?'Today':y}</span>`;$('years').innerHTML=s;$('today').style.left=(2026-N0)/NY*100+'%'}
function setWidths(){const mxb=Math.max(...births);widths=[];for(let i=0;i<NY;i+=group){let s=0,n=0;for(let j=i;j<Math.min(NY,i+group);j++){s+=births[j];n++}widths.push(s/n/mxb)}}
function drawCloth(){const c=$('cloth');setWidths();const n=widths.length;
  if(!gl){const x=c.getContext('2d');if(!x)return;x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);widths.forEach((w,i)=>{x.fillStyle=i%2?BLUE:PINK;const s=c.width/n;x.fillRect((i+.5-w*.47)*s,0,w*.94*s,c.height)});return}
  const b=new Uint8Array(n*4);widths.forEach((w,i)=>{b[i*4]=Math.round(w*240);b[i*4+3]=255});gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,n,1,0,gl.RGBA,gl.UNSIGNED_BYTE,b);
  gl.viewport(0,0,c.width,c.height);gl.uniform2f(loc.R,c.width,c.height);gl.uniform1f(loc.N,n);gl.uniform1f(loc.A,amp);gl.uniform1f(loc.T,(performance.now()-t0)/1000);gl.uniform1f(loc.D,c.width/c.clientWidth);gl.uniform2f(loc.M,mx*c.width/c.height,my);gl.drawArrays(gl.TRIANGLES,0,3)}
function wave(a){if(calm||!gl){drawCloth();return}amp=Math.max(amp,a);if(raf)return;t0=performance.now();let last=t0;const f=t=>{amp*=Math.exp(-(t-last)/650);last=t;if(amp<.012){amp=0;raf=0;drawCloth();return}drawCloth();raf=requestAnimationFrame(f)};raf=requestAnimationFrame(f)}
function hover(e){const c=$('cloth'),r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width;mx=x;my=1-(e.clientY-r.top)/r.height;const i=Math.max(0,Math.min(widths.length-1,x*widths.length|0)),y=N0+i*group;
  const v=births.slice(i*group,i*group+group),a=v.reduce((p,q)=>p+q,0)/v.length,t=$('tip');t.textContent=(group>1?`${y} to ${y+v.length-1}`:y)+': '+people(a)+' babies'+(group>1?' a year':'');t.style.left=Math.max(110,Math.min(r.width-110,x*r.width))+'px';t.style.opacity=1;wave(.55)}

/* ---------- projection ---------- */
const now=c=>c.t[75],fpath=(c,v)=>k=>k>=3?v:now(c)+(v-now(c))*(k+.5)/3.5;
function run(){const c=D.C[cur];S=project(c,fpath(c,tfr),extra);births=c.b.slice();for(let y=2026;y<=2100;y++){const p=(y-2027.5)/5,i=Math.floor(p),f=p-i,g=j=>S[Math.max(1,Math.min(15,j+1))].births;births.push(p<0?c.b[75]+(S[1].births-c.b[75])*(y-2025)/2.5:g(i)+(g(i+1)-g(i))*f)}}
const at=(y)=>{const p=(y-2025)/5,i=Math.min(14,Math.floor(p)),f=p-i,mixx=k=>S[i][k].map((v,j)=>v+(S[i+1][k][j]-v)*f);return{m:mixx('m'),f:mixx('f')}};
function pyramid(){const y=+$('yr').value,c=D.C[cur],s=at(y),tot=pop(s),M=Math.max(...c.m,...c.f,...S[15].m,...S[15].f,...S[7].m,...S[7].f)*1.02,W=600,mid=300,gap=30,w=mid-gap,h=23,top=36;
  let o='',px=v=>v/M*w;
  const Y=i=>top+(20-i)*h;
  for(let i=0;i<21;i++){o+=`<rect x="${mid-gap-px(s.m[i])}" y="${Y(i)}" width="${px(s.m[i])}" height="${h-3}" fill="${BLUE}"/><rect x="${mid+gap}" y="${Y(i)}" width="${px(s.f[i])}" height="${h-3}" fill="${PINK}"/>`;
    if(i%2==0)o+=T(mid,Y(i)+16,i==20?'100+':i*5,'text-anchor="middle"')}
  const out=(a,sg)=>{let p=[];for(let i=20;i>=0;i--){const x=mid+sg*(gap+px(a[i]));p.push([x,Y(i)-1.5],[x,Y(i)+h-1.5])}return`<path d="${path(p)}" fill="none" stroke="${INK}" stroke-width="2" stroke-dasharray="5 4"/>`};
  o+=out(c.m,-1)+out(c.f,1);o+=T(0,18,'Men','class="big"')+T(W,18,'Women','class="big" text-anchor="end"')+`<text x="${mid}" y="20" text-anchor="middle" style="font:850 30px Any;font-stretch:85%">${y}</text>`;
  o+=T(0,top+21*h+22,'Age in the center. Dashed outline: 2025.',`style="fill:${SOFT}"`);
  $('pyr').innerHTML=o;
  const r=Math.round(tfr*100)/100;$('futH').textContent=`At ${r.toFixed(r*10%1?2:1)} children per woman, ${the(cur)} ${y>2025?'has':'starts with'} ${people(tot)} people in ${y}, ${Math.round(old(s)*100)}% of them 65 or older`;totals(y)}
function totals(y){const c=D.C[cur],p=S.map(pop),m=Math.max(...p,...c.P)*1.05,E=nar()?222:408,X=v=>8+(v-2025)/75*(E-8),Y=v=>230-v/m*200;vb('tot',nar()?380:560,270);
  const mine=p.map((v,i)=>[X(2025+i*5),Y(v)]),un=c.P.map((v,i)=>[X(2025+i*5),Y(v)]);let a=mine[15][1],b=un[15][1];if(Math.abs(a-b)<44){const q=(a+b)/2,s=a<b?-1:1;a=q+s*22;b=q-s*22}
  a=Math.min(a,222);b=Math.min(b,222);if(Math.abs(a-b)<44){if(a<b)a=b-44;else b=a-44}
  const pt=pop(at(y));$('tot').innerHTML=L(8,230,E,230,`stroke="${INK}"`)+(nar()?[2025,2100]:[2025,2050,2075,2100]).map(v=>T(X(v),252,v,`text-anchor="${v==2025?'start':'middle'}"`)).join('')+`<path d="${path(un)}" fill="none" stroke="${INK}" stroke-width="2" stroke-dasharray="6 5"/><path d="${path(mine)}" fill="none" stroke="${PINK}" stroke-width="4"/><circle cx="${X(y)}" cy="${Y(pt)}" r="7" fill="${PINK}" stroke="#fff" stroke-width="2"/>`+
  T(E+12,a-2,people(p[15]),'class="big"')+T(E+12,a+16,'your setting')+T(E+12,b-2,people(c.P[15]),'class="big"')+T(E+12,b+16,'UN’s 2024 forecast')+T(8,18,'Total population','class="big"')}
const babe=p=>`<svg viewBox="0 0 19 27" aria-hidden="true"><path d="M9.5 1C4 1 1.5 5 2 11l2 12c.6 3 10.400 3 11 0l2-12C17.500 5 15 1 9.500 1z" fill="#fff" stroke="${INK}" stroke-width="1.300"/><circle cx="9.500" cy="8" r="4.300" fill="${p?'#F6C9A8':'#A9714B'}"/><path d="M5.200 7a4.300 4.300 0 0 1 8.600 0z" fill="${p?PINK:BLUE}"/><path d="M3 15.500h13M3.500 18.500h12M4 21.500h11" stroke="${p?PINK:BLUE}" stroke-width="1.500"/></svg>`;
function gens(){const c=D.C[cur];let l=1;for(let i=0;i<7;i++)l*=(c.s0[1][i]+c.s1[1][i])/2;const g=tfr/(1+c.srb)*l,n=[100,100*g,100*g*g].map(Math.round);
  $('genT').textContent=`If everyone had ${tfr.toFixed(2)} children per woman, 100 people would have ${n[1]} children and ${n[2]} grandchildren.`;
  $('babies').innerHTML=['people','children','grandchildren'].map((t,i)=>`<div><span><strong>${n[i]}</strong>${t}</span><div class="kids">${Array.from({length:Math.min(n[i],400)},(_,j)=>babe((j*7+i)%2)).join('')}</div></div>`).join('')}
function ui(){const c=D.C[cur],v=tfr.toFixed(2);for(const i of['tfr','tfr2'])$(i).value=tfr;$('tfrOut').textContent=$('tfrOut2').textContent=v;
  const m=mig0+extra/c.P[0]*1000;$('migOut').textContent=(m<0?'−':'')+Math.abs(m).toFixed(1);
  const more=births[150]>births[75];$('h1').textContent=more?'More babies':'Fewer babies';$('h1').style.fontStretch=Math.round(Math.max(50,Math.min(more?118:125,50+(births[150]/births[75])*62)))+'%';
  $('herotext').textContent=`Each stripe is ${group>1?'three years':'one year'} of births in ${the(cur)}, from 1950 to 2100. Wider stripes mean more babies. Move the slider to change the stripes after today.`;
  $('cloth').setAttribute('aria-label',`Striped blanket showing births in ${the(cur)}: ${people(births[0])} in 1950, ${people(births[75])} in 2025 and ${people(births[150])} in 2100 at your setting`)}
function update(w){run();ui();pyramid();gens();my=.55;mx=.75;wave(w??.35);try{history.replaceState(null,'',`#${cur}-${tfr.toFixed(2)}`)}catch(e){}}
function pick(k,v){cur=k;const c=D.C[k];extra=0;tfr=v??Math.round(now(c)*20)/20;const M=Math.max(4,Math.ceil(now(c)+.5));$('tfr').max=$('tfr2').max=M;mig0=Math.round(c.mm/c.P[0]*2000)/2;$('mig').min=mig0-10;$('mig').max=mig0+10;$('mig').value=mig0;$('migL').style.display=k=='WLD'?'none':'';$('country').value=k;update(.8)}
let timer=0;function play(){if(timer){cancelAnimationFrame(timer);timer=0;$('play').textContent='Play';return}if(calm){$('yr').value=2100;pyramid();return}
  $('play').textContent='Pause';let s=performance.now(),y0=+$('yr').value;if(y0>=2100)y0=2025;const f=t=>{const y=Math.min(2100,y0+(t-s)/90);$('yr').value=Math.floor(y);pyramid();if(y>=2100){timer=0;$('play').textContent='Play';return}timer=requestAnimationFrame(f)};timer=requestAnimationFrame(f)}

/* ---------- delay ---------- */
let seed=[];
function delay(){const C=+$('cfr').value,r=+$('rate').value/10,cv=$('dots'),d=Math.min(devicePixelRatio||1,2),w=cv.clientWidth,h=cv.clientHeight;cv.width=w*d;cv.height=h*d;const x=cv.getContext('2d');x.scale(d,d);
  const A=20,B=50,shift=t=>{const a=A+(B-A)*(1-r);return t<A?t:t<a?A+(t-A)/(1-r):B+(t-a)};const m=C*(1-r),pad=4,X=t=>pad+(t/70)*(w-pad*2),rows=22,top=30,ph=h-226,rh=ph/rows;
  x.fillStyle='rgba(255,255,255,.62)';x.fillRect(X(A),0,X(B)-X(A),h-26);
  x.font='600 16px Atk';x.fillStyle=INK;x.textAlign='center';x.fillText(r?'Mothers getting older':'No delay',X(35),20);
  const per=Math.round(C*8);
  for(let i=0;i<rows;i++){const c=-30+i*4;for(let j=0;j<per;j++){const q=(j+.5+(seed[i*31+j]||0)*.7)/per,z=Math.log(q/(1-q))*.55,t=shift(c+28+z*5.6);if(t<0||t>70)continue;x.beginPath();x.arc(X(t),top+rh*(i+.5),Math.min(4.6,rh*.42),0,7);x.fillStyle=(i%2)?BLUE:PINK;x.fill()}}
  const y0=h-28,Y=v=>y0-v/3.1*150;x.strokeStyle=INK;x.lineWidth=1.5;x.beginPath();x.moveTo(pad,y0);x.lineTo(w-pad,y0);x.stroke();
  x.setLineDash([5,4]);x.beginPath();x.moveTo(pad,Y(C));x.lineTo(w-pad,Y(C));x.stroke();x.setLineDash([]);
  x.lineWidth=4;x.strokeStyle=PINK;x.beginPath();x.moveTo(X(0),Y(C));x.lineTo(X(A),Y(C));x.lineTo(X(A),Y(m));x.lineTo(X(B),Y(m));x.lineTo(X(B),Y(C));x.lineTo(X(70),Y(C));x.stroke();
  x.fillStyle=INK;x.font='700 17px Atk';x.fillText(m.toFixed(2),X(35),Y(m)+22);x.textAlign='left';x.fillText('Measured rate: '+C.toFixed(1),X(0),Y(C)-10);
  x.font='16px Atk';x.textAlign='left';x.fillText('Year 0',X(0),h-8);x.textAlign='center';x.fillText('Year 20',X(20),h-8);x.fillText('Year 50',X(50),h-8);
  $('cOut').textContent=C.toFixed(1);$('rOut').textContent=(r*10).toFixed(1);const drop=Math.round(r*100);
  $('delH').textContent=r?`Waiting can make fertility look ${drop}% lower than it is`:'With no delay, the measured rate is right';
  $('delTxt').textContent=r?`Every woman still has ${C.toFixed(1)} children. While mothers are getting older, the measured rate is ${m.toFixed(2)}.`:`Every woman has ${C.toFixed(1)} children, and the measured rate is ${C.toFixed(1)}.`}
function adj(){const ks='FRA USA GBR SWE COL CHL THA ITA JPN CHN KOR'.split(' ').map(k=>{const c=D.C[k],a=c.t[73],r=(c.mac[1]-c.mac[0])/10;return{n:c.n,a,b:a/(1-r)}}).sort((p,q)=>q.a-p.a),X=v=>nar()?145+(v-.5)/1.7*212:170+(v-.5)/1.7*510;vb('adj',nar()?380:720,470);let o=nar()?'':L(X(2.1),8,X(2.1),430,`stroke="${INK}" stroke-width="2" stroke-dasharray="6 5"`)+T(X(2.1),456,'2.1 replaces a generation',`text-anchor="end" dx="22"`);
  ks.forEach((k,i)=>{const y=24+i*37;o+=T(0,y+5,k.n,'class="big"')+L(X(k.a),y,X(k.b),y,`stroke="${PINK}" stroke-width="7"`)+`<circle cx="${X(k.a)}" cy="${y}" r="8" fill="#FBDDE6" stroke="${PINK}" stroke-width="3"/><circle cx="${X(k.b)}" cy="${y}" r="9.500" fill="${PINK}"/>`+T(X(k.a)-16,y+5,k.a.toFixed(2),'text-anchor="end"')+T(X(k.b)+17,y+5,k.b.toFixed(2),`style="paint-order:stroke;stroke:#FBDDE6;stroke-width:5"`)});$('adj').innerHTML=o}

/* ---------- game ---------- */
const GX=[2002.5,2007.5,2012.5,2017.5,2022];let q=[],gi=0,mine=[],shown=false,won=0,played=0,gMax=4,drag=-1;
const g0=()=>nar()?1970:1950,gx=y=>nar()?28+(y-1970)/55*292:44+(y-1950)/75*592,GR=()=>gx(2025),gy=v=>420-v/gMax*390,tr=(k)=>{const t=D.C[k].t;return[2000,2005,2010,2015,2020].map((s,i)=>{const v=t.slice(s-1950,(i==4?2024:s+5)-1950);return v.reduce((a,b)=>a+b)/v.length})};
const miss=(a,b)=>a.reduce((s,v,i)=>s+Math.abs(v-b[i]),0)/5;
function newRound(){const k=q[gi%q.length],c=D.C[k];shown=false;mine=Array(5).fill(Math.round(c.t[49]*20)/20);gMax=Math.ceil(Math.max(...c.t.slice(0,50))+.6);$('gname').textContent=c.n;$('gshow').style.display='';$('gnext').className='';$('gres').textContent='';drawG()}
function drawG(){const k=q[gi%q.length],c=D.C[k],a=tr(k),[u,lo,hi]=D.U[k];let o='';
  for(let v=0;v<=gMax;v+=gMax>5?2:1)o+=L(gx(g0()),gy(v),GR(),gy(v),`stroke="${LINE}"`)+T(gx(g0())-10,gy(v)+5,v,'text-anchor="end"');
  vb('gsvg',nar()?380:720,470);for(const y of nar()?[1970,2000,2023]:[1950,1975,2000,2023])o+=T(gx(y),448,y,'text-anchor="middle"');
  const hist=c.t.slice(g0()-1950,50).map((v,i)=>[gx(g0()+i),gy(v)]),s=[gx(1999),gy(c.t[49])],P=v=>[s,...v.map((z,i)=>[gx(GX[i]),gy(z)])];
  o+=`<rect x="${gx(1999.5)}" y="20" width="${gx(2025)-gx(1999.5)}" height="400" fill="#FBDDE6" opacity=".55"/>`;
  if(shown)o+=`<path d="${path([...hi.map((z,i)=>[gx(GX[i]),gy(z)]),...lo.map((z,i)=>[gx(GX[i]),gy(z)]).reverse()])}Z" fill="${BLUE}" opacity=".2"/><path d="${path(u.map((z,i)=>[gx(GX[i]),gy(z)]))}" fill="none" stroke="${BLUE}" stroke-width="4"/><path d="${path(c.t.slice(49,74).map((v,i)=>[gx(1999+i),gy(v)]))}" fill="none" stroke="${INK}" stroke-width="5"/>`;
  o+=`<path d="${path(hist)}" fill="none" stroke="${INK}" stroke-width="5"/><path d="${path(P(mine))}" fill="none" stroke="${PINK}" stroke-width="4" stroke-dasharray="${shown?'':'9 6'}"/>`;
  mine.forEach((v,i)=>o+=`<circle data-i="${i}" cx="${gx(GX[i])}" cy="${gy(v)}" r="${shown?5:10}" fill="${PINK}" stroke="#fff" stroke-width="2.500" ${shown?'':`tabindex="0" role="slider" aria-label="Your forecast for ${['2000 to 2004','2005 to 2009','2010 to 2014','2015 to 2019','2020 to 2023'][i]}" aria-valuemin="0" aria-valuemax="${gMax}" aria-valuenow="${v}"`}/>`);
  if(shown){let e=[[a[4],'Actual',INK],[u[4],'UN',BLUE],[mine[4],'You',PINK]].map(z=>({y:gy(z[0]),t:z[1],c:z[2]})).sort((p,z)=>p.y-z.y);for(let i=1;i<3;i++)if(e[i].y-e[i-1].y<20)e[i].y=e[i-1].y+20;const ov=e[2].y-414;if(ov>0)e.forEach(z=>z.y-=ov);e.forEach(z=>o+=`<circle cx="${GR()+8}" cy="${z.y}" r="5" fill="${z.c}"/>`+T(GR()+17,z.y+5,z.t,'class="big"'))}
  else o+=T(gx(2012),42,'Drag','text-anchor="middle" class="big"');
  $('gsvg').innerHTML=o;$('gsvg').setAttribute('aria-label','Fertility in '+c.n)}
function reveal(){const k=q[gi%q.length],a=tr(k),m=miss(mine,a),u=miss(D.U[k][0],a),t=Math.abs(m-u)<.005;shown=true;played++;if(m<u&&!t)won++;drawG();$('gshow').style.display='none';$('gnext').className='go';
  $('gres').textContent=`You missed by ${m.toFixed(2)} children on average, and the UN missed by ${u.toFixed(2)}. ${t?'Call it a tie.':m<u?'You win this one.':'The UN wins this one.'}`;$('gtally').textContent=`You have beaten the UN in ${won} of ${played}.`}
function gmove(e){if(shown)return;const r=$('gsvg').getBoundingClientRect(),X=(e.clientX-r.left)/r.width*(nar()?380:720),Y=(e.clientY-r.top)/r.height*470;if(e.type=='pointerdown'&&X<gx(1998))return;let i=drag;if(e.type=='pointerdown'||drag>=0){i=GX.map((g,j)=>[Math.abs(gx(g)-X),j]).sort((a,b)=>a[0]-b[0])[0][1];drag=i}if(i<0)return;mine[i]=Math.max(.3,Math.min(gMax,Math.round((420-Y)/390*gMax*20)/20));drawG();e.preventDefault()}

/* ---------- freeze ---------- */
let hold=new Set(['mar']);const DEC=['1970s','1980s','1990s','2000s','2010s','2020s'],WORD={mar:'marriage',ed:'education',rel:'religion'};
const list=a=>a.length<2?a[0]||'':a.slice(0,-1).join(', ')+' and '+a[a.length-1];
function freeze(){const ks=['mar','ed','rel'].filter(k=>hold.has(k)),f=D.F.F[ks.join('+')],a=D.F.F[''].l,n=nar(),X=i=>n?34+i*47:30+i*112,Y=v=>360-(v-1)/2.5*330,XE=X(5)+(n?10:14);vb('frz',n?380:720,400);
  document.querySelectorAll('#tog button').forEach(b=>{const on=hold.has(b.dataset.k);b.setAttribute('aria-pressed',on);b.lastElementChild.textContent=on?'Held at 1970s':'As it happened'});
  $('frH').textContent=ks.length?`Holding ${list(ks.map(k=>WORD[k]))} at the 1970s mix erases ${Math.round(f.s)}% of the US decline`:'American women have a third fewer children than in the 1970s';
  $('frci').textContent=ks.length?`Allowing for survey sampling, the share is probably between ${Math.round(f.ci[0])}% and ${Math.round(f.ci[1])}%. It is an accounting result and does not show cause.`:'Choose at least one to hold.';
  let o='';for(const v of[1,2,3])o+=L(20,Y(v),X(5)+8,Y(v),`stroke="${LINE}"`)+T(0,Y(v)+5,v);DEC.forEach((d,i)=>o+=n&&i%2?'':T(X(i),390,d,'text-anchor="middle"'));
  const A=a.map((v,i)=>[X(i),Y(v)]),B=f.l.map((v,i)=>[X(i),Y(v)]);if(ks.length)o+=`<path d="${path([...A,...B.slice().reverse()])}Z" fill="${PINK}" opacity=".18"/><path d="${path(B)}" fill="none" stroke="${PINK}" stroke-width="4"/>`+B.slice(1).map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r="5" fill="${PINK}" stroke="#fff" stroke-width="2"/>`).join('');
  o+=`<path d="${path(A)}" fill="none" stroke="${INK}" stroke-width="4"/>`+A.map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r="5" fill="${INK}" stroke="#fff" stroke-width="2"/>`).join('');
  let ya=A[5][1]+6,yb=B[5][1]+6;if(ks.length&&ya-yb<22)yb=ya-22;o+=T(XE,ya,a[5].toFixed(2)+' actual','class="big"')+(ks.length?T(XE,yb,f.l[5].toFixed(2)+' held','class="big"'):'')+T(X(0)+12,Y(a[0])-8,a[0].toFixed(2),'class="big"');$('frz').innerHTML=o}
function ribs(){const N={mar:['Married','Widowed, divorced or separated','Never married'],ed:['No diploma','High school','Some college','College degree'],rel:['Has a religion','None']},c=['#12313F','#0080A3','#D6336C','#7A2048'];
  $('ribs').innerHTML=['mar','ed'].map(k=>`<div class="rib"><p>${k=='mar'?'Marriage':'Education'} among women 40 to 55</p>${['1970','2020'].map(y=>`<div class="r"><span>${y}s</span><div class="bar">${D.F.mix[k][y].map((v,i)=>`<i style="flex:${v} 0 0;background:${c[i]}" title="${N[k][i]}: ${v}%">${v>=7?Math.round(v)+'%':''}</i>`).join('')}</div></div>`).join('')}<div class="key">${N[k].map((n,i)=>`<span><i style="background:${c[i]}"></i>${n}</span>`).join('')}</div></div>`).join('')}

/* ---------- gap ---------- */
let sx=1,by=0,R;
function gap(){let a0=+$('a0').value,a1=+$('a1').value;$('a0o').textContent=a0;$('a1o').textContent=a1==89?'89+':a1;const g={};
  for(let i=0;i<R.length;i++){const v=R[i],s=v>>>6&1,age=(v>>>7&127)+18;if((sx<2&&s!=sx)||age<a0||age>a1)continue;const id=v>>>18&15;if(id==15)continue;const y=D.G[v&63],k=Math.floor((by?y-age:y)/10)*10,ch=v>>>14&15,o=g[k]||(g[k]={n:0,i:0,i2:0,c:0,c2:0,f:0,s:0,m:0});o.n++;o.i+=id;o.i2+=id*id;o.c+=ch;o.c2+=ch*ch;ch<id?o.f++:ch>id?o.m++:o.s++}
  const ks=Object.keys(g).map(Number).sort((a,b)=>a-b).filter(k=>g[k].n>=100);
  for(const[id,at,val]of[['sex','s',sx],['by','b',by]])document.querySelectorAll('#'+id+' button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset[at]===val));
  if(!ks.length){$('gapH').textContent='Too few people in this group';$('gsv').innerHTML='';$('gbars').innerHTML='';$('gbT').textContent='Widen the ages to include at least 100 people.';return}
  const r=ks.map(k=>{const o=g[k],i=o.i/o.n,c=o.c/o.n;return{k,n:o.n,i,c,ie:1.96*Math.sqrt((o.i2/o.n-i*i)/o.n),ce:1.96*Math.sqrt((o.c2/o.n-c*c)/o.n),o}}),mxv=Math.max(3.5,...r.map(z=>z.c+z.ce)),n=nar(),W=n?235:560,X=i=>ks.length<2?W/2:36+i*(W/(ks.length-1)),Y=v=>360-v/mxv*340;
  vb('gsv',n?380:720,400);let o='';for(let v=0;v<=mxv;v++)o+=L(26,Y(v),W+46,Y(v),`stroke="#9CC9C6"`)+T(0,Y(v)+5,v);r.forEach((z,i)=>o+=(n&&(r.length-1-i)%2)?'':T(X(i),390,z.k+'s','text-anchor="middle"'));
  for(const[f,e,c]of[['i','ie',BLUE],['c','ce',PINK]]){o+=`<path d="${path([...r.map((z,i)=>[X(i),Y(z[f]+z[e])]),...r.map((z,i)=>[X(i),Y(z[f]-z[e])]).reverse()])}Z" fill="${c}" opacity=".2"/><path d="${path(r.map((z,i)=>[X(i),Y(z[f])]))}" fill="none" stroke="${c}" stroke-width="4"/>`+r.map((z,i)=>`<circle cx="${X(i)}" cy="${Y(z[f])}" r="6" fill="${c}" stroke="#fff" stroke-width="2"><title>${z.k}s: ${z[f].toFixed(2)}, ${z.n.toLocaleString('en-US')} people</title></circle>`).join('')}
  const z=r[r.length-1];let yi=Y(z.i)+6,yc=Y(z.c)+6;if(Math.abs(yi-yc)<22){const q=(yi+yc)/2;if(z.i>=z.c){yi=q-11;yc=q+11}else{yi=q+11;yc=q-11}}
  o+=T(W+(n?48:52),yi,z.i.toFixed(2)+' ideal','class="big"')+T(W+(n?48:52),yc,z.c.toFixed(2)+' actual','class="big"');$('gsv').innerHTML=o;
  const d=z.i-z.c,sig=Math.abs(d)>Math.hypot(z.ie,z.ce),who=(sx==1?'Women':sx==0?'Men':'Adults')+(a0==18&&a1==89?'':a0==18?` under ${a1+1}`:a1==89?` ${a0} and older`:` ${a0}–${a1}`),wh=by?` born in the ${z.k}s`:'';
  $('gapH').textContent=!sig?`${who}${wh} have about as many children as their ideal`:`${who}${wh} have ${Math.abs(d).toFixed(1)} ${d>0?'fewer':'more'} children than their ideal`;
  $('gbT').textContent=by?`Of those born in the ${z.k}s, how many have fewer children than their ideal?`:`In the ${z.k}s, how many have fewer children than their ideal?`;
  $('gbars').innerHTML=[['Fewer',z.o.f],['The same number',z.o.s],['More',z.o.m]].map(([t,v])=>`<div class="g">${t}<span><i style="width:${88*v/z.n}%"></i>${Math.round(100*v/z.n)}%</span></div>`).join('');
  $('tbl').innerHTML=`<table><tr><th>${by?'Born':'Surveyed'}</th><th>People</th><th>Ideal</th><th>Actual</th><th>Fewer than ideal</th></tr>${r.map(z=>`<tr><td>${z.k}s</td><td>${z.n.toLocaleString('en-US')}</td><td>${z.i.toFixed(2)}</td><td>${z.c.toFixed(2)}</td><td>${Math.round(100*z.o.f/z.n)}%</td></tr>`).join('')}</table>`}
function preset(p){[sx,by]=p=='w'?[1,0]:[2,0];[$('a0').value,$('a1').value]=p=='w'?[40,55]:p=='y'?[18,29]:[18,89];gap()}

(async()=>{try{
  D=JSON.parse(new TextDecoder().decode(await unz(DATA_GZ)));R=new Uint32Array(await unz(GSS_GZ))}catch(e){$('herotext').textContent='This page needs a newer browser. Update yours and reload.';console.error(e);return}
  await document.fonts.ready;
  $('country').innerHTML=Object.entries(D.C).sort((a,b)=>a[0]=='WLD'?-1:b[0]=='WLD'?1:a[1].n.localeCompare(b[1].n)).map(([k,c])=>`<option value="${k}">${esc(c.n)}</option>`).join('');
  initCloth();sizeCloth();const h=location.hash.match(/^#([A-Z]{3})-(\d(?:\.\d+)?)$/);pick(h&&D.C[h[1]]?h[1]:'KOR',h&&D.C[h[1]]?Math.max(.5,Math.min(8,+h[2])):undefined);
  $('country').onchange=e=>pick(e.target.value);for(const i of['tfr','tfr2'])$(i).oninput=e=>{tfr=+e.target.value;update()};
  $('mig').oninput=e=>{extra=(+e.target.value-mig0)*D.C[cur].P[0]/1000;update()};$('reset').onclick=()=>pick(cur);$('yr').oninput=()=>{if(timer)play();pyramid()};$('play').onclick=play;
  const c=$('cloth');c.onpointermove=hover;c.onpointerdown=hover;c.onpointerleave=()=>$('tip').style.opacity=0;
  let s=7;for(let i=0;i<900;i++){s=(s*16807)%2147483647;seed.push(s/2147483647-.5)}$('cfr').oninput=$('rate').oninput=delay;delay();adj();
  q=Object.keys(D.U);const first=['ISR','KAZ','KOR','SWE','CHL','USA'],rest=q.filter(k=>!first.includes(k));for(let i=rest.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[rest[i],rest[j]]=[rest[j],rest[i]]}q=[...first,...rest];
  $('gshow').onclick=reveal;$('gnext').onclick=()=>{gi++;newRound()};const g=$('gsvg');g.onpointerdown=e=>{gmove(e);if(drag>=0)g.setPointerCapture(e.pointerId)};g.onpointermove=e=>{if(drag>=0)gmove(e)};g.onpointerup=g.onpointercancel=()=>drag=-1;
  g.onkeydown=e=>{const i=e.target.dataset?.i,d={ArrowUp:.05,ArrowRight:.05,ArrowDown:-.05,ArrowLeft:-.05}[e.key];if(i==null||!d||shown)return;e.preventDefault();mine[i]=Math.max(.3,Math.min(gMax,+(mine[i]+d).toFixed(2)));drawG();g.querySelector(`[data-i="${i}"]`).focus()};
  $('gfact').textContent=`Across ${D.u.n} countries, the UN’s 2000 forecast for the early 2020s was off by ${D.u.mae} children per woman on average. In ${D.u.out}% of them the actual rate fell outside its low-to-high range. Assuming that nothing would change from the late 1990s would have beaten the UN in 37 of the 59 countries it then put below 2.5.`;newRound();
  document.querySelectorAll('#tog button').forEach(b=>b.onclick=()=>{const k=b.dataset.k;hold.has(k)?hold.delete(k):hold.add(k);freeze()});freeze();ribs();
  document.querySelectorAll('#pre button').forEach(b=>b.onclick=()=>preset(b.dataset.p));document.querySelectorAll('#sex button').forEach(b=>b.onclick=()=>{sx=+b.dataset.s;gap()});document.querySelectorAll('#by button').forEach(b=>b.onclick=()=>{by=+b.dataset.b;gap()});
  $('a0').oninput=()=>{if(+$('a0').value>+$('a1').value-4)$('a1').value=+$('a0').value+4;gap()};$('a1').oninput=()=>{if(+$('a1').value<+$('a0').value+4)$('a0').value=+$('a1').value-4;gap()};preset('w');
  let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{sizeCloth();ui();drawCloth();pyramid();delay();adj();drawG();freeze();gap()},120)})
})();
