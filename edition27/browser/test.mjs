/** Test the published static package with a local installation of Chrome. */
import assert from 'node:assert/strict'
import {mkdtemp,readFile,rm} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {chromium} from 'playwright-core'
import {unzipSync,strFromU8} from 'fflate'

const base=process.argv[2]||pathToFileURL(resolve('docs/index.html')).href
const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const folder=await mkdtemp(join(tmpdir(),'stationery-'))
const errors=[]
try{
  const page=await browser.newPage({viewport:{width:1366,height:960}})
  await page.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>window.copied=s}}))
  await page.addInitScript(()=>localStorage.setItem('stationery-share','off'))
  page.on('pageerror',e=>errors.push(String(e)))
  page.on('response',resp=>{if(resp.status()>=400)errors.push(resp.url())})
  await page.goto(base)
  await page.click('[data-view=all]')
  const count=await page.evaluate(()=>items.length)
  for(;;){
    const visible=await page.locator('article').count()
    if(visible===count)break
    await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight))
    await page.waitForFunction(n=>document.querySelectorAll('article').length>n,visible)
  }
  await page.evaluate(()=>Promise.all(Array.from(document.querySelectorAll('article img')).map(i=>{
    i.loading='eager'
    return i.decode()
  })))
  await page.goto(base.split('#')[0]+'#design=long-weekend&sheet=5&week=sun&ink=%23006348&size=letter')
  await page.reload()
  await page.waitForSelector('#detail[open]')
  assert.equal(await page.inputValue('#hex'),'#006348')
  await page.click('#sample button[data-mode=pen]')
  await page.locator('#layer').evaluate(n=>n.decode())
  await page.locator('#large').evaluate(n=>n.decode())
  async function save(id){
    const next=page.waitForEvent('download')
    await page.click('#'+id)
    const dl=await next
    const path=join(folder,dl.suggestedFilename())
    await dl.saveAs(path)
    return readFile(path)
  }
  await page.click('#copyCredit')
  const credit=await page.evaluate(()=>window.copied)
  assert(credit.includes('Long weekend by Open Stationery'))
  assert(credit.includes('https://creativecommons.org/licenses/by/4.0/'))
  assert(!credit.includes('006348'))
  const svg=(await save('single')).toString()
  assert(svg.includes('<desc>Template design: '+credit+'</desc>'))
  assert.match(svg,/width="279.4mm" height="215.9mm"/)
  assert.match(svg,/#006348/)
  assert.match(svg,/May 2027/)
  assert(!svg.includes('Hike'))
  const bundle=unzipSync(await save('pack'))
  assert.equal(Object.keys(bundle).length,12)
  assert.equal(strFromU8(Object.values(bundle)[4]),svg)
  for(const kind of ['pdf','press','digital']){
    const pdf=(await save(kind)).toString('latin1')
    assert(pdf.startsWith('%PDF-1.7'))
    assert.match(pdf,/\/Info \d+ 0 R/)
    const subject=pdf.match(/\/Subject <feff([a-f0-9]+)>/)[1]
    assert.equal(Buffer.from(subject,'hex').swap16().toString('utf16le'),'Template design: '+credit)
    assert.equal(pdf.match(/\/Type \/Page /g).length,12)
    assert.equal((pdf.match(/\/Subtype \/Widget/g)||[]).length,kind==='digital'?365:0)
    assert.equal(pdf.includes('/TrimBox [0 0'),kind!=='press')
  }
  await page.fill('#hex','FFFFAA')
  assert(await page.isVisible('#colorHint'))
  await page.click('#keep')
  await page.click('#close')
  await page.click('#saved')
  assert.equal(await page.locator('article').count(),1)
  await page.setViewportSize({width:390,height:844})
  await page.click('[data-view=all]')
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  assert((await page.getAttribute('#library','href')).includes('calendars/'))
  await page.click('[data-view=week]')
  await page.click('.sheet')
  await page.selectOption('#weekPage','53')
  await page.locator('#large').evaluate(n=>n.decode())
  await page.click('#copyCredit')
  const archived=await page.evaluate(()=>window.copied)
  assert(archived.includes('/calendars/seven-lines/')&&archived.includes('CC BY 4.0'))
  await page.selectOption('#start','-sun')
  await page.selectOption('#language','ko')
  const data=await save('pdf')
  assert.equal((data.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length,53)
  assert.equal(Object.keys(unzipSync(await save('pack'))).length,53)
  await page.goto(new URL('archive.html#design=archive/cal02-week-planner-v1&sheet=53&size=letter',base).href)
  await page.waitForSelector('#detail[open]')
  assert.equal(await page.inputValue('#weekPage'),'53')
  assert.equal(await page.inputValue('#size'),'letter')
  assert.equal(data.subarray(0,5).toString(),'%PDF-')
  assert.deepEqual(errors,[])
  console.log('Passed gallery, ink, SVG, ZIP, fillable form, bleed, mobile and archive checks.')
}finally{
  await browser.close()
  await rm(folder,{recursive:true,force:true})
}
