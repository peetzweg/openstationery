const $=id=>document.getElementById(id);
const nn=n=>String(n).padStart(2,'0');
items.forEach((v,i)=>{v._base=i;v.no=nn(i+1)});
const baseURL=new URL(document.baseURI);
document.querySelector('base').href=baseURL.href;
const storageKey='wall27';
const scoresKey=storageKey+'-scores';
const totalDownloadsKey='wall27-total-downloads';
let interacted=false;
for(const ev of ['pointerdown','keydown'])addEventListener(ev,()=>{interacted=true},{once:true,passive:true});
function showTotalDownloads(n){
 const count=Number(n)||0;
 const el=$('totalDownloads');
 if(!el)return;
 el.hidden=false;
 el.textContent=count.toLocaleString()+(count===1?' download':' downloads');
}
function applyScores(map,rerender=false){
 if(!map||typeof map!=='object')return;
 items.sort((a,b)=>(Number(map[b.id])||0)-(Number(map[a.id])||0)||(a._base-b._base));
 items.forEach((v,i)=>v.no=nn(i+1));
 if(rerender&&!interacted&&scrollY<40&&!$('detail').open)grid(true);
}
try{applyScores(JSON.parse(localStorage.getItem(scoresKey)||'null'))}catch{}
try{const cached=localStorage.getItem(totalDownloadsKey);if(cached)showTotalDownloads(cached)}catch{}

