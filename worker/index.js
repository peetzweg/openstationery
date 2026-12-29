import { DurableObject } from 'cloudflare:workers'
import catalog from './catalog.json'

// A short, closed vocabulary. Never forward request headers, query strings,
// filenames, note text, user IDs or arbitrary browser strings to storage.
function normalize(input) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) return
  const { design, ink, size, week, mark, format, sheet } = input
  if (typeof design !== 'string' || !Object.hasOwn(catalog.designs, design)) return
  const { kind, flex, write, forms } = catalog.designs[design]
  const archive = design.startsWith('archive/')
  if (!['pdf','press','digital','single','pack'].includes(format)) return
  if (format === 'digital' && !write || format === 'pack' && kind === 'year') return
  if (format === 'press' && (archive || size === 'panorama')) return
  if (typeof ink !== 'string' || (!['carbon','original','iris'].includes(ink) && !/^#[0-9a-f]{6}$/i.test(ink))) return
  if (archive && ink !== 'original') return
  if (size === 'native' ? !archive : !catalog.sizes.includes(size)) return
  if (size === 'panorama' && design !== 'relay') return
  if (week !== 'mon' && !(flex && week === 'sun')) return
  if (forms ? !['dot','tint','hatch'].includes(mark) : mark !== '') return
  if (format === 'single' && kind !== 'year') {
    if (!Number.isInteger(sheet) || sheet < 1 || sheet > (kind === 'month' ? 12 : 53)) return
  } else if (sheet !== 0) return
  return {design, ink:ink.toLowerCase(), size, week, mark, format, sheet}
}

function reply(code, origin) {
  const headers = {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
    'Access-Control-Max-Age': '3600',
    'Cache-Control': 'no-store', Vary: 'Origin',
  }
  return new Response(null, {status:code, headers})
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname
    const origin = request.headers.get('Origin')
    if (!env.ORIGINS.split(' ').includes(origin)) return new Response(null, {status:403})
    if (request.method === 'OPTIONS') return reply(204,origin)
    const post = path === '/downloads' && request.method === 'POST'
    const live = path === '/live' && request.method === 'GET' && request.headers.get('Upgrade')?.toLowerCase() === 'websocket'
    const read = path === '/snapshot' && request.method === 'GET'
    if (!post && !live && !read) return reply(404,origin)
    const limit = post ? env.WRITES : env.READS
    const key = request.headers.get('CF-Connecting-IP') || 'local'
    if (!(await limit.limit({key})).success) return reply(429,origin)
    const room = env.COUNTER.getByName('2027')
    if (live) return room.fetch('https://room/live',{headers:{Upgrade:'websocket'}})
    if (read) return Response.json(await room.snapshot(), {headers:reply(200,origin).headers})
    if (!request.headers.get('Content-Type')?.toLowerCase().startsWith('application/json')) return reply(415,origin)
    if (!request.body) return reply(400,origin)
    const reader = request.body.getReader(), data = new Uint8Array(512)
    let offset = 0
    for (;;) {
      const {done,value} = await reader.read()
      if (done) break
      if (offset+value.length > data.length) { reader.cancel(); return reply(413,origin) }
      data.set(value,offset)
      offset += value.length
    }
    let job
    try { job = normalize(JSON.parse(new TextDecoder().decode(data.subarray(0,offset)))) }
    catch { return reply(400,origin) }
    if (!job) return reply(400,origin)
    await room.record(job)
    return reply(204,origin)
  }
}

export class PrintRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx,env)
    this.sql = ctx.storage.sql
    this.sql.exec('CREATE TABLE IF NOT EXISTS recent (id INTEGER PRIMARY KEY, ts INTEGER, job TEXT)')
    this.sql.exec('CREATE TABLE IF NOT EXISTS totals (design TEXT PRIMARY KEY, n INTEGER NOT NULL)')
    this.sql.exec('CREATE TABLE IF NOT EXISTS editions (job TEXT PRIMARY KEY, n INTEGER NOT NULL)')
    this.sql.exec('CREATE INDEX IF NOT EXISTS popular ON editions(n DESC,job)')
  }
  snapshot() {
    const recent = this.sql.exec('SELECT * FROM recent ORDER BY id DESC').toArray()
      .map(row=>({id:row.id, ts:row.ts, ...JSON.parse(row.job)}))
    const ranks = this.sql.exec('SELECT * FROM totals ORDER BY n DESC, design').toArray()
    const editions = this.sql.exec('SELECT * FROM editions ORDER BY n DESC, job LIMIT 10').toArray()
      .map(row=>({n:row.n,...JSON.parse(row.job)}))
    return { recent, ranks, editions }
  }
  record(job) {
    const data = JSON.stringify(job)
    this.ctx.storage.transactionSync(()=>{
      this.sql.exec('INSERT INTO recent(ts,job) VALUES (?,?)',Date.now(),data)
      this.sql.exec('DELETE FROM recent WHERE id <= (SELECT max(id) FROM recent) - 16')
      this.sql.exec('INSERT INTO totals VALUES (?,1) ON CONFLICT(design) DO UPDATE SET n=n+1',job.design)
      this.sql.exec('INSERT INTO editions VALUES (?,1) ON CONFLICT(job) DO UPDATE SET n=n+1',data)
    })
    const clients = this.ctx.getWebSockets()
    if (!clients.length) return
    const text = JSON.stringify(this.snapshot())
    for (const ws of clients) {
      try { ws.send(text) } catch { ws.close(1011,'Reconnect') }
    }
  }
  fetch() {
    const [client,server] = Object.values(new WebSocketPair())
    this.ctx.acceptWebSocket(server)
    server.send(JSON.stringify(this.snapshot()))
    return new Response(null,{status:101,webSocket:client})
  }
  webSocketMessage(ws) { ws.close(1008,'Read only') }
  webSocketClose(ws,code,reason) { ws.close(code,reason) }
  webSocketError(ws) { ws.close(1011,'Reconnect') }
}
