import { unstable_dev } from 'wrangler'
import { once } from 'node:events'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { WebSocket } from 'ws'

test('two concurrent readers, aggregation, validation and private data boundaries',async t=>{
  const app = await unstable_dev('index.js',{local:true,persist:false,port:0,logLevel:'error',experimental:{disableExperimentalWarning:true}})
  t.after(()=>app.stop())
  const headers = {Origin:'https://openstationery.pages.dev','Content-Type':'application/json'}
  const production=await app.fetch('/snapshot',{headers:{Origin:'https://openstationery.com'}})
  assert.equal(production.status,200)
  assert.equal((await app.fetch('/snapshot',{headers:{Origin:'https://www.openstationery.com'}})).status,200)
  assert.equal(production.headers.get('Access-Control-Allow-Origin'),'https://openstationery.com')
  assert.equal((await app.fetch('/snapshot',{headers:{Origin:'https://openstationery.com.example.org'}})).status,403)
  const post = data=>app.fetch('/downloads',{method:'POST',headers,body:JSON.stringify(data)})
  const sample = {design:'long-weekend',week:'sun',size:'a4',format:'single',ink:'#006348',sheet:2,mark:''}
  assert.equal((await app.fetch('/snapshot')).status,403)
  assert.equal((await app.fetch('/snapshot',{headers})).status,200)
  const connect = async ()=>{
    const socket=new WebSocket('ws://'+app.address+':'+app.port+'/live',{headers})
    const [initial]=await once(socket,'message')
    assert.deepEqual(JSON.parse(initial),{recent:[],history:[],savedHistory:[],editions:[],ranks:[],savedRanks:[],totalDownloads:0,totalSaves:0})
    t.after(()=>socket.terminate())
    return socket
  }
  const left=await connect(), right=await connect()
  for (const diff of [{design:'bad'},{size:'panorama'},{sheet:13},{ink:'name'},{design:'__proto__'},{week:'wed'},{format:'pack'}]) {
    assert.equal((await post({...sample,...diff})).status,400)
  }
  const count = (design=sample.design)=>app.fetch('/events',{method:'POST',headers,body:JSON.stringify({design,kind:'download'})})
  const privateUpdates = Promise.all([once(left,'message'),once(right,'message')])
  assert.deepEqual(await (await count('sidenote')).json(),{score:6,totalDownloads:1})
  for(const [text] of await privateUpdates){
    assert.deepEqual(JSON.parse(text),{recent:[],history:[{id:1,design:'sidenote'}],savedHistory:[],editions:[],ranks:[{design:'sidenote',n:1}],savedRanks:[],totalDownloads:1,totalSaves:0})
  }
  const both = Promise.all([once(left,'message'),once(right,'message')])
  await count()
  await both
  const updates = Promise.all([once(left,'message'),once(right,'message')])
  assert.equal((await post({...sample,notes:'private'})).status,204)
  for(const [text] of await updates){
    assert(!text.toString().includes('private'))
    assert.deepEqual(JSON.parse(text).editions,[{...sample,n:1}])
  }
  const jobs = await Promise.all([post(sample),post({...sample,ink:'carbon'})])
  assert(jobs.every(r=>r.status===204))
  await Promise.all([count(),count()])
  const state = await (await app.fetch('/snapshot',{headers})).json()
  assert.deepEqual(state.ranks,[{design:sample.design,n:3},{design:'sidenote',n:1}])
  assert.equal(state.totalDownloads,4)
  assert.equal(state.editions[0].n,2)
  assert.equal(state.recent.length,3)
})

test('weighted engagement scoring, validation and caching',async t=>{
  const app = await unstable_dev('index.js',{local:true,persist:false,port:0,logLevel:'error',experimental:{disableExperimentalWarning:true}})
  t.after(()=>app.stop())
  const headers = {Origin:'https://openstationery.com','Content-Type':'application/json'}
  const sendEvent = data=>app.fetch('/events',{method:'POST',headers,body:JSON.stringify(data)})
  for (const bad of [{design:'bad',kind:'click'},{design:'__proto__',kind:'click'},{design:'long-weekend',kind:'star'},{design:'long-weekend'}]) {
    assert.equal((await sendEvent(bad)).status,400)
  }
  assert.equal((await sendEvent({design:'sidenote',kind:'click',extra:'ignored'})).status,200)
  assert.equal((await sendEvent({design:'sidenote',kind:'click'})).status,200)
  assert.equal((await sendEvent({design:'sidenote',kind:'save'})).status,200)
  assert.equal((await sendEvent({design:'sidenote',kind:'download'})).status,200)
  assert.equal((await sendEvent({design:'blueprint-21',kind:'click'})).status,200)
  assert.equal((await sendEvent({design:'blueprint-21',kind:'save'})).status,200)
  const scoreRes = await app.fetch('/scores',{headers})
  assert.equal(scoreRes.status,200)
  assert.equal(scoreRes.headers.get('Cache-Control'),'no-store')
  const scoreBody = await scoreRes.json()
  assert.deepEqual(scoreBody.weights,{click:1,save:3,download:6})
  assert.equal(scoreBody.scores['sidenote'],11)
  assert.equal(scoreBody.scores['blueprint-21'],4)
  assert.equal(scoreBody.totalDownloads,1)
  assert(!JSON.stringify(scoreBody).includes('ignored'))
})

