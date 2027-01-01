/** Test Pinterest-style pill filters across desktop, mobile and retired redirects. */
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {chromium} from 'playwright-core'

const base=process.argv[2]||pathToFileURL(resolve('docs/index.html')).href
const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const errors=[]

try{
  // Desktop pill filter flow
  const dp=await browser.newPage({viewport:{width:1366,height:900}})
  dp.on('pageerror',e=>errors.push(String(e)))
  await dp.goto(base)
  await dp.waitForSelector('#pillStrip .pill')

  // No Picks tab; gallery opens directly on All with popularity sorting support
  assert.equal(await dp.locator('[data-view=pick]').count(),0)
  assert.equal(await dp.locator('[data-view=all]').getAttribute('aria-pressed'),'true')
  assert.equal(await dp.evaluate(()=>subset.length),await dp.evaluate(()=>items.length))

  // Top utility bar links and bookmark badge
  for(const href of ['about/','protocol/','https://github.com/peetzweg/openstationery','https://ko-fi.com/peetzweg']){
    assert.equal(await dp.locator('.topbar a[href*="'+href+'"]').count(),1,'missing topbar link '+href)
  }
  assert.equal(await dp.locator('.topbar a.gh .gh-logo').count(),1)
  assert.equal(await dp.locator('.topbar a.gh .gh-stars').count(),1)
  assert.equal(await dp.locator('#saved svg.bm').count(),1)
  assert.equal((await dp.textContent('#saved')).trim(),'Saved')
  await dp.locator('#grid article .save').first().click()
  assert.equal(await dp.textContent('#saved .bm-badge'),'1')
  await dp.locator('#grid article .save').first().click()
  assert.equal(await dp.locator('#saved .bm-badge').count(),0)

  // Desktop landscape vs portrait visual balance (justified rows with big previews)
  const desktopGeom=await dp.evaluate(()=>{
    const wide=document.querySelector('#grid article.wide .paper').getBoundingClientRect()
    const tall=document.querySelector('#grid article:not(.wide) .paper').getBoundingClientRect()
    return {wideW:wide.width,wideH:wide.height,tallW:tall.width,tallH:tall.height}
  })
  assert(desktopGeom.wideW>desktopGeom.tallW*1.65,'landscape paper should be substantially wider than portrait on desktop')
  assert(Math.abs(desktopGeom.wideH-desktopGeom.tallH)<desktopGeom.tallH*0.18,'landscape and portrait papers should share similar height')

  // No select dropdowns inside the filter bar or options panel
  assert.equal(await dp.locator('#options select, #pillStrip select').count(),0)
  assert.equal(await dp.locator('#activeFilters').isHidden(),true)

  // Finding a design never requires opening Filters. Prefer the actual
  // calendar period to incidental mentions of weeks in the description.
  assert(await dp.isVisible('#search'))
  await dp.keyboard.press('/')
  assert(await dp.evaluate(()=>document.activeElement.id==='search'))
  const results=async q=>{
    await dp.fill('#search',q)
    return dp.evaluate(()=>subset.map(v=>v.id))
  }
  const weekly=await results('wekly planers')
  assert(weekly.includes('seven-lines'))
  assert(await dp.evaluate(()=>subset.every(v=>v.kind==='week'&&v.styles.includes('planner'))))
  await results('seven lines')
  assert(await dp.isDisabled('[data-view=month]'))
  assert(await dp.isHidden('#pillStrip [data-value=Portrait]'))
  await dp.click('#filters')
  assert(await dp.isHidden('#orientation [data-value=Portrait]'))
  assert(await dp.isHidden('#paper [data-value=panorama]'))
  assert(await dp.isVisible('#orientation [data-value=Landscape]'))
  await dp.click('#doneFilters')
  assert.deepEqual(await results('big yaer'),['big-year'])
  assert.equal((await results('bigyear'))[0],'big-year')
  assert((await results('korean photo')).includes('silverprint'))
  assert.deepEqual(await results('unfindablezzzz'),[])
  assert(await dp.isVisible('#none'))
  assert((await results('monthly planners')).length>1)
  assert(await dp.evaluate(()=>subset.every(v=>v.kind==='month'&&v.styles.includes('planner'))))
  assert((await results('fillable')).length>1)
  assert(await dp.evaluate(()=>subset.every(v=>v.write)))
  await dp.press('#search','Escape')
  await dp.click('[data-view=year]')
  await results('weekly')
  await dp.click('#broaden')
  assert.equal(await dp.inputValue('#search'),'weekly')
  assert((await dp.locator('#grid .title').allTextContents()).includes('Seven lines'))
  await dp.click('#clearSearch')
  const ids=()=>dp.evaluate(()=>subset.map(v=>v.id))
  const popular=await ids()
  await dp.click('[data-sort=newest]')
  assert(await dp.evaluate(()=>subset[0].published===items.map(v=>v.published).sort().at(-1)))
  assert(await dp.evaluate(()=>subset.every((v,i)=>!i||v.published<=subset[i-1].published)))
  await dp.click('[data-sort=az]')
  assert(await dp.evaluate(()=>subset.every((v,i)=>!i||v.title.localeCompare(subset[i-1].title,'en',{numeric:true})>=0)))
  await dp.click('[data-sort=shuffle]')
  const shuffled=await ids()
  assert(await dp.evaluate(()=>{
    const n=new Set(items.map(v=>v.group)).size
    return new Set(subset.slice(0,n).map(v=>v.group)).size===n
  }))
  assert.deepEqual([...shuffled].sort(),[...popular].sort())
  await dp.click('[data-view=month]')
  const narrowed=await ids()
  assert.deepEqual(narrowed,shuffled.filter(id=>narrowed.includes(id)))
  await dp.click('[data-view=all]')
  assert.deepEqual(await ids(),shuffled)
  await dp.click('[data-sort=shuffle]')
  assert.notDeepEqual(await ids(),shuffled)
  await dp.click('[data-sort=popular]')
  assert.deepEqual(await ids(),popular)

  // Quick-add pills from the strip update grid and populate the active filter bar
  await dp.click('#pillStrip [data-filter=orientation][data-value=Portrait]')
  await dp.click('#pillStrip [data-filter=style][data-value=minimal]')
  await dp.click('#pillStrip [data-filter=colour][data-value=carbon]')
  assert.equal(await dp.locator('#activeFilters').isVisible(),true)
  assert.equal(await dp.locator('#activeFilters .active-pill').count(),3)
  assert.equal(await dp.textContent('#filters'),'Filters (3) +')
  const minimalPortrait=await dp.locator('#grid article').count()
  assert(minimalPortrait>0&&minimalPortrait<30)
  assert.match(await dp.locator('#grid article img').first().getAttribute('src'),/\/carbon\/cover/)

  // Combine multiple styles (AND) and multiple series (OR) inside the full pill panel
  await dp.click('#filters')
  assert.equal(await dp.locator('#pillStrip').isHidden(),true)
  assert.equal(await dp.locator('#options').isVisible(),true)
  await dp.click('#style [data-value=planner]')
  const combined=await dp.locator('#grid article').count()
  assert(combined>0&&combined<=minimalPortrait)
  assert.equal(await dp.locator('#activeFilters .active-pill').count(),4)

  // Multi-select series (OR logic): picking a second series adds designs rather than zeroing out
  await dp.click('#series [data-value=forms]')
  const oneSeries=await dp.locator('#grid article').count()
  await dp.click('#series [data-value=plotter]')
  const twoSeries=await dp.locator('#grid article').count()
  assert(twoSeries>oneSeries)
  assert.equal(await dp.locator('#activeFilters .active-pill').count(),6)

  // Preferred paper pill passes default size to opened design
  await dp.click('#paper [data-value=a4]')
  assert.equal(await dp.locator('#activeFilters .active-pill').count(),7)
  await dp.click('#doneFilters')
  assert.equal(await dp.locator('#options').isHidden(),true)
  assert.equal(await dp.locator('#pillStrip').isVisible(),true)
  assert.equal(await dp.locator('#activeFilters .active-pill').count(),7)
  await dp.locator('#grid .sheet').first().click()
  await dp.waitForSelector('#detail[open]')
  assert.equal(await dp.inputValue('#size'),'a4')
  assert.equal(await dp.inputValue('#ink'),'carbon')
  await dp.click('#close')

  // Remove a single active filter pill via its button, then Clear all
  await dp.locator('#activeFilters .active-pill',{hasText:'A4'}).click()
  assert.equal(await dp.locator('#activeFilters .active-pill').count(),6)
  await dp.click('#activeFilters .active-clear')
  assert.equal(await dp.locator('#activeFilters').isHidden(),true)
  assert.equal(await dp.textContent('#filters'),'Filters +')

  // Paper tab: 6 metric & imperial templates with true 1:1 physical scaling
  await dp.click('[data-view=sheet]')
  assert.equal(await dp.locator('#grid article').count(),6)
  await dp.locator('#grid .title',{hasText:'Dot grid · 5 mm'}).click()
  await dp.waitForSelector('#detail[open]')
  assert.equal(await dp.inputValue('#size'),'a4')
  assert.match(await dp.textContent('#sizes'),/5 mm dot grid · 38 × 55 dots/)
  await dp.selectOption('#size','a5')
  assert.match(await dp.textContent('#sizes'),/5 mm dot grid · 27 × 39 dots/)
  const paperCheck=await dp.evaluate(async()=>{
    const [svgName,svgBlob]=await press.download(ticket,'single')
    const svg=await svgBlob.text()
    const [pdfName,pdfBlob]=await press.download(ticket,'pdf')
    const pdf=await pdfBlob.text()
    return {svgName,pdfName,hasA5:svg.includes('width="148mm" height="210mm"'),isPdf:pdf.startsWith('%PDF-1.7')}
  })
  assert.equal(paperCheck.svgName,'dot-grid-metric-original-a5.svg')
  assert.equal(paperCheck.pdfName,'dot-grid-metric-original-a5.pdf')
  assert(paperCheck.hasA5&&paperCheck.isPdf)
  await dp.click('#close')
  for(const key of ['newest','shuffle']){
    await dp.goto(base+'#'+key)
    await dp.reload()
    assert.equal(await dp.getAttribute('[data-sort='+key+']','aria-pressed'),'true')
  }
  await dp.close()

  // Mobile touch flow across widths
  const mp=await browser.newPage({viewport:{width:375,height:812},isMobile:true,hasTouch:true})
  mp.on('pageerror',e=>errors.push(String(e)))
  await mp.goto(base)
  await mp.waitForSelector('#pillStrip .pill')
  const noOverflow=()=>mp.waitForFunction(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1)
  for(const width of [320,375,430,768]){
    await mp.setViewportSize({width,height:812})
    await noOverflow()
  }
  await mp.setViewportSize({width:375,height:812})
  await noOverflow()
  await mp.waitForFunction(()=>{
    const gridW=document.getElementById('grid').clientWidth
    const wide=document.querySelector('#grid article.wide')
    return wide&&Math.abs(wide.getBoundingClientRect().width-gridW)<=2
  })
  const mobileGeom=await mp.evaluate(()=>{
    const gridW=document.getElementById('grid').clientWidth
    const wide=document.querySelector('#grid article.wide').getBoundingClientRect()
    const talls=[...document.querySelectorAll('#grid article:not(.wide)')].slice(0,2).map(el=>el.getBoundingClientRect())
    return {gridW,wideW:wide.width,t0:talls[0],t1:talls[1]}
  })
  assert(mobileGeom.wideW>=mobileGeom.gridW-2,'landscape card should span full width on mobile')
  assert(Math.abs(mobileGeom.t0.top-mobileGeom.t1.top)<=1&&mobileGeom.t1.left>mobileGeom.t0.right,'portrait cards should pair 2-up on mobile')
  await mp.locator('[data-sort=newest]').tap()
  assert.equal(await mp.locator('.title').first().textContent(),await mp.evaluate(()=>subset[0].title))
  await mp.fill('#search','wekly planners')
  await noOverflow()
  assert.equal(parseInt(await mp.textContent('#matches')),weekly.length)
  await mp.tap('#clearSearch')
  await mp.tap('[data-sort=popular]')
  await mp.locator('#pillStrip [data-filter=orientation][data-value=Portrait]').tap()
  await mp.locator('#pillStrip [data-filter=colour][data-value=iris]').tap()
  assert.equal(await mp.locator('#activeFilters .active-pill').count(),2)
  await noOverflow()
  await mp.locator('#filters').tap()
  assert(await mp.locator('#options').isVisible())
  await noOverflow()
  await mp.locator('[data-expand=series]').tap()
  assert.equal(await mp.locator('[data-expand=series]').getAttribute('aria-expanded'),'true')
  await noOverflow()
  await mp.locator('#search').fill('sidenote')
  assert.equal(await mp.locator('#grid article').count(),1)
  await mp.locator('#clearSearch').tap()
  assert.equal(await mp.inputValue('#search'),'')
  await mp.locator('#doneFilters').tap()
  assert(await mp.locator('#options').isHidden())
  await mp.close()

  // Retired template links redirect cleanly and migrate saved entries.
  const ap=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true})
  ap.on('pageerror',e=>errors.push(String(e)))
  await ap.goto(base)
  await ap.waitForSelector('#pillStrip .pill')
  await ap.evaluate(()=>{
    localStorage.setItem('wall27',JSON.stringify(['day-slip','watermark','verso']))
    localStorage.setItem('wall27-editions',JSON.stringify({'day-slip':'#design=day-slip&sheet=6&lang=ja',verso:'#design=verso&ink=carbon',watermark:'#design=watermark&ink=iris'}))
  })
  await ap.goto(new URL('calendars/day-slip/index.html#design=day-slip&size=letter&sheet=6&lang=ja',base).href)
  await ap.waitForSelector('#detail[open]')
  assert.deepEqual(await ap.evaluate(()=>[...selected]),['sidenote','verso'])
  assert.equal(await ap.evaluate(()=>editions.get('sidenote')),'#design=sidenote&sheet=6&lang=ja')
  assert.equal(await ap.evaluate(()=>editions.get('verso')),'#design=verso&ink=carbon')
  assert.deepEqual(await ap.evaluate(()=>[it.id,month,$('size').value,$('language').value]),['sidenote',6,'letter','ja'])
  await ap.close()

  assert.deepEqual(errors,[])
  console.log('Passed pill filter strip, multi-select styles/series, active pill tray, mobile and redirect checks.')
}finally{
  await browser.close()
}
