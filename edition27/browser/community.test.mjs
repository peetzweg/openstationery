/** Test interaction with an isolated feed. No telemetry leaves this browser. */
import assert from 'node:assert/strict'
import {chromium} from 'playwright-core'
import {mkdir} from 'node:fs/promises'
import path from 'node:path'

const domain='https://openstationery.com'
const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const log=[],events=[],issues=[]
const scores={'sidenote':42,'quicksilver':18}
try {
  const ctx=await browser.newContext({viewport:{width:1366,height:900}})
  const page=await ctx.newPage()
  const shots=process.argv.includes('--proof')
  await mkdir('build',{recursive:true})
  const proof=async name=>{if(shots)await page.screenshot({path:'build/'+name+'.png'})}
  page.setDefaultTimeout(7500)
  page.on('pageerror',e=>issues.push(e.toString()))
  page.on('response',r=>{if(r.status()>=400)issues.push([r.status(),r.url()])})
  let send,failNext=false,downloads=128,saves=12
  const room={recent:[],editions:[],ranks:[],history:[],savedHistory:[{id:12,ts:Date.now()-120000,design:'sidenote'}],savedRanks:[{design:'sidenote',n:9},{design:'quicksilver',n:3}],totalDownloads:128,totalSaves:12}
  let connection,tickerSend
  await ctx.routeWebSocket('**/ticker',ws=>{tickerSend=()=>ws.send(JSON.stringify({totalDownloads:downloads,latest:room.history[0]}));tickerSend()})
  await ctx.routeWebSocket('**/live',ws=>{connection=ws;send=()=>ws.send(JSON.stringify(room));send()})
  await ctx.route('**/*',async route=>{
    const url=new URL(route.request().url())
    if(url.origin==='https://analytics.466920160.xyz'){
      assert.equal(url.pathname,'/js/script.file-downloads.outbound-links.js')
      return route.fulfill({contentType:'application/javascript',body:''})
    }
    if(url.origin==='https://api.github.com'){
      assert.equal(url.pathname,'/repos/peetzweg/openstationery')
      return route.fulfill({status:200,contentType:'application/json',headers:{'Access-Control-Allow-Origin':'*'},body:'{"stargazers_count":42}'})
    }
    if(url.pathname==='/scores'){
      assert.equal(url.origin,'https://api.openstationery.com')
      return route.fulfill({status:200,contentType:'application/json',headers:{'Access-Control-Allow-Origin':domain},body:JSON.stringify({weights:{click:1,download:6},scores,totalDownloads:128})})
    }
    if(url.pathname==='/snapshot')return route.fulfill({json:room,headers:{'Access-Control-Allow-Origin':domain}})
    if(url.pathname==='/events'){
      assert.equal(url.origin,'https://api.openstationery.com')
      const data=route.request().postDataJSON()
      if(failNext){failNext=false;return route.abort('failed')}
      events.push(data)
      if(data.kind==='download'){
        room.totalDownloads=++downloads
        const job=data.settings
        const row=job?{...job,ts:Date.now(),id:downloads}:{design:data.design,id:downloads}
        if(job){
          log.push(job)
          room.recent.unshift(row)
          room.editions.push({...job,n:1})
        }
        room.history.unshift(row)
        const rank=room.ranks.find(r=>r.design===row.design)
        if(rank)rank.n++
        else room.ranks.push({design:row.design,n:1})
        tickerSend?.()
      }
      if(data.kind==='save'){
        room.totalSaves=++saves
        room.savedHistory.unshift({id:saves,ts:Date.now(),design:data.design})
        const srank=room.savedRanks.find(r=>r.design===data.design)
        if(srank)srank.n++
        else room.savedRanks.push({design:data.design,n:1})
        room.savedRanks.sort((a,b)=>b.n-a.n||a.design.localeCompare(b.design))
      }
      scores[data.design]=(scores[data.design]||0)+({click:1,save:3,download:6})[data.kind]
      return route.fulfill({json:{score:scores[data.design],totalDownloads:downloads,totalSaves:saves},headers:{'Access-Control-Allow-Origin':domain}})
    }
    assert.equal(url.origin,domain)
    const file=path.resolve('docs','.'+url.pathname+(url.pathname.endsWith('/')?'index.html':''))
    assert(file.startsWith(path.resolve('docs')+path.sep))
    return route.fulfill({path:file})
  })
  const click=id=>page.click('#'+id)
  const download=async id=>{const [dl]=await Promise.all([page.waitForEvent('download'),click(id)]);assert.equal(await dl.failure(),null)}
  const view=async()=>{await page.waitForSelector('#detail[open] #large[src]');await page.locator('#large').evaluate(im=>im.decode())}
  const noOverflow=()=>page.waitForFunction(()=>[document.documentElement,...document.querySelectorAll('dialog[open]')].every(el=>el.scrollWidth<=el.clientWidth+1))
  await page.goto(domain)
  await page.waitForFunction(()=>document.querySelector('#grid article .title')?.textContent==='Sidenote')
  assert.equal(await page.locator('#grid article .title').nth(1).textContent(),'Quicksilver')
  assert.equal(await page.textContent('#totalDownloads'),'128 downloads')
  await page.waitForFunction(()=>document.querySelector('.topbar a.gh .gh-stars')?.textContent==='42')
  assert.equal(await page.locator('.topbar a.gh').getAttribute('aria-label'),'Open Stationery on GitHub, 42 stars')
  await noOverflow()
  await proof('shelf')
  await click('watch')
  await page.waitForFunction(()=>document.querySelector('video').currentTime>0)
  await click('stopFilm')
  await page.goto(domain+'/calendars/blueprint-21/#design=blueprint-21&size=letter&ink=%23006348&week=sun')
  await view()
  assert.equal(await page.inputValue('#size'),'letter')
  assert.equal(await page.locator('#relations a').count(),6)
  await proof('detail')
  await click('keep')
  await page.locator('#relations a').first().click()
  assert.notEqual(await page.textContent('#name'),'Blueprint 21')
  assert.equal(await page.inputValue('#custom'),'#006348')
  await click('backDesign')
  await page.waitForFunction(()=>document.querySelector('#name').textContent==='Blueprint 21')
  await view()
  assert.equal(await page.textContent('#name'),'Blueprint 21')
  assert.equal(await page.inputValue('#start'),'-sun')
  await page.reload()
  await view()
  assert.equal(await page.getAttribute('#keep','aria-pressed'),'true')
  assert.equal(await page.isChecked('#share'),false)
  await download('single')
  assert(await page.isVisible('#thanks'))
  assert.equal(log.length,0)
  await page.waitForTimeout(50)
  assert(events.some(e=>e.design==='blueprint-21'&&e.kind==='click'))
  assert(events.some(e=>e.design==='blueprint-21'&&e.kind==='save'))
  assert(events.some(e=>e.design==='blueprint-21'&&e.kind==='download'))
  await click('dismiss')
  await page.check('#share')
  await download('single')
  await page.waitForTimeout(100)
  assert.equal(log.length,1)
  assert.equal(events.filter(e=>e.design==='blueprint-21'&&e.kind==='click').length,1)
  assert.equal(events.filter(e=>e.design==='blueprint-21'&&e.kind==='download').length,2)
  assert.equal(await page.textContent('#totalDownloads'),'130 downloads')
  assert.equal(log[0].ink,'#006348')
  assert.equal(log[0].week,'sun')
  assert.equal(log[0].size,'letter')
  assert.equal(log[0].design,'blueprint-21')
  assert.equal(log[0].sheet,0)
  assert(!await page.isVisible('#thanks'))
  await click('close')
  await page.waitForSelector('#lastPrint span')
  assert.match(await page.textContent('#lastPrint'),/Blueprint 21/)
  await click('liveStrip')
  await page.waitForURL(domain+'/live/')
  await page.waitForSelector('#feed .event')
  assert.match(await page.textContent('#feed'),/Letter/)
  const addition={design:'long-weekend',ink:'iris',format:'single',size:'a1',mark:'',week:'sun',sheet:5}
  assert.deepEqual(events.find(e=>e.kind==='download'),{kind:'download',design:'blueprint-21'})
  assert.equal(await page.locator('#feed .event').count(),2)
  await click('sharedPrints')
  assert.equal(await page.locator('#feed .event').count(),1)
  await click('liveSaves')
  assert.equal(await page.locator('#feed .event').count(),2)
  assert.match(await page.textContent('#feed'),/Blueprint 21/)
  room.totalSaves=++saves
  room.savedHistory.unshift({id:saves,ts:Date.now(),design:'long-weekend'})
  room.savedRanks.push({design:'long-weekend',n:1})
  send()
  await page.waitForSelector('#feed .incoming')
  assert.match(await page.locator('#feed .event').first().textContent(),/Long weekend/)
  await click('rankSaved')
  assert.match(await page.locator('#ranks .event').first().textContent(),/Sidenote/)
  assert.match(await page.textContent('#designTotal'),/14 saves/)
  await click('rankDesigns')
  await click('allPrints')
  room.totalDownloads=++downloads
  room.recent.unshift({...addition,ts:Date.now(),id:downloads})
  room.history.unshift(room.recent[0])
  room.editions.unshift({...addition,n:2})
  room.ranks.unshift({design:addition.design,n:2})
  send()
  await page.waitForSelector('#feed .incoming')
  await connection.close()
  await page.waitForFunction(()=>document.querySelector('#signal').textContent.includes('snapshot'))
  await page.waitForSelector('#signal.connected')
  assert.equal(await page.textContent('#downloadTotal'),'131 downloads')
  await click('rankSettings')
  await proof('live')
  assert.match(await page.locator('#ranks a').first().getAttribute('href'),/^calendars\/long-weekend\/#design=long-weekend&/)
  await page.locator('#ranks a').first().click()
  await view()
  assert.equal(await page.inputValue('#ink'),'iris')
  assert.equal(await page.textContent('#months .on'),'May')
  assert.equal(await page.inputValue('#start'),'-sun')
  assert.equal(await page.inputValue('#size'),'a1')
  await page.setViewportSize({width:390,height:844})
  await noOverflow()
  await proof('phone')
  await click('close')
  await click('saved')
  assert.equal(await page.locator('article').count(),1)
  await page.setInputFiles('#fileList',{name:'shortlist.txt',mimeType:'text/plain',buffer:Buffer.from('01  Long weekend  /  long-weekend\n08  Blueprint 21  /  blueprint-21')})
  await page.waitForSelector('article:nth-child(2)')
  await noOverflow()
  await proof('shortlist')
  await page.locator('article',{hasText:'Long weekend'}).locator('.sheet').click()
  await view()
  await page.locator('#relations a').first().click()
  await page.goBack()
  await page.waitForFunction(()=>document.querySelector('#name').textContent==='Long weekend')
  await page.goForward()
  await page.waitForFunction(()=>document.querySelector('#name').textContent!=='Long weekend')
  await click('close')
  await page.waitForFunction(()=>location.pathname==='/')
  const other=await ctx.newPage()
  await other.goto(domain)
  await other.locator('article',{hasText:'Long weekend'}).locator('.save').click()
  await page.waitForFunction(()=>document.querySelectorAll('article').length===1)
  await other.close()
  await click('activity')
  await page.waitForURL(domain+'/live/')
  await page.waitForSelector('#feed .event')
  await noOverflow()
  await proof('pocket-room')
  for(const width of [320,375,430,768,1024]){
    await page.setViewportSize({width,height:820})
    await noOverflow()
  }
  await page.goBack()
  await page.waitForSelector('#grid article')
  for(const width of [320,375,430,768,1024]){
    await page.setViewportSize({width,height:820})
    await noOverflow()
    assert.equal(await page.evaluate(()=>$('weekly').offsetTop===$('saved').offsetTop),true)
  }
  await page.locator('[data-view=week]').click()
  await page.locator('.sheet').first().click()
  await view()
  assert.equal(await page.locator('#relations a').count(),6)
  await noOverflow()
  failNext=true
  await page.evaluate(()=>printRoom.track('verso','save'))
  assert(!await page.evaluate(()=>JSON.parse(sessionStorage.getItem('stationery-confirmed')).includes('save:verso')))
  await page.evaluate(()=>Promise.all([printRoom.track('verso','save'),printRoom.track('verso','save')]))
  assert.equal(events.filter(e=>e.design==='verso'&&e.kind==='save').length,1)
  const before=events.length
  await page.addInitScript(()=>Object.defineProperty(navigator,'globalPrivacyControl',{value:true}))
  await page.reload()
  await page.evaluate(()=>printRoom.track('verso','download'))
  assert.equal(events.length,before)
  assert.deepEqual(issues,[])
  console.log('Passed film, settings, recommendations, privacy, live replay, shortlist migration, cross-tab and mobile checks.')
} finally { await browser.close() }
