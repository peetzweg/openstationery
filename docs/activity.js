/* The press, saved list and gallery work independently of the optional public feed. */
window.printRoom=(()=>{
  const endpoint=['https://openstationery.com','https://www.openstationery.com'].includes(location.origin)?'https://api.openstationery.com':'https://stationery-activity.phil-czek.workers.dev'
  const supported=['https://openstationery.com','https://www.openstationery.com','https://openstationery.pages.dev','https://peetzweg-stationery.pages.dev','https://peetzweg.github.io'].includes(location.origin)
  const preference='stationery-share'
  const allowed=()=>supported&&navigator.doNotTrack!=='1'&&!navigator.globalPrivacyControl
  const latest=$('lastPrint')
  $('shareChoice').hidden=!allowed()
  $('liveStrip').hidden=$('activity').hidden=!supported
  const privacy='Your browser’s privacy preference is on. Your downloads won’t be counted.'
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
    if(increased&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
      $('totalDownloads').animate?.([{opacity:.4,transform:'translateY(4px)'},{opacity:1,transform:'translateY(0)'}],{duration:380})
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

  const node=(name,text,cls='')=>{
    const el=document.createElement(name)
    el.className=cls;el.textContent=text
    return el
  }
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
  }
  function status(live=false){
    $('liveStrip').classList.toggle('connected',live)
    $('activity').classList.toggle('connected',live)
  }
  // Keep the gallery connection lightweight: only a live total and latest design ID.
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
    }catch{}
  }
  function connect(){
    disconnect()
    if(!supported||document.hidden)return
    const token=epoch
    const fallback=()=>{
      if(epoch!==token)return
      disconnect()
      status(false)
      snapshot(epoch)
      retry=setTimeout(connect,Math.min(30000,2000*2**attempts++)+Math.random()*800)
    }
    let ws
    try{ws=socket=new WebSocket(endpoint.replace(/^http/,'ws')+'/ticker')}
    catch{return fallback()}
    timeout=setTimeout(fallback,8000)
    ws.onmessage=e=>{
      if(token!==epoch)return
      clearTimeout(timeout)
      attempts=0
      status(true)
      draw(JSON.parse(e.data))
    }
    ws.onclose=fallback
  }
  function refresh(){attempts=0;connect()}
  document.addEventListener('visibilitychange',refresh)
  window.addEventListener('pagehide',disconnect)
  window.addEventListener('pageshow',e=>{if(e.persisted){refresh();loadScores()}})
  window.addEventListener('online',refresh)
  window.addEventListener('hashchange',()=>{if(location.hash==='#live'&&supported)location.href='live/'})
  if(location.hash!=='#live')connect()
  loadScores()
  return {download,track}
})()
