/** Real mouse and two-finger gestures, isolated photo printing, and crop persistence. */
import assert from 'node:assert/strict'
import {chromium,webkit} from 'playwright-core'
import {mkdir,readFile} from 'node:fs/promises'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const safari=process.env.BROWSER==='webkit'
const browser=safari?await webkit.launch():await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const base=process.argv[2]||pathToFileURL(resolve('docs/index.html')).href
const issues=[]
try{
  await mkdir('build',{recursive:true})
  const p=await browser.newPage({viewport:{width:1296,height:900},hasTouch:true})
  p.setDefaultTimeout(10000)
  p.on('pageerror',e=>issues.push(String(e)))
  p.on('request',r=>{
    if(r.method()!=='GET'||r.url().includes('private-test-photo'))issues.push(r.url())
  })
  await p.route('**/downloads',route=>route.abort())
  await p.goto(base+'#design=silverprint&size=letter')
  const box=sel=>p.locator(sel).boundingBox()
  const at=async(sel,x=.5,y=.5)=>{
    const b=await box(sel)
    return {x:b.x+x*b.width,y:b.y+y*b.height}
  }
  async function drag(from,dx,dy){
    await p.mouse.move(from.x,from.y)
    await p.mouse.down()
    await p.mouse.move(from.x+dx,from.y+dy,{steps:6})
    await p.mouse.up()
  }
  const settings=()=>p.evaluate(()=>photoDesk.settings())
  const active=()=>p.evaluate(()=>photoDesk.active())
  const check=()=>p.waitForFunction(()=>[document.documentElement,...document.querySelectorAll('dialog[open]')].every(el=>el.scrollWidth<=el.clientWidth+1))
  const shot=async n=>p.screenshot({path:'build/proof-'+n+'.png'})
  const testPhoto={name:'private-test-photo.webp',mimeType:'image/webp',buffer:await readFile('docs/quicksilver/original/cover.webp')}
  await p.waitForSelector('#detail[open]')
  await p.setInputFiles('#pickPhoto',testPhoto)
  await p.waitForSelector('.frame.active')
  await p.waitForFunction(()=>ticket.photos[0]&&ticket.photoColor)
  const frame=await box('.frame.active')
  const photo=await at('.frame.active',.42,.5)
  await p.mouse.move(photo.x,photo.y)
  await p.mouse.wheel(0,-320)
  await p.waitForFunction(()=>photoDesk.scale()>1.4)
  const before=await settings()
  await drag(photo,24,-15)
  const after=await settings()
  assert.notEqual(after,before)
  const [offsetX,offsetY,zoom]=after.split(',').slice(1,4).map(Number)
  assert(zoom>140&&offsetX<50&&offsetY>50)
  assert.equal((await box('.frame.active')).width,frame.width)
  await p.click('#sheetMode')
  const sheet=await box('#art')
  await p.mouse.move(photo.x,photo.y)
  await p.mouse.wheel(0,-310)
  await p.waitForFunction(()=>parseInt(document.querySelector('#zoomLevel').value)>140)
  const zoomed=await box('#art')
  assert(Math.abs((photo.x-sheet.x)/sheet.width-(photo.x-zoomed.x)/zoomed.width)<.001)
  await drag(photo,18,27)
  assert(Math.abs((await box('#art')).y-zoomed.y-27)<1)
  assert.equal(await settings(),after)
  await p.click('#expand')
  await p.keyboard.press('Escape')
  await p.waitForSelector('#detail[open]:not(.expanded)')
  await p.click('#fit')
  assert(Math.abs((await box('#art')).width-sheet.width)<1)
  await p.click('#photoMode')
  await p.click('#rotatePhoto')
  await p.click('#focusCrop')
  await p.click('#comparePrints')
  await p.waitForSelector('#proofs canvas')
  assert.equal(await p.locator('#proofs canvas').count(),10)
  await p.waitForFunction(()=>document.querySelector('#proofs button:last-child canvas').getContext('2d').getImageData(0,0,1,1).data[3]>0)
  await shot('filters')
  await p.locator('#proofs button').nth(3).click()
  assert.equal(await p.inputValue('#screen'),'etch')
  await p.check('#negative')
  await p.selectOption('#detailLevel','fine')
  await p.click('#keep')
  const crop=await settings()
  const saved=await p.evaluate(()=>localStorage.getItem(editionsKey))
  assert(saved.length<300&&!saved.includes('private-test-photo')&&!saved.includes('blob:'))
  assert(!p.url().includes('crop'))
  await p.click('#resetPhoto')
  await p.evaluate(()=>restore(editions.get(it.id)))
  assert.equal(await settings(),crop)
  await p.uncheck('#negative')
  await p.selectOption('#detailLevel','normal')
  // Only the static design file is required. Block all network I/O during
  // additional rendering and export. Sharing preference must not override this.
  await p.evaluate(()=>{document.querySelector('#share').checked=true})
  await p.context().setOffline(true)
  const sizes=await p.evaluate(async()=>{
    const result=[]
    for(const o of $('screen').options){
      $('screen').value=o.value
      $('screen').dispatchEvent(new Event('change'))
      const svg=await press.preview(ticket)
      if(/NaN|Infinity|<image|data-window=|blob:|base64|private-test-photo/.test(svg))throw Error(o.value)
      const [,file]=await press.download(ticket,'single')
      if(svg!==await file.text())throw Error('Different print and preview')
      const [,doc]=await press.download(ticket,'pdf')
      const data=await doc.text()
      if(!data.startsWith('%PDF-1.7')||data.includes('/Image'))throw Error(o.value)
      result.push(file.size)
    }
    return result
  })
  assert.equal(new Set(sizes).size,10)
  const [dl]=await Promise.all([p.waitForEvent('download'),p.click('#single')])
  assert.equal(await dl.failure(),null)
  await p.context().setOffline(false)
  await p.locator('#detail').evaluate(el=>el.scrollTop=0)
  await shot('photo')
  await p.goto(base+'#design=contact-strip&size=legal')
  await p.reload()
  await p.setViewportSize({width:375,height:812})
  await p.setInputFiles('#pickPhoto',[testPhoto,testPhoto,testPhoto])
  await p.waitForFunction(()=>ticket.photos?.filter(Boolean).length===3)
  await p.tap('#focusCrop')
  const center=await at('.frame.active')
  const initial=await settings()
  if(!safari){
    const cdp=await p.context().newCDPSession(p)
    const touch=(type,points)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points.map(([x,y],id)=>({x,y,id}))})
    const pair=(x,y,d)=>[[x-d,y],[x+d,y]]
    await touch('touchStart',pair(center.x,center.y,18))
    await touch('touchMove',pair(center.x,center.y,36))
    await touch('touchEnd',[])
    await p.waitForFunction(()=>photoDesk.scale()>1.6)
    const pinch=await settings()
    await touch('touchStart',[[center.x,center.y]])
    await touch('touchMove',[[center.x-20,center.y+22]])
    await touch('touchEnd',[])
    await p.waitForFunction(old=>photoDesk.settings()!==old,pinch)
  }else{
    await p.tap('#larger')
    await drag(center,-12,10)
  }
  assert.notEqual(await settings(),initial)
  await p.tap('#swapPhoto')
  assert.equal(await active(),1)
  await p.tap('#frames button:nth-child(3)')
  assert.equal(await active(),2)
  await p.tap('#focusCrop')
  await p.tap('#sheetMode')
  await p.tap('#expand')
  await check()
  await p.tap('#expand')
  await p.tap('#photoMode')
  for(const width of [320,375,430,768,1024]){
    await p.setViewportSize({width,height:830})
    await check()
  }
  assert.deepEqual(issues,[])
  console.log('Passed free navigation, crop gestures, persistence and ten offline vector treatments.')
}finally{await browser.close()}
