/* The press, stars and gallery work independently of the optional public feed. */
window.printRoom=(()=>{
  const endpoint=['https://openstationery.com','https://www.openstationery.com'].includes(location.origin)?'https://api.openstationery.com':'https://stationery-activity.phil-czek.workers.dev'
  const supported=['https://openstationery.com','https://www.openstationery.com','https://openstationery.pages.dev','https://peetzweg-stationery.pages.dev','https://peetzweg.github.io'].includes(location.origin)
  const preference='stationery-share'
  const allowed=()=>supported&&navigator.doNotTrack!=='1'&&!navigator.globalPrivacyControl
  const room=$('room')
  const latest=$('lastPrint')
  $('shareChoice').hidden=!allowed()
  $('liveStrip').hidden=$('activity').hidden=!supported
  const privacy='Your browser’s privacy preference is on. Your downloads won’t be counted.'
  $('trackingInfo').textContent=allowed()?'Only template names appear by default. Share settings at download time to include paper, ink and time.':privacy
  if(supported){
    $('counterNotice').hidden=false
    $('counterNotice').textContent=allowed()?'Downloads appear by template name in the Print room.':privacy
  }
  function sync(){
    try{$('share').checked=allowed()&&localStorage.getItem(preference)==='on'}catch{$('share').checked=false}
  }
  sync()
  $('share').onchange=()=>{
    try{localStorage.setItem(preference,$('share').checked?'on':'off')}catch{}
  }
  window.addEventListener('storage',e=>{if(e.key===preference||!e.key)sync()})
  const seenKey='stationery-confirmed'
  let seen=new Set()
  try{seen=new Set(JSON.parse(sessionStorage.getItem(seenKey)||'[]'))}catch{}
  const pending=new Set()
  // Keep confirmed writes if an earlier read or another response arrives late.
  const confirmed={}
  let confirmedTotal=0
  function updateTotal(total){
    if(!Number.isFinite(total))return
    if(total<confirmedTotal)return
    const increased=total>confirmedTotal&&confirmedTotal>0
    confirmedTotal=total
    try{localStorage.setItem(totalDownloadsKey,String(confirmedTotal))}catch{}
    showTotalDownloads(total)
    $('downloadTotal').textContent=$('totalDownloads').textContent
    if(increased&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
      for(const id of ['downloadTotal','totalDownloads']){
        $(id).animate?.([{opacity:.4,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:380})
      }
    }
  }
  function updateScores(scores,initial){
    for(const [id,value] of Object.entries(confirmed))scores[id]=Math.max(scores[id]||0,value)
    try{localStorage.setItem(scoresKey,JSON.stringify(scores))}catch{}
    applyScores(scores,initial)
  }
  async function track(design,kind,settings){
    if(!allowed()||!design||!['click','save','download'].includes(kind))return
    const key=kind+':'+design,once=kind!=='download'
    if(once&&(seen.has(key)||pending.has(key)))return
    if(once)pending.add(key)
    try{
      const res=await fetch(endpoint+'/events',{method:'POST',headers:{'Content-Type':'application/json'},
        referrerPolicy:'no-referrer',credentials:'omit',keepalive:true,signal:AbortSignal.timeout(10000),body:JSON.stringify({design,kind,settings})})
      if(!res.ok)return
      if(once){
        seen.add(key)
        try{sessionStorage.setItem(seenKey,JSON.stringify([...seen]))}catch{}
      }
      if(res.status===204)return loadScores()
      const data=await res.json()
      updateTotal(data.totalDownloads)
      if(!Number.isFinite(data.score))return
      confirmed[design]=Math.max(confirmed[design]||0,data.score)
      let scores={}
      try{scores=JSON.parse(localStorage.getItem(scoresKey))||{}}catch{}
      updateScores(scores,false)
      return data
    }catch{}finally{pending.delete(key)}
  }
  async function loadScores(){
    if(!supported)return
    try{
      const res=await fetch(endpoint+'/scores',{cache:'no-store',referrerPolicy:'no-referrer',credentials:'omit'})
      if(!res.ok)return
      const data=await res.json()
      if(!data.scores||typeof data.scores!=='object')return
      updateScores(data.scores,true)
      updateTotal(data.totalDownloads)
    }catch{}
  }
  let lastDownload=0
  async function download(design,job){
    if(!supported)return
    const receipt=$('receipt'),serial=++lastDownload
    receipt.hidden=false
    if(!allowed()){
      receipt.textContent='Counting off · Explore the Print room ↗'
      return
    }
    receipt.textContent='Updating Print room…'
    const share=!design.frames&&$('share').checked
    const data=await track(design.id,'download',share?job:undefined)
    if(serial!==lastDownload||it?.id!==design.id)return
    receipt.textContent=data
      ? (share?'Settings shared':'Download counted')+' · '+confirmedTotal.toLocaleString()+' total ↗'
      : 'Count unconfirmed · Check Print room ↗'
  }

  let state,rankMode='designs',feedMode='all'
  const formats={pdf:'PDF',digital:'Fillable PDF',pack:'SVG set',single:'SVG',press:'Bleed PDF'}
  const inks={original:'Original',iris:'Iris',carbon:'Carbon'}
  const node=(name,text,cls='')=>{
    const el=document.createElement(name)
    el.className=cls;el.textContent=text
    return el
  }
  function age(ts){
    const sec=Math.max(0,Math.floor((Date.now()-ts)/1000))
    return sec<60?'Now':sec<3600?Math.floor(sec/60)+'m':sec<86400?Math.floor(sec/3600)+'h':Math.floor(sec/86400)+'d'
  }
  function card(row,i){
    const design=window.reissues[row.design]||row.design
    const [title,kind,flex]=printNames[design]
    const link=node('a','','event'),art=new Image(),info=node('div','')
    const legacy=row.design.startsWith('archive/')
    const params=new URLSearchParams({design})
    const meta=row.format?[paperName(row.size),formats[row.format]]:[]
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
    link.href='index.html'+'#'+params
    link.onclick=e=>{
      if(!plainClick(e))return
      e.preventDefault();room.close()
      restore('#'+params)
    }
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
  let latestId=0
  function draw(data){
    const total=data.totalDownloads??data.ranks?.reduce((sum,row)=>sum+row.n,0)
    if(total!==undefined&&total<confirmedTotal)return
    updateTotal(total)
    const newest=data.latest||data.history?.[0]||data.recent?.[0]
    if(newest&&newest.id>latestId&&Object.hasOwn(printNames,newest.design)){
      const design=window.reissues[newest.design]||newest.design
      const art=new Image()
      art.alt=''
      art.src=design+'/original/cover.webp'
      latest.hidden=false
      latest.replaceChildren(art,node('span',printNames[design][0],latestId?'incoming':''))
      latestId=newest.id
    }
    if(!data.ranks||!room.open)return
    const previous=state
    state={...data,history:data.history??data.recent,savedHistory:data.savedHistory??[],savedRanks:data.savedRanks??[]}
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
    $('liveStrip').classList.toggle('connected',live)
    $('activity').classList.toggle('connected',live)
  }
  // The gallery only receives a total and one design ID. Load the history
  // and rankings while the reader is actually looking at the Print room.
  let socket,retry,timeout,timer,attempts=0,epoch=0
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
    if(!supported||document.hidden)return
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
    try{ws=socket=new WebSocket(endpoint.replace(/^http/,'ws')+(room.open?'/live':'/ticker'))}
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
  function openRoom(){
    if(room.open||!supported)return
    room.showModal()
    room.scrollTop=0
    if(state)draw(state)
    refresh()
    if(!$('detail').open)try{history.replaceState(history.state,'',location.pathname+'#live')}catch{}
    timer=setInterval(()=>room.querySelectorAll('time').forEach(t=>t.textContent=age(+t.dataset.ts)),15000)
  }
  $('liveStrip').onclick=$('receipt').onclick=$('activity').onclick=openRoom
  $('refreshRoom').onclick=refresh
  $('exitRoom').onclick=()=>room.close()
  room.onclose=()=>{
    clearInterval(timer)
    if(location.hash==='#live')try{history.replaceState(history.state,'',location.pathname)}catch{}
    refresh()
  }
  document.addEventListener('visibilitychange',refresh)
  window.addEventListener('pagehide',disconnect)
  window.addEventListener('pageshow',e=>{if(e.persisted){refresh();loadScores()}})
  window.addEventListener('online',refresh)
  window.addEventListener('hashchange',()=>{if(location.hash==='#live')openRoom()})
  if(location.hash!=='#live')connect()
  loadScores()
  return {download,track}
})()
