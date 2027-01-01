// The public page has a stable preview. Private edition settings stay in the editor.
;(()=>{
  if(location.protocol==='file:'){
    for(const a of document.querySelectorAll('a[href*="#design="]'))a.href='index.html'+a.hash
  }
  const button=document.getElementById('shareTemplate')
  const url=document.querySelector('link[rel="canonical"]').href
  const title=document.title
  const native=typeof navigator.share==='function'
  const label=native?'Share template':'Copy page link'
  button.textContent=label
  button.hidden=false
  let reset
  button.onclick=async()=>{
    if(native){
      try{await navigator.share({title,url});return}
      catch(e){if(e.name==='AbortError')return}
    }
    try{
      await navigator.clipboard.writeText(url)
      button.textContent='Link copied'
      clearTimeout(reset)
      reset=setTimeout(()=>button.textContent=label,2200)
    }catch{window.prompt('Copy the template link',url)}
  }
})()
