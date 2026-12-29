import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFile,access} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {gunzipSync} from 'node:zlib'

const catalog=JSON.parse(await readFile('docs/templates.json','utf8'))
const ids=new Set(catalog.templates.map(t=>t.id))
assert.equal(ids.size,catalog.templates.length)
const translated=catalog.templates.filter(t=>t.languages.length>1)
const koCount=catalog.templates.filter(t=>t.languages.includes('ko')).length
const cjkLabels={ko:'월',ja:'月','zh-Hans':'月','zh-Hant':'月'}
const monthChecks={
  es:[['Enero','Ene'],['Febrero','Feb'],['Marzo','Mar'],['Abril','Abr'],['Mayo','May'],['Junio','Jun'],['Julio','Jul'],['Agosto','Ago'],['Septiembre','Sep'],['Octubre','Oct'],['Noviembre','Nov'],['Diciembre','Dic']],
  fr:[['Janvier','Jan'],['Février','Fév'],['Mars','Mar'],['Avril','Avr'],['Mai','Mai'],['Juin','Jun'],['Juillet','Jul'],['Août','Aoû'],['Septembre','Sep'],['Octobre','Oct'],['Novembre','Nov'],['Décembre','Déc']],
  de:[['Januar','Jan'],['Februar','Feb'],['März','Mär'],['April','Apr'],['Mai','Mai'],['Juni','Jun'],['Juli','Jul'],['August','Aug'],['September','Sep'],['Oktober','Okt'],['November','Nov'],['Dezember','Dez']],
  pt:[['Janeiro','Jan'],['Fevereiro','Fev'],['Março','Mar'],['Abril','Abr'],['Maio','Mai'],['Junho','Jun'],['Julho','Jul'],['Agosto','Ago'],['Setembro','Set'],['Outubro','Out'],['Novembro','Nov'],['Dezembro','Dez']],
  hi:[['जनवरी','जन'],['फ़रवरी','फ़र'],['मार्च','मार्च'],['अप्रैल','अप्रै'],['मई','मई'],['जून','जून'],['जुलाई','जुला'],['अगस्त','अग'],['सितंबर','सित'],['अक्टूबर','अक्टू'],['नवंबर','नवं'],['दिसंबर','दिस']],
}
const plate=async path=>JSON.parse(gunzipSync(Buffer.from((await readFile(path,'utf8')).split('"')[3],'base64')))
let checked=0
for(const t of catalog.templates){
  const c=t.capabilities
  assert(c.paper.includes(c.defaultPaper)&&c.paper.every(k=>catalog.paperMM[k]))
  assert.equal(t.recommendations.length,6)
  assert([...t.related,...t.recommendations].every(id=>id!==t.id&&ids.has(id)))
  assert(t.languages.every(l=>catalog.languages[l]))
  await access('docs/'+t.cover)
  await access('docs/'+t.href+'index.html')
  if(t.languages.length===1)continue
  for(const lang of t.languages.slice(1)){
    for(const ink of ['original','carbon','iris'])await access('docs/'+t.id+'/'+ink+'/cover-'+lang+'.webp')
    for(const start of c.weekStarts){
      for(let month=1;month<=t.sheets;month++){
        const suffix=(start==='sun'?'-sun':'')+(t.sheets===1?'':'-'+String(month).padStart(2,'0'))+'.js'
        const root='docs/'+t.id+'/art'
        const base=await plate(root+suffix)
        const local=await plate(root+'-'+lang+suffix)
        assert.deepEqual(local.fields,base.fields)
        const svg=local.svg||local.editions[0]
        assert(svg.includes('xml:lang="'+lang+'"'))
        const firstDay=new Date(Date.UTC(2026,11,28+(month-1)*7-(start==='sun'?1:0)))
        const expected=t.period==='week'?firstDay.getUTCFullYear()===2026?1:firstDay.getUTCMonth()+1:month
        if(cjkLabels[lang]){
          assert(svg.includes('aria-label="'+expected+cjkLabels[lang]+'"'),t.id+' '+lang)
          if(t.id!=='slipcase')assert(!/aria-label="[^"]*[a-zA-Z]/.test(svg),t.id+' untranslated label')
        }else{
          const [full,short]=monthChecks[lang][expected-1]
          const low=svg.toLowerCase()
          assert(low.includes(full.toLowerCase())||low.includes(short.toLowerCase()),t.id+' '+lang+' missing '+full)
          if(lang==='hi'&&t.id!=='slipcase')assert(!/aria-label="[^"]*[a-zA-Z]/.test(svg),t.id+' hi untranslated label')
        }
        checked++
      }
    }
  }
}
const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
try{
  const p=await browser.newPage({viewport:{width:375,height:812},hasTouch:true,isMobile:true})
  const base=pathToFileURL(resolve('docs/index.html')).href
  const errors=[]
  p.on('pageerror',err=>errors.push(String(err)))
  p.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')errors.push([req.url(),req.failure()])})
  p.setDefaultTimeout(7500)
  await p.goto(base)
  await p.click('#filters')
  await p.click('#languageFilter [data-value="ko"]')
  assert.equal(await p.evaluate(()=>subset.length),koCount)
  await p.click('#languageFilter [data-value="es"]')
  assert.equal(await p.evaluate(()=>subset.length),translated.filter(t=>t.languages.includes('es')).length)
  await p.click('#languageFilter [data-value="ko"]')
  await p.fill('#search','메모')
  assert.equal(await p.locator('#grid article').count(),translated.filter(t=>t.keywords.includes('메모')).length)
  await p.locator('#grid .title',{hasText:'Sidenote'}).click()
  assert.equal(await p.inputValue('#language'),'ko')
  assert((await p.url()).includes('lang=ko'))
  await p.click('#keep')
  assert((await p.evaluate(()=>editions.get('sidenote'))).includes('lang=ko'))
  await p.locator('#relations a').first().click()
  assert.equal(await p.inputValue('#language'),'ko')
  await p.goto(base+'#design=reservoir&sheet=5&week=sun&lang=zh-Hant')
  await p.reload()
  for(const [lang,sunday] of Object.entries({es:'Domingo',fr:'Dimanche',de:'Sonntag',pt:'Domingo',hi:'रविवार',ko:'일요일',ja:'日曜日','zh-Hans':'星期日','zh-Hant':'星期日'})){
    await p.selectOption('#language',lang)
    const result=await p.evaluate(async()=>{
      const [name,blob]=await press.download(ticket,'single')
      const svg=await blob.text()
      const doc=new DOMParser().parseFromString(svg,'image/svg+xml')
      const headers=Array.from(doc.querySelectorAll('g[aria-label]'),el=>el.getAttribute('aria-label'))
      return [name,headers[3],await press.preview(ticket)===svg,document.querySelector('#detail').scrollWidth<=document.querySelector('#detail').clientWidth]
    })
    assert(result[0].includes('-'+lang+'-sun-'))
    assert.deepEqual(result.slice(1),[sunday,true,true])
  }
  const pdf=await p.evaluate(async()=>{
    const [name,blob]=await press.download(ticket,'digital')
    const txt=await blob.text()
    return [name,txt.startsWith('%PDF'),(txt.match(/\/Type\s*\/Page\b/g)||[]).length,txt.includes('/AcroForm')]
  })
  assert(pdf[0].includes('zh-Hant'))
  assert.deepEqual(pdf.slice(1),[true,12,true])
  await p.goto(base+'#design=linefeed&lang=ko')
  await p.reload()
  assert(await p.locator('#languageLabel').isHidden())
  assert.equal(await p.evaluate(()=>ticket.lang),'en')
  assert.deepEqual(errors,[])
  console.log(checked,'translated plates, links, related sheets, saved language, SVG and fillable PDF passed.')
}finally{await browser.close()}
