import {readFile,readdir,stat} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {resolve} from 'node:path'

const domain='https://openstationery.pages.dev/'
const xml=await readFile('docs/sitemap.xml','utf8')
const urls=[...xml.matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1])
const cards=new Set(),titles=new Set()
assert((await readFile('docs/robots.txt','utf8')).includes(domain+'sitemap.xml'))
assert(urls.length>=112)
assert.equal(new Set(urls).size,urls.length)
for(const url of urls){
  assert(url.startsWith(domain))
  const slug=url.slice(domain.length)
  const html=await readFile('docs/'+(slug==='archive'?'archive.html':slug+'index.html'),'utf8')
  assert(!html.includes('@@')&&!html.includes('/*CATALOG*/'))
  const social=Object.fromEntries([...html.matchAll(/<meta (?:name|property)="(.*?)" content="(.*?)">/g)].map(m=>[m[1],m[2]]))
  const data=JSON.parse(html.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1])
  assert.equal(data.url,url)
  assert.equal(social['og:url'],url)
  assert(social['og:title']&&social.description&&social['og:image:alt'])
  assert(html.includes('<link rel="canonical" href="'+url+'">'))
  assert.equal(social['og:image'],social['twitter:image'])
  const image=social['og:image'].slice(domain.length)
  assert((await stat('docs/'+image)).size>5000)
  assert.equal(html.includes('Stationery or stationary?'),!slug)
  assert(!html.includes('peetzweg/stationery-studio'))
  if(!slug){
    assert.equal(data.mainEntity.numberOfItems,urls.length-2)
    assert.equal(data.video.contentUrl,social['og:video'])
    assert.equal(data.video.thumbnailUrl[0],social['og:image'])
    assert.equal((await readFile('docs/stationery-2027.mp4')).toString('ascii',4,8),'ftyp')
  }
  if(slug.startsWith('calendars/')){
    assert(html.includes('<base href="../../">'))
    assert.equal(image,'cards/'+slug.split('/')[1]+'.jpg')
    cards.add(image)
  }
  titles.add(social['og:title'])
}
assert.equal(titles.size,urls.length)
assert.equal(cards.size,urls.length-2)
const files=await readdir('docs',{recursive:true,withFileTypes:true})
assert(files.length<20000)
for(const f of files)if(f.isFile())assert((await stat(resolve(f.parentPath,f.name))).size<=25*1024**2,f.name)
console.log('Passed sitemap, canonical, Open Graph, video, card and Pages budget checks.')
