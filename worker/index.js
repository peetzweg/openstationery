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
    const live = (path === '/live' || path === '/ticker') && request.method === 'GET' && request.headers.get('Upgrade')?.toLowerCase() === 'websocket'
    const read = path === '/snapshot' && request.method === 'GET'
    const scores = path === '/scores' && request.method === 'GET'
    if (!post && !event && !live && !read && !scores) return reply(404,origin)
    const limit = post || event ? env.WRITES : env.READS
    const key = request.headers.get('CF-Connecting-IP') || 'local'
    if (!(await limit.limit({key})).success) return reply(429,origin)
    const room = env.COUNTER.getByName('2027')
    if (live) return room.fetch('https://room'+path,{headers:{Upgrade:'websocket'}})
    if (read) return Response.json(await room.snapshot(), {headers:reply(200,origin).headers})
    if (scores) return Response.json(await room.scores(), {headers:reply(200,origin).headers})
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
    let body
    try { body = JSON.parse(new TextDecoder().decode(data.subarray(0,offset))) }
    catch { return reply(400,origin) }
    if (event) {
      const hit = normalizeEvent(body)
      if (!hit) return reply(400,origin)
      let settings
      if (body.settings !== undefined) {
        settings = normalize(body.settings)
        if (hit.kind !== 'download' || !settings || settings.design !== hit.design || catalog.designs[hit.design].photo) return reply(400,origin)
      }
      return Response.json(await room.score(hit.design, hit.kind, settings), {headers:reply(200,origin).headers})
    }
    const job = normalize(body)
    if (!job || catalog.designs[job.design].photo) return reply(400,origin)
    await room.record(job)
    return reply(204,origin)
  }
}

export class PrintRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx,env)
    this.sql = ctx.storage.sql
    this.sql.exec('CREATE TABLE IF NOT EXISTS recent (id INTEGER PRIMARY KEY, ts INTEGER, job TEXT)')
    // Keep only the template ID for an anonymous print. A shared print can
    // also point to a timestamped edition. Import only the existing public rows.
    this.sql.exec('CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, design TEXT NOT NULL, shared INTEGER)')
    this.sql.exec('CREATE TABLE IF NOT EXISTS save_history (id INTEGER PRIMARY KEY, ts INTEGER NOT NULL, design TEXT NOT NULL)')
    this.sql.exec(`INSERT INTO history(design, shared)
      SELECT json_extract(job, '$.design'), id FROM recent
      WHERE NOT EXISTS (SELECT 1 FROM history) ORDER BY id`)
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
    const savedRanks = this.sql.exec('SELECT design, saves AS n FROM engagement WHERE saves > 0 ORDER BY saves DESC, design').toArray()
    const editions = this.sql.exec('SELECT * FROM editions ORDER BY n DESC, job LIMIT 10').toArray()
      .map(row=>({n:row.n,...JSON.parse(row.job)}))
    const totalDownloads = ranks.reduce((sum,row)=>sum+row.n,0)
    const totalSaves = savedRanks.reduce((sum,row)=>sum+row.n,0)
    const jobs = new Map(recent.map(row=>[row.id,row]))
    const history = this.sql.exec('SELECT * FROM history ORDER BY id DESC LIMIT 100').toArray()
      .map(row=>({...jobs.get(row.shared),id:row.id,design:row.design}))
    const savedHistory = this.sql.exec('SELECT id, ts, design FROM save_history ORDER BY id DESC LIMIT 100').toArray()
    return { recent, history, savedHistory, ranks, savedRanks, editions, totalDownloads, totalSaves }
  }
  ticker() {
    const totalDownloads = this.sql.exec('SELECT COALESCE(SUM(downloads),0) AS n FROM engagement').one().n
    const latest = this.sql.exec('SELECT id, design FROM history ORDER BY id DESC LIMIT 1').toArray()[0]
    return {totalDownloads,latest}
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
  score(design, kind, settings) {
    if (kind === 'click') {
      this.sql.exec('INSERT INTO engagement(design, clicks, saves, downloads) VALUES (?,1,0,0) ON CONFLICT(design) DO UPDATE SET clicks=clicks+1', design)
    } else if (kind === 'save') {
      this.ctx.storage.transactionSync(()=>{
        this.sql.exec('INSERT INTO engagement(design, clicks, saves, downloads) VALUES (?,0,1,0) ON CONFLICT(design) DO UPDATE SET saves=saves+1', design)
        this.sql.exec('INSERT INTO save_history(ts, design) VALUES (?,?)', Date.now(), design)
        this.sql.exec('DELETE FROM save_history WHERE id <= (SELECT max(id) FROM save_history) - 100')
      })
    } else {
      this.ctx.storage.transactionSync(()=>{
        this.sql.exec('INSERT INTO engagement(design, clicks, saves, downloads) VALUES (?,0,0,1) ON CONFLICT(design) DO UPDATE SET downloads=downloads+1', design)
        const shared = settings ? this.saveEdition(settings) : null
        this.sql.exec('INSERT INTO history(design,shared) VALUES (?,?)',design,shared)
        this.sql.exec('DELETE FROM history WHERE id <= (SELECT max(id) FROM history) - 100')
      })
    }
    const row = this.sql.exec('SELECT clicks, saves, downloads FROM engagement WHERE design = ?',design).one()
    const result = {score: row.clicks * WEIGHTS.click + row.saves * WEIGHTS.save + row.downloads * WEIGHTS.download}
    if (kind === 'save') {
      result.totalSaves = this.sql.exec('SELECT SUM(saves) AS n FROM engagement').one().n
      this.broadcast(false)
    } else if (kind === 'download') {
      result.totalDownloads = this.sql.exec('SELECT SUM(downloads) AS n FROM engagement').one().n
      this.broadcast(true)
    }
    return result
  }
  saveEdition(job) {
    const data = JSON.stringify(job)
    const {id} = this.sql.exec('INSERT INTO recent(ts,job) VALUES (?,?) RETURNING id',Date.now(),data).one()
    this.sql.exec('DELETE FROM recent WHERE id <= ?',id-100)
    this.sql.exec('INSERT INTO editions VALUES (?,1) ON CONFLICT(job) DO UPDATE SET n=n+1',data)
    return id
  }
  // Old clients submit shared settings separately after counting a download.
  record(job) {
    this.ctx.storage.transactionSync(()=>this.saveEdition(job))
    this.broadcast()
  }
  broadcast(includeTicker = true) {
    let full, compact
    for (const ws of this.ctx.getWebSockets()) {
      try {
        if (this.ctx.getTags(ws).includes('ticker')) {
          if (includeTicker) ws.send(compact ??= JSON.stringify(this.ticker()))
        } else ws.send(full ??= JSON.stringify(this.snapshot()))
      } catch { try { ws.close(1011,'Reconnect') } catch {} }
    }
  }
  fetch(request) {
    const [client,server] = Object.values(new WebSocketPair())
    const compact = new URL(request.url).pathname === '/ticker'
    this.ctx.acceptWebSocket(server,[compact?'ticker':'live'])
    server.send(JSON.stringify(compact?this.ticker():this.snapshot()))
    return new Response(null,{status:101,webSocket:client})
  }
  webSocketMessage(ws) { ws.close(1008,'Read only') }
  webSocketClose(ws) { ws.close(1000) }
  webSocketError(ws) { ws.close(1011,'Reconnect') }
}
