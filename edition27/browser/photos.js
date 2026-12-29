/* Photos are decoded into tab-local canvases. Only opaque marks enter the print. */
window.photoDesk=(()=>{
  const byId=id=>document.getElementById(id)
  const sets=new Map()
  const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n))
  const blank=()=>({offsetX:50,offsetY:50,scalePhoto:100,tone:100,turn:0})
  let current,active=0,pending=0,refresh,raf,dirty=false,overlay
  const slot=()=>current?.slots[active]
  const filled=(i=active)=>!!current?.slots[i]?.image
  function labels(){
    const s=slot()
    byId('scalePhoto').value=s.scalePhoto
    byId('scaleLabel').value=Math.round(s.scalePhoto)+'%'
    byId('tone').value=s.tone
    byId('toneLabel').value=s.tone+'%'
  }
  function select(index,edit=true){
    if(dirty)settle()
    active=index
    for(const [j,button] of [...byId('frames').children].entries()){
      button.setAttribute('aria-pressed',j===index)
      button.textContent=(filled(j)?'✓ ':'')+'Frame '+(j+1)
    }
    byId('focusCrop').hidden=byId('adjust').hidden=!filled()
    byId('choose').textContent=filled()?'Replace photo':'Add photo'
    byId('screen').value=current.screen
    byId('detailLevel').value=current.detail
    byId('negative').checked=current.negative
    byId('swapPhoto').hidden=current.slots.length===1
    labels()
    if(edit)sheetView.mark(true)
  }
  function open(design){
    if(dirty)commit()
    clearOverlay()
    pending++
    byId('photoDesk').hidden=!design.frames
    if(!design.frames){current=null;return}
    if(!sets.has(design.id))sets.set(design.id,{boxes:design.frames,slots:design.frames.map(blank),screen:'dots',detail:'normal',negative:false})
    current=sets.get(design.id)
    byId('frames').replaceChildren(...current.boxes.map((_,j)=>{
      const b=document.createElement('button')
      b.type='button';b.onclick=()=>select(j)
      return b
    }))
    byId('frames').hidden=current.slots.length<2
    byId('pickPhoto').multiple=current.slots.length>1
    byId('photoStatus').textContent=''
    select(Math.max(0,current.slots.findIndex(s=>s.image)),false)
  }
  function render(s,index){
    s.paths=printScreens.engrave(s,current.boxes[index],current)
  }
  function clearOverlay(){
    overlay?.remove()
    overlay=null
  }
  // An inexpensive local proof follows the pointer without parsing a whole
  // calendar SVG on each move. The final plate replaces it on image decode.
  function proof(){
    raf=0
    const frame=byId('guides').children[active]
    if(!dirty||!frame||frame.hidden)return
    if(!overlay||overlay.parentNode!==frame){
      clearOverlay()
      overlay=document.createElement('canvas')
      frame.append(overlay)
    }
    const box=current.boxes[active],[,,w,h]=box
    const k=clamp(frame.getBoundingClientRect().width*devicePixelRatio/w,.6,1.8)
    overlay.width=Math.round(k*w);overlay.height=Math.round(k*h)
    drawInk(overlay,box,printScreens.engrave(slot(),box,current,true))
  }
  function drawInk(canvas,[x,y,w,h],paths){
    const ctx=canvas.getContext('2d',{alpha:false})
    ctx.fillStyle=ticket.paperColor||'white'
    ctx.fillRect(0,0,canvas.width,canvas.height)
    ctx.scale(canvas.width/w,canvas.height/h)
    ctx.translate(-x,-y)
    ctx.fillStyle=ticket.photoColor||'#171717'
    ctx.fill(new Path2D(paths.join('')))
  }
  // Generate comparisons only while the proof dialog is open. Yield between
  // plates so the user can choose a filter before the last one is drawn.
  const comparison=byId('printProof'),proofs=byId('proofs')
  comparison.onclose=()=>proofs.replaceChildren()
  byId('endProof').onclick=()=>comparison.close()
  byId('comparePrints').onclick=()=>{
    settle()
    const frame=current.boxes[active],snapshot=slot()
    const buttons=Array.from(byId('screen').options,option=>{
      const button=document.createElement('button'),canvas=document.createElement('canvas')
      canvas.width=320
      canvas.height=Math.round(320*frame[3]/frame[2])
      button.append(canvas,option.text)
      button.setAttribute('aria-pressed',option.value===current.screen)
      button.onclick=()=>{
        current.screen=byId('screen').value=option.value
        comparison.close()
        refreshSlots()
      }
      return {button,canvas,screen:option.value}
    })
    proofs.replaceChildren(...buttons.map(b=>b.button))
    comparison.showModal()
    comparison.scrollTop=0
    function next(){
      const entry=buttons.shift()
      if(!entry||!comparison.open||!entry.canvas.isConnected||snapshot!==slot())return
      drawInk(entry.canvas,frame,printScreens.engrave(snapshot,frame,{...current,screen:entry.screen}))
      requestAnimationFrame(next)
    }
    requestAnimationFrame(next)
  }
  function commit(){
    clearTimeout(refresh)
    cancelAnimationFrame(raf)
    raf=0
    if(!dirty)return
    dirty=false
    render(slot(),active)
  }
  function settle(){
    if(!dirty)return
    commit()
    update()
  }
  function refreshSlots(){
    commit()
    current.slots.forEach((s,j)=>{if(s.image)render(s,j)})
    update()
  }
  function schedule(){
    dirty=true
    labels()
    if(!raf)raf=requestAnimationFrame(proof)
    clearTimeout(refresh)
    refresh=setTimeout(settle,110)
  }
  function move(from,to,factor,frame){
    if(!filled())return
    const s=slot(),r=frame.getBoundingClientRect()
    if(!r.width||!r.height)return
    const old=printScreens.cover(s,r.width,r.height)
    const zoom=clamp(s.scalePhoto*factor,100,600)
    const ratio=zoom/s.scalePhoto
    // Keep the source pixel under the moving focal point. Normalised offsets
    // measure the fraction of the overflow cropped away at the leading edge.
    function offset(n,span,extent,a,b){
      const size=extent*ratio-span
      if(size<1e-5)return 50
      return clamp(((a+(extent-span)*n/100)*ratio-b)*100/size,0,100)
    }
    s.offsetX=offset(s.offsetX,r.width,old.w,from.x-r.left,to.x-r.left)
    s.offsetY=offset(s.offsetY,r.height,old.h,from.y-r.top,to.y-r.top)
    s.scalePhoto=zoom
    schedule()
  }
  function reset(){
    if(!filled())return
    Object.assign(slot(),blank(),{tone:slot().tone})
    select(active)
    refreshSlots()
  }
  byId('resetPhoto').onclick=reset
  byId('rotatePhoto').onclick=()=>{
    const s=slot()
    Object.assign(s,{turn:(s.turn+1)%4,offsetX:100-s.offsetY,offsetY:s.offsetX})
    select(active)
    refreshSlots()
  }
  byId('swapPhoto').onclick=()=>{
    commit()
    const next=(active+1)%current.slots.length,slots=current.slots
    const swap=slots[active]
    slots[active]=slots[next]
    slots[next]=swap
    select(next);refreshSlots()
  }
  byId('screen').onchange=e=>{current.screen=e.target.value;refreshSlots()}
  byId('detailLevel').onchange=e=>{current.detail=e.target.value;refreshSlots()}
  byId('negative').onchange=e=>{current.negative=e.target.checked;refreshSlots()}
  byId('scalePhoto').oninput=e=>{
    sheetView.mark(true)
    const frame=byId('guides').children[active],r=frame.getBoundingClientRect()
    const p={x:r.left+r.width/2,y:r.top+r.height/2}
    move(p,p,Number(e.target.value)/slot().scalePhoto,frame)
    sheetView.controls()
  }
  byId('tone').oninput=e=>{slot().tone=Number(e.target.value);schedule()}
  for(const key of ['tone','scalePhoto'])byId(key).onchange=settle
  byId('removePhoto').onclick=()=>{
    pending++
    commit();clearOverlay()
    current.slots[active]=blank()
    select(active);update()
  }
  byId('choose').onclick=()=>byId('pickPhoto').click()
  byId('pickPhoto').onchange=async e=>{
    const files=Array.from(e.target.files)
    e.target.value=''
    const owner=current,start=active,request=++pending
    const status=byId('photoStatus')
    if(!files.length)return
    if(files.length>owner.slots.length){status.textContent='Choose up to '+owner.slots.length+' images.';return}
    status.textContent='Preparing ink…'
    try{
      const decoded=[]
      for(const file of files){
        if(!/^image\/(jpeg|png|webp|avif|heic|heif)$/i.test(file.type)||file.size>32*1024*1024)throw Error()
        const url=URL.createObjectURL(file)
        try{
          const im=new Image()
          im.src=url
          await im.decode()
          if(current!==owner||request!==pending)return
          const image=document.createElement('canvas')
          const scale=Math.min(1,1800/Math.max(im.naturalWidth,im.naturalHeight))
          image.width=Math.max(1,Math.round(im.naturalWidth*scale))
          image.height=Math.max(1,Math.round(im.naturalHeight*scale))
          image.getContext('2d').drawImage(im,0,0,image.width,image.height)
          decoded.push(image)
        }finally{URL.revokeObjectURL(url)}
      }
      commit()
      decoded.forEach((image,j)=>{
        const index=(start+j)%owner.slots.length
        owner.slots[index].image=image
        render(owner.slots[index],index)
      })
      status.textContent=''
      select(start);update()
    }catch{
      if(current===owner&&request===pending)status.textContent='Could not read that photo. Try a JPEG, PNG or WebP under 32 MB.'
    }
  }
  // Preserve old four-number-per-frame favourites and append screen settings.
  function settings(){
    return [current.screen,...current.slots.flatMap(s=>[s.offsetX,s.offsetY,s.scalePhoto,s.tone].map(n=>+n.toFixed(3))),
      current.detail,+current.negative,...current.slots.map(s=>s.turn)].join(',')
  }
  function apply(value){
    const [screen,...nums]=value.split(',')
    if(!Array.from(byId('screen').options).some(o=>o.value===screen))return
    const extras=nums.splice(4*current.slots.length)
    if(nums.length!==4*current.slots.length||!nums.every(n=>/^\d{1,3}(\.\d{1,3})?$/.test(n)))return
    const [detail='normal',negative='0',...turns]=extras
    if(!['coarse','normal','fine'].includes(detail)||!['0','1'].includes(negative))return
    if(turns.length&&(turns.length!==current.slots.length||!turns.every(n=>/^[0-3]$/.test(n))))return
    Object.assign(current,{screen,detail,negative:negative==='1'})
    current.slots.forEach((s,i)=>Object.assign(s,{
      offsetX:clamp(+nums.shift(),0,100),offsetY:clamp(+nums.shift(),0,100),
      scalePhoto:clamp(+nums.shift(),100,600),tone:clamp(+nums.shift(),35,180),turn:+turns[i]||0
    }))
    select(active)
    refreshSlots()
  }
  byId('large').addEventListener('load',()=>{if(!dirty)clearOverlay()})
  return {open,settings,apply,select,move,settle,reset,filled,active:()=>active,scale:()=>slot().scalePhoto/100,
    plates:()=>{commit();return current?.slots.map(s=>s.paths)}}
})()
