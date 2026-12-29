// The sheet camera only affects the viewport. The crop camera edits print data.
const sheetView=(()=>{
  const dialog=$('detail'),surface=$('studio'),fit=$('fitFrame'),art=$('art'),guides=$('guides')
  let z=1,x=0,y=0,design,layoutKey='',editing=false,focused=false,drag=null,tap=null,scroll=0
  const pointers=new Map()
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n))
  const center=el=>{
    const r=el.getBoundingClientRect()
    return {x:r.left+r.width/2,y:r.top+r.height/2}
  }
  function controls(){
    const n=editing?photoDesk.scale():z
    $('zoomLevel').value=Math.round(n*100)+'%'
    $('smaller').disabled=n<=1
    $('larger').disabled=n>=(editing?6:12)
    $('fit').textContent=editing?'Reset':'Fit'
    $('fit').title=editing?'Reset photo crop':'Fit sheet to preview'
    $('targets').hidden=!design?.frames||!photoDesk.filled()
    $('sheetMode').setAttribute('aria-pressed',!editing)
    $('photoMode').setAttribute('aria-pressed',editing)
    surface.classList.toggle('movable',z>1)
  }
  function paint(){
    const r=fit.getBoundingClientRect()
    // Leave enough slack to inspect a corner away from the screen edge.
    const bound=(v,w)=>clamp(v,-w*(z-1)/2,w*(z-1)/2)
    x=bound(x,r.width);y=bound(y,r.height)
    art.style.width=art.style.height=z*100+'%'
    art.style.transform='translate(calc(-50% + '+x+'px),calc(-50% + '+y+'px))'
    controls()
  }
  function setFocus(on){
    focused=on
    $('focusCrop').setAttribute('aria-pressed',on)
    $('focusCrop').textContent=on?'Full sheet':'Close-up'
  }
  function focusFrame(){
    const frame=guides.children[photoDesk.active()]
    if(!frame||frame.hidden)return
    const box=frame.getBoundingClientRect(),a=center(art),b=center(frame)
    const next=Math.min(12,z*.88*Math.min(surface.clientWidth/box.width,surface.clientHeight/box.height))
    x=(a.x-b.x)*next/z;y=(a.y-b.y)*next/z
    z=next;setFocus(true);paint()
  }
  $('focusCrop').onclick=()=>{
    if(focused)reset()
    else{mark(true);focusFrame()}
  }
  function mark(on){
    editing=!!on&&photoDesk.filled()
    for(const [i,el] of [...guides.children].entries()){
      el.classList.toggle('active',editing&&i===photoDesk.active())
      el.classList.toggle('filled',photoDesk.filled(i))
      el.hidden=!editing&&photoDesk.filled()
    }
    if(focused){
      if(editing)focusFrame()
      else reset()
    }
    controls()
  }
  function layout([w,h]){
    const key=w+'/'+h
    if(layoutKey===key)return
    if(layoutKey)reset()
    layoutKey=key
    fit.style.setProperty('--ratio',w/h)
    // Match press.paper's uniform imposition, including the US stock gutters.
    const cw=design.landscape?1414:1000,ch=design.landscape?1000:1414,k=Math.min(w/cw,h/ch)
    guides.replaceChildren(...(design.frames||[]).map(([a,b,u,v],i)=>{
      const el=document.createElement('div')
      el.className='frame';el.dataset.index=i
      el.style.left=100*((w-k*cw)/2+a*k)/w+'%'
      el.style.top=100*((h-k*ch)/2+b*k)/h+'%'
      el.style.width=100*u*k/w+'%'
      el.style.height=100*v*k/h+'%'
      return el
    }))
    mark(editing)
  }
  function reset(){
    setFocus(false);z=1;x=y=0;paint()
  }
  function open(v){
    cancel()
    design=v;layoutKey='';editing=photoDesk.filled()
    reset()
  }
  function close(){
    cancel()
    if(dialog.classList.contains('expanded'))expand(false)
  }
  function expand(on){
    if(on)scroll=dialog.scrollTop
    dialog.classList.toggle('expanded',on)
    const label=on?'Exit expanded preview':'Expand preview'
    $('expand').setAttribute('aria-pressed',on)
    $('expand').setAttribute('aria-label',label)
    $('expand').title=label
    dialog.scrollTop=on?0:scroll
    surface.focus({preventScroll:true})
  }
  $('expand').onclick=()=>expand(!dialog.classList.contains('expanded'))
  dialog.addEventListener('cancel',e=>{
    if(dialog.classList.contains('expanded')){e.preventDefault();expand(false)}
  })
  $('sheetMode').onclick=()=>mark(false)
  $('photoMode').onclick=()=>mark(true)
  function moveSheet(from,to,factor){
    setFocus(false)
    const c=center(surface),next=clamp(z*factor,1,12)
    x=to.x-c.x-(from.x-c.x-x)*next/z
    y=to.y-c.y-(from.y-c.y-y)*next/z
    z=next;paint()
  }
  function change(from,to,factor,frame){
    if(frame){
      photoDesk.move(from,to,factor,frame)
      controls()
    }else moveSheet(from,to,factor)
  }
  function step(factor,dx=0,dy=0){
    const frame=editing?guides.children[photoDesk.active()]:null
    const c=center(frame||surface)
    change(c,{x:c.x+dx,y:c.y+dy},factor,frame)
    if(frame)photoDesk.settle()
  }
  $('larger').onclick=()=>step(1.3)
  $('smaller').onclick=()=>step(1/1.3)
  $('fit').onclick=()=>editing?photoDesk.reset():reset()

  const point=e=>({x:e.clientX,y:e.clientY})
  function frameAt(e){
    const el=e.target.closest('.frame')
    if(!el||!photoDesk.filled(+el.dataset.index))return null
    if(+el.dataset.index!==photoDesk.active())photoDesk.select(+el.dataset.index)
    return el
  }
  function pair(){
    const [a,b]=pointers.values()
    return b?{x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))}:{...a,d:1}
  }
  function cancel(){
    pointers.clear()
    drag=tap=null
    surface.classList.remove('dragging')
  }
  surface.onpointerdown=e=>{
    if(e.button!==0||pointers.size>=2)return
    if(e.pointerType==='mouse')surface.focus({preventScroll:true})
    surface.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId,point(e))
    if(pointers.size===1){
      drag={frame:frameAt(e),hit:e.target.closest('.frame'),first:point(e),moved:false,time:performance.now()}
    }else drag.moved=true
    drag.prev=pair()
  }
  surface.onpointermove=e=>{
    if(!pointers.has(e.pointerId))return
    const a=drag.prev
    pointers.set(e.pointerId,point(e))
    const b=pair()
    if(!drag.moved&&Math.hypot(b.x-drag.first.x,b.y-drag.first.y)<3)return
    drag.moved=true
    surface.classList.add('dragging')
    change(a,b,b.d/a.d,drag.frame)
    drag.prev=b
  }
  function end(e){
    if(!pointers.delete(e.pointerId))return
    if(pointers.size){drag.prev=pair();return}
    const {hit,moved,frame,time}=drag
    drag=null
    surface.classList.remove('dragging')
    if(frame&&moved)photoDesk.settle()
    if(e.type!=='pointerup'||moved||performance.now()-time>420){tap=null;return}
    if(hit&&!photoDesk.filled(+hit.dataset.index)){
      photoDesk.select(+hit.dataset.index);$('pickPhoto').click();return
    }
    const now=performance.now(),p=point(e)
    if(tap&&now-tap.time<320&&Math.hypot(p.x-tap.x,p.y-tap.y)<24){
      if(frame){change(p,p,1.6,frame);photoDesk.settle()}
      else if(z>1)reset()
      else moveSheet(p,center(surface),2.5)
      tap=null
    }else tap={...p,time:now}
  }
  for(const name of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(name,end)
  surface.addEventListener('wheel',e=>{
    e.preventDefault()
    if(drag)return
    const frame=frameAt(e),p=point(e)
    const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?surface.clientHeight:1)
    change(p,p,Math.exp(clamp(-delta*(e.ctrlKey ? .009 : .002),-.6,.6)),frame)
  },{passive:false})
  // Safari trackpads can deliver native pinch events instead of Ctrl+wheel.
  let lastScale=1
  for(const name of ['gesturestart','gesturechange','gestureend'])surface.addEventListener(name,e=>{
    e.preventDefault()
    if(pointers.size)return
    if(name==='gesturechange'){
      const p=Number.isFinite(e.clientX)?point(e):center(surface)
      change(p,p,e.scale/lastScale,frameAt(e))
    }
    lastScale=name==='gestureend'?1:e.scale
  },{passive:false})
  surface.onkeydown=e=>{
    if(e.metaKey||e.ctrlKey||e.altKey)return
    const d=e.shiftKey?40:editing?2:15
    const keys={ArrowUp:[1,0,-d],ArrowDown:[1,0,d],ArrowLeft:[1,-d,0],ArrowRight:[1,d,0],
      '+':[1.25],'=':[1.25],'-':[.8],Enter:[1.5]}
    if(e.key==='0'||e.key==='Home')$('fit').click()
    else if(Object.hasOwn(keys,e.key))step(...keys[e.key])
    else return
    e.preventDefault();e.stopPropagation()
  }
  let prevWidth=0
  new ResizeObserver(()=>{
    const w=fit.getBoundingClientRect().width
    if(!w)return
    if(prevWidth){x*=w/prevWidth;y*=w/prevWidth}
    prevWidth=w
    if(focused)focusFrame()
    else paint()
  }).observe(fit)
  return {open,close,layout,mark,controls}
})()