const filters={
 search:'',orientation:'',flex:false,colour:'original',language:'',paper:'',
 styles:new Set(),series:new Set(),origins:new Set()
};
const inkEditions=[['original','Original inks'],['carbon','Carbon · B/W'],['iris','Iris · Colour']];
const inkShort={original:'Original',carbon:'Carbon · B/W',iris:'Iris · Colour'};
$('specimens').onclick=e=>{if(plainClick(e)){e.preventDefault();$('books').showModal()}};
$('closeBooks').onclick=()=>$('books').close();
$('notebooks').onclick=()=>{
  view='write';clearFilters(false);filters.series.add('pocket');filters.paper='a5';grid()
};
function weekOptions(sunday){
 $('weekPage').replaceChildren()
 for(let i=0;i<53;i++){
  const first=new Date(Date.UTC(2026,11,28+i*7-Number(sunday)));
  const last=new Date(first.getTime()+6*86400000);
  const pretty=d=>months[d.getUTCMonth()].slice(0,3)+' '+d.getUTCDate();
  $('weekPage').add(new Option(pretty(first)+' – '+pretty(last),i+1));
 }
 $('weekPage').onchange=()=>{month=Number($('weekPage').value);update()};
}
let view='all',subset=items,it,month=1,selected=new Set(),shown=0,mode='',overview='pen';
const currentId=id=>Object.hasOwn(window.reissues,id)?window.reissues[id]:id;
try{selected=new Set(JSON.parse(localStorage.getItem(storageKey)||'[]').map(currentId).filter(id=>items.some(v=>v.id===id)))}catch{}
const labels={native:'Native','arch-c':'Arch C','arch-d':'Arch D',letter:'Letter',tabloid:'Tabloid',legal:'Legal',panorama:'Panorama'};
const paperName=s=>labels[s]||s.toUpperCase();
function artworkCover(v,ink,lang){
 const tag=lang&&lang!=='en'&&v.languages?.includes(lang)?'-'+lang:'';
 return v.id+'/'+ink+'/cover'+tag+'.webp'
}
const findDesigns=catalogSearch(items,languageNames,window.designKeywords);
let sort='popular',shuffleOrder=new Map();
for(const button of document.querySelectorAll('[data-sort]'))button.onclick=()=>{
 sort=button.dataset.sort;
 if(sort==='shuffle')shuffleOrder=shuffleDesigns(items);
 grid()
};
function orderResults(scores){
 if(sort==='newest')subset.sort((a,b)=>b.published.localeCompare(a.published)||a._base-b._base);
 else if(sort==='az')subset.sort((a,b)=>a.title.localeCompare(b.title,'en',{numeric:true}));
 else if(sort==='shuffle')subset.sort((a,b)=>shuffleOrder.get(a.id)-shuffleOrder.get(b.id));
 else if(scores)subset.sort((a,b)=>scores.get(b)-scores.get(a));
 for(const b of document.querySelectorAll('[data-sort]')){
  b.setAttribute('aria-pressed',String(b.dataset.sort===sort));
  if(b.dataset.sort==='popular')b.textContent=scores?'Best match':'Popular';
 }
}
const allStyles=[...new Set(items.flatMap(v=>v.styles||[]))].sort();
const styleCounts=Object.fromEntries(allStyles.map(s=>[s,items.filter(v=>v.styles?.includes(s)).length]));
const allAuthors=[...new Set(items.map(v=>v.author?.name).filter(Boolean))].sort();
const allSeries=Object.entries(series).sort((a,b)=>a[1].localeCompare(b[1]));
const allPapers=Object.keys(papers);
function makePill(kind,value,label,opts={}){
 const b=document.createElement('button');
 b.type='button';b.className='pill';b.dataset.filter=kind;b.dataset.value=value;
 b.setAttribute('aria-pressed','false');
 if(opts.dot){const d=document.createElement('span');d.className='ink-dot '+opts.dot;d.setAttribute('aria-hidden','true');b.append(d)}
 b.append(document.createTextNode(label));
 if(opts.count){const n=document.createElement('span');n.className='n';n.setAttribute('aria-hidden','true');b.append(n)}
 b.onclick=()=>toggleFilter(kind,value);
 return b
}
function isFilterActive(kind,value){
 if(kind==='orientation')return filters.orientation===value;
 if(kind==='flex')return filters.flex;
 if(kind==='colour')return filters.colour===value;
 if(kind==='language')return filters.language===value;
 if(kind==='paper')return filters.paper===value;
 if(kind==='style')return filters.styles.has(value);
 if(kind==='series')return filters.series.has(value);
 if(kind==='origin')return filters.origins.has(value);
 return false
}
function toggleFilter(kind,value){
 if(kind==='orientation'){filters.orientation=filters.orientation===value?'':value}
 else if(kind==='flex'){filters.flex=!filters.flex}
 else if(kind==='colour'){filters.colour=value==='original'||filters.colour===value?'original':value}
 else if(kind==='language'){filters.language=filters.language===value?'':value}
 else if(kind==='paper'){filters.paper=filters.paper===value?'':value}
 else if(kind==='style'){if(filters.styles.has(value))filters.styles.delete(value);else filters.styles.add(value)}
 else if(kind==='series'){if(filters.series.has(value))filters.series.delete(value);else filters.series.add(value)}
 else if(kind==='origin'){if(filters.origins.has(value))filters.origins.delete(value);else filters.origins.add(value)}
 grid()
}
function clearFilters(refresh=true){
 filters.search='';$('search').value='';
 filters.orientation='';filters.flex=false;filters.colour='original';
 filters.language='';filters.paper='';
 filters.styles.clear();filters.series.clear();filters.origins.clear();
 if(refresh)grid()
}
function buildPills(){
 $('orientation').replaceChildren(...['Portrait','Landscape'].map(v=>makePill('orientation',v,v,{count:true})));
 $('paper').replaceChildren(...allPapers.map(k=>makePill('paper',k,paperName(k))));
 $('series').replaceChildren(...allSeries.map(([k,label])=>makePill('series',k,label,{count:true})));
 $('flex').replaceChildren(makePill('flex','yes','Mon / Sun',{count:true}));
 $('colour').replaceChildren(...inkEditions.map(([k])=>makePill('colour',k,inkShort[k],{dot:k})));
 $('languageFilter').replaceChildren(...Object.entries(languageNames).map(([k,label])=>makePill('language',k,label,{count:true})));
 $('style').replaceChildren(...allStyles.map(s=>makePill('style',s,s[0].toUpperCase()+s.slice(1),{count:true})));
 if(allAuthors.length>1){
  $('originGroup').hidden=false;
  $('origin').replaceChildren(...allAuthors.map(name=>makePill('origin',name,name,{count:true})));
 }
 const quick=[];
 const addStyle=s=>quick.push(makePill('style',s,s[0].toUpperCase()+s.slice(1),{count:true}));
 const featured=['planner','notes'];
 for(const s of featured)if(allStyles.includes(s))addStyle(s);
 for(const v of ['Portrait','Landscape'])quick.push(makePill('orientation',v,v,{count:true}));
 quick.push(makePill('flex','yes','Mon / Sun',{count:true}));
 quick.push(makePill('colour','carbon',inkShort.carbon,{dot:'carbon'}),makePill('colour','iris',inkShort.iris,{dot:'iris'}));
 for(const s of [...allStyles].sort((a,b)=>styleCounts[b]-styleCounts[a]||a.localeCompare(b)))
  if(!featured.includes(s))addStyle(s);
 for(const [k,label] of Object.entries(languageNames))if(k!=='en')quick.push(makePill('language',k,label,{count:true}));
 for(const k of ['a5','a4','letter'])if(allPapers.includes(k))quick.push(makePill('paper',k,paperName(k)));
 const more=document.createElement('button');
 more.type='button';more.className='pill pill-more';
 more.textContent='+ All filters';
 more.onclick=()=>setOptionsOpen(true);
 quick.push(more);
 $('pillStrip').replaceChildren(...quick);
}
buildPills();
for(const [value,text] of inkEditions)$('ink').add(new Option(text,value));
$('counts').textContent='Open source / '+items.length+' designs';
const press=window.Stationery;
let ticket,previewId=0,url='',printing=false;
$('ink').add(new Option('Single ink','mono'));
function useInk(value){
 $('custom').value=value;$('hex').value=value.toUpperCase();$('ink').value='mono';update()
}
for(const [name,hex] of inkList){
 const b=document.createElement('button');b.title=name;b.setAttribute('aria-label',name);
 b.dataset.hex=hex;b.style.setProperty('--ink-chip',hex);b.onclick=()=>useInk(hex);
 $('swatches').insertBefore(b,$('colourWell'))
}
$('resetInk').onclick=()=>{$('ink').value='original';update()};
$('custom').oninput=e=>useInk(e.target.value);
$('hex').oninput=e=>{
 const value=e.target.value.replace(/^#/,'');
 if(/^[0-9a-f]{6}$/i.test(value))useInk('#'+value);
};
$('hex').onblur=()=>{$('hex').value=$('custom').value.toUpperCase()};
function inkPanel(){
 const mono=$('ink').value==='mono',key=$('custom').value;
 const current=inkList.find(pair=>pair[1]===key);
 for(const b of $('swatches').querySelectorAll('button'))b.setAttribute('aria-pressed',mono&&b.dataset.hex===key);
 $('inkName').textContent=mono?(current?current[0]:'Custom'):'';
 $('codeRow').hidden=!mono;$('colorHint').hidden=!mono||press.contrast(key)>=4.5;
 return mono?key:$('ink').value
}
function message(text=''){$('pressMessage').hidden=!text;$('pressMessage').textContent=text}
async function renderSheet(job){
 const version=++previewId;
 try{
  const svg=await press.preview(job);
  if(version!==previewId)return;
  const previous=url;
  url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
  $('large').src=url;
  if(previous)URL.revokeObjectURL(previous);
 }catch(e){if(version===previewId){$('large').removeAttribute('src');message('Unable to load artwork. Reopen this sheet to retry.');console.error(e)}}
}
async function exportFile(e){
 e.preventDefault();
 if(printing)return;
 const link=e.currentTarget,job=ticket,design=it;
 if(design.frames)job.photos=photoDesk.plates();
 const start=$('start').value,mark=$('weekend').value;
 printing=true;link.setAttribute('aria-busy','true');
 try{
  const [filename,file]=await press.download(job,link.id,(i,n)=>message('Preparing '+job.title+' · '+i+' / '+n));
  const a=document.createElement('a');
  a.download=filename;a.href=URL.createObjectURL(file);document.body.appendChild(a);a.click();a.remove();
  afterDownload(design,job.size,job.page,job.ink,start,mark,link.id);
  setTimeout(()=>URL.revokeObjectURL(a.href),60000);message();
 }catch(e){console.error(e);message('Could not create this download. Please retry.')}
 finally{printing=false;link.removeAttribute('aria-busy')}
}
for(const link of document.querySelectorAll('#downloads a'))link.addEventListener('click',exportFile);
function setLink(){
 if(!it)return;
 const attrs=new URLSearchParams({design:it.id});
 if(it.kind==='month'||it.kind==='week')attrs.set('sheet',month);
 if(ticket.lang!=='en')attrs.set('lang',ticket.lang);
 if(ticket.ink!=='original')attrs.set('ink',ticket.ink);
 if(it.flex&&$('start').value)attrs.set('week','sun');
 if(it.group==='forms'&&$('weekend').value)attrs.set('mark',$('weekend').value.slice(1));
 if($('size').value!==it.wall)attrs.set('size',$('size').value);
 const hash='#'+attrs.toString();
 const savedParams=new URLSearchParams({design:it.id});
 savedParams.set('size',$('size').value);
 for(const key of ['sheet','week','mark','lang'])if(attrs.has(key))savedParams.set(key,attrs.get(key));
 savedParams.set('ink',ticket.ink);
 if(it.frames)savedParams.set('crop',photoDesk.settings());
 currentEdition='#'+savedParams.toString();
 savedButton();
 const path=location.protocol==='file:'?location.pathname:baseURL.pathname+'calendars/'+it.id+'/';
 try{history.replaceState({depth:history.state?.depth||0,trail},'',path+hash)}catch{}
 document.title=it.pageTitle
 window.dispatchEvent(new Event('stationery:navigate'));
 $('copyLink').textContent='Copy link to this edition'
}
$('copyCredit').onclick=async()=>{
 const design=it;
 try{
  await navigator.clipboard.writeText(design.attribution);
  if(it===design)$('copyCredit').textContent='Credit copied';
 }catch{window.prompt('Copy the template credit',design.attribution)}
};
$('copyLink').onclick=async()=>{
 const url=new URL('calendars/'+it.id+'/',document.querySelector('link[rel="canonical"]').href);
 url.hash=location.hash;
 try{await navigator.clipboard.writeText(url.href);$('copyLink').textContent='Copied'}
 catch{window.prompt('Copy this link',url.href)}
};
for(let j=0;j<53;j++){
 const t=j/52,angle=Math.PI*(t*1.35-.13),x=26+170*t;
 const r=28+17*Math.sin(Math.PI*t);
 $('coil').insertAdjacentHTML('beforeend','<ellipse cx="'+x+'" cy="50" rx="14" ry="'+r+'" transform="rotate('+(angle*180/Math.PI)+' '+x+' 50)"/>');
}
// Keep the original ID array readable by older galleries and offline copies.
const editionsKey=storageKey+'-editions';
let editions=new Map(),currentEdition='';
function validEdition(id,hash){
 if(typeof hash!=='string'||hash.length>320||!hash.startsWith('#design='))return false;
 const p=new URLSearchParams(hash.slice(1));
 return p.get('design')===id&&[...p.keys()].every(k=>['design','sheet','size','ink','week','mark','crop','lang'].includes(k))
   &&hash==='#'+p.toString()
}
function currentEditionHash(id,hash){
 if(!validEdition(id,hash))return
 if(currentId(id)===id)return hash
 const params=new URLSearchParams(hash.slice(1))
 params.set('design',currentId(id))
 if(params.get('size')==='native')params.delete('size')
 return '#'+params
}
function readEditions(){
 try{
  const data=JSON.parse(localStorage.getItem(editionsKey)||'{}');
  editions=new Map()
  for(const [key,value] of Object.entries(data)){
   const id=currentId(key),hash=currentEditionHash(key,value)
   if(hash&&(key===id||!editions.has(id)))editions.set(id,hash)
  }
 }catch{editions=new Map()}
}
readEditions();
function persist(){
 try{
  localStorage.setItem(editionsKey,JSON.stringify(Object.fromEntries(editions)));
  localStorage.setItem(storageKey,JSON.stringify([...selected]));
 }catch{message('Storage unavailable. Export your Saved list before leaving.')}
}
function savedButton(){
 const b=$('resave'),same=editions.get(it.id)===currentEdition;
 b.hidden=!selected.has(it.id);
 b.disabled=same;
 b.textContent=same?'Settings saved':'Update saved settings'
}
$('resave').onclick=()=>{
 editions.set(it.id,currentEdition);persist();savedButton()
};
const bookmarkSVG='<svg class="bm" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M5 4.5C5 3.67 5.67 3 6.5 3h11c.83 0 1.5.67 1.5 1.5V21l-7-4.5L5 21V4.5Z"/></svg>';
function star(btn,v){
 const saved=selected.has(v.id);
 btn.setAttribute('aria-label',(saved?'Remove ':'Save ')+v.title);
 btn.setAttribute('aria-pressed',String(saved));
 btn.title=saved?'Saved':'Save';
 btn.classList.toggle('on',saved);
 btn.innerHTML=btn===$('keep')?bookmarkSVG+'<span>'+(saved?'Saved':'Save')+'</span>':bookmarkSVG;
 btn.onclick=()=>{
 if(saved){selected.delete(v.id);editions.delete(v.id)}
 else{
  selected.add(v.id);
  window.printRoom?.track(v.id,'save');
  if(btn===$('keep'))editions.set(v.id,currentEdition);
  else{
   const p=new URLSearchParams({design:v.id,size:filters.paper||v.wall});
   if(v.kind==='month'||v.kind==='week')p.set('sheet','1');
   if(filters.language&&filters.language!=='en')p.set('lang',filters.language);
   p.set('ink',filters.colour);
   editions.set(v.id,'#'+p.toString())
  }
 }
 persist();
 updateStars();if(view==='saved'&&!$('detail').open)grid(true)};
}
function updateStars(){
 const count=selected.size;
 $('saved').dataset.count=String(count);
 $('saved').innerHTML=bookmarkSVG+'<span>Saved</span>'+(count?'<span class="bm-badge">'+count+'</span>':'');
 if(it){star($('keep'),it);savedButton()}
 $('exportList').hidden=!count;
 document.querySelectorAll('article').forEach((a,i)=>star(a.querySelector('.save'),subset[i]));
}
function sampleButtons(id,value,change){
 $(id).replaceChildren(...['','pen','typed'].map((key,i)=>{
   const b=document.createElement('button');b.textContent=['Blank','Pen','Typed'][i];b.dataset.mode=key;
   b.setAttribute('aria-pressed',key===value);b.classList.toggle('on',key===value);
   b.onclick=()=>change(key);return b;
 }));
}
function arrange(){
 const W=$('grid').clientWidth;
 const cards=Array.from($('grid').children);
 if(!cards.length){$('grid').style.height='0px';$('ending').textContent='0 designs';return}
 const gap=innerWidth<590?12:Math.round(innerWidth*.015);
 const metaH=innerWidth<590?74:84;
 const itemsData=cards.map((article,i)=>{
  const v=subset[i],ratio=v.native?v.native[0]/v.native[1]:v.landscape?1.414:1/1.414;
  return {article,ratio,wide:ratio>1.05};
 });
 function place(item,left,top,cw,H){
  const pad=Math.round(Math.min(cw,H)*.045);
  const pw=Math.max(1,Math.min(cw-pad*2,(H-pad*2)*item.ratio));
  const paper=item.article.querySelector('.paper');
  paper.style.aspectRatio=String(item.ratio);
  paper.style.width=Math.round(pw)+'px';
  item.article.style.width=cw+'px';
  item.article.style.left=left+'px';
  item.article.style.top=top+'px';
  item.article.firstChild.style.height=H+'px';
 }
 let y=0;
 if(W<310){
  for(const item of itemsData){
   const H=Math.round(W*(.09+.91/item.ratio));
   place(item,0,y,W,H);
   y+=H+metaH;
  }
 }else if(W<640){
  const half=(W-gap)/2;
  const placed=new Uint8Array(itemsData.length);
  for(let i=0;i<itemsData.length;i++){
   if(placed[i])continue;
   const item=itemsData[i];
   placed[i]=1;
   if(item.wide){
    const H=Math.round(W*(.09+.91/item.ratio));
    place(item,0,y,W,H);
    y+=H+metaH;
   }else{
    let j=-1;
    for(let k=i+1;k<itemsData.length&&k<=i+4;k++){
     if(!placed[k]&&!itemsData[k].wide){j=k;break}
    }
    const H=Math.round(half*(.09+.91/item.ratio));
    if(j!==-1){
     placed[j]=1;
     const rowH=Math.max(H,Math.round(half*(.09+.91/itemsData[j].ratio)));
     place(item,0,y,half,rowH);
     place(itemsData[j],half+gap,y,half,rowH);
     y+=rowH+metaH;
    }else{
     place(item,0,y,half,H);
     y+=H+metaH;
    }
   }
  }
 }else{
  const targetH=Math.round(Math.min(430,Math.max(275,220+W*.165)));
  const weight=it=>it.wide?Math.min(1.42,Math.max(1.34,it.ratio*.975)):Math.max(.71,Math.min(.78,it.ratio*1.05));
  const rows=[];
  let row=[],sum=0;
  for(const item of itemsData){
   const w=weight(item);
   if(row.length){
    const hBefore=(W-gap*(row.length-1))/sum;
    const hAfter=(W-gap*row.length)/(sum+w);
    if(Math.abs(hAfter-targetH)>Math.abs(hBefore-targetH)&&hBefore<=targetH*1.4){
     rows.push(row);row=[];sum=0;
    }
   }
   row.push({item,w});sum+=w;
  }
  if(row.length)rows.push(row);
  for(let r=0;r<rows.length;r++){
   const group=rows[r];
   const uniform=group.every(g=>g.item.wide)||group.every(g=>!g.item.wide);
   const eff=group.map(g=>uniform?g.item.ratio:g.w);
   const effSum=eff.reduce((a,b)=>a+b,0);
   const naturalH=(W-gap*(group.length-1))/effSum;
   const isLast=r===rows.length-1;
   const justify=!isLast||naturalH<=targetH*1.32;
   const H=Math.round(justify?naturalH:Math.min(naturalH,uniform&&group[0].item.wide?targetH*.95:targetH));
   let x=0;
   for(let k=0;k<group.length;k++){
    const cw=justify&&k===group.length-1?Math.max(1,W-x):Math.round(H*eff[k]);
    place(group[k].item,x,y,cw,H);
    x+=cw+gap;
   }
   y+=H+metaH;
  }
 }
 $('grid').style.height=Math.max(0,y-12)+'px';
 $('ending').textContent=shown<subset.length?'Loading…':shown+' designs';
}
function appendBatch(minimum=20){
 const end=Math.min(subset.length,shown+minimum);
 const frag=document.createDocumentFragment();
 for(;shown<end;shown++){
  const v=subset[shown],article=document.createElement('article');
  article.innerHTML='<a class="sheet"><span class="paper"><img loading="lazy"></span></a><div class="caption"><span class="code"></span><button class="title"></button><button class="save"></button></div><div class="tags"></div>';
  if(v.landscape)article.classList.add('wide');
  const im=article.querySelector('img');if(shown<10)im.loading='eager';const edition=view==='saved'&&editions.get(v.id);
  const lang=edition?new URLSearchParams(edition.slice(1)).get('lang'):filters.language;
  im.src=artworkCover(v,filters.colour,lang);im.alt=v.title;
  if(view==='write'&&overview){const layer=new Image();layer.alt='';layer.src=v.id+'/notes'+(v.kind==='month'?'-01':'')+'-'+overview+'.svg';im.after(layer)}
  article.querySelector('.code').textContent=v.no;
  article.querySelector('.title').textContent=v.title;
  article.querySelector('.tags').textContent=(v.kind==='year'?'Annual':v.kind==='week'?'53 weeks':v.kind==='sheet'?(v.sheetSpec?.unit==='in'?'Imperial':'Metric'):'12 months')+'  ·  '+v.series+(v.write?'  ·  Fillable':'');
  if(sort==='newest'&&!edition){
   const date=new Date(v.published).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
   article.querySelector('.tags').prepend(date+'  ·  ');
  }
  article.querySelector('.sheet').href=edition?designURL(v).split('#')[0]+edition:designURL(v,lang);
  if(edition){
   const attrs=new URLSearchParams(edition.slice(1));
   article.querySelector('.tags').textContent=[v.series,paperName(attrs.get('size')||v.wall),attrs.get('ink'),languageNames[attrs.get('lang')],attrs.get('week')==='sun'?'Sun':null].filter(Boolean).join(' · ');
  }
  article.querySelectorAll('.sheet,.title').forEach(n=>n.onclick=e=>{if(plainClick(e)){e.preventDefault();visit();if(edition)restore(edition);else openItem(v,true)}});
  star(article.querySelector('.save'),v);frag.append(article);
 }
 $('grid').append(frag);arrange();
}
// Recheck after each batch, even when a fast scroll keeps the sentinel in view.
const loader=new IntersectionObserver(entries=>{
 if(!entries.at(-1).isIntersecting||shown>=subset.length)return;
 loader.unobserve($('ending'));
 appendBatch();
 loader.observe($('ending'));
},{rootMargin:'1100px'});
loader.observe($('ending'));
// The gallery writes its own height. Observe width only and lay out outside
// the observer's delivery cycle, particularly during iOS orientation changes.
let observedWidth=-1, layoutFrame;
new ResizeObserver(([entry])=>{
 const width=entry.contentRect.width;
 if(width===observedWidth)return;
 observedWidth=width;
 cancelAnimationFrame(layoutFrame);
 layoutFrame=requestAnimationFrame(arrange);
}).observe(document.body);
function matchesItem(v,scores,skip=null,viewMode=view){
 if(!(viewMode==='all'||(viewMode==='photo'&&v.frames)||v.kind===viewMode||(viewMode==='write'&&v.write)||(viewMode==='saved'&&selected.has(v.id))))return false;
 if(skip!=='series'&&filters.series.size&&!filters.series.has(v.group))return false;
 if(skip!=='origin'&&filters.origins.size&&!filters.origins.has(v.author?.name))return false;
 if(skip!=='language'&&filters.language&&!v.languages?.includes(filters.language))return false;
 if(skip!=='style'&&filters.styles.size&&[...filters.styles].some(s=>!v.styles?.includes(s)))return false;
 if(skip!=='flex'&&filters.flex&&!v.flex)return false;
 if(skip!=='paper'&&filters.paper==='panorama'&&v.id!=='relay')return false;
 if(skip!=='orientation'&&filters.orientation&&filters.orientation!==(v.landscape?'Landscape':'Portrait'))return false;
 return !scores||scores.has(v)
}
// Count each facet with its own selection relaxed. Style tags are
// conjunctive, so an extra style must occur in the current result set.
function facetCounts(scores){
 const counts=new Map();
 function add(kind,value){
  const key=kind+':'+value;
  counts.set(key,(counts.get(key)||0)+1);
 }
 for(const v of items){
  if(scores&&!scores.has(v))continue;
  if(matchesItem(v,scores,'orientation'))add('orientation',v.landscape?'Landscape':'Portrait');
  if(matchesItem(v,scores,'flex')&&v.flex)add('flex','yes');
  if(matchesItem(v,scores,'language'))for(const lang of v.languages)add('language',lang);
  if(matchesItem(v,scores,'paper')){
   add('paper','standard');
   if(v.id==='relay')add('paper','panorama');
  }
  if(matchesItem(v,scores,'series'))add('series',v.group);
  if(matchesItem(v,scores,'origin'))add('origin',v.author.name);
 }
 for(const v of subset)for(const value of v.styles)add('style',value);
 return counts
}
const scrollables=()=>[$('pillStrip'),...document.querySelectorAll('#options .pill-row')];
function updateScrollFade(el){
 if(!el)return;
 el.classList.remove('fade-l','fade-r','fade-lr');
 if(el.classList.contains('expanded'))return;
 const left=el.scrollLeft>6,right=el.scrollWidth-el.clientWidth-el.scrollLeft>8;
 if(left&&right)el.classList.add('fade-lr');
 else if(left)el.classList.add('fade-l');
 else if(right)el.classList.add('fade-r');
}
function updateAllFades(){for(const el of scrollables())updateScrollFade(el)}
for(const el of scrollables())el.addEventListener('scroll',()=>updateScrollFade(el),{passive:true});
window.addEventListener('resize',updateAllFades,{passive:true});
function syncFilters(scores){
 const counts=facetCounts(scores);
 for(const b of document.querySelectorAll('[data-filter]')){
  const kind=b.dataset.filter,val=b.dataset.value,on=isFilterActive(kind,val);
  b.setAttribute('aria-pressed',String(on));
  const key=kind==='paper'&&val!=='panorama'?'paper:standard':kind+':'+val;
  const count=kind==='colour'?subset.length:counts.get(key)||0;
  const badge=b.querySelector('.n');
  const canSwitch=kind==='language'&&filters.language||kind==='orientation'&&filters.orientation;
  const redundant=b.parentElement===$('pillStrip')&&badge&&count===subset.length&&!canSwitch;
  b.hidden=!on&&(!count||redundant);
  if(badge)badge.textContent=String(count);
 }
 for(const group of document.querySelectorAll('.filter-group')){
  group.hidden=!group.querySelector('.pill:not([hidden])');
 }
 const active=[];
 if(filters.orientation)active.push({label:filters.orientation,remove:()=>{filters.orientation='';grid()}});
 if(filters.flex)active.push({label:'Mon / Sun',remove:()=>{filters.flex=false;grid()}});
 if(filters.colour!=='original')active.push({cat:'Ink',label:inkShort[filters.colour],remove:()=>{filters.colour='original';grid()}});
 if(filters.language)active.push({label:languageNames[filters.language],remove:()=>{filters.language='';grid()}});
 for(const s of filters.styles)active.push({label:s[0].toUpperCase()+s.slice(1),remove:()=>{filters.styles.delete(s);grid()}});
 if(filters.paper)active.push({cat:'Paper',label:paperName(filters.paper),remove:()=>{filters.paper='';grid()}});
 for(const g of filters.series)active.push({cat:'Series',label:series[g]||g,remove:()=>{filters.series.delete(g);grid()}});
 for(const o of filters.origins)active.push({cat:'Author',label:o,remove:()=>{filters.origins.delete(o);grid()}});
 const tray=$('activeFilters');
 tray.hidden=!active.length;
 if(active.length){
  const nodes=active.map(entry=>{
   const b=document.createElement('button');b.type='button';b.className='active-pill';
   b.setAttribute('aria-label','Remove filter: '+(entry.cat?entry.cat+' ':'')+entry.label);
   if(entry.cat){const c=document.createElement('span');c.className='cat';c.textContent=entry.cat;b.append(c)}
   const val=document.createElement('span');val.className='val';val.textContent=entry.label;
   const x=document.createElement('span');x.className='x';x.setAttribute('aria-hidden','true');x.textContent='×';
   b.append(val,x);b.onclick=entry.remove;return b
  });
  const meta=document.createElement('span');meta.className='active-meta';
  meta.hidden=!$('options').hidden;
  const cnt=document.createElement('span');cnt.className='mono active-count';
  cnt.textContent=subset.length+(subset.length===1?' design':' designs');
  const clr=document.createElement('button');clr.type='button';clr.className='active-clear';
  clr.textContent='Clear all';clr.onclick=()=>clearFilters();
  meta.append(cnt,clr);
  tray.replaceChildren(...nodes,meta);
 }else tray.replaceChildren();
 const n=active.length;
 $('filters').textContent='Filters'+(n?' ('+n+')':'')+($('options').hidden?' +':' −');
 $('filterCount').textContent=subset.length+' of '+items.length+' designs';
 $('matches').textContent=subset.length+(subset.length===1?' match':' matches');
 $('reset').hidden=!n&&!filters.search;
 $('clearSearch').hidden=!filters.search;
 $('matches').hidden=!filters.search;
 $('pillStrip').hidden=!$('options').hidden||!subset.length;
 requestAnimationFrame(updateAllFades);
}
function setOptionsOpen(open){
 $('options').hidden=!open;
 $('filters').setAttribute('aria-expanded',String(open));
 $('pillStrip').hidden=open||!subset.length;
 const meta=$('activeFilters').querySelector('.active-meta');
 if(meta)meta.hidden=open;
 const n=$('activeFilters').querySelectorAll('.active-pill').length;
 $('filters').textContent='Filters'+(n?' ('+n+')':'')+(open?' −':' +');
 requestAnimationFrame(updateAllFades);
}
function grid(keep=false){
 const scores=findDesigns(filters.search);
 $('pick-list').hidden=view!=='write'&&view!=='saved';
 $('shortlist').hidden=view!=='saved';$('sampleGroup').hidden=$('sampleInfo').hidden=view!=='write';
 sampleButtons('sampleGroup',overview,k=>{overview=k;grid(true)});
 subset=items.filter(v=>matchesItem(v,scores));
 orderResults(scores);
 document.querySelectorAll('[data-view]').forEach(n=>{
  const target=n.dataset.view;
  n.disabled=target!==view&&target!=='all'&&target!=='saved'&&!items.some(v=>matchesItem(v,scores,null,target));
  n.classList.toggle('on',n.dataset.view===view);n.setAttribute('aria-pressed',n.dataset.view===view)});
 $('total').textContent=nn(subset.length)+' / '+items.length;$('none').hidden=!!subset.length;
 if(!subset.length){
  const count=scores?.size||0;
  $('emptyMessage').textContent=view==='saved'&&!selected.size?'Bookmark a design to see it here.':count?'No matches in this selection.':'No matches. Try a name, style or format.';
  $('broaden').hidden=!count;
  $('broaden').textContent='Show '+count+' '+(count===1?'match':'matches')+' across the collection';
 }
 $('grid').replaceChildren();const n=shown;shown=0;appendBatch(keep?Math.max(n,20):20);updateStars();syncFilters(scores);
 if(!keep&&scrollY>$('grid').offsetTop)window.scrollTo(0,Math.max(0,$('grid').offsetTop-$('options').parentElement.offsetHeight));
}
$('filters').onclick=()=>setOptionsOpen($('options').hidden);
$('doneFilters').onclick=()=>setOptionsOpen(false);
$('options').onkeydown=e=>{if(e.key==='Escape'){setOptionsOpen(false);$('filters').focus()}};
$('search').oninput=()=>{filters.search=$('search').value;grid()};
$('broaden').onclick=()=>{
 const q=filters.search;clearFilters(false);view='all';$('search').value=filters.search=q;grid();
};
document.addEventListener('keydown',e=>{
 if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!document.querySelector('dialog[open]')&&
    !e.target.matches('input,textarea,select,[contenteditable]')){
  e.preventDefault();$('search').focus();$('search').select()
 }
});
$('search').onkeydown=e=>{
 if(e.key==='Escape'){e.preventDefault();if(filters.search)$('clearSearch').click();else $('search').blur()}
 if(e.key==='Enter'&&!e.isComposing){setOptionsOpen(false);$('search').blur()}
};
$('clearSearch').onclick=()=>{filters.search='';$('search').value='';grid();$('search').focus()};
for(const b of document.querySelectorAll('.expand-row'))b.onclick=()=>{
 const row=$(b.dataset.expand);
 const expanded=row.classList.toggle('expanded');
 b.setAttribute('aria-expanded',String(expanded));
 b.textContent=expanded?'Compact':'Show all';
 updateScrollFade(row);
};

