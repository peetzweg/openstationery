/* Progressive enhancement: live GitHub star count for the top-bar GitHub link.
   Fails silently offline or when rate-limited; keeps the build-time or cached count. */
;(()=>{
  const links=[...document.querySelectorAll('a.gh')]
  if(!links.length)return
  const key='stationery-gh-stars',ttl=10*60*1000
  const supported=['https://openstationery.com','https://www.openstationery.com','https://openstationery.pages.dev','https://peetzweg-stationery.pages.dev','https://peetzweg.github.io'].includes(location.origin)
  function show(count){
    if(!Number.isInteger(count)||count<0)return
    const text=count.toLocaleString('en-US')
    const label=`Open Stationery on GitHub, ${text} ${count===1?'star':'stars'}`
    for(const a of links){
      const slot=a.querySelector('.gh-stars')
      if(slot)slot.textContent=text
      a.setAttribute('aria-label',label)
    }
  }
  let cached=null
  try{
    const raw=JSON.parse(localStorage.getItem(key)||'null')
    if(raw&&Number.isInteger(raw.n)&&raw.n>=0&&typeof raw.t==='number')cached=raw
  }catch{}
  if(cached){
    const fresh=Date.now()-cached.t<ttl
    const empty=links.some(a=>!a.querySelector('.gh-stars')?.textContent.trim())
    if(fresh||empty)show(cached.n)
    if(fresh)return
  }
  if(!supported)return
  fetch('https://api.github.com/repos/peetzweg/openstationery',{
    headers:{Accept:'application/vnd.github+json'},
    referrerPolicy:'no-referrer',
    credentials:'omit',
    signal:AbortSignal.timeout(8000),
  })
    .then(r=>r.ok?r.json():null)
    .then(data=>{
      const count=data?.stargazers_count
      if(!Number.isInteger(count)||count<0)return
      show(count)
      try{localStorage.setItem(key,JSON.stringify({n:count,t:Date.now()}))}catch{}
    })
    .catch(()=>{})
})()
