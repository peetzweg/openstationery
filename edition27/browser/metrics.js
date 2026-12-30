// Only the isolated frame loads Plausible. Never give it the editor's DOM or full URL.
;(()=>{
  // Local copies have no web server to resolve a directory's index.
  if(location.protocol==='file:'){
    for(const a of document.querySelectorAll('a[href]')){
      const url=new URL(a.href)
      if(url.protocol==='file:'&&url.pathname.endsWith('/')){
        url.pathname+='index.html'
        a.href=url.href
      }
    }
    return
  }
  if(!['openstationery.com','www.openstationery.com'].includes(location.hostname) ||
     location.protocol!=='https:' || navigator.globalPrivacyControl || navigator.doNotTrack==='1')return
  try{if(localStorage.plausible_ignore==='true')return}catch{return}
  const frame=document.createElement('iframe')
  frame.hidden=true
  frame.title='Site statistics'
  frame.setAttribute('sandbox','allow-scripts')
  frame.referrerPolicy='no-referrer'
  frame.src='metrics.html'
  let ready=false,last=''
  function send(message){
    if(ready)frame.contentWindow.postMessage(message,'*')
  }
  function page(){
    const path=location.pathname.replace(/index\.html$/,'')
    if(!/^\/(?:(?:about|protocol|privacy|live|calendars(?:\/[a-z0-9-]+)?)\/|archive(?:\.html)?)?$/.test(path)||last===path)return
    if(ready)last=path
    send({path})
  }
  window.addEventListener('message',e=>{
    if(e.source!==frame.contentWindow||e.data!=='ready')return
    ready=true
    page()
  })
  document.body.append(frame)
  window.addEventListener('stationery:navigate',page)
  function track(event){
    const link=event.target.closest('a[href]')
    if(!link||!['https:','http:'].includes(link.protocol)||link.closest('#downloads,#shortlist'))return
    // Exclude URL parameters, hashes, local blobs and filenames generated in the editor.
    const url=link.origin+link.pathname
    if(link.origin!==location.origin)send({event:'Outbound Link: Click',url})
    else if(/\.(pdf|mp4|zip|svg|txt)$/i.test(link.pathname))send({event:'File Download',url})
  }
  document.addEventListener('click',track)
  document.addEventListener('auxclick',e=>{if(e.button===1)track(e)})
})()