function openItem(v,fresh=false,params=null){
 const prior=$('size').value;
 it=v;if(fresh){$('ink').value=filters.colour;month=1;$('start').value='';$('weekend').value='';mode=view==='write'?overview:''}
 const preferred=params?params.get('lang'):fresh?filters.language:$('language').value;
 const langs=v.languages||['en'];
 $('languageLabel').hidden=langs.length<2;
 $('language').replaceChildren(...langs.map(code=>new Option(languageNames[code],code)));
 $('language').value=langs.includes(preferred)?preferred:'en';
 $('position').textContent=it.no+'  /  Collection';
 $('receipt').hidden=true;
 window.printRoom?.track(v.id,'click');
 $('copyCredit').textContent='Copy credit';
 $('sheetInfo').hidden=false;
 $('sheetInfo').href='calendars/'+v.id+'/'+(location.protocol==='file:'?'index.html':'');
 $('byline').replaceChildren()
 if(v.author){
   const credit=document.createElement(v.author.url?'a':'span')
   credit.textContent=v.author.name
   if(v.author.url){credit.href=v.author.url;credit.rel='noopener noreferrer';credit.target='_blank'}
   $('byline').append('By ',credit,' · '+v.styles.join(' / '))
 }
 $('name').textContent=it.title;$('desc').textContent=it.info;
 $('weekLabel').hidden=!v.flex;$('weekendLabel').hidden=v.group!=='forms';
 $('monthly').hidden=v.kind!=='month';$('weekNav').hidden=v.kind!=='week';if(v.kind==='month'&&month>12)month=1;$('examples').hidden=!v.write;
 $('size').replaceChildren();
 if(v.native)$('size').add(new Option('Native / '+v.native.join(' × ')+' mm','native'));
 for(const [key,dims] of Object.entries(papers)){
   if(key==='panorama'&&v.id!=='relay')continue;
   $('size').add(new Option(paperName(key)+'   /   '+(v.landscape?[...dims].reverse():dims).join(' × ')+' mm',key));
 }
 $('size').value=(!fresh&&filters.paper?prior:filters.paper)||v.wall;
 if(!$('size').value)$('size').value=v.wall;
 photoDesk.open(v);relatedShelf(v);
 star($('keep'),v);sheetView.open(v);if(!params)update();
 if(!$('detail').open)$('detail').showModal();$('detail').scrollTo(0,0)
}
function update(){
 const s=$('size').value,roll=s==='panorama',set=it.kind==='month'||it.kind==='week',week=it.kind==='week';
 const start=it.flex?$('start').value:'',key=set?'-'+nn(month):roll?'-panorama':'';
 const ink=$('ink').value+start+(it.group==='forms'?$('weekend').value:'');
 const base=it.id+'/'+ink+'/'+(it.slug||it.id)+'-2027-'+ink;
 const svg=base+key+'.svg',stock=roll?s:it.wall;
 const dims=s==='native'?it.native:it.landscape?[...papers[s]].reverse():papers[s];
 sheetView.layout(dims);
 $('art').style.backgroundColor='white';
 if(week){weekOptions(Boolean(start));$('weekPage').value=month}
 const pageName=week?$('weekPage').selectedOptions[0].text:months[month-1];
 ticket={attribution:it.attribution,author:it.author.name,lang:$('language').value,photos:photoDesk.plates(),sheetSpec:it.sheetSpec||null,slug:it.id,title:it.title,dims,size:s,set,pages:week?53:12,roll,page:month,extra:start+(it.group==='forms'?$('weekend').value:''),ink:inkPanel()};
 if(!printing)message();
 renderSheet(ticket);
 setLink();$('large').alt=it.kind==='sheet'?it.title:it.title+(set?' / '+pageName:'')+' 2027';
 $('layer').hidden=!it.write||!mode;
 if(!$('layer').hidden)$('layer').src=it.id+'/notes'+start+key+'-'+mode+'.svg';
 sampleButtons('sample',mode,k=>{mode=k;update()});
 const monthShort={
  es:['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'],
  fr:['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc'],
  de:['Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez'],
  pt:['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'],
  hi:['जन','फ़र','मार्च','अप्रै','मई','जून','जुला','अग','सित','अक्टू','नवं','दिस']
 };
 $('months').replaceChildren(...months.map((m,i)=>{
   const lang=$('language').value,b=document.createElement('button');
   b.textContent=lang==='en'?m.slice(0,3):monthShort[lang]?monthShort[lang][i]:(i+1)+(lang==='ko'?'월':'月');
   b.classList.toggle('on',month===i+1);
   b.setAttribute('aria-pressed',month===i+1);b.onclick=()=>{month=i+1;update()};return b}));
 $('pdf').href=base+'-'+s+'.pdf';$('pdf').textContent=paperName(s)+' PDF  ·  '+(week?'53 pages':set?'12 pages':'1 sheet')+' ↓';
 $('digital').hidden=!it.write;
 if(it.write){$('digital').href=base+'-'+stock+'-fillable.pdf';$('digital').textContent='Fillable PDF  ·  '+paperName(stock)+' ↓'}
 $('single').href=svg;$('single').textContent=(set?pageName+' ':'')+'SVG ↓';
 $('pack').hidden=!set;$('pack').textContent=week?'All 53 SVGs ↓':'All twelve SVGs ↓';$('pack').href=base+'-svg.zip';
 $('press').hidden=roll;$('press').href=base+'-'+it.wall+'-bleed.pdf';$('press').textContent=paperName(it.wall)+' PDF  ·  3 mm bleed ↓';
 for(const node of document.querySelectorAll('#downloads a'))node.href='#download-'+node.id;
 $('digital').textContent='Fillable PDF  ·  '+paperName(s)+' ↓';
 $('single').textContent=(set?pageName+' · ':'')+paperName(s)+' SVG ↓';
 $('press').textContent=paperName(s)+' PDF  ·  3 mm bleed ↓';
 $('sizes').textContent=(!set&&it.kind!=='sheet'&&s!=='native'&&Math.min(...dims)<594?'Fine print. '+(it.write?'Use A1 or larger for handwriting. ':'Check at actual size. '):set&&s!=='native'&&Math.min(...dims)<297?'Small format. Check at actual size. ':'')+
 (roll?'Reflowed to four weeks across. ':'')+'Vector artwork. No fonts needed.';
 if(it.id==='big-year'){
  const scale=Math.min(dims[0]/420,dims[1]/297);
  $('sizes').textContent='Day boxes '+(scale*410/21).toFixed(1)+' × '+(scale*287/18).toFixed(1)+' mm. '+
    (scale<.98?'Small type. Try A3 or larger for handwriting. ':'')+'Print at 100%.';
 }
 if(it.sheetSpec){
  const [W,H]=dims,sp=it.sheetSpec,step=sp.step;
  if(sp.pattern==='lines'){
   const top=sp.unit==='in'?Math.min(25.4,Math.max(16,H*.09)):Math.min(24,Math.max(14,H*.08));
   const bot=Math.min(16,Math.max(10,H*.055));
   const rows=Math.max(2,Math.floor((H-top-bot)/step));
   $('sizes').textContent=(sp.unit==='in'?'9/32 in (7.14 mm) college-ruled':'7 mm ruled')+' · '+rows+' lines. Print at 100%.'
  }else{
   const m=Math.min(12,Math.max(7,Math.min(W,H)*.055));
   const nx=Math.max(1,Math.floor((W-2*m)/step)),ny=Math.max(1,Math.floor((H-2*m)/step));
   const unitLabel=sp.unit==='in'?'¼ in (6.35 mm)':'5 mm';
   $('sizes').textContent=unitLabel+(sp.pattern==='dots'?' dot grid · '+(nx+1)+' × '+(ny+1)+' dots':' square grid · '+nx+' × '+ny+' squares')+'. Print at 100%.'
  }
 }
 if(it.writing){
  const k=Math.min(dims[0]/(it.landscape?1414:1000),dims[1]/(it.landscape?1000:1414));
  const [w,h,mw,mh]=it.writing[start?'sun':'mon'][month-1].map(n=>(n*k).toFixed(1));
  $('sizes').textContent='Smallest day space '+w+' × '+h+' mm. Notes '+mw+' × '+mh+' mm. Print at 100%.'
 }
}
function turn(delta){
 const list=subset.includes(it)&&subset.length>1?subset:items;
 const next=list[(list.indexOf(it)+delta+list.length)%list.length];
 if(view==='saved'&&editions.has(next.id))restore(editions.get(next.id));else openItem(next)
}
$('prev').onclick=()=>turn(-1);$('next').onclick=()=>turn(1);
$('close').onclick=()=>$('detail').close()
$('detail').onclose=()=>{sheetView.close();closeDesign()}
$('detail').onkeydown=e=>{if(['SELECT','INPUT'].includes(e.target.tagName))return;if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();turn(e.key==='ArrowRight'?1:-1)}};
$('language').onchange=()=>{relatedShelf(it);update()};
for(const id of ['ink','size','start','weekend'])$(id).onchange=update;
document.querySelectorAll('[data-view]').forEach(n=>n.onclick=()=>{view=n.dataset.view;grid()});
$('reset').onclick=()=>clearFilters();
$('clear').onclick=()=>{view='all';clearFilters()};
$('top').onclick=()=>window.scrollTo(0,0);
$('exportList').onclick=()=>{
 const link=document.createElement('a');
 link.href=URL.createObjectURL(new Blob([items.filter(v=>selected.has(v.id)).map(v=>v.no+'  '+v.title+(editions.has(v.id)?'  '+editions.get(v.id):'')+'  /  '+v.id).join('\n')],{type:'text/plain'}));
 link.download='wall-2027-shortlist.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),4000)
};
function restore(hash=location.hash){
 const params=new URLSearchParams(hash.slice(1));
 const target=items.find(v=>v.id===currentId(params.get('design')||document.body.dataset.design));
 if(!target)return;
 openItem(target,true,params);
 if(target.frames&&params.has('crop'))photoDesk.apply(params.get('crop'));
 const page=Number(params.get('sheet'));
 if((it.kind==='month'||it.kind==='week')&&Number.isInteger(page)&&page>=1&&page<=(it.kind==='week'?53:12))month=page;
 const ink=params.get('ink')||'';
 if(/^#[a-f0-9]{6}$/i.test(ink)){$('custom').value=ink;$('hex').value=ink.toUpperCase();$('ink').value='mono'}
 else if(['iris','original','carbon'].includes(ink))$('ink').value=ink;
 if(it.flex&&params.get('week')==='sun')$('start').value='-sun';
 if(it.group==='forms'&&['dot','tint'].includes(params.get('mark')))$('weekend').value='-'+params.get('mark');
 if(Array.from($('size').options).some(o=>o.value===params.get('size')))$('size').value=params.get('size');
 update()
}
