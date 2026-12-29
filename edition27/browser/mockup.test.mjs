/** Check actual downloads on desktop and a phone without contacting the live site. */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {readFile,mkdir} from 'node:fs/promises'
import assert from 'node:assert/strict'
const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const origin='https://studio.test'
try{
  const catalog=JSON.parse(await readFile('docs/templates.json'))
  for(const t of catalog.templates){
    const text=await readFile('docs/'+t.href+'index.html','utf8')
    assert(text.includes('class="desk '+t.orientation+'"')&&text.includes('data-slug="'+t.id+'"'))
  }
  await mkdir('build/mockups',{recursive:true})
  const samples=['carriage','date-wheel','day-train','seven-lines','fanfold','six-pairs','blueprint-21','tabstop','telegrid','verso','orbit-365','running-head','dot-grid-imperial','lined-metric']
  for(const width of [375,1440]){
    const p=await browser.newPage({viewport:{width,height:900},hasTouch:width<500,isMobile:width<500})
    p.setDefaultTimeout(5000)
    await p.route('**/*',route=>{
      const u=new URL(route.request().url())
      if(u.protocol==='blob:')return route.continue()
      assert.equal(u.origin,origin)
      return route.fulfill({path:resolve('docs','.'+u.pathname+(u.pathname.endsWith('/')?'index.html':''))})
    })
    for(const id of width===375?samples.slice(0,2):samples){
      await p.goto(origin+'/calendars/'+id+'/')
      const box=await p.locator('.desk').boundingBox()
      assert(Math.abs(box.width/box.height-1.25)<.01)
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      const download=p.waitForEvent('download')
      await p.click('#mockup')
      const dl=await download
      const data=await readFile(await dl.path())
      assert.equal(data.readUInt32BE(16),1600)
      assert.equal(data.readUInt32BE(20),1280)
      await dl.saveAs('build/mockups/'+dl.suggestedFilename())
    }
    await p.close()
  }
  console.log('Verified all mockup links and downloaded 16 desktop and mobile PNGs.')
}finally{await browser.close()}
