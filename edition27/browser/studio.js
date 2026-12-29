const trail=history.state?.trail||[]
let leaving=false
// Add browser history between designs, never between every ink or paper change.
function visit(){
  if(location.protocol==='file:')return
  try{history.pushState({depth:(history.state?.depth||0)+1},'',location.href)}catch{}
}
function returnToGrid(){
  const home=location.protocol==='file:'?location.pathname:baseURL.pathname+(archive?'archive.html':'')
  try{history.replaceState(null,'',home)}catch{}
  window.dispatchEvent(new Event('stationery:navigate'))
  document.title=archive?'Open Stationery — 2027 Archive':'Free Printable 2027 Wall Calendars & Planners | Open Stationery'
}
function closeDesign(){
  trail.length=0
  if(history.state?.depth){
    leaving=true
    history.go(-history.state.depth)
  }else returnToGrid()
  if(view==='saved')grid(true)
}
window.addEventListener('popstate',e=>{
  if(leaving){leaving=false;returnToGrid();return}
  if(!location.hash.startsWith('#design=')){
    if($('detail').open)$('detail').close()
    return
  }
  trail.splice(0,trail.length,...(e.state?.trail||[]))
  restore()
})
const plainClick=e=>!(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button)
function designURL(design,lang){
  if(lang&&lang!=='en'&&design.languages?.includes(lang))
    return designURL(design).split('#')[0]+'#design='+design.id+'&lang='+lang
  if(archive||location.protocol==='file:')return (archive?'archive':'index')+'.html#design='+encodeURIComponent(design.id)
  return 'calendars/'+design.id+'/'
}
function relatedShelf(design){
  const prev=trail.at(-1)
  $('backDesign').hidden=!prev
  if(prev)$('backDesign').textContent='← '+prev.name
  const lang=$('language').value
  const candidates=items.filter(v=>lang==='en'||v.languages?.includes(lang))
  $('relations').replaceChildren(...window.relatedDesigns(candidates,design).map(other=>{
    const a=document.createElement('a'),img=new Image(),caption=document.createElement('span')
    img.src=artworkCover(other,'original',lang)
    img.alt=''
    caption.textContent=other.title
    a.href=designURL(other,lang)
    a.title=other.title
    a.append(img,caption)
    a.onclick=e=>{
      if(!plainClick(e))return
      e.preventDefault()
      visit()
      trail.push({hash:location.hash,name:it.title,mode})
      if(trail.length>100)trail.shift()
      const current=ticket
      openItem(other,true)
      if(!archive&&current){
        if(other.languages?.includes(current.lang)){$('language').value=current.lang;relatedShelf(other)}
        if(current.ink.startsWith('#'))useInk(current.ink)
        else $('ink').value=current.ink
        if(other.flex&&current.extra.includes('-sun'))$('start').value='-sun'
        if(other.group==='forms')$('weekend').value=current.extra.replace('-sun','')
        if(current.size!=='panorama')$('size').value=current.size
        if(current.set&&current.pages===12&&other.kind==='month')month=current.page
        update()
      }
      $('close').focus({preventScroll:true})
    }
    return a
  }))
}
$('backDesign').onclick=()=>{
  if(history.state?.depth){history.back();return}
  const past=trail.pop()
  if(past){restore(past.hash);mode=past.mode;update()}
}

function savedElsewhere(e){
  if(e.key!==storageKey&&e.key!==editionsKey&&e.key!==null)return
  try{
    readEditions()
    const list=JSON.parse(localStorage.getItem(storageKey)||'[]').map(currentId)
    selected=new Set(items.filter(v=>list.includes(v.id)).map(v=>v.id))
    if(view==='saved'&&!$('detail').open)grid(true)
    else updateStars()
  }catch{}
}
window.addEventListener('storage',savedElsewhere)
$('importList').onclick=()=>$('fileList').click()
$('fileList').onchange=async e=>{
  const file=e.target.files[0]
  e.target.value=''
  if(!file)return
  try {
    if(file.size>50000)throw Error()
    const ids=new Map((await file.text()).split(/\r?\n/).map(line=>{
      const id=line.split('  /  ').at(-1).trim()
      return [currentId(id),currentEditionHash(id,line.match(/  (#design=\S+)  \/  /)?.[1])]
    }))
    const found=items.filter(v=>ids.has(v.id))
    if(!found.length)throw Error()
    for(const v of found){
      selected.add(v.id)
      if(validEdition(v.id,ids.get(v.id)))editions.set(v.id,ids.get(v.id))
    }
    persist()
    $('feedback').textContent=found.length+' matched'
    grid(true)
  } catch { $('feedback').textContent='Choose a shortlist exported from this collection.' }
}

$('playFilm').onclick=$('watch').onclick=async e=>{
  e.preventDefault()
  $('film').showModal()
  try{await $('reel').play()}catch{}
}
$('stopFilm').onclick=()=>$('film').close()
$('film').onclose=()=>$('reel').pause()
$('dismiss').onclick=()=>{
  $('thanks').hidden=true
  try{localStorage.setItem('hide-kofi','yes')}catch{}
}
function afterDownload(design,size,page,ink,start,mark,format){
  try{if(localStorage.getItem('hide-kofi')!=='yes')$('thanks').hidden=false}catch{}
  window.printRoom?.track(design.id,'download')
  if(design.frames||!$('share').checked)return
  window.printRoom.record({
    design:design.id,size,ink,week:design.flex&&start?'sun':'mon',
    mark:design.group==='forms'?mark.slice(1)||'hatch':'',format,
    sheet:format==='single'&&(design.kind==='month'||design.kind==='week')?page:0
  })
}
