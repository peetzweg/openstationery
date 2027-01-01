import {readFile,readdir,stat} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'

const domain='https://openstationery.com/'
const xml=await readFile('docs/sitemap.xml','utf8')
const urls=[...xml.matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1])
const catalog=JSON.parse(await readFile('docs/templates.json','utf8'))
assert.equal(catalog.version,'1.2')
const templates=catalog.templates
assert.deepEqual(await readFile('LICENSE'),await readFile('docs/licenses/MIT.txt'))
assert.deepEqual(await readFile('LICENSES/CC-BY-4.0.txt'),await readFile('docs/licenses/CC-BY-4.0.txt'))
for(const icon of ['favicon.svg','favicon.ico','apple-touch-icon.png'])assert((await stat('docs/'+icon)).size>200)
const cards=new Set(),titles=new Set(),fingerprints=new Set()
for(const path of ['about/','brand/','privacy/','protocol/','calendars/','live/'])assert(urls.includes(domain+path))
const directory=await readFile('docs/calendars/index.html','utf8')
for(const t of templates){
  assert(urls.includes(domain+t.href))
  assert(directory.includes('href="'+t.href+'"'))
}
assert((await readFile('docs/robots.txt','utf8')).includes(domain+'sitemap.xml'))
assert(urls.length>=112)
assert.equal(new Set(urls).size,urls.length)
for(const url of urls){
  assert(url.startsWith(domain))
  const slug=url.slice(domain.length)
  const html=await readFile('docs/'+slug+'index.html','utf8')
  assert(!html.includes('@@')&&!html.includes('/*CATALOG*/'))
  const social=Object.fromEntries([...html.matchAll(/<meta (?:name|property)="(.*?)" content="(.*?)">/g)].map(m=>[m[1],m[2]]))
  const data=JSON.parse(html.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1])
  assert.equal(data.url,url)
  assert.equal(social['og:url'],url)
  assert(social['og:title']&&social.description&&social['og:image:alt'])
  assert(html.includes('<link rel="canonical" href="'+url+'">'))
  assert.equal(social['og:image'],social['twitter:image'])
  assert.equal(social['twitter:card'],'summary_large_image')
  assert(social['twitter:description'].length<=200,url)
  assert(html.includes('href="favicon.svg"')&&html.includes('href="apple-touch-icon.png"'),url)
  const image=social['og:image'].slice(domain.length)
  assert((await stat('docs/'+image)).size>5000)
  assert.equal(html.includes('Stationery or stationary?'),!slug)
  assert(!html.includes('peetzweg/stationery-studio'))
  assert(html.includes('src="metrics.js"'))
  assert(html.includes('src="stars.js"'))
  assert(html.includes('class="gh-stars"'))
  assert(!html.includes('src="https://analytics.466920160.xyz'))
  if(!slug){
    assert.equal(data.mainEntity.numberOfItems,templates.length)
    assert.equal(data.video.contentUrl,social['og:video'])
    assert.equal(data.video.thumbnailUrl[0],social['og:image'])
    assert.equal((await readFile('docs/stationery-2027.mp4')).toString('ascii',4,8),'ftyp')
  }
  if(slug==='brand/'){
    assert.equal(data.video.contentUrl,social['og:video'])
    assert.equal(data.video.thumbnailUrl[0],social['og:image'])
    assert.equal((await readFile('docs/brand/brand-morph.mp4')).toString('ascii',4,8),'ftyp')
    assert((await stat('docs/brand/openstationery-brand-kit.zip')).size>100000)
  }
  if(slug!=='calendars/'&&slug.startsWith('calendars/')){
    assert(html.includes('<base href="../../">'))
    assert.equal(image,'cards/'+slug.split('/')[1]+'.jpg')
    const t=templates.find(t=>t.href===slug)
    assert(t&&data.identifier===t.id)
    assert.equal(t.license,'CC-BY-4.0')
    assert.equal(t.licenseUrl,'https://creativecommons.org/licenses/by/4.0/')
    assert.equal(data.license,t.licenseUrl)
    assert.equal(data.creditText,t.attribution)
    assert(t.attribution.includes(url)&&t.attribution.includes(t.author.name)&&t.attribution.includes(t.licenseUrl))
    assert(html.includes('rel="license" href="'+t.licenseUrl+'"'))
    assert(html.includes('<h1>')&&html.includes('class="primary"')&&html.includes('src="'+t.cover+'"'))
    assert(!html.includes('id="grid"'))
    assert(html.includes('href="index.html#design='+t.id+'"'))
    for(const id of t.recommendations)assert(html.includes('href="calendars/'+id+'/"'))
    cards.add(image)
    fingerprints.add(createHash('sha256').update(await readFile('docs/'+image)).digest('hex'))
  }
  titles.add(social['og:title'])
}
assert.equal(titles.size,urls.length)
assert.equal(cards.size,templates.length)
assert.equal(fingerprints.size,templates.length)
const files=await readdir('docs',{recursive:true,withFileTypes:true})
assert(files.length<20000)
for(const f of files)if(f.isFile())assert((await stat(resolve(f.parentPath,f.name))).size<=25*1024**2,f.name)
console.log('Passed sitemap, canonical, Open Graph, video, card and Pages budget checks.')
