import {chromium,webkit} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {readFile,mkdir} from 'node:fs/promises'
import assert from 'node:assert/strict'
const browser=process.env.BROWSER==='webkit'?await webkit.launch():await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const base=process.argv[2]||pathToFileURL(resolve('docs/index.html')).href
try{
  await mkdir('build',{recursive:true})
  const p=await browser.newPage({viewport:{width:375,height:812},isMobile:true,hasTouch:true})
  p.setDefaultTimeout(15000)
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('request',req=>{if(req.method()==='POST')errors.push(req.url())})
  await p.addInitScript(()=>localStorage.setItem('stationery-share','off'))
  await p.goto(base)
  const tap=selector=>p.locator(selector).first().tap()
  const check=async()=>p.waitForFunction(()=>[document.documentElement,...document.querySelectorAll('dialog[open]')].every(el=>el.scrollWidth<=el.clientWidth+1))
  const proof=async name=>p.screenshot({path:'build/'+name+'.png'})
  const save=async id=>{
    const [download]=await Promise.all([p.waitForEvent('download',{timeout:60000}),tap('#'+id)])
    const path='build/photo-'+download.suggestedFilename()
    await download.saveAs(path)
    return readFile(path)
  }
  for(const width of [320,375,430,768,1024,390]){
    await p.setViewportSize({width,height:844})
    await check()
    await tap('#filters')
    await check()
    await tap('#filters')
  }
  await tap('[data-view=photo]')
  await proof('photo-index')
  const im=resolve('docs/quicksilver/original/cover.webp')
  for(const [slug,count] of [['silverprint',1],['contact-strip',3]]){
    await tap('a.sheet[href*="'+slug+'"]')
    await p.setInputFiles('#pickPhoto',Array(count).fill(im))
    await p.waitForSelector('#adjust:visible')
    await p.waitForFunction(()=>ticket.photos?.filter(Boolean).length===it.frames.length)
    await p.selectOption('#start','-sun')
    await p.selectOption('#size','letter')
    await p.selectOption('#screen','lines')
    await p.locator('#scalePhoto').fill('140')
    await p.selectOption('#screen','tiles')
    await p.selectOption('#screen','dots')
    // A zoom change may still be rendering when the next filter is selected.
    const expected=await p.evaluate(()=>press.preview(ticket))
    const preview=await p.evaluate(async()=>{
      const img=document.getElementById('large')
      for(let i=0;i<100;i++){
        const src=img.src
        try{
          if(src.startsWith('blob:')){
            await img.decode()
            const data=await (await fetch(src)).text()
            if(src===img.src&&data===await press.preview(ticket))return data
          }
        }catch(e){if(src===img.src)throw e}
        await new Promise(resolve=>setTimeout(resolve,30))
      }
      throw Error('Preview did not settle on selected filter')
    })
    assert(preview===expected)
    await check()
    await p.locator('#detail').evaluate(el=>el.scrollTop=0)
    await proof(slug)
    const svg=(await save('single')).toString()
    assert(!svg.includes('data-window=')&&!svg.includes('<image')&&!svg.includes('base64'))
    assert(svg.includes('c0 -'))
    assert(svg===preview)
    const pdf=(await save('pdf')).toString('latin1')
    assert.equal(pdf.match(/\/Type \/Page /g)?.length,count===3?12:1)
    assert(!pdf.includes('/Image'))
    assert.equal(pdf.match(/\/Subtype \/Form /g)?.length,count)
    assert.equal(pdf.match(/\/Plate\d \d+ 0 R/g)?.length,count*(count===3?12:1))
    await tap('#keep')
    const settings=await p.evaluate(()=>JSON.parse(localStorage.getItem(editionsKey))[it.id])
    assert(settings.includes('crop=dots%2C50%2C50%2C140')&&settings.length<250)
    await tap('#removePhoto')
    assert.equal(await p.evaluate(()=>ticket.photos.filter(Boolean).length),count-1)
    await tap('#close')
    await p.waitForFunction(()=>!location.hash)
  }
  assert.deepEqual(errors,[])
  console.log('Mobile photo templates, vector screens, local-only exports and 12-page PDF passed.')
}finally{await browser.close()}
