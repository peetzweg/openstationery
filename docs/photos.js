/* Input pixels live in memory only. Only opaque printer's marks enter the SVG. */
window.photoDesk=(()=>{
  const byId=id=>document.getElementById(id)
  const sets=new Map()
  const options=['offsetX','offsetY','scalePhoto','tone']
  let current,active=0,pending=0,refresh
  function previewCrop(){
    const slot=current.slots[active],box=current.boxes[active],canvas=byId('crop')
    canvas.width=300
    canvas.height=Math.round(300*box[3]/box[2])
    if(!slot.paths)return
    const c=canvas.getContext('2d')
    c.fillStyle='#161616'
    c.scale(300/box[2],300/box[2])
    c.translate(-box[0],-box[1])
    c.fill(new Path2D(slot.paths.join('')))
  }
  function select(index){
    active=index
    const slot=current.slots[index]
    for(const [j,button] of [...byId('frames').children].entries()){
      button.setAttribute('aria-pressed',j===index)
      button.textContent=(current.slots[j].image?'✓ ':'')+'Frame '+(j+1)
    }
    previewCrop()
    byId('adjust').hidden=!slot.image
    byId('choose').textContent=slot.image?'Replace photo':'Add photo'
    byId('screen').value=current.screen
    for(const key of options)byId(key).value=slot[key]
  }
  function blank(){return {offsetX:50,offsetY:50,scalePhoto:100,tone:100}}
  function open(design){
    clearTimeout(refresh)
    pending++
    byId('photoDesk').hidden=!design.frames
    if(!design.frames){current=null;return}
    if(!sets.has(design.id))sets.set(design.id,{boxes:design.frames,slots:design.frames.map(blank),screen:'dots'})
    current=sets.get(design.id)
    byId('frames').replaceChildren(...current.boxes.map((_,j)=>{
      const b=document.createElement('button')
      b.type='button';b.onclick=()=>select(j)
      return b
    }))
    byId('frames').hidden=current.slots.length<2
    byId('pickPhoto').multiple=current.slots.length>1
    byId('photoStatus').textContent=''
    select(0)
  }
  function engrave(slot,frame,screen){
    const [x,y,w,h]=frame
    const source=slot.image
    const nx=w>400?88:48,ny=Math.round(nx*h/w)
    const canvas=document.createElement('canvas')
    canvas.width=nx;canvas.height=ny
    const c=canvas.getContext('2d',{alpha:false})
    c.fillStyle='white';c.fillRect(0,0,nx,ny)
    const k=Math.max(nx/source.width,ny/source.height)*slot.scalePhoto/100
    const dx=(nx-source.width*k)*slot.offsetX/100,dy=(ny-source.height*k)*slot.offsetY/100
    c.imageSmoothingQuality='high'
    c.drawImage(source,dx,dy,source.width*k,source.height*k)
    const data=c.getImageData(0,0,nx,ny).data
    const pitch=Math.min(w/nx,h/ny)
    const f=n=>Math.round(n*100)/100
    let paths=[]
    for(let j=0;j<ny;j++){
      let row=''
      for(let i=0;i<nx;i++){
        const a=4*(j*nx+i),v=(.2126*data[a]+.7152*data[a+1]+.0722*data[a+2])/255
        const shade=Math.min(1,Math.max(0,(1-v)*slot.tone/100))
        if(shade<.035)continue
        const X=f(x+w*(i+.5)/nx),Y=f(y+h*(j+.5)/ny)
        if(screen==='lines'){
          const r=f(pitch*.5),q=f(pitch*shade*.5)
          row+='M'+f(X-r)+' '+f(Y-q)+'h'+2*r+'v'+2*q+'h-'+2*r+'Z'
        }else if(screen==='tiles'){
          const d=f(pitch*Math.sqrt(shade))
          row+='M'+f(X-d/2)+' '+f(Y-d/2)+'h'+d+'v'+d+'h-'+d+'Z'
        }else{
          const r=f(pitch*.5*Math.sqrt(shade)),b=f(1.33*r)
          row+='M'+f(X-r)+' '+Y+'c0 -'+b+' '+f(2*r)+' -'+b+' '+f(2*r)+' 0s-'+f(2*r)+' '+b+' -'+f(2*r)+' 0Z'
        }
      }
      if(row)paths.push(row)
    }
    return paths
  }
  function render(slot,index){
    slot.paths=engrave(slot,current.boxes[index],current.screen)
    if(index===active)previewCrop()
  }
  function refreshSlots(){
    current.slots.forEach((s,j)=>{if(s.image)render(s,j)})
    update()
  }
  byId('screen').onchange=e=>{current.screen=e.target.value;refreshSlots()}
  for(const key of options)byId(key).oninput=e=>{
    const slot=current.slots[active]
    slot[key]=Number(e.target.value)
    render(slot,active)
    clearTimeout(refresh)
    refresh=setTimeout(update,75)
  }
  byId('removePhoto').onclick=()=>{
    current.slots[active]=blank()
    select(active);update()
  }
  byId('choose').onclick=()=>byId('pickPhoto').click()
  byId('pickPhoto').onchange=async e=>{
    const files=Array.from(e.target.files)
    e.target.value=''
    const owner=current,start=active,request=++pending
    const status=byId('photoStatus')
    if(files.length>owner.slots.length){status.textContent='Choose up to '+owner.slots.length+' images.';return}
    status.textContent='Preparing ink…'
    try{
      for(const [j,file] of files.entries()){
        if(!/^image\/(jpeg|png|webp|avif|heic|heif)$/i.test(file.type)||file.size>32*1024*1024)throw Error()
        const url=URL.createObjectURL(file)
        try{
          const im=new Image()
          im.src=url
          await im.decode()
          if(current!==owner||request!==pending)return
          const image=document.createElement('canvas')
          const scale=Math.min(1,1400/Math.max(im.naturalWidth,im.naturalHeight))
          image.width=Math.max(1,Math.round(im.naturalWidth*scale))
          image.height=Math.max(1,Math.round(im.naturalHeight*scale))
          image.getContext('2d').drawImage(im,0,0,image.width,image.height)
          const index=(start+j)%owner.slots.length
          const slot=owner.slots[index]={...owner.slots[index],image}
          render(slot,index)
        }finally{URL.revokeObjectURL(url)}
      }
      status.textContent=''
    }catch{status.textContent='Could not read that photo. Try a JPEG, PNG or WebP under 32 MB.'}
    if(owner===current&&request===pending){select(start);update()}
  }
  // Only numeric settings and the screen name can leave this tab.
  function settings(){
    return [current.screen,...current.slots.flatMap(slot=>options.map(k=>slot[k]))].join(',')
  }
  function apply(value){
    const [screen,...nums]=value.split(',')
    if(!['dots','lines','tiles'].includes(screen)||nums.length!==options.length*current.slots.length)return
    if(!nums.every(n=>/^\d{1,3}$/.test(n)))return
    current.screen=screen
    for(const slot of current.slots)for(const key of options){
      const input=byId(key)
      input.value=nums.shift()
      slot[key]=Number(input.value)
    }
    select(active)
    refreshSlots()
  }
  return {open,settings,apply,plates:()=>current?.slots.map(slot=>slot.paths)}
})()
