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
    assert.deepEqual(JSON.parse(initial),{recent:[],editions:[],ranks:[]})
    t.after(()=>socket.terminate())
    return socket
  }
  const left=await connect(), right=await connect()
  for (const diff of [{design:'bad'},{size:'panorama'},{sheet:13},{ink:'name'},{design:'__proto__'},{week:'wed'},{format:'pack'}]) {
    assert.equal((await post({...sample,...diff})).status,400)
  }
  const updates = Promise.all([once(left,'message'),once(right,'message')])
  assert.equal((await post({...sample,notes:'private'})).status,204)
  for(const [text] of await updates){
    assert(!text.toString().includes('private'))
    assert.deepEqual(JSON.parse(text).editions,[{...sample,n:1}])
  }
  const jobs = await Promise.all([post(sample),post({...sample,ink:'carbon'})])
  assert(jobs.every(r=>r.status===204))
  const state = await (await app.fetch('/snapshot',{headers})).json()
  assert.deepEqual(state.ranks,[{design:sample.design,n:3}])
  assert.equal(state.editions[0].n,2)
  assert.equal(state.recent.length,3)
})