test('latest 100 designs, opt-in settings, compact gallery stream and lifetime totals',async t=>{
  const app = await unstable_dev('index.js',{local:true,persist:false,port:0,logLevel:'error',experimental:{disableExperimentalWarning:true}})
  t.after(()=>app.stop())
  const headers = {Origin:'https://openstationery.com','Content-Type':'application/json'}
  const socket = new WebSocket('ws://'+app.address+':'+app.port+'/ticker',{headers})
  t.after(()=>socket.terminate())
  assert.deepEqual(JSON.parse((await once(socket,'message'))[0]),{totalDownloads:0})
  const send = (i,design,settings)=>app.fetch('/events',{method:'POST',
    headers:{...headers,'CF-Connecting-IP':'192.0.2.'+i},body:JSON.stringify({design,kind:'download',settings})})
  const sample = {design:'long-weekend',week:'sun',size:'a4',format:'single',ink:'#006348',sheet:2,mark:''}
  assert.equal((await send(1,'sidenote',sample)).status,400)
  assert.equal((await send(1,'silverprint',{...sample,design:'silverprint'})).status,400)
  const next=once(socket,'message')
  assert.equal((await send(1,sample.design,sample)).status,200)
  assert.deepEqual(JSON.parse((await next)[0]),{totalDownloads:1,latest:{id:1,design:sample.design}})
  socket.terminate()
  for(let i=2;i<=103;i++){
    const res=i===103?await send(i,'sidenote'):await send(i,sample.design,{...sample,notes:'secret'})
    assert.equal(res.status,200)
  }
  const state=await (await app.fetch('/snapshot',{headers})).json()
  assert.equal(state.totalDownloads,103)
  assert.equal(state.history.length,100)
  assert.equal(state.recent.length,100)
  assert.equal(state.editions[0].n,102)
  assert.deepEqual(state.history[0],{id:103,design:'sidenote'})
  assert.equal(state.history[1].ink,sample.ink)
  assert.equal(state.history.at(-1).id,4)
  assert(!JSON.stringify(state).includes('secret'))
})

test('live saved stream, all-time saved rankings and 100-item save history cap',async t=>{
  const app = await unstable_dev('index.js',{local:true,persist:false,port:0,logLevel:'error',experimental:{disableExperimentalWarning:true}})
  t.after(()=>app.stop())
  const headers = {Origin:'https://openstationery.com','Content-Type':'application/json'}
  const live = new WebSocket('ws://'+app.address+':'+app.port+'/live',{headers})
  t.after(()=>live.terminate())
  await once(live,'message')
  const save = (i,design)=>app.fetch('/events',{method:'POST',headers:{...headers,'CF-Connecting-IP':'198.51.100.'+i},body:JSON.stringify({design,kind:'save'})})
  const firstUpdate = once(live,'message')
  assert.deepEqual(await (await save(1,'sidenote')).json(),{score:3,totalSaves:1})
  const liveMsg = JSON.parse((await firstUpdate)[0])
  assert.equal(liveMsg.totalSaves,1)
  assert.deepEqual(liveMsg.savedRanks,[{design:'sidenote',n:1}])
  assert.equal(liveMsg.savedHistory.length,1)
  assert.equal(liveMsg.savedHistory[0].design,'sidenote')
  assert.equal(typeof liveMsg.savedHistory[0].ts,'number')
  live.terminate()
  for(let i=2;i<=102;i++)assert.equal((await save(i,i===102?'blueprint-21':'sidenote')).status,200)
  const state = await (await app.fetch('/snapshot',{headers})).json()
  assert.equal(state.totalSaves,102)
  assert.equal(state.savedHistory.length,100)
  assert.equal(state.savedHistory[0].design,'blueprint-21')
  assert.equal(state.savedHistory[0].id,102)
  assert.equal(state.savedHistory.at(-1).id,3)
  assert.deepEqual(state.savedRanks,[{design:'sidenote',n:101},{design:'blueprint-21',n:1}])
})
