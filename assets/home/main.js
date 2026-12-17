
const $=id=>document.getElementById(id);
const card=i=>`<a class="card" href="${i.url}"><figure><img src="assets/home/art/${i.id}.jpg" loading="lazy" alt=""><figcaption>${i.format} · ${i.time} min</figcaption></figure><div><h3>${i.title}</h3><p>${i.desc}</p></div></a>`;
$('picks').innerHTML=items.slice(1,4).map(card).join('');
let chosen='All',quick=false,full=false;
const names=['All','Forecasting','Games','Simulations','Data stories','Explorers','Assessments'];
const types=['All','Forecasting','Game','Simulation','Data story','Explorer','Assessment'];
$('filters').innerHTML=names.map((n,i)=>`<button data-index="${i}">${n}</button>`).join('');
function show(){
 const mode=$('order').value,filtered=chosen!=='All'||quick||mode!=='rank';
 let arr=items.filter(x=>(chosen==='All'||[x.format,x.other].includes(chosen))&&(!quick||x.time<=5));
 if(!filtered&&!full)arr=arr.slice(4);
 for(const btn of $('filters').children)btn.setAttribute('aria-pressed',types[btn.dataset.index]===chosen);
 $('quick').setAttribute('aria-pressed',quick);$('reset').hidden=!filtered;
 if(mode!=='rank')arr.sort((a,b)=>mode==='time'?a.time-b.time:b.month-a.month);
 const grid=a=>`<div class="tiles">${a.map(card).join('')}</div>`;
 $('sections').innerHTML=mode==='rank'&&chosen==='All'?departments.map((d,i)=>{const part=arr.filter(x=>x.dept===i);return part.length?`<section><h2>${d}<span>n = ${part.length}</span></h2>${grid(part)}</section>`:''}).join(''):grid(arr)
}
function update(){show();$('collection').scrollIntoView()}
$('filters').onclick=e=>{if(e.target.dataset.index!=null){chosen=types[e.target.dataset.index];full=true;update()}};
$('quick').onclick=()=>{quick=!quick;update()};
$('order').onchange=update;
function reset(all=false){full=all;chosen='All';quick=false;$('order').value='rank';$('filters').scrollLeft=0;update()}
$('reset').onclick=()=>reset();
document.querySelector('a[href="#collection"]').onclick=()=>reset(true);
$('surprise').onclick=()=>{location.href=items[Math.floor(Math.random()*items.length)].url};
$('about').onclick=()=>$('bio').showModal();
show();
const prompts={
teenbirth:['In 1990, the US recorded 60 births per 1,000 teenage girls. How many in 2024?',100,' per 1,000'],
nycmurder:['New York City recorded 2,245 murders in 1990. How many in 2025?',3000,''],
violent:['In 1990, the US recorded 732 violent crimes per 100,000 people. How many in 2024?',1200,' per 100,000'],
ped:['In 1990, 6,482 pedestrians died on US roads. How many in 2024?',12000,''],
papers:['US newspapers circulated 62 million copies each weekday in 1990. How many in 2022?',100,' million']};
let index=Math.floor(Math.random()*series.length);
function quiz(){
 const {id,data,source}=series[index], [q,max,unit]=prompts[id],r=$('response'),[end,actual]=data.at(-1);
 $('question').textContent=q;
 r.innerHTML=`<label class="choice" for="guess">Your guess <output id="value"></output></label><input type="range" id="guess" max="${max}" value="${max/2}"><div class="row"><button id="reveal" class="primary">Show answer</button><button id="skip">Another question</button></div>`;
 const fmt=v=>v.toLocaleString('en-US',{maximumFractionDigits:1})+unit;
 const next=()=>{index=(index+1)%series.length;quiz()};
 $('skip').onclick=next;
 const slider=$('guess');slider.oninput=()=>$('value').textContent=fmt(+slider.value);slider.oninput();
 $('reveal').onclick=()=>{
 const subset=data.filter(p=>p[0]>=1990),guess=+slider.value,high=Math.max(guess,...subset.map(p=>p[1]))*1.08;
 const y=v=>70-64*v/high;
 r.innerHTML=`<p>Actual <b>${fmt(actual)}</b> · You guessed ${fmt(guess)}</p><svg viewBox="0 0 410 90" role="img" aria-label="Actual trend from 1990 through ${end}, with your estimate in red"><path d="M5 70H398" stroke="#989488"/><polyline fill="none" stroke="#1d4f91" stroke-width="2.7" points="${subset.map(([x,v])=>`${5+390*(x-1990)/(end-1990)},${y(v)}`).join(' ')}"/><circle cx="395" cy="${y(guess)}" r="5" fill="#c8341f"/><text x="5" y="87" font-size="12">1990</text><text x="395" text-anchor="end" y="87" font-size="12">${end}</text></svg><p style="font-size:12px">${source}</p><div class="row"><a href="${items[0].url}">Play Mesofacts</a><button id="skip">Another question</button></div>`;
 $('skip').onclick=next
 }
}
quiz()

