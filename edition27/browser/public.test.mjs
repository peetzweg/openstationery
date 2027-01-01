/** Test the published HTML and sandbox without sending a single live request. */
import {chromium,webkit} from 'playwright-core'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
const origin='https://openstationery.com'
const browser=process.env.BROWSER==='webkit'?await webkit.launch():await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const errors=[],events=[]
let embeds=0
try{
  const ctx=await browser.newContext({viewport:{width:375,height:820},hasTouch:true,isMobile:true})
  await ctx.routeWebSocket('**/ticker',ws=>ws.send('{"totalDownloads":0}'))
  await ctx.routeWebSocket('**/live',ws=>ws.send('{"recent":[],"history":[],"savedHistory":[],"ranks":[],"savedRanks":[],"editions":[],"totalDownloads":0,"totalSaves":0}'))
  const p=await ctx.newPage()
  p.setDefaultTimeout(7500)
  p.on('pageerror',err=>errors.push(err.message))
  await ctx.route('**/*',route=>{
    const req=route.request(),u=new URL(req.url())
    if(u.protocol==='blob:')return route.continue()
    if(u.origin==='https://analytics.466920160.xyz'){
      if(u.pathname==='/api/event'){
        events.push(JSON.parse(req.postData()))
        return route.fulfill({status:202,headers:{'Access-Control-Allow-Origin':'*'}})
      }
      assert.equal(u.pathname,'/js/script.file-downloads.outbound-links.js')
      embeds++
      // Emulate the embed's full location read and automatic pageview.
      return route.fulfill({contentType:'application/javascript',body:`
        window.plausible=(name,args)=>fetch("https://analytics.466920160.xyz/api/event",{
          method:"POST",body:JSON.stringify({name,url:location.href,props:args?.props,ref:document.referrer})
        })
        window.plausible("pageview")
      `})
    }
    if(u.origin==='https://api.github.com'){
      assert.equal(u.pathname,'/repos/peetzweg/openstationery')
      return route.fulfill({status:200,contentType:'application/json',headers:{'Access-Control-Allow-Origin':'*'},body:'{"stargazers_count":1234}'})
    }
    if(u.origin==='https://api.openstationery.com'){
      assert(u.pathname==='/scores'||u.pathname==='/events',u.pathname)
      if(u.pathname==='/events')assert(!req.postData().includes('PRIVATE'))
      return route.fulfill({status:u.pathname==='/scores'?200:204,contentType:'application/json',headers:{'Access-Control-Allow-Origin':origin},body:u.pathname==='/scores'?'{"scores":{}}':''})
    }
    assert.equal(u.origin,origin)
    const file=resolve('docs','.'+u.pathname+(u.pathname.endsWith('/')?'index.html':''))
    return route.fulfill({path:file})
  })
  const wait=async path=>{
    for(let i=0;i<80;i++){
      if(events.some(e=>e.url===origin+path))return
      await p.waitForTimeout(50)
    }
    assert.fail('No isolated pageview for '+path)
  }
  for(const path of ['/about/','/brand/','/protocol/','/privacy/','/calendars/','/live/','/calendars/sidenote/']){
    await p.goto(origin+path+'?hidden=PRIVATE#secret=PRIVATE')
    await wait(path)
    assert.equal(await p.locator('h1').count(),1)
    await p.waitForFunction(()=>document.querySelector('.pubbar a.gh .gh-stars')?.textContent==='1,234')
    assert.equal(await p.locator('.pubbar a.gh').getAttribute('aria-label'),'Open Stationery on GitHub, 1,234 stars')
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    assert(await p.locator('article').evaluateAll(nodes=>nodes.every(el=>getComputedStyle(el).position!=='absolute')))
  }
  await p.evaluate(()=>Object.defineProperty(navigator,'share',{value:async data=>window.shareResult=data}))
  await p.click('#shareTemplate')
  assert.equal(await p.evaluate(()=>window.shareResult.url),origin+'/calendars/sidenote/')
  await ctx.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>window.copied=text}}))
  await p.click('.datablock .primary')
  await p.waitForSelector('#detail[open]')
  await p.selectOption('#language','ko')
  await p.click('#copyLink')
  const edition=new URL(await p.evaluate(()=>window.copied))
  assert.equal(edition.pathname,'/calendars/sidenote/')
  assert.equal(new URLSearchParams(edition.hash.slice(1)).get('lang'),'ko')
  await p.evaluate(()=>{history.replaceState(null,'',location.pathname+'#ink=PRIVATE')})
  const click=href=>p.evaluate(url=>{
    const a=document.createElement('a')
    a.href=url
    a.addEventListener('click',e=>e.preventDefault())
    document.body.append(a)
    a.click()
    a.remove()
  },href)
  await click('https://github.com/peetzweg/openstationery?private=PRIVATE')
  await click('2027-monthly.pdf#PRIVATE')
  await click('blob:'+origin+'/PRIVATE')
  await p.waitForTimeout(300)
  assert(events.some(e=>e.name==='Outbound Link: Click'))
  assert(events.some(e=>e.name==='File Download'))
  assert(!JSON.stringify(events).includes('PRIVATE'))
  assert(!events.some(e=>e.ref))
  assert(embeds>0||process.env.BROWSER==='webkit')
  const count=events.length
  await ctx.addInitScript(()=>Object.defineProperty(navigator,'globalPrivacyControl',{value:true}))
  await p.goto(origin+'/protocol/')
  assert.equal(await p.locator('iframe').count(),0)
  assert.equal(events.length,count)
  assert.deepEqual(errors,[])
  console.log('Static pages, customisation links, analytics isolation and privacy controls passed.')
}finally{await browser.close()}
