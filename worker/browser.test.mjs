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
  await ctx.route('**/*',route=>{
    const url=new URL(route.request().url())
    if(url.origin===api)return route.continue()
    if(url.origin!==origin)return route.abort()
    if(url.pathname==='/activity.js')return route.fulfill({contentType:'text/javascript',body:script})
    const file=path.resolve(root,'.'+url.pathname+(url.pathname.endsWith('/')?'index.html':''))
    assert(file.startsWith(root+path.sep))
    return route.fulfill({path:file})
  })
  const live=await ctx.newPage(),page=await ctx.newPage()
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
  assert.equal(await live.locator('#feed .event').count(),0)
  await page.check('#share')
  assert.deepEqual(await download(),{score:16,totalDownloads:2})
  await live.waitForSelector('#feed .event')
  assert.equal(await live.textContent('#ranks strong'),'2')
  await live.click('#rankSettings')
  assert.equal(await live.textContent('#ranks strong'),'1')
  assert.equal((await hit(()=>page.click('#next'))).score,1)
  await page.goto(origin)
  await page.waitForFunction(()=>document.querySelector('#grid article .title')?.textContent==='Blueprint 21')
  assert.equal(await page.textContent('#totalDownloads'),'2 downloads')
})
