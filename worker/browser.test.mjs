// Exercise actual cross-origin fetches and WebSockets against a disposable Worker.
// Use the built site on a separate loopback origin. No production writes or analytics.
import {unstable_dev} from 'wrangler'
import {chromium} from '../edition27/browser/node_modules/playwright-core/index.mjs'
import {readFile} from 'node:fs/promises'
import path from 'node:path'
import assert from 'node:assert/strict'
import {test} from 'node:test'

test('browser to Worker, private and shared downloads, ranking and navigation',async t=>{
  const origin='http://127.0.0.1:8800'
  const app=await unstable_dev('index.js',{local:true,persist:false,port:0,logLevel:'error',
    experimental:{disableExperimentalWarning:true},vars:{ORIGINS:origin}})
  const api='http://127.0.0.1:'+app.port
  const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
  t.after(async()=>{await browser.close();await app.stop()})
  const ctx=await browser.newContext()
  await ctx.grantPermissions(['local-network-access'],{origin})
  ctx.setDefaultTimeout(7500)
  const root=path.resolve('../docs')
  const script=(await readFile(path.join(root,'activity.js'),'utf8'))
    .replaceAll('https://openstationery.com',origin).replaceAll('https://api.openstationery.com',api)
  const liveScript=(await readFile(path.join(root,'live.js'),'utf8'))
    .replaceAll('https://openstationery.com',origin).replaceAll('https://api.openstationery.com',api)
  const routeLocally=route=>{
    const url=new URL(route.request().url())
    if(url.origin===api)return route.continue()
    if(url.origin!==origin)return route.abort()
    if(url.pathname==='/activity.js')return route.fulfill({contentType:'text/javascript',body:script})
    if(url.pathname==='/live.js')return route.fulfill({contentType:'text/javascript',body:liveScript})
    const file=path.resolve(root,'.'+url.pathname+(url.pathname.endsWith('/')?'index.html':''))
    assert(file.startsWith(root+path.sep))
    return route.fulfill({path:file})
  }
  await ctx.route('**/*',routeLocally)
  const live=await ctx.newPage(),page=await ctx.newPage()
  const reader=await browser.newPage({viewport:{width:375,height:812}})
  await reader.context().grantPermissions(['local-network-access'],{origin})
  await reader.context().route('**/*',routeLocally)
  await reader.goto(origin)
  await reader.waitForSelector('#liveStrip.connected',{timeout:7500})
  await live.goto(origin+'/#live')
  await live.waitForSelector('#signal.connected')
  const hit=async action=>{
    const [res]=await Promise.all([page.waitForResponse(r=>r.url()===api+'/events'),action()])
    assert.equal(res.status(),200)
    return res.json()
  }
  const open=await hit(()=>page.goto(origin+'/#design=blueprint-21'))
  assert.equal(open.score,1)
  assert.equal((await hit(()=>page.click('#keep'))).score,4)
  const download=()=>hit(()=>page.click('#single'))
  assert.deepEqual(await download(),{score:10,totalDownloads:1})
  await live.waitForSelector('#ranks .event')
  assert.equal(await live.locator('#feed .event').count(),1)
  assert.equal(await live.locator('#feed time').count(),0)
  assert.equal(await live.locator('#feed .job-ink').count(),0)
  await reader.waitForFunction(()=>document.querySelector('#totalDownloads').textContent==='1 download',null,{timeout:7500})
  assert.match(await reader.textContent('#lastPrint'),/Blueprint 21/)
  await live.click('#sharedPrints')
  assert.equal(await live.locator('#feed .event').count(),0)
  await page.check('#share')
  assert.deepEqual(await download(),{score:16,totalDownloads:2})
  await live.waitForSelector('#feed .event')
  assert.equal(await live.textContent('#ranks strong'),'2')
  await reader.click('#liveStrip')
  await reader.waitForURL(origin+'/live/')
  await reader.waitForSelector('#feed time',{timeout:7500})
  assert.equal(await reader.locator('#feed .event').count(),2)
  await page.click('#receipt')
  await page.waitForURL(origin+'/live/')
  await page.waitForSelector('#feed time')
  await page.goBack()
  await page.waitForSelector('#detail[open]')
  assert.equal(await page.isVisible('#detail[open]'),true)
  await live.click('#rankSettings')
  assert.equal(await live.textContent('#ranks strong'),'1')
  assert.equal((await hit(()=>page.click('#next'))).score,1)
  await page.goto(origin)
  await page.waitForFunction(()=>document.querySelector('#grid article .title')?.textContent==='Blueprint 21')
  assert.equal(await page.textContent('#totalDownloads'),'2 downloads')
})
