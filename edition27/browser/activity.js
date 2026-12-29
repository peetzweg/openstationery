/* The press, stars and gallery work independently of the optional public feed. */
window.printRoom=(()=>{
  const endpoint=['https://openstationery.com','https://www.openstationery.com'].includes(location.origin)?'https://api.openstationery.com':'https://stationery-activity.phil-czek.workers.dev'
  const supported=['https://openstationery.com','https://www.openstationery.com','https://openstationery.pages.dev','https://peetzweg-stationery.pages.dev','https://peetzweg.github.io'].includes(location.origin)
  const preference='stationery-share'
  const allowed=()=>supported&&navigator.doNotTrack!=='1'&&!navigator.globalPrivacyControl
  const room=$('room')
  const latest=$('lastPrint')
  $('shareChoice').hidden=!allowed()
  $('activity').hidden=!supported
  function sync(){
    try{$('share').checked=allowed()&&localStorage.getItem(preference)==='on'}catch{$('share').checked=false}
  }
  sync()
  $('share').onchange=()=>{
    try{localStorage.setItem(preference,$('share').checked?'on':'off')}catch{}
  }
  window.addEventListener('storage',e=>{if(e.key===preference||!e.key)sync()})
  const seenKey='stationery-seen'
  let seen=new Set()
  try{seen=new Set(JSON.parse(sessionStorage.getItem(seenKey)||'[]'))}catch{}
  function track(design,kind){
    if(!allowed()||!design||(kind!=='click'&&kind!=='save'&&kind!=='download'))return
    const key=kind+':'+design
    if(seen.has(key))return
    seen.add(key)
    try{sessionStorage.setItem(seenKey,JSON.stringify([...seen]))}catch{}
    fetch(endpoint+'/events',{method:'POST',headers:{'Content-Type':'application/json'},
      referrerPolicy:'no-referrer',credentials:'omit',keepalive:true,body:JSON.stringify({design,kind})}).catch(()=>{})
    try{
      const cached=JSON.parse(localStorage.getItem(scoresKey)||'{}')
      cached[design]=(Number(cached[design])||0)+(kind==='download'?6:kind==='save'?3:1)
      localStorage.setItem(scoresKey,JSON.stringify(cached))
      if(kind==='download'){
        const total=(Number(localStorage.getItem(totalDownloadsKey))||0)+1
        localStorage.setItem(totalDownloadsKey,String(total))
        showTotalDownloads(total)
      }
    }catch{}
  }
  function loadScores(){
    if(!supported)return
    fetch(endpoint+'/scores',{referrerPolicy:'no-referrer',credentials:'omit'}).then(res=>res.ok?res.json():null).then(data=>{
      if(!data||!data.scores||typeof data.scores!=='object')return
      try{localStorage.setItem(scoresKey,JSON.stringify(data.scores))}catch{}
      applyScores(data.scores,true)
      if(typeof data.totalDownloads==='number'){
        try{localStorage.setItem(totalDownloadsKey,String(data.totalDownloads))}catch{}
        showTotalDownloads(data.totalDownloads)
      }
    }).catch(()=>{})
  }
  function record(data){
    if(allowed()&&$('share').checked){
      fetch(endpoint+'/downloads',{method:'POST',headers:{'Content-Type':'application/json'},
        referrerPolicy:'no-referrer',credentials:'omit',keepalive:true,body:JSON.stringify(data)}).catch(()=>{})
    }
  }

  let state,showEditions=false,socket,retry,attempts=0,timer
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
    const [title,kind,flex]=printNames[row.design]
    const link=node('a','','event'),art=new Image(),info=node('div','')
    const legacy=row.design.startsWith('archive/')
    const params=new URLSearchParams({design:row.design})
    const meta=row.format?[paperName(row.size),formats[row.format]]:[]
    art.src=row.design+'/original/cover.webp'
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
    info.append(node('span',label+(legacy?' · Archive':''),'help'))
    link.href=(legacy?'archive.html':'index.html')+'#'+params
    if(legacy===archive)link.onclick=e=>{
      if(!plainClick(e))return
      e.preventDefault();room.close()
      restore('#'+params)
    }
    if(row.n)link.append(node('span',nn(i+1),'code'))
    link.append(art,info)
    if(row.ts){
      const time=node('time',age(row.ts),'mono')
      time.dateTime=new Date(row.ts).toISOString()
      time.title=new Date(row.ts).toLocaleString()
      time.dataset.ts=row.ts
      link.append(time)
    }else link.append(node('strong',row.n.toLocaleString(),'mono'))
    return link
  }
  function list(id,rows,empty){
    const box=$(id)
    const active=[...box.children].indexOf(document.activeElement)
    const children=rows.filter(v=>Object.hasOwn(printNames,v.design)).map(card)
    box.replaceChildren(...(children.length?children:[node('p',empty,'empty')]))
    if(active!==-1)box.children[active]?.focus({preventScroll:true})
  }
  function leaders(){
    $('rankDesigns').setAttribute('aria-pressed',!showEditions)
    $('rankSettings').setAttribute('aria-pressed',showEditions)
    if(state)list('ranks',showEditions?state.editions:state.ranks,showEditions?'The ten most downloaded print settings will appear here.':'Designs will be ranked after the first shared download.')
  }
  $('rankDesigns').onclick=()=>{showEditions=false;leaders()}
  $('rankSettings').onclick=()=>{showEditions=true;leaders()}
  function draw(data){
    const fresh=state&&data.recent[0]?.id> (state.recent[0]?.id||0)
    state=data
    const newest=data.recent[0]
    if(newest&&Object.hasOwn(printNames,newest.design)){
      latest.hidden=false
      latest.replaceChildren(node('span',printNames[newest.design][0]+' · '+paperName(newest.size)+' · '+(inks[newest.ink]||newest.ink.toUpperCase()),fresh?'incoming':''))
    }
    const shared=data.ranks.reduce((a,b)=>a+b.n,0)
    const n=Math.max(shared,Number(data.totalDownloads)||0)
    if(n>0){
      try{localStorage.setItem(totalDownloadsKey,String(n))}catch{}
      showTotalDownloads(n)
    }
    if(!room.open)return
    $('downloadTotal').textContent=n.toLocaleString()+(n===1?' download':' downloads')
    list('feed',data.recent,'No shared downloads yet. The first one will appear here automatically.')
    if(fresh)$('feed').firstElementChild.classList.add('incoming')
    leaders()
  }
  function status(s,live=false){
    $('signal').textContent=s
    $('signal').classList.toggle('connected',live)
  }
  // Most visitors only browse. Start a socket on demand, then keep the desktop ticker live.
  let joined=false
  const visible=()=>supported&&joined&&!document.hidden&&(room.open||wide.matches)
  const wide=matchMedia('(min-width:1100px)')
  function disconnect(){
    clearTimeout(retry)
    const previous=socket
    socket=null
    if(previous)previous.close()
  }
  function connect(){
    disconnect()
    if(!visible())return
    status('Connecting…')
    const ws=socket=new WebSocket(endpoint.replace(/^http/,'ws')+'/live')
    ws.onmessage=e=>{
      if(socket!==ws)return
      attempts=0
      status('Live',true)
      draw(JSON.parse(e.data))
    }
    ws.onclose=()=>{
      if(socket!==ws||!visible())return
      status('Reconnecting…')
      if(++attempts>4){status('Feed unavailable · reopen to retry');socket=null;return}
      retry=setTimeout(connect,Math.min(60000,3000*2**attempts)+Math.random()*1800)
      fetch(endpoint+'/snapshot',{referrerPolicy:'no-referrer'}).then(res=>res.json()).then(data=>{
        if(socket===ws&&data.ranks){draw(data);status('Last snapshot')}
      }).catch(()=>{if(socket===ws)status('Offline · retrying')})
    }
  }
  $('activity').onclick=()=>{
    joined=true
    room.showModal()
    room.scrollTop=0
    if(state)draw(state)
    if(!socket){attempts=0;connect()}
    try{history.replaceState(null,'',location.pathname+'#live')}catch{}
    timer=setInterval(()=>room.querySelectorAll('time').forEach(t=>t.textContent=age(+t.dataset.ts)),15000)
  }
  $('exitRoom').onclick=()=>room.close()
  room.onclose=()=>{
    if(!wide.matches)disconnect()
    clearInterval(timer)
    if(location.hash==='#live')try{history.replaceState(null,'',location.pathname)}catch{}
  }
  function reconcile(){
    if(!visible())disconnect()
    else if(!socket)connect()
  }
  wide.addEventListener('change',reconcile)
  document.addEventListener('visibilitychange',reconcile)
  window.addEventListener('pagehide',disconnect)
  window.addEventListener('pageshow',reconcile)
  reconcile()
  loadScores()
  return {record,track}
})()
