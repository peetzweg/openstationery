/* Standalone Print room page (/live/). Streams the last 100 prints & saves plus all-time rankings. */
(()=>{
  const $=id=>document.getElementById(id)
  const endpoint=['https://openstationery.com','https://www.openstationery.com'].includes(location.origin)?'https://api.openstationery.com':'https://stationery-activity.phil-czek.workers.dev'
  const supported=['https://openstationery.com','https://www.openstationery.com','https://openstationery.pages.dev','https://peetzweg-stationery.pages.dev','https://peetzweg.github.io'].includes(location.origin)
  const allowed=()=>supported&&navigator.doNotTrack!=='1'&&!navigator.globalPrivacyControl
  const privacy='Your browser’s privacy preference is on. Your downloads and saves won’t be counted.'
  $('trackingInfo').textContent=supported
    ?(allowed()?'Only template names appear by default. Share settings at download time to include paper, ink and time.':privacy)
    :'Live activity is available on openstationery.com. Offline downloads still work.'

  const paperNames={a5:'A5',a4:'A4',a3:'A3',a2:'A2',a1:'A1',a0:'A0',letter:'Letter',legal:'Legal',tabloid:'Tabloid',archc:'ARCH C',archd:'ARCH D',panorama:'Panorama',native:'Original'}
  const months=['January','February','March','April','May','June','July','August','September','October','November','December']
  const formats={pdf:'PDF',digital:'Fillable PDF',pack:'SVG set',single:'SVG',press:'Bleed PDF'}
  const inks={original:'Original',iris:'Iris',carbon:'Carbon'}
  const nn=n=>String(n).padStart(2,'0')
  const node=(name,text,cls='')=>{
    const el=document.createElement(name)
    el.className=cls;el.textContent=text
    return el
  }
  function age(ts){
    const sec=Math.max(0,Math.floor((Date.now()-ts)/1000))
    return sec<60?'Now':sec<3600?Math.floor(sec/60)+'m':sec<86400?Math.floor(sec/3600)+'h':Math.floor(sec/86400)+'d'
  }

  let state,rankMode='designs',feedMode='all',confirmedTotal=0
  function card(row,i){
    const design=window.reissues[row.design]||row.design
    const [title,kind,flex]=printNames[design]
    const link=node('a','','event'),art=new Image(),info=node('div','')
    const legacy=row.design.startsWith('archive/')
    const params=new URLSearchParams({design})
    const meta=row.format?[paperNames[row.size]||row.size.toUpperCase(),formats[row.format]]:[]
    art.src=design+'/original/cover.webp'
    art.alt=''
    art.loading='lazy'
    info.append(node('b',title))
    if(row.format){
      params.set('size',row.size)
      if(!legacy){
        params.set('ink',row.ink)
        const dot=node('i','','chip')
        dot.style.background=({original:'conic-gradient(#1544d2,#ffcc25,#fb3012,#1544d2)',iris:'#7541bd',carbon:'#191919'})[row.ink]||row.ink
        const ink=node('span',inks[row.ink]||row.ink.toUpperCase(),'job-ink')
        ink.prepend(dot);info.append(ink)
      }
      if(row.sheet){params.set('sheet',row.sheet);meta.push(kind==='week'?'Week '+row.sheet:months[row.sheet-1])}
      if(flex){params.set('week',row.week);meta.push(row.week==='sun'?'Sun first':'Mon first')}
      if(row.mark){params.set('mark',row.mark);meta.push(row.mark+' weekends')}
    }
    const label=row.format?meta.join(' · '):({year:'Annual',week:'Weekly',month:'Monthly',sheet:'Paper'})[kind]
    info.append(node('span',label,'help'))
    link.href='index.html#'+params
    link.dataset.key=row.id!=null?'event-'+row.id:JSON.stringify({...row,n:undefined})
    if(row.n){
      link.append(node('span',nn(i+1),'code'))
      const pool=rankMode==='editions'?state.editions:rankMode==='saved'?state.savedRanks:state.ranks
      const max=pool[0]?.n||1
      link.style.setProperty('--share',100*row.n/max+'%')
    }
    link.append(art,info)
    if(row.ts){
      const time=node('time',age(row.ts),'mono')
      time.dateTime=new Date(row.ts).toISOString()
      time.title=new Date(row.ts).toLocaleString()
      time.dataset.ts=row.ts
      link.append(time)
    }else if(row.n)link.append(node('strong',row.n.toLocaleString(),'mono'))
    else link.append(node('span','↗','mono'))
    return link
  }
  function list(id,rows,empty){
    const box=$(id)
    const active=box.contains(document.activeElement)?document.activeElement.dataset.key:null
    const top=box.scrollTop,old=box.firstElementChild?.dataset.key
    const children=rows.filter(v=>Object.hasOwn(printNames,v.design)).map(card)
    box.replaceChildren(...(children.length?children:[node('p',empty,'empty')]))
    if(active)children.find(el=>el.dataset.key===active)?.focus({preventScroll:true})
    const anchor=children.find(el=>el.dataset.key===old)
    if(top>0&&anchor)box.scrollTop=top+anchor.offsetTop-children[0].offsetTop
  }
  function historyRows(fresh=false){
    $('allPrints').setAttribute('aria-pressed',feedMode==='all')
    $('sharedPrints').setAttribute('aria-pressed',feedMode==='shared')
    $('liveSaves').setAttribute('aria-pressed',feedMode==='saved')
    if(!state)return
    const rows=feedMode==='shared'?state.recent:feedMode==='saved'?state.savedHistory:state.history
    const empty=feedMode==='shared'?'No one has shared print settings yet.':feedMode==='saved'?'New saves will appear here.':'New downloads will appear here.'
    list('feed',rows,empty)
    if(fresh)$('feed').firstElementChild?.classList.add('incoming')
  }
  $('allPrints').onclick=()=>{feedMode='all';$('feed').scrollTop=0;historyRows()}
  $('sharedPrints').onclick=()=>{feedMode='shared';$('feed').scrollTop=0;historyRows()}
  $('liveSaves').onclick=()=>{feedMode='saved';$('feed').scrollTop=0;historyRows()}
  function leaders(){
    $('rankDesigns').setAttribute('aria-pressed',rankMode==='designs')
    $('rankSaved').setAttribute('aria-pressed',rankMode==='saved')
    $('rankSettings').setAttribute('aria-pressed',rankMode==='editions')
    if(!state)return
    const rows=rankMode==='editions'?state.editions:rankMode==='saved'?state.savedRanks:state.ranks
    const empty=rankMode==='editions'?'The ten most downloaded print settings will appear here.':rankMode==='saved'?'Designs will be ranked after the first save.':'Designs will be ranked after the first download.'
    list('ranks',rows,empty)
  }
  $('rankDesigns').onclick=()=>{rankMode='designs';$('ranks').scrollTop=0;leaders()}
  $('rankSaved').onclick=()=>{rankMode='saved';$('ranks').scrollTop=0;leaders()}
  $('rankSettings').onclick=()=>{rankMode='editions';$('ranks').scrollTop=0;leaders()}

  function draw(data){
    const total=data.totalDownloads??data.ranks?.reduce((sum,row)=>sum+row.n,0)
    if(Number.isFinite(total)){
      const increased=total>confirmedTotal&&confirmedTotal>0
      confirmedTotal=Math.max(confirmedTotal,total)
      $('downloadTotal').textContent=confirmedTotal.toLocaleString()+(confirmedTotal===1?' download':' downloads')
      if(increased&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
        $('downloadTotal').animate?.([{opacity:.4,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:380})
      }
    }
    if(!data.ranks)return
    const previous=state
    state={...data,history:data.history??data.recent??[],savedHistory:data.savedHistory??[],savedRanks:data.savedRanks??[]}
    const key=feedMode==='shared'?'recent':feedMode==='saved'?'savedHistory':'history'
    const fresh=previous&&state[key][0]?.id>(previous[key][0]?.id||0)
    const n=data.ranks.length
    const s=data.totalSaves??state.savedRanks.reduce((sum,row)=>sum+row.n,0)
    $('designTotal').textContent='across '+n.toLocaleString()+(n===1?' design':' designs')+(s?' · '+s.toLocaleString()+(s===1?' save':' saves'):'')
    historyRows(fresh)
    leaders()
  }
  function status(s,live=false){
    $('signal').textContent=s
    $('signal').classList.toggle('connected',live)
  }

  let socket,retry,timeout,attempts=0,epoch=0
  function disconnect(){
    epoch++
    clearTimeout(retry)
    clearTimeout(timeout)
    const previous=socket
    socket=null
    if(previous)previous.close()
  }
  async function snapshot(token){
    try{
      const res=await fetch(endpoint+'/snapshot',{credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(8000)})
      if(!res.ok)throw Error()
      const data=await res.json()
      if(token!==epoch)return
      draw(data)
      status('Last snapshot · retrying')
    }catch{
      if(token!==epoch)return
      status('Offline · retrying')
      if(!state)for(const id of ['feed','ranks'])$(id).replaceChildren(node('p','Activity unavailable. Downloads still work.','empty'))
    }
  }
  function connect(){
    disconnect()
    if(!supported||document.hidden){
      if(!supported){
        status('Offline copy')
        for(const id of ['feed','ranks'])$(id).replaceChildren(node('p','Live activity runs on openstationery.com.','empty'))
      }
      return
    }
    const token=epoch
    const fallback=()=>{
      if(epoch!==token)return
      disconnect()
      status('Reconnecting…')
      snapshot(epoch)
      retry=setTimeout(connect,Math.min(30000,2000*2**attempts++)+Math.random()*800)
    }
    status(attempts?'Reconnecting…':'Connecting…')
    let ws
    try{ws=socket=new WebSocket(endpoint.replace(/^http/,'ws')+'/live')}
    catch{return fallback()}
    timeout=setTimeout(fallback,8000)
    ws.onmessage=e=>{
      if(token!==epoch)return
      clearTimeout(timeout)
      attempts=0
      status('Live',true)
      draw(JSON.parse(e.data))
    }
    ws.onclose=fallback
  }
  function refresh(){attempts=0;connect()}
  $('refreshRoom').onclick=refresh
  setInterval(()=>document.querySelectorAll('#room time').forEach(t=>t.textContent=age(+t.dataset.ts)),15000)
  document.addEventListener('visibilitychange',refresh)
  window.addEventListener('pagehide',disconnect)
  window.addEventListener('pageshow',e=>{if(e.persisted)refresh()})
  window.addEventListener('online',refresh)
  connect()
})()
