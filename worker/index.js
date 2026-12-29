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
  if (format === 'digital' && !write || format === 'pack' && (kind === 'year' || kind === 'sheet')) return
  if (format === 'press' && (archive || size === 'panorama')) return
  if (typeof ink !== 'string' || (!['carbon','original','iris'].includes(ink) && !/^#[0-9a-f]{6}$/i.test(ink))) return
  if (archive && ink !== 'original') return
  if (size === 'native' ? !archive : !catalog.sizes.includes(size)) return
  if (size === 'panorama' && design !== 'relay') return
  if (week !== 'mon' && !(flex && week === 'sun')) return
  if (forms ? !['dot','tint','hatch'].includes(mark) : mark !== '') return
  if (format === 'single' && (kind === 'month' || kind === 'week')) {
    if (!Number.isInteger(sheet) || sheet < 1 || sheet > (kind === 'month' ? 12 : 53)) return
  } else if (sheet !== 0) return
  return {design, ink:ink.toLowerCase(), size, week, mark, format, sheet}
}

const WEIGHTS = { click: 1, save: 3, download: 6 }

function normalizeEvent(input) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) return
  const { design, kind } = input
  if (typeof design !== 'string' || !Object.hasOwn(catalog.designs, design)) return
  if (kind !== 'click' && kind !== 'save' && kind !== 'download') return
  return { design, kind }
}

function reply(code, origin, cache = 'no-store') {
  const headers = {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
    'Access-Control-Max-Age': '3600',
    'Cache-Control': cache, Vary: 'Origin',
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
    const event = path === '/events' && request.method === 'POST'
    const live = path === '/live' && request.method === 'GET' && request.headers.get('Upgrade')?.toLowerCase() === 'websocket'
    const read = path === '/snapshot' && request.method === 'GET'
    const scores = path === '/scores' && request.method === 'GET'
    if (!post && !event && !live && !read && !scores) return reply(404,origin)
    const limit = post || event ? env.WRITES : env.READS
    const key = request.headers.get('CF-Connecting-IP') || 'local'
    if (!(await limit.limit({key})).success) return reply(429,origin)
    const room = env.COUNTER.getByName('2027')
    if (live) return room.fetch('https://room/live',{headers:{Upgrade:'websocket'}})
    if (read) return Response.json(await room.snapshot(), {headers:reply(200,origin).headers})
    if (scores) return Response.json(await room.scores(), {headers:reply(200,origin).headers})
    if (!request.headers.get('Content-Type')?.toLowerCase().startsWith('application/json')) return reply(415,origin)
    if (!request.body) return reply(400,origin)
    const reader = request.body.getReader(), data = new Uint8Array(event ? 128 : 512)
    let offset = 0
    for (;;) {
      const {done,value} = await reader.read()
      if (done) break
      if (offset+value.length > data.length) { reader.cancel(); return reply(413,origin) }
      data.set(value,offset)
      offset += value.length
    }
    let body
    try { body = JSON.parse(new TextDecoder().decode(data.subarray(0,offset))) }
    catch { return reply(400,origin) }
    if (event) {
      const hit = normalizeEvent(body)
      if (!hit) return reply(400,origin)
      return Response.json(await room.score(hit.design, hit.kind), {headers:reply(200,origin).headers})
    }
    const job = normalize(body)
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
    this.sql.exec('CREATE TABLE IF NOT EXISTS engagement (design TEXT PRIMARY KEY, clicks INTEGER NOT NULL DEFAULT 0, saves INTEGER NOT NULL DEFAULT 0, downloads INTEGER NOT NULL DEFAULT 0)')
    try { this.sql.exec('ALTER TABLE engagement ADD COLUMN saves INTEGER NOT NULL DEFAULT 0') } catch {}
    const hasEngagement = this.sql.exec('SELECT 1 FROM engagement LIMIT 1').toArray().length > 0
    if (!hasEngagement) {
      this.sql.exec('INSERT OR IGNORE INTO engagement(design, clicks, saves, downloads) SELECT design, 0, 0, n FROM totals')
    }
  }
  snapshot() {
    const recent = this.sql.exec('SELECT * FROM recent ORDER BY id DESC').toArray()
      .map(row=>({id:row.id, ts:row.ts, ...JSON.parse(row.job)}))
    const ranks = this.sql.exec('SELECT design, downloads AS n FROM engagement WHERE downloads > 0 ORDER BY downloads DESC, design').toArray()
    const editions = this.sql.exec('SELECT * FROM editions ORDER BY n DESC, job LIMIT 10').toArray()
      .map(row=>({n:row.n,...JSON.parse(row.job)}))
    const totalDownloads = ranks.reduce((sum,row)=>sum+row.n,0)
    return { recent, ranks, editions, totalDownloads }
  }
  scores() {
    const rows = this.sql.exec('SELECT design, clicks, saves, downloads FROM engagement').toArray()
    const scores = {}
    let totalDownloads = 0
    for (const row of rows) {
      totalDownloads += row.downloads
      const value = row.clicks * WEIGHTS.click + row.saves * WEIGHTS.save + row.downloads * WEIGHTS.download
      if (value > 0) scores[row.design] = value
    }
    return { weights: WEIGHTS, scores, totalDownloads }
  }
  score(design, kind) {
    if (kind === 'click') {
      this.sql.exec('INSERT INTO engagement(design, clicks, saves, downloads) VALUES (?,1,0,0) ON CONFLICT(design) DO UPDATE SET clicks=clicks+1', design)
    } else if (kind === 'save') {
      this.sql.exec('INSERT INTO engagement(design, clicks, saves, downloads) VALUES (?,0,1,0) ON CONFLICT(design) DO UPDATE SET saves=saves+1', design)
    } else {
      this.sql.exec('INSERT INTO engagement(design, clicks, saves, downloads) VALUES (?,0,0,1) ON CONFLICT(design) DO UPDATE SET downloads=downloads+1', design)
    }
    const row = this.sql.exec('SELECT clicks, saves, downloads FROM engagement WHERE design = ?',design).one()
    const result = {score: row.clicks * WEIGHTS.click + row.saves * WEIGHTS.save + row.downloads * WEIGHTS.download}
    if (kind === 'download') {
      result.totalDownloads = this.sql.exec('SELECT SUM(downloads) AS n FROM engagement').one().n
      this.broadcast()
    }
    return result
  }
  // Sharing settings is independent. The event above already counted the download.
  record(job) {
    const data = JSON.stringify(job)
    this.ctx.storage.transactionSync(()=>{
      this.sql.exec('INSERT INTO recent(ts,job) VALUES (?,?)',Date.now(),data)
      this.sql.exec('DELETE FROM recent WHERE id <= (SELECT max(id) FROM recent) - 16')
      this.sql.exec('INSERT INTO editions VALUES (?,1) ON CONFLICT(job) DO UPDATE SET n=n+1',data)
    })
    this.broadcast()
  }
  broadcast() {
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
