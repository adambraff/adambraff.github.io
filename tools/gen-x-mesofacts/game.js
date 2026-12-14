const root=$('game'), num=(v,c)=>Number(v).toLocaleString('en-US',{maximumFractionDigits:+c.fmt}), clamp=(v,l,h)=>Math.max(l,Math.min(v,h));
let deck,round,results,cut=1990,guess,shown,active,renderPlot=()=>{};
// Game charts. The first 14 must keep this order: challenge links encode each chart by its position.
// s: which series on the card; t, u, h: game title, unit and reveal headline where they differ from the card.
const games={
teenbirth:{max:100,short:'Teen births'},nonmarital:{max:100,short:'Nonmarital births'},violent:{max:1200,short:'Violent crime'},murder:{max:16,short:'Murder rate'},nycmurder:{max:4000,short:'NYC murders'},ped:{max:12000,short:'Pedestrian deaths'},teenmh:{max:20,short:'Teen suicide'},teensmoke:{max:60,short:'Teen smoking'},wlfp:{max:100,short:'Women at work'},colgender:{max:100,short:'Women in college'},enrollrate:{max:80,short:'College enrollment'},papers:{max:100,short:'Newspapers'},movies:{max:2500,short:'Movie tickets'},co2:{max:10,short:'US carbon emissions'},
tfr:{s:0,max:4,short:'Fertility rate',t:'US fertility rate',h:'US fertility hit a record low of 1.6 births per woman'},
adultages:{s:0,max:40,short:'Marriage age',t:"Women's age at first marriage",u:'Median age (years)',h:'Women now marry for the first time at 28, up from 21 in 1970'},
theft:{s:0,max:2400,short:'Burglary',t:'Burglary rate'},
trafficrate:{max:8,short:'Traffic deaths'},
deaths:{s:0,max:800,short:'Heart disease',t:'Heart disease death rate'},
drinking:{max:100,short:'Drinkers'},
rates:{s:1,max:24,short:'Mortgage rates',t:'30-year mortgage rate',u:'%, annual average',h:'Mortgage rates fell below 3% in 2021, then more than doubled'},
debt:{max:160,short:'Federal debt'},
interest:{s:1,max:6,short:'Interest costs',t:'Net interest on the federal debt'},
oilprod:{max:20,short:'Oil production'},
japan:{s:0,max:30,short:"Japan's economy",t:"Japan's share of world GDP"},
globalpov:{s:1,max:80,short:'Extreme poverty',u:'% of world population, basic-needs measure',h:'Extreme poverty fell from 45% of humanity to 10%'},
mfg:{s:1,max:160,short:'Factory jobs',t:'Manufacturing jobs',h:'Factory employment is down more than a third since 1979'},
lawmed:{s:0,max:100,short:'Women in law',t:"Women's share of law degrees",h:'Women went from 5% of new law graduates to more than half'},
admit:{s:1,max:40,short:'Yale admits',t:'Yale admission rate',h:'Yale went from admitting one in four applicants to one in 22'},
nettuition:{s:1,max:80000,short:'Private tuition',t:'Private college sticker price',h:'Private college sticker prices tripled after inflation'},
massaud:{s:1,max:60,short:'Top TV show',t:"Rating of TV's No. 1 series",h:"The No. 1 show's rating fell by two-thirds after 1986"},
mail:{s:0,max:160,short:'First-class mail',t:'First-class mail'},
teenwork:{s:0,max:100,short:'Teen summer jobs',t:'Teens in the summer labor force',u:'% of 16–19-year-olds, July'},
daytona:{max:16,short:'Daytona 500'},
nones:{s:1,max:40,short:'No religion',t:'Americans with no religion',h:'Americans with no religion went from 3% to 24%'},
executions:{max:160,short:'Executions'},
nukes:{s:0,max:120,short:'Nuclear warheads',t:'World nuclear warheads'},
military:{max:5,short:'Military size'},
union:{max:40,short:'Union members'}};
const codes=Object.keys(games),ALPH='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ';
const pool=codes.map(id=>{const c=DATA.cards.find(x=>x.id===id),g=games[id];return {...c,card:c,title:g.t||c.title,unit:g.u||c.unit,head:g.h||c.head,s:g.s??0,max:g.max,short:g.short}});
const scoreFor=(error,height)=>clamp(100-200*error/height,0,100);
const averageScore=()=>results.reduce((sum,r)=>sum+r.score,0)/results.length;
const displayScore=n=>n===100?'100':Math.min(99.9,n).toFixed(1);
let challenge=false;
function setup(initial=false){
 const mix=pool.slice();
 for(let j=mix.length-1;j>0;j--){const k=Math.floor(Math.random()*(j+1));[mix[k],mix[j]]=[mix[j],mix[k]]}
 deck=mix.slice(0,10);
 const m=initial&&location.hash.match(/^#play=(1985|1990|1995|2000|2005)-([0-9a-zA-Z]{10})$/);
 challenge=!!m&&new Set(m[2]).size===10;
 if(challenge){cut=+m[1];deck=[...m[2]].map(k=>pool.find(c=>c.id===codes[ALPH.indexOf(k)]))}
 if(!initial&&location.hash.startsWith('#play='))history.replaceState(null,'',location.pathname+location.search);
 round=0;results=[];if(initial&&restore())return;start()
}

const blue='#174b9b',red='#d4422b',ink='#191916',paper='#f8f6ef';
const svgIcon=(d,size=22)=>`<svg viewBox="0 0 24 24" width="${size}" height="${size}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
const emblems=[
'M8 48V27L32 8L56 27V48H8M3 29L32 5L61 29M26 48V32H38V48M14 29H21V36H14ZM43 29H50V36H43ZM45 15V7H51V20M3 52H61M12 56H29M35 56H57',
'M32 6V56M17 56H47M10 16H54M16 16L5 39H27ZM48 16L37 39H59ZM5 39Q16 54 27 39M37 39Q48 54 59 39M28 12H36L32 5ZM23 52H41',
'M32 54C12 40 4 32 5 20C6 5 25 4 32 19C39 4 58 5 59 20C60 32 52 40 32 54ZM3 30H20L25 23L31 41L37 18L44 30H61M10 20Q11 13 18 13',
'M6 20H58V52H6ZM6 25L27 35H37L58 25M24 20V14Q24 10 28 10H36Q40 10 40 14V20M28 20V14H36V20M28 32V39H36V32ZM11 32V48H23M41 48H54V32M10 55H51',
'M3 24L32 10L61 24L32 38ZM15 30V44Q32 56 49 44V30M32 23L56 28V44M53 51L56 42L59 51ZM18 35V43M22 37V45M26 39V46M6 28L32 41',
'M6 9H53V48Q53 54 57 54H12Q6 54 6 48ZM53 21H60V50Q60 54 57 54M11 15H48V23H11ZM11 29H26V42H11ZM31 29H48M31 34H48M31 39H48M11 47H48M14 19H45',
'M4 50H60V56H4ZM10 24H54L32 9ZM14 28V45M22 28V45M30 28V45M38 28V45M46 28V45M8 46H56',
'M5 51L22 21L32 36L45 14L61 51ZM16 32L22 35L26 30M38 26L44 30L51 25M10 55H55M22 51L32 36M10 16A6 6 0 1 0 22 16A6 6 0 1 0 10 16M16 6V3M6 16H3M23 9L26 6M9 9L6 6'];
function emblem(c){return `<svg viewBox="0 0 64 64" aria-hidden="true"><path d="${emblems[DATA.cats.indexOf(c.cat)]}" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>`}
const storageKey=()=>`meso-v3:${location.pathname}:${challenge?location.hash:'normal'}`;
let sizeWatch;let undo=[],frame=0,saveTimer,action=null;
function save(){
 clearTimeout(saveTimer);
 try{localStorage.setItem(storageKey(),JSON.stringify({ids:deck.map(c=>c.id),round,cut,guess:[...guess],undo,shown,results:results.map(({c,...r})=>({...r,id:c.id}))}))}catch{}
}
function restore(){
 try{
 const d=JSON.parse(localStorage.getItem(storageKey()));
 if(!d||d.round>10||d.ids.length!==10||d.ids.some(id=>!codes.includes(id))||d.results.length!==Math.min(10,d.round+Number(d.shown)))return false;
 if(challenge&&(d.cut!==cut||deck.some((c,i)=>c.id!==d.ids[i])))return false;
 deck=d.ids.map(id=>pool.find(c=>c.id===id));cut=d.cut;round=d.round;guess=new Map(d.guess);shown=d.shown;undo=d.undo||[];
 results=d.results.map(({id,...r})=>({...r,c:pool.find(c=>c.id===id)}));if(round===10)finish();else page();return true
 }catch{return false}
}
window.addEventListener('pagehide',save);
document.addEventListener('visibilitychange',()=>{if(document.hidden)save()});
function start(){undo=[];document.body.classList.add('playing');guess=new Map();shown=false;active=null;page();save();window.scrollTo(0,0)}
function mode(archive){
 $('archive').hidden=!archive;root.hidden=archive;$('browse').setAttribute('aria-pressed',archive);$('play').setAttribute('aria-pressed',!archive);
 document.body.classList.toggle('playing',!archive&&round<10);
 if(archive){controls();render()}else renderPlot();window.scrollTo(0,0)
}
const pctUnit=c=>c.unit.startsWith('%');
const fmtVal=(y,c)=>num(y,c)+(pctUnit(c)?'%':'');
function observation(r){
 const delta=r.truth-r.b, est=r.final-r.b,miss=r.final-r.truth,unit=pctUnit(r.c)?' percentage points':'';
 const direction=delta>0?'rise':'fall';
 if(Math.abs(miss)<.005*r.c.max)return `You came within half a percent of the chart height at the finish.`;
 if(delta*est>0)return `You saw the ${direction} and ${Math.abs(est)>Math.abs(delta)?'overestimated':'underestimated'} it by ${num(Math.abs(miss),r.c)}${unit}.`;
 return `Your ${r.end} estimate was ${num(Math.abs(miss),r.c)}${unit} too ${miss>0?'high':'low'}.`
}
function fullCurve(c){return c.series[c.s].pts.filter(([x])=>x>=1970)}
function page(animate=false){
 cancelAnimationFrame(frame);active=null;document.body.classList.add('playing');
 const c=deck[round],p=fullCurve(c),hist=p.filter(q=>q[0]<=cut),future=p.filter(q=>q[0]>cut),[a,b]=hist.at(-1),[end,truth]=p.at(-1),high=c.max;
 const sample=hist.filter(q=>q[0]>cut-6),avg=f=>sample.reduce((s,q)=>s+f(...q),0)/sample.length,mx=avg(x=>x),my=avg((x,y)=>y),slope=avg((x,y)=>(x-mx)*(y-my))/avg(x=>(x-mx)**2);
 const base=x=>clamp(my+slope*(x-mx),0,pctUnit(c)?100:Infinity);
 const points=()=>[[a,b],...Array.from(guess).sort((u,v)=>u[0]-v[0])];
 function pred(x){let q=points(),j=q.findIndex(t=>t[0]>=x);if(j<0)return q.at(-1)[1];if(j===0)return b;let [i,u]=q[j-1],[k,v]=q[j];return u+(x-i)*(v-u)/(k-i)}
 const err=f=>future.reduce((s,[x,y])=>s+Math.abs(y-f(x)),0)/future.length;
 const label=v=>fmtVal(v,c),res=results[round],begin=performance.now();
 const moving=animate&&!matchMedia('(prefers-reduced-motion: reduce)').matches;
 const totals=()=>{const done=results.slice(0,round+Number(shown&&finished));return `<span>Round ${round+1}/10 ${!round&&!shown&&!challenge?` · <label>From <select id="cut">${[1985,1990,1995,2000,2005].map(y=>`<option ${cut===y?'selected':''}>${y}</option>`).join('')}</select></label>`:''}</span><div class="dots">${deck.map((_,i)=>`<i class="${done[i]?'taken':i===round?'now':''}" aria-label="Round ${i+1}${done[i]?', score '+displayScore(done[i].score):''}">${done[i]?Math.round(done[i].score):i===round?i+1:''}</i>`).join('')}</div><span>Avg ${done.length?displayScore(done.reduce((s,r)=>s+r.score,0)/done.length):'—'}</span>`};
 let finished=!moving;
 root.innerHTML=`<section id="stage"><div class="progress" id="progress">${totals()}</div>
 <div class="title3">${emblem(c)}<div><div class="kick">${esc(c.cat)} · ${a}–${end}${challenge?' · Challenge':''}</div><h2>${esc(c.title)}</h2><p>${esc(c.unit)}</p></div></div>
 <div class="drawing"><svg id="plot" class="${shown?'lock':''}" role="img" aria-label="${esc(c.title)}, ${a} value ${label(b)}. ${shown?'Actual '+label(truth)+', your estimate '+label(pred(end)):'Draw on the chart or use the keyboard button.'}"></svg></div>
 <div class="bar3">${shown?`<div class="gain"><span id="points">…</span><small> / 100</small></div><p class="comment" id="comment" aria-live="polite"></p><button class="cta" id="next" ${moving?'disabled':''}>${round===9?'See results':'Next chart'} →</button>`:`<p class="hint" id="hint">${round===0?'Draw through '+end+'. The whole line counts.':''}</p>
 <div class="tools"><button class="icon" title="Undo last stroke" aria-label="Undo last stroke" id="undo">${svgIcon('M9 5L3 11L9 17M3 11H15Q21 11 21 16Q21 20 16 20')}</button>
 <button class="icon" id="keyboard" aria-label="Type an estimate" aria-expanded="false" title="Type an estimate">${svgIcon('M2 5H22V19H2ZM6 9H7M10 9H11M14 9H15M18 9H19M6 12H7M10 12H11M14 12H15M18 12H19M8 15H16')}</button>
 <form class="entry" id="entry" hidden><label>${end} <input id="val" type="number" required step="any" min="0" max="${high}" placeholder="0–${high}" inputmode="decimal"></label><button class="act">Set</button></form>
 <button class="cta" disabled id="reveal">Reveal →</button></div>`}</div></section>`;
 sizeWatch?.disconnect();const svg=$('plot');let X,Y,w,h,L,R,T,B,hover=null;
 const complete=()=>guess.size&&Math.max(...guess.keys())>=end-Math.floor((end-a)*.08);
 function conclude(){
 finished=true;$('progress').innerHTML=totals();$('points').textContent=displayScore(res.score);
 $('comment').innerHTML=`<b>${esc(c.head)}</b>${observation(res)} <button class="plain" id="view">Source →</button>`;
 $('view').onclick=()=>view(c);$('next').disabled=false
 }
 renderPlot=()=>{
 if(root.hidden||!svg.isConnected)return;
 const elapsed=moving?performance.now()-begin:3000,progress=clamp((elapsed-180)/1250,0,1);
 w=svg.clientWidth;h=svg.clientHeight;L=w<550?40:62;R=w-(w<550?24:38);T=30;B=30;
 X=x=>L+(R-L)*(x-1970)/(end-1970);Y=y=>T+(h-B-T)*(1-y/high);
 const txt=(x,y,s,align='middle',color='#65665d',cls='')=>`<text x="${x}" y="${y}" text-anchor="${align}" fill="${color}" class="${cls}">${s}</text>`;
 const coords=q=>q.map(([x,y])=>X(x)+','+Y(y)).join(' ');
 const path=(q,color,weight=3,attr='')=>`<polyline ${attr} points="${coords(q)}" fill="none" stroke="${color}" stroke-width="${weight}" stroke-linejoin="round" stroke-linecap="round"/>`;
 const dot=(x,y,col)=>`<circle cx="${X(x)}" cy="${Y(y)}" r="4.6" fill="${col}" stroke="${paper}" stroke-width="1.5"/>`;
 let g=`<rect x="${X(a)}" y="${T}" width="${R-X(a)}" height="${h-B-T}" fill="#eeece3"/>`;
 for(let i=0;i<=4;i++){let y=high*i/4;g+=`<path d="M${L} ${Y(y)}H${R}" stroke="#d4d1c7"/>`+txt(L-7,Y(y)+4,Number(y.toFixed(2))+(pctUnit(c)?'%':''),'end')}
 const years=[1970,a,end];for(let y=1980;y<end;y+=10)if(years.every(k=>Math.abs(X(k)-X(y))>43))years.push(y);
 for(let y of years)g+=txt(X(y),h-9,y);
 let last=points().at(-1),user=points();
 if(complete()&&last[0]<end)user.push([end,last[1]]);
 if(shown&&elapsed>=1430)g+=`<polygon points="${coords([[a,b],...future,...user.slice().reverse()])}" fill="#887c68" fill-rule="evenodd" opacity="${.19*clamp((elapsed-1430)/260,0,1)}"/>`;
 g+=path(hist,blue)+dot(a,b,blue);
 if(!guess.size){
 g+=`<circle class="beacon" cx="${X(a)}" cy="${Y(b)}" r="6" fill="none" stroke="${blue}" stroke-width="2"/>`;
 if(round===0&&R-X(a)>125)g+=txt((X(a)+R)/2,h*.52,'Draw here →','middle',red)
 }
 if(guess.size)g+=path(user,red,2.6)+dot(...user.at(-1),red);
 if(shown){
 g+=`<clipPath id="sweep"><rect x="${X(a)-1}" y="0" width="${(R-X(a)+6)*progress}" height="${h}"/></clipPath>`+path([[a,b],...future],blue,3,'clip-path="url(#sweep)"');
 if(progress===1)g+=dot(end,truth,blue);
 }
 if(!shown||progress<1)g+=txt(X(a)-3,Y(b)-12,label(b),'end',blue,'endpoint');
 if(guess.size&&!hover){
 const [x,y]=user.at(-1),both=shown&&progress===1;
 let ry=Y(y)-11,by=Y(truth)-11;
 if(both&&Math.abs(ry-by)<20){if(y>truth)by=Y(truth)+17;else ry=Y(y)+17}
 if(both)g+=txt(R,by,'Actual '+label(truth),'end',blue,'endpoint');
 g+=txt(X(x),ry,'You '+label(y),'end',red,'endpoint')
 }
 if(!shown){
 $('undo').disabled=!undo.length;$('reveal').disabled=!complete();
 if(guess.size)$('hint').textContent=complete()?'':`Continue to ${end} →`;
 if(hover){
 const [x,y]=hover,u=X(x),v=Y(y),tx=clamp(u,60,w-60),ty=Math.max(14,v-54);
 g+=`<g transform="translate(${u},${v})"><path d="M0 0L2 -8L16 -22L22 -16L8 -2ZM2 -8L8 -2M13 -19L19 -13" stroke="${ink}" fill="${paper}" stroke-width="1.6"/></g><rect x="${tx-55}" y="${ty-13}" width="110" height="26" rx="3" fill="${ink}"/>`+txt(tx,ty+4,x+' · '+label(y),'middle',paper)
 }}
 svg.innerHTML=g;
 if(shown&&!finished){
 if(elapsed>=1620)$('points').textContent=displayScore(res.score*clamp((elapsed-1620)/380,0,1));
 if(elapsed>=2050)conclude();else{cancelAnimationFrame(frame);frame=requestAnimationFrame(renderPlot)}
 }
 };
 if(window.ResizeObserver){sizeWatch=new ResizeObserver(()=>{if(svg.isConnected&&!root.hidden)renderPlot()});sizeWatch.observe(svg)}
 renderPlot();
 if(shown){
 if(finished)conclude();
 $('next').onclick=()=>{round++;if(round===10){sizeWatch?.disconnect();finish()}else start()};return
 }
 if($('cut'))$('cut').onchange=e=>{cut=+e.target.value;start()};
 function backup(){undo.push([...guess]);if(undo.length>35)undo.shift()}
 $('undo').onclick=()=>{if(!undo.length)return;guess=new Map(undo.pop());if(!guess.size)$('hint').textContent=round?'':'Draw through '+end+'. The whole line counts.';renderPlot();save()};
 const input=$('val');
 function entry(open){$('entry').hidden=!open;$('keyboard').setAttribute('aria-expanded',open);if(open){input.value=guess.has(end)?+pred(end).toFixed(+c.fmt):'';input.focus()}}
 $('keyboard').onclick=()=>entry($('entry').hidden);
 $('entry').onsubmit=e=>{e.preventDefault();backup();guess.set(end,+input.value);entry(false);renderPlot();save()};
 input.onkeydown=e=>{if(e.key==='Escape')entry(false)};
 function locate(e){
 const r=svg.getBoundingClientRect(),x=clamp(Math.round(1970+(e.clientX-r.left-L)*(end-1970)/(R-L)),a+1,end),y=clamp((h-B-e.clientY+r.top)/(h-B-T)*high,0,high);
 return [x,y]
 }
 let stroke=new Map(),pid;
 function pen(e){
 const [x,y]=locate(e);
 if(active!==null)for(let k=Math.min(active,x)+1;k<Math.max(active,x);k++){guess.delete(k);stroke.delete(k)}
 stroke.set(x,y);guess.set(x,y);active=x;hover=[x,y];renderPlot();
 clearTimeout(saveTimer);saveTimer=setTimeout(save,180)
 }
 svg.onpointerdown=e=>{if(!e.isPrimary||e.button!==0||e.clientX-svg.getBoundingClientRect().left<X(a)-16)return;entry(false);backup();pid=e.pointerId;svg.setPointerCapture(pid);active=null;stroke=new Map();pen(e)};
 svg.onpointermove=e=>{if(svg.hasPointerCapture(e.pointerId))pen(e);else if(e.pointerType==='mouse'){hover=e.clientX-svg.getBoundingClientRect().left>=X(a)?locate(e):null;svg.style.cursor=hover?'none':'default';renderPlot()}};
 svg.onpointerleave=()=>{hover=null;renderPlot()};
 svg.onlostpointercapture=e=>{
 if(e.pointerId!==pid)return;
 for(const [x,y] of stroke)if(stroke.has(x-1)&&stroke.has(x+1)){
 let d=(stroke.get(x-1)+stroke.get(x+1)-2*y)*.18;guess.set(x,y+clamp(d,-high*.008,high*.008))
 }
 active=null;hover=null;renderPlot();save()
 };
 $('reveal').onclick=()=>{
 if(!complete())return;
 const you=err(pred),bot=err(base);
 results.push({c,you,bot,score:scoreFor(you,high),win:Math.abs(you-bot)<1e-8?.5:+(you<bot),final:pred(end),truth,end,b,bench:base(end),rows:future.map(([x,y])=>[x,y,pred(x),base(x)])});shown=true;save();page(true)
 }
}

$('browse').onclick=()=>mode(true);$('play').onclick=()=>mode(false);
$('find').oninput=render;$('clear').onclick=()=>{$('find').value='';state.cat='All';state.shapes.clear();state.range=1970;state.trend=false;controls();render()};
const method='<details><summary>How is my score calculated?</summary><p>Every missing observation counts equally. We average the absolute gaps between your line and the actual data, then subtract two points for each 1% of chart height you missed by on average. A perfect match scores 100. A 10% average gap scores 80. Scores stop at zero.</p><p>The final score averages all ten rounds equally before rounding. The trend comparison is separate. It projects the last six years forward by least squares, bounded at zero and at 100 for percentages.</p><p>Tap to add points or drag to draw. We connect points and extend your last value horizontally if you finish just short of the edge. Entering only a final number gives a straight line from the cutoff.</p></details>';
function view(c){
 state.cat=c.cat;state.shapes.clear();$('find').value=c.card.title;mode(true)
}
window.addEventListener('resize',()=>renderPlot());

const short=r=>r.c.short;
function mini(r){
 const pts=k=>[[cut,r.b],...r.rows.map(q=>[q[0],q[k]])].map(([x,y])=>[(x-cut)/(r.end-cut),1-y/r.c.max]);
 return [pts(2),pts(1)]
}
function spark(r){
 return `<svg viewBox="0 0 160 80" aria-hidden="true"><path d="M3 40H157M3 77H157" stroke="#d2cfc4"/>${mini(r).map((p,i)=>`<polyline points="${p.map(([x,y])=>[3+x*154,3+y*74].join(',')).join(' ')}" fill="none" stroke="${i?blue:red}" stroke-width="2.3" stroke-linejoin="round"/>`).join('')}</svg>`
}
function makeImage(){
 const cv=document.createElement('canvas');cv.width=1200;cv.height=1500;const g=cv.getContext('2d');
 g.fillStyle=paper;g.fillRect(0,0,1200,1500);
 function text(s,x,y,size,color=ink,font='"Archivo Black",Arial',align='left',max=1100){g.font=size+'px '+font;g.textAlign=align;g.fillStyle=color;g.fillText(s,x,y,max)}
 function line(x,y,w,h=2,col=ink){g.fillStyle=col;g.fillRect(x,y,w,h)}
 text('Gen X Mesofacts',56,89,52);text('REPORT CARD   /   '+cut,1144,85,28,ink,'monospace','right');line(56,118,1088,6);
 text(displayScore(averageScore()),52,285,154,blue);text('out of 100',58,334,36,ink,'Georgia');
 for(const [i,s] of ['Actual','My line'].entries()){line(865,216+60*i,73,6,i?red:blue);text(s,960,230+60*i,34,i?red:blue)}
 results.forEach((r,i)=>{
 const x=56+i%2*560,y=375+Math.floor(i/2)*210;line(x,y,525);
 text(short(r),x,y+43,28,ink,'"Archivo Black",Arial','left',380);text(displayScore(r.score),x+525,y+43,30,blue,'monospace','right');
 line(x,y+124,525,1,'#d2cfc4');
 mini(r).forEach((pts,k)=>{g.beginPath();pts.forEach(([u,v],j)=>g[j?'lineTo':'moveTo'](x+u*524,y+65+v*116));g.lineWidth=5;g.lineJoin='round';g.strokeStyle=k?blue:red;g.stroke()})
 });
 line(56,1425,1088,4);text('ADAM BRAFF    /    GEN X MESOFACTS',56,1470,23,ink,'monospace');text('10 CHARTS',1144,1470,23,ink,'monospace','right');
 return new Promise(resolve=>cv.toBlob(resolve,'image/png'))
}
function shareScore(){
 const url=new URL(location.href);url.search='';url.hash='play='+cut+'-'+deck.map(c=>ALPH[codes.indexOf(c.id)]).join('');
 const text=`I scored ${displayScore(averageScore())}/100 on Gen X Mesofacts. Can you beat me on the same ten charts from ${cut}?`;
 const full=text+(url.protocol.startsWith('http')?'\n'+url.href:'');
 const status=$('feedback'),box=$('fallback'),button=$('shareScore');
 async function copy(){try{await navigator.clipboard.writeText(full);status.textContent='Score and challenge link copied.';box.hidden=true}catch{box.hidden=false;box.value=full;box.focus();box.select();status.textContent='Select Copy on your device.'}}
 $('copyScore').onclick=copy;
 $('challenge').onclick=async()=>{
 if(!navigator.share||!url.protocol.startsWith('http'))return copy();
 try{await navigator.share({title:'Gen X Mesofacts',text,url:url.href})}catch(e){if(e.name!=='AbortError')await copy()}
 };
 button.disabled=true;
 document.fonts.ready.then(()=>button.isConnected?makeImage():null).then(blob=>{
 if(!blob){status.textContent='Image unavailable. You can still copy your score.';return}
 const file=new File([blob],'gen-x-mesofacts.png',{type:'image/png'});
 function download(){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=file.name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000)}
 button.disabled=false;button.onclick=async()=>{
 if(!navigator.canShare?.({files:[file]}))return download();
 try{await navigator.share({files:[file],title:'My Gen X Mesofacts report card'})}catch(e){if(e.name!=='AbortError')download()}
 }
 })
}
function finish(){
 document.body.classList.remove('playing');renderPlot=()=>{};save();
 const wins=results.filter(r=>r.win===1).length,dir=results.filter(r=>(r.truth-r.b)*(r.final-r.b)>0).length;
 const rev=results.filter(r=>(r.truth-r.b)*(r.bench-r.b)<0),caught=rev.filter(r=>(r.final-r.b)*(r.truth-r.b)>0).length;
 const under=results.filter(r=>Math.abs(r.final-r.b)<Math.abs(r.truth-r.b)).length;
 const ranked=results.slice().sort((a,b)=>b.score-a.score);
 root.innerHTML=`<div class="reportHead"><div><div class="kick">Your Gen X report card · ${cut}</div><h2>${displayScore(averageScore())}<small> / 100</small></h2></div><button class="reset3" id="again">Play again ↻</button></div>
 <p>You beat the ${cut-5}–${cut} trend on ${wins} of 10 charts and called the direction correctly on ${dir}.</p>
 <div class="scorekey"><b>━ Actual</b><strong>━ Your line</strong><span>From ${cut}</span></div>
 <div class="gallery">${results.map((r,i)=>`<button class="tile" data-open="${i}" title="${esc(r.c.title)} · ${cut}–${r.end} · View source chart"><span>${short(r)}<b>${displayScore(r.score)}</b></span>${spark(r)}</button>`).join('')}</div>
 <div class="stats"><div><div class="tiny">Closest match</div><p>${esc(ranked[0].c.title)} · ${displayScore(ranked[0].score)}</p></div><div><div class="tiny">Biggest miss</div><p>${esc(ranked[9].c.title)} · ${displayScore(ranked[9].score)}</p></div><div><div class="tiny">Your pattern</div><p>You underestimated the size of the change ${under} times.${rev.length?` You spotted ${caught} of ${rev.length} trend reversals.`:''}</p></div></div>
 <div class="share3"><button class="cta" id="shareScore">Share results image</button><button id="challenge">Challenge a friend</button><button id="copyScore">Copy score</button></div><small>The image shows your answers. The challenge link gives friends the same ten charts without the answers.</small>
 <div id="feedback" role="status"></div><textarea readonly hidden id="fallback" aria-label="Copy score"></textarea>
 ${method}<button class="plain" id="csv">Download all paths (CSV) ↓</button>`;
 shareScore();
 root.querySelectorAll('[data-open]').forEach(btn=>btn.onclick=()=>view(results[+btn.dataset.open].c));
 $('again').onclick=()=>setup();
 $('csv').onclick=()=>{const data=[['Series','Unit','Cutoff','Year','Actual','You','Trend','Round score','Source'],...results.flatMap(r=>r.rows.map(row=>[r.c.title,r.c.unit,cut,...row,r.score,r.c.src]))];const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([data.map(row=>row.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));link.download='mesofacts-'+cut+'.csv';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000)};
 window.scrollTo(0,0)
}
setup(true);

