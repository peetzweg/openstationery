const $=id=>document.getElementById(id);
const nn=n=>String(n).padStart(2,'0');
items.forEach((v,i)=>v.no=nn(i+1));
const baseURL=new URL(document.baseURI);
document.querySelector('base').href=baseURL.href;
const storageKey=archive?'wall27-archive':'wall27';
$('library').hidden=!hasArchive;
if(!archive){
 $('specimens').onclick=e=>{if(plainClick(e)){e.preventDefault();$('books').showModal()}};
 $('closeBooks').onclick=()=>$('books').close();
 $('notebooks').onclick=()=>{
   view='write';$('reset').click();$('series').value='pocket';$('paper').value='a5';grid()
 };
}
if(archive){
 document.title='Open Stationery — 2027 Archive';$('masthead').textContent='Typst archive';
 $('library').textContent='Wall calendars ↗';$('library').href='index.html';
 $('specimens').href='archive-specimens.pdf';$('weekly').hidden=false;
 $('uses').hidden=$('switch').hidden=$('pressInks').hidden=true;
 $('formatHelp').textContent='The archive keeps native SVG dimensions. Print PDFs fit the selected paper.';
 document.body.dataset.archive='';
 for(const k of ['write','pick','photo'])document.querySelector('[data-view="'+k+'"]').hidden=true;
 for(const id of ['origin','flex','colour','style','languageFilter'])$(id).parentNode.hidden=true;
 $('paper').options[0].text='Native size';
 for(let i=0;i<53;i++){
  const first=new Date(Date.UTC(2026,11,28+i*7));
  const last=new Date(first.getTime()+6*86400000);
  const pretty=d=>months[d.getUTCMonth()].slice(0,3)+' '+d.getUTCDate();
  $('weekPage').add(new Option(pretty(first)+' – '+pretty(last),i+1));
 }
 $('weekPage').onchange=()=>{month=Number($('weekPage').value);update()};
}
let view=archive?'all':'pick',subset=items,it,month=1,selected=new Set(),shown=0,mode='',overview='pen';
try{selected=new Set(JSON.parse(localStorage.getItem(storageKey)||'[]').filter(id=>items.some(v=>v.id===id)))}catch{}
const labels={native:'Native','arch-c':'Arch C','arch-d':'Arch D',letter:'Letter',tabloid:'Tabloid',legal:'Legal',panorama:'Panorama'};
const paperName=s=>labels[s]||s.toUpperCase();
const options=(node,map)=>Object.entries(map).forEach(([key,value])=>node.add(new Option(value,key)));
options($('series'),series);
if(!archive)options($('languageFilter'),languageNames);
function artworkCover(v,ink,lang){
 const tag=lang&&lang!=='en'&&v.languages?.includes(lang)?'-'+lang:'';
 return v.id+'/'+ink+'/cover'+tag+'.webp'
}
if(!archive){
 for(const tag of [...new Set(items.flatMap(v=>v.styles))].sort())$('style').add(new Option(tag[0].toUpperCase()+tag.slice(1),tag));
 for(const name of [...new Set(items.map(v=>v.author.name))].sort())$('origin').add(new Option(name,name));
}
for(const key of Object.keys(papers))if(!archive||key!=='panorama')$('paper').add(new Option(paperName(key),key));
$('ink').innerHTML=$('colour').innerHTML;
$('counts').textContent=(archive?'Archive':'Wall calendars')+' / '+items.length+' designs';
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
 if(archive){afterDownload(it,$('size').value==='native'||e.currentTarget.id!=='pdf'?'native':$('size').value,month,'original','','',e.currentTarget.id);return}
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
 if(it.kind!=='year')attrs.set('sheet',month);
 if(!archive&&ticket.lang!=='en')attrs.set('lang',ticket.lang);
 if(!archive&&ticket.ink!=='original')attrs.set('ink',ticket.ink);
 if(it.flex&&$('start').value)attrs.set('week','sun');
 if(it.group==='forms'&&$('weekend').value)attrs.set('mark',$('weekend').value.slice(1));
 if($('size').value!==it.wall)attrs.set('size',$('size').value);
 const hash='#'+attrs.toString();
 const savedParams=new URLSearchParams({design:it.id});
 savedParams.set('size',$('size').value);
 for(const key of ['sheet','week','mark','lang'])if(attrs.has(key))savedParams.set(key,attrs.get(key));
 if(!archive)savedParams.set('ink',ticket.ink);
 if(it.frames)savedParams.set('crop',photoDesk.settings());
 currentEdition='#'+savedParams.toString();
 savedButton();
 const path=location.protocol==='file:'?location.pathname:archive?baseURL.pathname+'archive.html':baseURL.pathname+'calendars/'+it.id+'/';
 try{history.replaceState({depth:history.state?.depth||0,trail},'',path+hash)}catch{}
 document.title=it.group==='pocket'?it.title+' · A5 Monthly Planner with Notes for 2027 | Open Stationery':it.title+' · 2027 '+(it.kind==='year'?'Year Planner':it.kind==='month'?'Monthly Calendar':'Weekly Planner')+' | Open Stationery'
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
 try{await navigator.clipboard.writeText(location.href);$('copyLink').textContent='Copied'}
 catch{window.prompt('Copy this link',location.href)}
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
function readEditions(){
 try{
  const data=JSON.parse(localStorage.getItem(editionsKey)||'{}');
  editions=new Map(Object.entries(data).filter(([id,h])=>validEdition(id,h)))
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
function star(btn,v){
 const saved=selected.has(v.id);
 btn.setAttribute('aria-label',(saved?'Remove ':'Save ')+v.title);
 btn.setAttribute('aria-pressed',String(saved));
 btn.classList.toggle('on',saved);btn.textContent=saved?'★':'☆';
 btn.onclick=()=>{
 if(saved){selected.delete(v.id);editions.delete(v.id)}
 else{
  selected.add(v.id);
  if(btn===$('keep'))editions.set(v.id,currentEdition);
  else{
   const p=new URLSearchParams({design:v.id,size:$('paper').value||v.wall});
   if(v.kind!=='year')p.set('sheet','1');
   if($('languageFilter').value&&$('languageFilter').value!=='en')p.set('lang',$('languageFilter').value);
   if(!archive)p.set('ink',$('colour').value);
   editions.set(v.id,'#'+p.toString())
  }
 }
 persist();
 updateStars();if(view==='saved'&&!$('detail').open)grid(true)};
}
function updateStars(){
 $('saved').textContent='★ Saved '+selected.size;
 if(it){star($('keep'),it);savedButton()}
 $('exportList').hidden=!selected.size;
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
 const W=$('grid').clientWidth,cols=W<345?1:W<735?2:W<1050?3:W<1610?4:W<2050?5:6;
 const gap=innerWidth<590?12:Math.round(innerWidth*.015),width=(W-gap*(cols-1))/cols;
 const heights=Array(cols).fill(0);
 Array.from($('grid').children).forEach((article,i)=>{
  const col=heights.indexOf(Math.min(...heights)),v=subset[i];
  const ratio=v.native?v.native[0]/v.native[1]:v.landscape?1.414:1/1.414;
  const height=Math.round(width*(.14+.86/ratio));
  article.querySelector('.paper').style.aspectRatio=String(ratio);
  article.style.width=width+'px';article.style.left=col*(width+gap)+'px';
  article.style.top=heights[col]+'px';article.firstChild.style.height=height+'px';
  heights[col]+=height+(innerWidth<590?76:88);
 });
 $('grid').style.height=Math.max(...heights)+'px';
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
  const lang=edition?new URLSearchParams(edition.slice(1)).get('lang'):$('languageFilter').value;
  im.src=artworkCover(v,$('colour').value,lang);im.alt=v.title;
  if(view==='write'&&overview){const layer=new Image();layer.alt='';layer.src=v.id+'/notes'+(v.kind==='month'?'-01':'')+'-'+overview+'.svg';im.after(layer)}
  article.querySelector('.code').textContent=v.no;
  article.querySelector('.title').textContent=v.title;
  article.querySelector('.tags').textContent=(v.kind==='year'?'Annual':v.kind==='week'?'53 weeks':'12 months')+'  ·  '+v.series+(v.write?'  ·  Fillable':'');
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
const controls=['colour','series','origin','style','languageFilter','search','orientation','flex','paper'];
function grid(keep=false){
 const words=$('search').value.toLowerCase().replace(/\b(open\s*station[ae]ry|station[ae]ry|templates?|calendars?|2027|printable)\b/g,' ').trim().split(/\s+/);
 $('pick-list').hidden=view!=='write'&&view!=='saved';
 $('shortlist').hidden=view!=='saved';$('sampleGroup').hidden=$('sampleInfo').hidden=view!=='write';
 sampleButtons('sampleGroup',overview,k=>{overview=k;grid(true)});
 subset=items.filter(v=>(view==='all'||(view==='pick'&&v.pick)||(view==='photo'&&v.frames)||v.kind===view||(view==='write'&&v.write)||(view==='saved'&&selected.has(v.id)))&&
 (!$('series').value||$('series').value===v.group)&&(!$('origin').value||$('origin').value===v.author?.name)&&
 (!$('languageFilter').value||v.languages?.includes($('languageFilter').value))&&
 (!$('style').value||v.styles?.includes($('style').value))&&
 (!$('flex').value||v.flex)&&($('paper').value!=='panorama'||v.id==='relay')&&
 (!$('orientation').value||$('orientation').value===(v.landscape?'Landscape':'Portrait'))&&
 words.every(q=>[v.title,v.no,v.info,v.series,v.id,v.author?.name,v.kind==='year'?'annual yearly':v.kind==='month'?'monthly':'weekly',...(v.styles||[]),...(v.keywords||[]),...window.designKeywords(v),...(v.languages||[]).map(l=>languageNames[l]),v.landscape?'landscape':'portrait'].join(' ').toLowerCase().includes(q)));
 document.querySelectorAll('[data-view]').forEach(n=>{n.classList.toggle('on',n.dataset.view===view);n.setAttribute('aria-pressed',n.dataset.view===view)});
 $('total').textContent=nn(subset.length)+' / '+items.length;$('none').hidden=!!subset.length;
 $('grid').replaceChildren();const n=shown;shown=0;appendBatch(keep?Math.max(n,20):20);updateStars();filterTitle();
 if(!keep&&scrollY>$('grid').offsetTop)window.scrollTo(0,$('grid').offsetTop-$('options').parentElement.offsetHeight);
}
function filterTitle(){
 const n=controls.filter(id=>$(id).value&&$(id).value!=='original').length;
 $('filters').textContent='Filters'+(n?' ('+n+')':'')+($('options').hidden?' +':' −');
}
$('filters').onclick=()=>{$('options').hidden=!$('options').hidden;$('filters').setAttribute('aria-expanded',!$('options').hidden);filterTitle()};

function openItem(v,fresh=false,params=null){
 const prior=$('size').value;
 it=v;if(fresh){$('ink').value=$('colour').value;month=1;$('start').value='';$('weekend').value='';mode=view==='write'?overview:''}
 const preferred=params?params.get('lang'):fresh?$('languageFilter').value:$('language').value;
 const langs=v.languages||['en'];
 $('languageLabel').hidden=langs.length<2;
 $('language').replaceChildren(...langs.map(code=>new Option(languageNames[code],code)));
 $('language').value=langs.includes(preferred)?preferred:'en';
 $('position').textContent=it.no+'  /  '+(archive?'Archive':it.pick?'Selected':'Collection');
 $('copyCredit').textContent='Copy credit';
 $('sheetInfo').hidden=archive;
 if(!archive)$('sheetInfo').href='calendars/'+v.id+'/'+(location.protocol==='file:'?'index.html':'');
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
 $('size').value=(!fresh&&$('paper').value?prior:$('paper').value)||v.wall;
 if(!$('size').value)$('size').value=v.wall;
 photoDesk.open(v);relatedShelf(v);
 star($('keep'),v);sheetView.open(v);if(!params)update();
 if(!$('detail').open)$('detail').showModal();$('detail').scrollTo(0,0)
}
function update(){
 const s=$('size').value,roll=s==='panorama',set=it.kind!=='year',week=it.kind==='week';
 const start=it.flex?$('start').value:'',key=set?'-'+nn(month):roll?'-panorama':'';
 const ink=$('ink').value+start+(it.group==='forms'?$('weekend').value:'');
 const base=it.id+'/'+ink+'/'+(it.slug||it.id)+'-2027-'+ink;
 const svg=base+key+'.svg',stock=roll?s:it.wall;
 const dims=s==='native'?it.native:it.landscape?[...papers[s]].reverse():papers[s];
 sheetView.layout(dims);
 $('art').style.backgroundColor='white';
 if(week)$('weekPage').value=month;
 const pageName=week?$('weekPage').selectedOptions[0].text:months[month-1];
 if(archive)$('large').src=svg;
 else{
  ticket={attribution:it.attribution,author:it.author.name,lang:$('language').value,photos:photoDesk.plates(),slug:it.id,title:it.title,dims,size:s,set,roll,page:month,extra:start+(it.group==='forms'?$('weekend').value:''),ink:inkPanel()};
  if(!printing)message();
  renderSheet(ticket);
 }
 setLink();$('large').alt=it.title+(set?' / '+pageName:'')+' 2027';
 $('layer').hidden=!it.write||!mode;
 if(!$('layer').hidden)$('layer').src=it.id+'/notes'+start+key+'-'+mode+'.svg';
 sampleButtons('sample',mode,k=>{mode=k;update()});
 $('months').replaceChildren(...months.map((m,i)=>{
   const b=document.createElement('button');b.textContent=$('language').value==='en'?m.slice(0,3):(i+1)+($('language').value==='ko'?'월':'月');b.classList.toggle('on',month===i+1);
   b.setAttribute('aria-pressed',month===i+1);b.onclick=()=>{month=i+1;update()};return b}));
 $('pdf').href=base+'-'+s+'.pdf';$('pdf').textContent=paperName(s)+' PDF  ·  '+(week?'53 pages':set?'12 pages':'1 sheet')+' ↓';
 $('digital').hidden=!it.write;
 if(it.write){$('digital').href=base+'-'+stock+'-fillable.pdf';$('digital').textContent='Fillable PDF  ·  '+paperName(stock)+' ↓'}
 $('single').href=svg;$('single').textContent=(set?pageName+' ':'')+'SVG ↓';
 $('pack').hidden=!set;$('pack').textContent=week?'All 53 SVGs ↓':'All twelve SVGs ↓';$('pack').href=base+'-svg.zip';
 $('press').hidden=roll||archive;$('press').href=base+'-'+it.wall+'-bleed.pdf';$('press').textContent=paperName(it.wall)+' PDF  ·  3 mm bleed ↓';
 if(!archive){
  for(const node of document.querySelectorAll('#downloads a'))node.href='#download-'+node.id;
  $('digital').textContent='Fillable PDF  ·  '+paperName(s)+' ↓';
  $('single').textContent=(set?pageName+' · ':'')+paperName(s)+' SVG ↓';
  $('press').textContent=paperName(s)+' PDF  ·  3 mm bleed ↓';
 }
 $('sizes').textContent=(!set&&s!=='native'&&Math.min(...dims)<594?'Fine print. '+(it.write?'Use A1 or larger for handwriting. ':'Check at actual size. '):set&&s!=='native'&&Math.min(...dims)<297?'Small format. Check at actual size. ':'')+
 (roll?'Reflowed to four weeks across. ':'')+'Vector artwork. No fonts needed.';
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
for(const id of controls)$(id).oninput=()=>{if(view==='pick')view='all';grid()};
document.querySelectorAll('[data-view]').forEach(n=>n.onclick=()=>{view=n.dataset.view;grid()});
$('reset').onclick=()=>{for(const id of controls)$(id).value=id==='colour'?'original':'';grid()};
$('clear').onclick=()=>{view='all';$('reset').click()};
$('top').onclick=()=>window.scrollTo(0,0);
$('exportList').onclick=()=>{
 const link=document.createElement('a');
 link.href=URL.createObjectURL(new Blob([items.filter(v=>selected.has(v.id)).map(v=>v.no+'  '+v.title+(editions.has(v.id)?'  '+editions.get(v.id):'')+'  /  '+v.id).join('\n')],{type:'text/plain'}));
 link.download='wall-2027-shortlist.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),4000)
};
function restore(hash=location.hash){
 const params=new URLSearchParams(hash.slice(1));
 const target=items.find(v=>v.id===(params.get('design')||document.body.dataset.design));
 if(!target)return;
 openItem(target,true,params);
 if(target.frames&&params.has('crop'))photoDesk.apply(params.get('crop'));
 const page=Number(params.get('sheet'));
 if(it.kind!=='year'&&Number.isInteger(page)&&page>=1&&page<=(it.kind==='week'?53:12))month=page;
 const ink=params.get('ink')||'';
 if(!archive&&/^#[a-f0-9]{6}$/i.test(ink)){$('custom').value=ink;$('hex').value=ink.toUpperCase();$('ink').value='mono'}
 else if(!archive&&['iris','original','carbon'].includes(ink))$('ink').value=ink;
 if(it.flex&&params.get('week')==='sun')$('start').value='-sun';
 if(it.group==='forms'&&['dot','tint'].includes(params.get('mark')))$('weekend').value='-'+params.get('mark');
 if(Array.from($('size').options).some(o=>o.value===params.get('size')))$('size').value=params.get('size');
 update()
}
