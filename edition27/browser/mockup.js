// The orthographic desk scenes are shared. Composite only on request.
;(()=>{
  const button=document.getElementById('mockup')
  if(location.protocol==='file:')return // Browsers restrict local canvas reads.
  button.hidden=false
  button.onclick=async()=>{
    button.disabled=true
    const stage=document.querySelector('.desk')
    const print=stage.querySelector('img')
    const desk=new Image()
    const landscape=stage.classList.contains('landscape')
    const letter=stage.dataset.paper==='LETTER'
    desk.src=letter?'desk-letter.webp':landscape?'desk-landscape.webp':'desk-portrait.webp'
    try{
      print.loading='eager'
      await Promise.all([desk.decode(),print.decode()])
      const out=document.createElement('canvas')
      out.width=desk.naturalWidth
      out.height=desk.naturalHeight
      const ctx=out.getContext('2d',{alpha:false})
      ctx.drawImage(desk,0,0)
      ctx.globalCompositeOperation='multiply'
      ctx.imageSmoothingQuality='high'
      const [w,h]=landscape?[1018,720]:[642,letter?831:908]
      ctx.drawImage(print,(out.width-w)/2,(out.height-h)/2,w,h)
      const png=await new Promise(resolve=>out.toBlob(resolve))
      const link=document.createElement('a')
      link.href=URL.createObjectURL(png)
      link.download=button.dataset.slug+'-studio.png'
      document.body.append(link)
      link.click()
      link.remove()
      setTimeout(()=>URL.revokeObjectURL(link.href),30000)
    }catch{button.textContent='Retry mockup download ↓'}
    finally{button.disabled=false}
  }
})()
