import {chromium,webkit} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFile,mkdir} from 'node:fs/promises'
import assert from 'node:assert/strict'

const base=process.argv[2]||pathToFileURL(resolve('docs/index.html')).href
const browser=process.env.BROWSER==='webkit'?await webkit.launch():await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
try{
  const p=await browser.newPage({viewport:{width:375,height:812},hasTouch:true,isMobile:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('request',req=>{if(req.method()==='POST')errors.push(req.url())})
  await p.addInitScript(()=>localStorage.setItem('stationery-share','off'))
  p.setDefaultTimeout(10000)
  const tap=sel=>p.locator(sel).first().tap()
  const save=async(sel,name)=>{
    const [download]=await Promise.all([p.waitForEvent('download'),tap(sel)])
    const file=resolve('build',name)
    await download.saveAs(file)
    return readFile(file)
  }
  await mkdir('build',{recursive:true})
  await p.goto(base)
  await tap('#specimens')
  assert.equal(await p.locator('#books a').count(),3)
  await tap('#closeBooks')
  await tap('#filters')
  for(const term of ['A5 stationary notes','A5 stationery notes']){
    await p.fill('#search',term)
    assert.equal(await p.locator('article').count(),3)
  }
  await tap('#filters')
  // A fresh start covers direct links to the A5 series.
  await p.goto(base+'#notebooks')
  await p.reload()
  await p.waitForSelector('article .sheet')
  assert.equal(await p.locator('article').count(),3)
  await tap('a.sheet[href*="sidenote"]')
  assert.equal(await p.inputValue('#size'),'a5')
  assert.match(await p.textContent('#sizes'),/54\.2 × 5\.5 mm.*50\.3 × 171\.1 mm/)
  await tap('#months button:nth-child(5)')
  await p.selectOption('#start','-sun')
  await p.evaluate(()=>useInk('#0c4487'))
  await tap('#keep')
  assert.equal(await p.isDisabled('#resave'),true)
  await p.selectOption('#size','legal')
  await tap('#resave')
  await tap('#close')
  await tap('#saved')
  const txt=await save('#exportList','notebook.txt')
  assert.match(txt.toString(),/size=legal.*sheet=5.*week=sun/)
  await p.evaluate(()=>localStorage.clear())
  await p.goto(base+'#saved')
  await p.reload()
  await p.setInputFiles('#fileList',{name:'list.txt',mimeType:'text/plain',buffer:txt})
  await tap('.sheet')
  assert.equal(await p.inputValue('#size'),'legal')
  assert.equal(await p.inputValue('#start'),'-sun')
  assert.equal(await p.inputValue('#custom'),'#0c4487')
  assert.equal(await p.textContent('#months [aria-pressed=true]'),'May')
  for(const size of ['legal','letter','a5']){
    await p.selectOption('#size',size)
    const pdf=(await save('#digital','sidenote-'+size+'.pdf')).toString('latin1')
    assert.equal(pdf.match(/\/Subtype \/Widget/g).length,377)
    assert.equal(pdf.match(/-notes\) \/TU/g).length,12)
    const box=pdf.match(/\/Rect \[([^\]]+)\] \/T \(2027-01-01-notes\)/)[1].split(' ').map(Number)
    const [w,h]=({legal:[215.9,355.6],letter:[215.9,279.4],a5:[148,210]})[size]
    const scale=Math.min(w/1000,h/1414)
    const expected=[w/2+86*scale,h/2-644*scale,w/2+426*scale,h/2+512*scale]
    assert(box.every((v,i)=>Math.abs(v*25.4/72-expected[i])<0.01))
  }
  assert.match((await save('#single','sidenote.svg')).toString(),/width="148mm" height="210mm"/)
  assert(await p.evaluate(()=>[document.documentElement,...document.querySelectorAll('dialog[open]')].every(el=>el.scrollWidth<=el.clientWidth+1)))
  assert.deepEqual(errors,[])
  console.log('Passed notebook discovery, spelling, saved editions, mobile downloads and form geometry.')
}finally{await browser.close()}
