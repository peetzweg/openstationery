import {gunzipSync,zipSync,strFromU8,strToU8} from 'fflate'
import {PrintDocument} from './vector'

const waiting=new Map(),plates=new Map()
function register(key,data){
  const task=waiting.get(key)
  if(!task)return
  try{
    const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0))
    const plate=JSON.parse(strFromU8(gunzipSync(bytes)))
    if(plates.size>=16)plates.delete(plates.keys().next().value)
    plates.set(key,plate);task.resolve(plate)
  }catch(e){task.reject(e)}
  waiting.delete(key)
}
function load(key){
  if(plates.has(key))return Promise.resolve(plates.get(key))
  if(waiting.has(key))return waiting.get(key).promise
  const script=document.createElement('script')
  script.src=key+'.js'
  const task={}
  task.promise=new Promise((resolve,reject)=>Object.assign(task,{resolve,reject}))
  waiting.set(key,task)
  script.onerror=()=>{waiting.delete(key);script.remove();task.reject(Error('Could not load this sheet'))}
  script.onload=()=>script.remove()
  document.head.appendChild(script)
  return task.promise
}
function rgb(hex){
  return hex.slice(1).match(/../g).map(v=>parseInt(v,16))
}
function light(hex){
  const [r,g,b]=rgb(hex)
  return .299*r+.587*g+.114*b
}
function contrast(hex) {
  const [r,g,b]=rgb(hex).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4)
  return 1.05/(.2126*r+.7152*g+.0722*b+.05)
}
function recolor(plate,key){
  const index=['original','carbon','iris'].indexOf(key)
  if(index>=0&&plate.editions)return plate.editions[index]
  let colors=plate.inks
  const tint=key.startsWith('#')
  if(tint&&!/^#[\da-f]{6}$/i.test(key))throw Error('Use six hex digits for ink')
  if(!colors){
    const original=plate.editions[0]
    colors=[...new Set(original.match(/#[a-f0-9]{6}(?=")/gi))].map(x=>[x])
  }
  let table
  if(!tint)table=colors.map(c=>c[index])
  else{
    // Keep paper white, normalize the darkest original to the selected ink,
    // and carry the relative values of rules, shadows and hatching with it.
    const levels=colors.map(c=>light(c[0]))
    const min=Math.min(...levels),range=Math.max(1,Math.max(...levels)-min),ink=rgb(key)
    table=levels.map(v=>'#'+ink.map(x=>Math.round(x+(255-x)*(v-min)/range).toString(16).padStart(2,'0')).join(''))
  }
  return plate.svg?plate.svg.replace(/@(\d+)(?=")/g,(_,i)=>table[i]):
    plate.editions[0].replace(/#[a-f0-9]{6}(?=")/gi,h=>table[colors.findIndex(c=>c[0]===h)])
}
const units=n=>Number(n.toFixed(7))
function paper(svg,dims) {
  const [w,h]=dims
  const [,a,b]=svg.match(/<clipPath id="sheet"><rect width="([.\d]+)" height="([.\d]+)"/)
  const scale=Math.min(w/a,h/b),width=units(w/scale),height=units(h/scale)
  const x=units((a-width)/2),y=units((b-height)/2)
  const view=[x,y,width,height].join(' ')
  return svg.replace(/width="[^"]+" height="[^"]+" viewBox="[^"]+"/,'width="'+w+'mm" height="'+h+'mm" viewBox="'+view+'"')
    .replace(/<\/defs><rect [^>]+? fill=/,'</defs><rect x="'+x+'" y="'+y+'" width="'+width+'" height="'+height+'" fill=')
}
function languageTag(job){
  return job.lang && job.lang!=='en'?'-'+job.lang:''
}
function id(job,page){
  return job.slug+'/art'+languageTag(job)+job.extra+(job.roll?'-panorama':job.set?'-'+String(page).padStart(2,'0'):'')
}
function finished(plate,job){
  // Keep the date coordinates in <metadata> intact for existing readers.
  const credit=job.attribution?.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
  const original=recolor(plate,job.ink)
  const svg=credit?original.replace('</title>',()=>'</title><desc>Template design: '+credit+'</desc>'):original
  if(!job.photos?.some(Boolean))return svg
  job.paperColor=svg.match(/<\/defs><rect [^>]+? fill="(#[0-9a-f]{6})"/i)?.[1]
  job.photoColor=svg.match(/<g data-window="0" fill="(#[0-9a-f]{6})"/i)?.[1]
  return svg.replace(/<g data-window="(\d+)" fill="(#[0-9a-f]{6})">[\s\S]*?<\/g>/gi,(original,id,color)=>{
    const rows=job.photos[id]
    return rows ? rows.map(d=>'<path d="'+d+'" fill="'+color+'"/>').join('') : original
  })
}
const fmt=n=>Number(n.toFixed(4))
function mixHex(a,b,t){
  const p=rgb(a),q=rgb(b)
  return '#'+p.map((v,i)=>Math.round(v+(q[i]-v)*t).toString(16).padStart(2,'0')).join('')
}
function paperColors(spec,key){
  if(key==='carbon')return ['#ffffff','#868686','#4e4e4e']
  if(key==='iris')return ['#fcf8ff','#9682b8',spec.marginLine?'#a44c8e':'#5d3e94']
  if(key.startsWith('#')){
    if(!/^#[\da-f]{6}$/i.test(key))throw Error('Use six hex digits for ink')
    return ['#ffffff',mixHex('#ffffff',key,.52),mixHex('#ffffff',key,.76)]
  }
  return spec.colors
}
function paperSVG(job){
  const spec=job.sheetSpec
  const [W,H]=job.dims
  const [bg,rule,accent]=paperColors(spec,job.ink)
  const step=spec.step
  const elements=[]
  if(spec.pattern==='dots'||spec.pattern==='grid'){
    const m=Math.min(12,Math.max(7,Math.min(W,H)*.055))
    const nx=Math.max(1,Math.floor((W-2*m)/step))
    const ny=Math.max(1,Math.floor((H-2*m)/step))
    const x0=(W-nx*step)/2,y0=(H-ny*step)/2
    if(spec.pattern==='dots'){
      const r=.33,fast=(nx+1)*(ny+1)>8000,parts=[]
      for(let j=0;j<=ny;j++){
        const cy=y0+j*step
        for(let i=0;i<=nx;i++){
          const cx=x0+i*step
          if(fast)parts.push('M'+fmt(cx-r)+' '+fmt(cy-r)+'H'+fmt(cx+r)+'V'+fmt(cy+r)+'H'+fmt(cx-r)+'Z')
          else parts.push('M'+fmt(cx)+','+fmt(cy-r)+'Q'+fmt(cx+r)+','+fmt(cy-r)+' '+fmt(cx+r)+','+fmt(cy)+'Q'+fmt(cx+r)+','+fmt(cy+r)+' '+fmt(cx)+','+fmt(cy+r)+'Q'+fmt(cx-r)+','+fmt(cy+r)+' '+fmt(cx-r)+','+fmt(cy)+'Q'+fmt(cx-r)+','+fmt(cy-r)+' '+fmt(cx)+','+fmt(cy-r)+'Z')
        }
      }
      elements.push('<path d="'+parts.join('')+'" fill="'+rule+'"/>')
    }else{
      const gw=nx*step,gh=ny*step,parts=[]
      for(let i=1;i<nx;i++)parts.push('M'+fmt(x0+i*step)+' '+fmt(y0)+'V'+fmt(y0+gh))
      for(let j=1;j<ny;j++)parts.push('M'+fmt(x0)+' '+fmt(y0+j*step)+'H'+fmt(x0+gw))
      if(parts.length)elements.push('<path d="'+parts.join('')+'" fill="none" stroke="'+rule+'" stroke-width="0.22"/>')
      elements.push('<rect x="'+fmt(x0)+'" y="'+fmt(y0)+'" width="'+fmt(gw)+'" height="'+fmt(gh)+'" fill="none" stroke="'+accent+'" stroke-width="0.34"/>')
    }
  }else{
    const mx=Math.min(16,Math.max(10,W*.075))
    const top=spec.unit==='in'?Math.min(25.4,Math.max(16,H*.09)):Math.min(24,Math.max(14,H*.08))
    const bot=Math.min(16,Math.max(10,H*.055))
    const rows=Math.max(2,Math.floor((H-top-bot)/step))
    const x1=mx,x2=W-mx,parts=[]
    for(let i=1;i<=rows;i++)parts.push('M'+fmt(x1)+' '+fmt(top+i*step)+'H'+fmt(x2))
    elements.push('<path d="'+parts.join('')+'" fill="none" stroke="'+rule+'" stroke-width="0.24"/>')
    const headCol=spec.marginLine?rule:accent,headW=spec.marginLine?'0.28':'0.36'
    elements.push('<path d="M'+fmt(x1)+' '+fmt(top)+'H'+fmt(x2)+'" fill="none" stroke="'+headCol+'" stroke-width="'+headW+'"/>')
    if(spec.marginLine){
      const xm=Math.min(31.75,W*.147)
      elements.push('<path d="M'+fmt(xm)+' 0V'+fmt(H)+'" fill="none" stroke="'+accent+'" stroke-width="0.32"/>')
    }
  }
  const esc=s=>String(s||'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
  const desc=job.attribution?'<desc>Template design: '+esc(job.attribution)+'</desc>':''
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+fmt(W)+'mm" height="'+fmt(H)+'mm" viewBox="0 0 '+fmt(W)+' '+fmt(H)+'" role="img"><title>'+esc(job.title)+'</title>'+desc+'<defs><clipPath id="sheet"><rect width="'+fmt(W)+'" height="'+fmt(H)+'"/></clipPath></defs><rect x="0" y="0" width="'+fmt(W)+'" height="'+fmt(H)+'" fill="'+bg+'"/><g clip-path="url(#sheet)">'+elements.join('')+'</g></svg>'
}
async function preview(job){
  if(job.sheetSpec)return paperSVG(job)
  const plate=await load(id(job,job.page))
  return paper(finished(plate,job),job.dims)
}
async function download(job,kind,progress=()=>{}){
  if(job.sheetSpec){
    const name=job.slug+'-'+job.ink.replace('#','')+'-'+job.size
    const svg=paperSVG(job)
    if(kind==='single')return [name+'.svg',new Blob([strToU8(svg)],{type:'image/svg+xml'})]
    const doc=new PrintDocument()
    doc.sheet(svg,job.dims,kind==='press'?3:0,null,null)
    return [name+(kind==='press'?'-bleed':'')+'.pdf',doc.save(job)]
  }
  const pack=kind==='pack',svg=kind==='single'
  const count=job.set&&!svg?(job.pages||12):1
  const pages={},doc=new PrintDocument()
  const name=job.slug+'-2027-'+job.ink.replace('#','')+languageTag(job)+job.extra+'-'+job.size
  for(let i=1;i<=count;i++){
    const n=svg?job.page:i
    progress(i,count)
    await new Promise(resolve=>setTimeout(resolve,0))
    const plate=await load(id(job,n))
    if(svg||pack){
      const text=finished(plate,job)
      const file=name+(job.set?'-'+String(n).padStart(2,'0'):'')+'.svg'
      const data=strToU8(paper(text,job.dims))
      if(svg)return [file,new Blob([data],{type:'image/svg+xml'})]
      pages[file]=data
    }else doc.sheet(recolor(plate,job.ink),job.dims,kind==='press'?3:0,kind==='digital'?plate.fields:null,job.photos)
  }
  if(pack)return [name+'-svg.zip',new Blob([zipSync(pages,{level:5})],{type:'application/zip'})]
  return [name+(kind==='press'?'-bleed':kind==='digital'?'-fillable':'')+'.pdf',doc.save(job)]
}
window.Stationery={register,preview,download,contrast}
