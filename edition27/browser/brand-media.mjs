/**
 * Generate 60fps eased-cadence Brand OG video, vertical 9:16 Reels/TikTok editions,
 * Brand OG card, and press-ready studio mockup stills using the single-line Open Helix.
 */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {mkdir, readFile, writeFile} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const outDir = resolve('docs/brand')
const pressDir = resolve('docs/brand/press')
const posterDir = resolve('docs/brand/posters')
await mkdir(outDir, {recursive: true})
await mkdir(pressDir, {recursive: true})
await mkdir(posterDir, {recursive: true})
await mkdir(resolve('docs/cards'), {recursive: true})

const brandOnly = process.argv.includes('--brand-only')
const brandFontCss = await readFile(resolve('edition27/browser/brand-fonts.css'), 'utf8')

function encodeJpegPipe(outPath, fps, width, height, crf = 22) {
  const args = [
    '-hide_banner', '-loglevel', 'error', '-y',
    '-f', 'image2pipe', '-framerate', String(fps), '-vcodec', 'mjpeg', '-i', '-',
    '-vf', `scale=${width}:${height}:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p`,
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-vcodec', 'libx264', '-preset', 'medium', '-crf', String(crf),
    '-an', '-movflags', '+faststart', outPath
  ]
  const enc = spawn('ffmpeg', args, {stdio: ['pipe', 'ignore', 'inherit']})
  return {enc, done: once(enc, 'close')}
}

async function runPipe(page, evalName, totalFrames, enc, done, label) {
  for (let i = 0; i < totalFrames; i++) {
    const b64 = await page.evaluate(([fn, idx, n]) => window[fn](idx, n), [evalName, i, totalFrames])
    if (!enc.stdin.write(Buffer.from(b64, 'base64'))) await once(enc.stdin, 'drain')
    if (i > 0 && i % 120 === 0) console.log(`  ${label}: ${i}/${totalFrames}`)
  }
  enc.stdin.end()
  const [code] = await done
  if (code) throw new Error(`ffmpeg failed for ${label} (exit ${code})`)
  console.log(`  ${label}: done (${totalFrames} frames)`)
}

const browser = await chromium.launch(process.env.CHROME ? {executablePath: process.env.CHROME} : {channel: 'chrome'})
try {
  const page = await browser.newPage({viewport: {width: 1440, height: 900}})
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  await page.waitForSelector('#grid article')
  await page.addStyleTag({content: brandFontCss})

  const deskPortrait = 'data:image/webp;base64,' + (await readFile(resolve('docs/desk-portrait.webp'))).toString('base64')
  const deskLandscape = 'data:image/webp;base64,' + (await readFile(resolve('docs/desk-landscape.webp'))).toString('base64')

  await page.evaluate(async ({deskPortrait, deskLandscape}) => {
    const fontSpecs = [
      '48px BrandCooperItalic', '46px BrandCooperBold', '36px BrandInterRegular', '44px BrandInterBold',
      '39px BrandPlexMono', '41px BrandBodoni', '50px BrandBodoniItalic', '40px BrandArchivoBlack',
      '52px BrandBarlowCondensed', '43px BrandBagelFat', '51px BrandKalam',
      '700 84px Inter', '600 28px Inter', '500 20px Plex', '600 22px Plex', '68px Cooper'
    ]
    await Promise.all(fontSpecs.map(s => document.fonts.load(s)))

    const loadImg = async src => { const im = new Image(); im.src = src; await im.decode(); return im }
    const renderPlate = async (slug, targetW, opts = {}) => {
      const item = items.find(v => v.id === slug)
      const size = opts.size || item.wall
      const dims = item.landscape ? [...papers[size]].reverse() : papers[size]
      const job = {
        attribution: item.attribution, author: item.author.name,
        lang: opts.lang || 'en', photos: null, sheetSpec: item.sheetSpec || null,
        slug: item.id, title: item.title, dims, size,
        set: item.kind === 'month' || item.kind === 'week',
        pages: item.kind === 'week' ? 53 : 12, roll: false, page: opts.page || 1,
        extra: opts.extra || '', ink: opts.ink || 'original',
        first: opts.first || 0
      }
      const svg = await window.Stationery.preview(job)
      const blob = new Blob([svg], {type: 'image/svg+xml'})
      const url = URL.createObjectURL(blob)
      try {
        const im = await loadImg(url)
        const h = Math.round(targetW * dims[1] / dims[0])
        const c = document.createElement('canvas')
        c.width = targetW; c.height = h
        const ctx = c.getContext('2d', {alpha: false})
        ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, targetW, h)
        ctx.drawImage(im, 0, 0, targetW, h)
        return c
      } finally { URL.revokeObjectURL(url) }
    }

    // Single continuous 5-loop ballpoint-pen Open Helix path with defined open start and end
    const TAU = Math.PI * 2
    function buildHelixPoints(opts = {}) {
      const {samples = 360, rx = 3.55, ryBase = 7.4, ryAmp = 4.1, angleDeg = 20, wobble = 0} = opts
      const rot = angleDeg * Math.PI / 180, cosR = Math.cos(rot), sinR = Math.sin(rot)
      const pts = []
      for (let i = 0; i <= samples; i++) {
        const s = i / samples
        const theta = s * 4.62 * TAU + Math.PI * 0.72
        let cx = 6.6 + 18.6 * s
        let ry = ryBase + ryAmp * Math.sin(Math.PI * s)
        if (wobble) {
          ry += wobble * Math.sin(s * 17.3)
          cx += wobble * 0.35 * Math.cos(s * 11.7)
        }
        const lx = rx * Math.cos(theta), ly = ry * Math.sin(theta)
        pts.push([cx + lx * cosR - ly * sinR, 16 + lx * sinR + ly * cosR])
      }
      return pts
    }

    const HELIX_CACHE = {
      classic:   buildHelixPoints(),
      swiss:     buildHelixPoints({rx: 3.45, angleDeg: 14}),
      terminal:  buildHelixPoints(),
      didone:    buildHelixPoints({rx: 3.7, angleDeg: 22}),
      heavy:     buildHelixPoints({rx: 3.55, ryBase: 7.3, ryAmp: 3.8, angleDeg: 18}),
      timetable: buildHelixPoints({rx: 2.7, ryBase: 7.8, ryAmp: 4.2, angleDeg: 11}),
      sticker:   buildHelixPoints({rx: 3.6, ryBase: 7.2, ryAmp: 3.7, angleDeg: 21}),
      pen:       buildHelixPoints({rx: 3.55, angleDeg: 21, wobble: 0.55}),
      blueprint: buildHelixPoints(),
      riso:      buildHelixPoints(),
    }

    function strokePts(ctx, pts, color, lw, dash = null, offset = 0, alpha = 1, dx = 0, dy = 0) {
      ctx.save()
      ctx.translate(dx, dy)
      ctx.globalAlpha = alpha
      ctx.strokeStyle = color
      ctx.lineWidth = lw
      ctx.lineCap = 'round'
      ctx.lineJoin = 'round'
      if (dash) { ctx.setLineDash(dash); ctx.lineDashOffset = offset }
      ctx.beginPath()
      ctx.moveTo(pts[0][0], pts[0][1])
      for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1])
      ctx.stroke()
      ctx.restore()
    }

    // 10 single-ink voices (zero two-color splits!)
    const VERSIONS = [
      {id:'01', name:'Cobalt Classic', font:'Cooper Bold Italic', bg:'#073fce', fg:'#fffdf4', mode:'classic',
       style:'48px BrandCooperItalic', text:'Open Stationery', track:-1.5, yOff:0},
      {id:'02', name:'Swiss Grid', font:'Inter Bold', bg:'#ffffff', fg:'#111214', mode:'swiss',
       style:'44px BrandInterBold', text:'Open Stationery', track:-1.5, yOff:0},
      {id:'03', name:'Paper Terminal', font:'IBM Plex Mono', bg:'#f4f3ee', fg:'#16191d', mode:'terminal', pattern:'dots',
       style:'39px BrandPlexMono', text:'OPEN STATIONERY', track:-0.8, yOff:0},
      {id:'04', name:'Didone Folio', font:'Bodoni Moda + Italic', bg:'#faf6ee', fg:'#691b2e', mode:'didone',
       parts:[{style:'41px BrandBodoni', text:'OPEN', track:2.0}, {style:'50px BrandBodoniItalic', text:' Stationery', track:-0.6}], yOff:0},
      {id:'05', name:'Heavy Poster', font:'Archivo Black', bg:'#ffd24c', fg:'#0c0c0d', mode:'heavy',
       style:'39.5px BrandArchivoBlack', text:'Open Stationery', track:-1.4, yOff:0},
      {id:'06', name:'Railway Timetable', font:'Barlow Condensed', bg:'#f5f7f3', fg:'#0c593c', mode:'timetable',
       style:'52px BrandBarlowCondensed', text:'OPEN STATIONERY', track:3.8, yOff:1},
      {id:'07', name:'Sticker Press', font:'Bagel Fat One', bg:'#fff7ea', fg:'#e03c28', mode:'sticker',
       style:'42.5px BrandBagelFat', text:'Open Stationery', track:-0.2, yOff:0},
      {id:'08', name:'Ballpoint Note', font:'Kalam', bg:'#fcfbf6', fg:'#1842b3', mode:'pen', pattern:'bluedots',
       style:'51px BrandKalam', text:'Open Stationery', track:-0.4, yOff:3},
      {id:'09', name:'Blueprint Plotter', font:'Inter Regular', bg:'#0b2b73', fg:'#eef5ff', mode:'blueprint', pattern:'grid',
       style:'36px BrandInterRegular', text:'OPEN STATIONERY', track:3.1, yOff:0},
      {id:'10', name:'Riso Letterpress', font:'Cooper Bold', bg:'#f6f1e6', fg:'#073fce', mode:'riso',
       style:'46.5px BrandCooperBold', text:'Open Stationery', track:-1.3, yOff:0},
    ]

    const mCanvas = document.createElement('canvas')
    const mCtx = mCanvas.getContext('2d')
    function measureVersion(v) {
      if (v.parts) {
        let total = 0
        for (const p of v.parts) {
          mCtx.font = p.style
          mCtx.letterSpacing = (p.track || 0) + 'px'
          total += mCtx.measureText(p.text).width
        }
        return total
      }
      mCtx.font = v.style
      mCtx.letterSpacing = (v.track || 0) + 'px'
      return mCtx.measureText(v.text).width
    }
    for (const v of VERSIONS) v.scale = 388 / measureVersion(v)

    function drawHelix(ctx, mode, x, y, size, fg, cutout) {
      const s = size / 32
      const pts = HELIX_CACHE[mode]
      ctx.save()
      ctx.translate(x, y)
      ctx.scale(s, s)
      if (mode === 'classic') strokePts(ctx, pts, fg, 1.9)
      else if (mode === 'swiss') strokePts(ctx, pts, fg, 2.05)
      else if (mode === 'terminal') strokePts(ctx, pts, fg, 1.75, [0.45, 2.4])
      else if (mode === 'didone') {
        strokePts(ctx, pts, fg, 0.92)
        strokePts(ctx, pts, fg, 2.15, [13, 29], 4)
      } else if (mode === 'heavy') strokePts(ctx, pts, fg, 2.55)
      else if (mode === 'timetable') strokePts(ctx, pts, fg, 1.95)
      else if (mode === 'sticker') {
        strokePts(ctx, pts, fg, 3.45)
        strokePts(ctx, pts, cutout, 1.05)
      } else if (mode === 'pen') strokePts(ctx, pts, fg, 1.55)
      else if (mode === 'blueprint') {
        ctx.save()
        ctx.strokeStyle = fg; ctx.globalAlpha = 0.35; ctx.lineWidth = 0.6; ctx.setLineDash([1.5, 1.5])
        ctx.beginPath(); ctx.moveTo(0, 16); ctx.lineTo(32, 16); ctx.moveTo(16, 1); ctx.lineTo(16, 31); ctx.stroke()
        ctx.restore()
        strokePts(ctx, pts, fg, 1.08)
      } else if (mode === 'riso') {
        strokePts(ctx, pts, fg, 2.1, null, 0, 0.28, 1.6, 0.95)
        strokePts(ctx, pts, fg, 2.1)
      }
      ctx.restore()
    }

    function drawPattern(ctx, w, h, pattern) {
      if (pattern === 'dots' || pattern === 'bluedots') {
        ctx.fillStyle = pattern === 'dots' ? 'rgba(22,25,29,0.12)' : 'rgba(26,70,184,0.17)'
        const step = pattern === 'dots' ? 22 : 26
        for (let y = step; y < h; y += step)
          for (let x = step; x < w; x += step) ctx.fillRect(x, y, 2, 2)
      } else if (pattern === 'grid') {
        ctx.strokeStyle = 'rgba(232,243,255,0.08)'; ctx.lineWidth = 1
        ctx.beginPath()
        for (let x = 0; x < w; x += 36) { ctx.moveTo(x, 0); ctx.lineTo(x, h) }
        for (let y = 0; y < h; y += 36) { ctx.moveTo(0, y); ctx.lineTo(w, y) }
        ctx.stroke()
      }
    }

    function drawLockup(ctx, v, cx, cy, S, fg, cutout) {
      ctx.save()
      ctx.translate(cx - 236 * S, cy - 34 * S)
      ctx.scale(S, S)
      drawHelix(ctx, v.mode, 1, 6, 56, fg, cutout)
      ctx.save()
      ctx.translate(74, 34 + (v.yOff || 0))
      ctx.scale(v.scale, v.scale)
      ctx.textBaseline = 'middle'
      ctx.fillStyle = fg
      if (v.parts) {
        let x = 0
        for (const p of v.parts) {
          ctx.font = p.style
          ctx.letterSpacing = (p.track || 0) + 'px'
          ctx.fillText(p.text, x, 0)
          x += ctx.measureText(p.text).width
        }
      } else {
        ctx.font = v.style
        ctx.letterSpacing = (v.track || 0) + 'px'
        ctx.fillText(v.text, 0, 0)
      }
      ctx.restore()
      ctx.restore()
    }

    function buildGrain() {
      const g = document.createElement('canvas'); g.width = 256; g.height = 256
      const gx = g.getContext('2d')
      const img = gx.createImageData(256, 256); const d = img.data
      let seed = 424242
      const rand = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296 }
      for (let i = 0; i < d.length; i += 4) {
        const v = 247 + (rand() - 0.5) * 14
        d[i] = v; d[i+1] = v - 1; d[i+2] = v - 5; d[i+3] = 255
      }
      gx.putImageData(img, 0, 0)
      return g
    }
    const grain = buildGrain()

    // =========================================================================
    // EASED NON-LINEAR AMO MOMENTUM TIMELINE (600 frames = 10.0s @ 60fps)
    // Accelerates out of hero rests, whips through typefaces, eases to a stop!
    // =========================================================================
    // Each step: [versionIndex, frames, groundMode ('pal'|'paper'|'cobalt')]
    const MORPH_TIMELINE = [
      // Phrase 1: Hold on 01 Cobalt Classic, then accelerate & decelerate into 05 Heavy Poster
      [0, 68, 'pal'],    // 1.13s hero breath on Cobalt Classic
      [1, 18, 'paper'],  // kick off
      [2, 12, 'paper'],  // faster
      [3,  8, 'paper'],  // peak flurry
      [6,  7, 'paper'],
      [7,  7, 'paper'],
      [8,  9, 'paper'],
      [9, 13, 'paper'],  // slowing down
      [4, 20, 'paper'],
      [4, 62, 'pal'],    // 1.03s landing breath on Heavy Poster (Signal Gold!)

      // Phrase 2: Accelerate through palettes -> land on 04 Didone Folio
      [5, 18, 'pal'],
      [6, 12, 'pal'],
      [7,  8, 'pal'],
      [8,  7, 'pal'],
      [9,  7, 'pal'],
      [1,  9, 'pal'],
      [2, 13, 'pal'],
      [3, 66, 'pal'],    // 1.10s landing breath on Didone Folio

      // Phrase 3: Kinetic Cobalt/Blueprint burst -> land on 09 Blueprint Plotter -> whip home to 01!
      [8, 56, 'pal'],    // 0.93s Blueprint Plotter
      [9, 16, 'cobalt'],
      [7, 11, 'cobalt'],
      [6,  8, 'cobalt'],
      [5,  7, 'cobalt'],
      [4,  7, 'cobalt'],
      [3,  8, 'cobalt'],
      [2, 11, 'cobalt'],
      [1, 16, 'cobalt'],
      [0, 96, 'pal'],    // settle cleanly back on 01 Cobalt Classic -> seamless loop!
    ]
    // Verify sum = 600 frames
    const TOTAL_MORPH = MORPH_TIMELINE.reduce((s, x) => s + x[1], 0)
    const FRAME_MAP = []
    for (const [vIdx, dur, mode] of MORPH_TIMELINE) {
      for (let k = 0; k < dur; k++) FRAME_MAP.push([vIdx, mode])
    }

    function resolveMorph(i) {
      const [vIdx, mode] = FRAME_MAP[i % TOTAL_MORPH]
      const v = VERSIONS[vIdx]
      if (mode === 'paper') return {v, bg: '#f6f5f0', fg: '#073fce', pat: null}
      if (mode === 'cobalt') return {v, bg: '#073fce', fg: '#fffdf4', pat: null}
      return {v, bg: v.bg, fg: v.fg, pat: v.pattern}
    }

    // =========================================================================
    // 1. BRAND OG CARD (1200x630 -> docs/cards/page-brand.jpg)
    // =========================================================================
    window.renderBrandCard = () => {
      const hi = document.createElement('canvas'); hi.width = 2400; hi.height = 1260
      const c = hi.getContext('2d', {alpha: false}); c.scale(2, 2); c.imageSmoothingQuality = 'high'
      const BLUE = '#073fce', CREAM = '#fffdf4', GOLD = '#ffd24c'
      c.fillStyle = BLUE; c.fillRect(0, 0, 1200, 630)

      const show = [VERSIONS[1], VERSIONS[4], VERSIONS[3], VERSIONS[8], VERSIONS[6], VERSIONS[5]]
      const rx = 596, rw = 556, rh = 82, gap = 14, startY = 34
      show.forEach((v, idx) => {
        const y = startY + idx * (rh + gap)
        c.save()
        c.shadowBlur = 22; c.shadowOffsetY = 8; c.shadowColor = 'rgba(2,10,48,0.34)'
        c.fillStyle = v.bg
        c.beginPath(); c.roundRect(rx, y, rw, rh, 10); c.fill()
        c.shadowColor = 'transparent'
        c.clip()
        if (v.pattern) drawPattern(c, 1200, 630, v.pattern)
        drawLockup(c, v, rx + rw / 2, y + rh / 2, 0.92, v.fg, v.bg)
        c.restore()
      })

      c.fillStyle = 'rgba(255,253,244,0.78)'
      c.font = '500 14px Plex'; c.letterSpacing = '1.4px'
      c.fillText('OPENSTATIONERY.COM/BRAND', 52, 54)
      c.fillStyle = 'rgba(255,253,244,0.22)'
      c.fillRect(52, 70, 496, 1.2)

      drawHelix(c, 'classic', 46, 104, 118, CREAM, BLUE)

      c.fillStyle = CREAM
      c.font = '700 84px Inter'; c.letterSpacing = '-4.5px'
      c.fillText('Brand &', 50, 314)
      c.fillText('Press Kit', 50, 394)

      c.fillStyle = 'rgba(255,253,244,0.24)'
      c.fillRect(52, 434, 496, 1.2)

      c.fillStyle = GOLD
      c.font = '600 17px Plex'; c.letterSpacing = '1.2px'
      c.fillText('ONE OPEN LINE · TEN VOICES', 52, 476)

      c.fillStyle = CREAM
      c.font = '500 17px Plex'; c.letterSpacing = '0.7px'
      c.fillText('OUTLINED SVGS · PNGS · 60 FPS REELS', 52, 510)

      c.fillStyle = 'rgba(255,253,244,0.76)'
      c.font = '500 15px Plex'; c.letterSpacing = '0.8px'
      c.fillText('OPEN SOURCE · READY FOR PRESS & BLOGS · CC BY 4.0', 52, 544)

      const out = document.createElement('canvas'); out.width = 1200; out.height = 630
      const o = out.getContext('2d', {alpha: false}); o.imageSmoothingQuality = 'high'
      o.drawImage(hi, 0, 0, 1200, 630)
      return out.toDataURL('image/jpeg', 0.94).split(',')[1]
    }

    // =========================================================================
    // 2. BRAND MORPH OG VIDEO (1440x756 @ 60fps, 600 frames, eased momentum!)
    // =========================================================================
    const morphW = document.createElement('canvas'); morphW.width = 1440; morphW.height = 756
    const mwCtx = morphW.getContext('2d', {alpha: false}); mwCtx.imageSmoothingQuality = 'high'
    window.brandMorphWide = (i) => {
      const st = resolveMorph(i)
      mwCtx.fillStyle = st.bg; mwCtx.fillRect(0, 0, 1440, 756)
      if (st.pat) drawPattern(mwCtx, 1440, 756, st.pat)
      drawLockup(mwCtx, st.v, 720, 368, 2.22, st.fg, st.bg)
      mwCtx.save()
      mwCtx.fillStyle = st.fg; mwCtx.globalAlpha = 0.56
      mwCtx.font = '500 18px BrandPlexMono'; mwCtx.letterSpacing = '1.8px'
      mwCtx.textAlign = 'left'; mwCtx.fillText(`${st.v.id} / 10  ·  ${st.v.name.toUpperCase()}`, 56, 704)
      mwCtx.textAlign = 'right'; mwCtx.fillText('OPENSTATIONERY.COM/BRAND', 1384, 704)
      mwCtx.restore()
      return morphW.toDataURL('image/jpeg', 0.94).split(',')[1]
    }

    // =========================================================================
    // 3. BRAND MORPH VERTICAL (1080x1920 @ 60fps, 600 frames, eased momentum!)
    // =========================================================================
    const morphV = document.createElement('canvas'); morphV.width = 1080; morphV.height = 1920
    const mvCtx = morphV.getContext('2d', {alpha: false}); mvCtx.imageSmoothingQuality = 'high'
    window.brandMorphVert = (i) => {
      const st = resolveMorph(i)
      mvCtx.fillStyle = st.bg; mvCtx.fillRect(0, 0, 1080, 1920)
      if (st.pat) drawPattern(mvCtx, 1080, 1920, st.pat)
      drawLockup(mvCtx, st.v, 540, 930, 1.98, st.fg, st.bg)
      mvCtx.save()
      mvCtx.fillStyle = st.fg; mvCtx.globalAlpha = 0.62
      mvCtx.font = '500 22px BrandPlexMono'; mvCtx.letterSpacing = '2.4px'
      mvCtx.textAlign = 'center'
      mvCtx.fillText('OPEN-SOURCE PRINT LIBRARY', 540, 310)
      mvCtx.fillText(`${st.v.id} / 10  ·  ${st.v.name.toUpperCase()}`, 540, 1140)
      mvCtx.globalAlpha = 0.45
      mvCtx.font = '500 18px BrandPlexMono'; mvCtx.letterSpacing = '1.8px'
      mvCtx.fillText(st.v.font.toUpperCase(), 540, 1178)
      mvCtx.globalAlpha = 0.62
      mvCtx.fillText('OPENSTATIONERY.COM', 540, 1610)
      mvCtx.restore()
      return morphV.toDataURL('image/jpeg', 0.93).split(',')[1]
    }

    // =========================================================================
    // 4. VERTICAL LAUNCH REEL (1080x1920 @ 60fps, continuous single-line Open Helix trace!)
    // =========================================================================
    const ease = x => x * x * (3 - 2 * x)
    const launchPlates = {
      bp_en: await renderPlate('blueprint-21', 1200),
      dw_en: await renderPlate('date-wheel', 1200),
      dw_fr: await renderPlate('date-wheel', 1200, {lang: 'fr'}),
      dw_ja: await renderPlate('date-wheel', 1200, {lang: 'ja'}),
      dw_hi: await renderPlate('date-wheel', 1200, {lang: 'hi'}),
      db_en: await renderPlate('daybook', 1200),
      db_sun: await renderPlate('daybook', 1200, {first: 6}),
      sn_orig: await renderPlate('sidenote', 900, {size: 'a5'}),
      sn_ter: await renderPlate('sidenote', 900, {size: 'a5', ink: 'terracotta'}),
      sn_for: await renderPlate('sidenote', 900, {size: 'a5', ink: 'forest'}),
      car: await renderPlate('carriage', 900),
      par: await renderPlate('parallel', 1100),
    }
    const lv = document.createElement('canvas'); lv.width = 1080; lv.height = 1920
    const lvCtx = lv.getContext('2d', {alpha: false}); lvCtx.imageSmoothingQuality = 'high'
    const helixPts = HELIX_CACHE.classic

    function drawTraceHelix(ctx, x, y, scale, startU, endU, color) {
      const i0 = Math.max(0, Math.floor(startU * (helixPts.length - 1)))
      const i1 = Math.min(helixPts.length - 1, Math.ceil(endU * (helixPts.length - 1)))
      if (i1 <= i0) return
      ctx.save()
      ctx.translate(x, y); ctx.scale(scale, scale)
      ctx.strokeStyle = color; ctx.lineWidth = 1.9; ctx.lineCap = 'round'; ctx.lineJoin = 'round'
      ctx.beginPath()
      ctx.moveTo(helixPts[i0][0], helixPts[i0][1])
      for (let k = i0 + 1; k <= i1; k++) ctx.lineTo(helixPts[k][0], helixPts[k][1])
      ctx.stroke()
      ctx.restore()
    }

    const slides = [
      {kicker: 'OPEN SOURCE · CC BY 4.0', title: ['Print-ready', '2027 stationery.']},
      {kicker: '10 PRINT LANGUAGES', title: ['Switch languages', 'right on the sheet.']},
      {kicker: 'CUSTOM INKS', title: ['Match your pen,', 'paper or printer.']},
      {kicker: 'MON OR SUN · PDF + SVG', title: ['Zero accounts.', 'Runs in browser.']},
    ]
    window.launchVert = (i, n) => {
      const t = i / n
      const BLUE = '#073fce', CREAM = '#fffdf4', GOLD = '#ffd24c'
      lvCtx.fillStyle = BLUE; lvCtx.fillRect(0, 0, 1080, 1920)

      const langPlate = t < 0.30 ? launchPlates.dw_en : t < 0.38 ? launchPlates.dw_fr : t < 0.45 ? launchPlates.dw_ja : launchPlates.dw_hi
      const inkPlate = t < 0.54 ? launchPlates.sn_orig : t < 0.64 ? launchPlates.sn_ter : launchPlates.sn_for
      const weekPlate = t < 0.78 ? launchPlates.db_en : launchPlates.db_sun

      const rowA = [launchPlates.bp_en, langPlate, weekPlate, launchPlates.par]
      const rowB = [inkPlate, launchPlates.car, launchPlates.bp_en, langPlate]
      lvCtx.save()
      lvCtx.beginPath(); lvCtx.rect(0, 740, 1080, 1040); lvCtx.clip()
      lvCtx.translate(540, 1260); lvCtx.rotate(-0.07)
      const drawRow = (arr, y, h, dir) => {
        const gap = 22
        const widths = arr.map(im => Math.round(h * im.width / im.height))
        const cycle = widths.reduce((s, w) => s + w + gap, 0)
        const off = ((t * cycle * dir) % cycle + cycle) % cycle
        for (let rep = -1; rep <= 1; rep++) {
          let x = -700 + rep * cycle - off
          for (let k = 0; k < arr.length; k++) {
            const w = widths[k]
            if (x < 850 && x + w > -850) {
              lvCtx.save()
              lvCtx.shadowBlur = 32; lvCtx.shadowOffsetY = 14; lvCtx.shadowColor = 'rgba(2,10,48,0.42)'
              lvCtx.fillStyle = '#ffffff'; lvCtx.fillRect(x, y, w, h)
              lvCtx.shadowColor = 'transparent'
              lvCtx.drawImage(arr[k], x, y, w, h)
              lvCtx.restore()
            }
            x += w + gap
          }
        }
      }
      drawRow(rowA, -470, 440, 1)
      drawRow(rowB, 14, 440, -1)
      lvCtx.restore()

      const topMask = lvCtx.createLinearGradient(0, 620, 0, 810)
      topMask.addColorStop(0, BLUE); topMask.addColorStop(1, 'rgba(7,63,206,0)')
      lvCtx.fillStyle = BLUE; lvCtx.fillRect(0, 0, 1080, 640)
      lvCtx.fillStyle = topMask; lvCtx.fillRect(0, 620, 1080, 190)

      const botMask = lvCtx.createLinearGradient(0, 1640, 0, 1790)
      botMask.addColorStop(0, 'rgba(7,63,206,0)'); botMask.addColorStop(1, BLUE)
      lvCtx.fillStyle = botMask; lvCtx.fillRect(0, 1640, 1080, 150)
      lvCtx.fillStyle = BLUE; lvCtx.fillRect(0, 1780, 1080, 140)

      const traceIn = Math.min(1, t / 0.11)
      const traceOut = t > 0.89 ? (t - 0.89) / 0.11 : 0
      drawTraceHelix(lvCtx, 74, 156, 3.3, ease(traceOut), ease(traceIn), CREAM)
      lvCtx.fillStyle = CREAM; lvCtx.font = '66px BrandCooperItalic'; lvCtx.letterSpacing = '-2.4px'
      lvCtx.fillText('Open Stationery', 196, 228)

      const seg = t * slides.length
      const sIdx = Math.floor(seg) % slides.length
      const u = seg - Math.floor(seg)
      const fadeIn = Math.min(1, u / 0.12)
      const fadeOut = u > 0.86 ? 1 - (u - 0.86) / 0.14 : 1
      const alpha = ease(Math.max(0, Math.min(fadeIn, fadeOut)))
      const yShift = (1 - ease(fadeIn)) * 22 - (u > 0.86 ? ease((u - 0.86) / 0.14) * 18 : 0)

      lvCtx.save()
      lvCtx.globalAlpha = alpha
      lvCtx.translate(0, yShift)
      lvCtx.fillStyle = GOLD; lvCtx.font = '600 28px BrandPlexMono'; lvCtx.letterSpacing = '2.4px'
      lvCtx.fillText(slides[sIdx].kicker, 78, 356)
      lvCtx.fillStyle = CREAM; lvCtx.font = '700 94px Inter'; lvCtx.letterSpacing = '-4.2px'
      lvCtx.fillText(slides[sIdx].title[0], 74, 466)
      lvCtx.fillText(slides[sIdx].title[1], 74, 566)
      lvCtx.restore()

      lvCtx.fillStyle = 'rgba(255,253,244,0.82)'; lvCtx.font = '600 26px BrandPlexMono'; lvCtx.letterSpacing = '2.6px'
      lvCtx.textAlign = 'center'
      lvCtx.fillText('OPENSTATIONERY.COM', 540, 1835)
      lvCtx.textAlign = 'left'

      return lv.toDataURL('image/jpeg', 0.91).split(',')[1]
    }
  }, {deskPortrait, deskLandscape})

  // 1. Write Brand OG Card
  const cardB64 = await page.evaluate(() => window.renderBrandCard())
  await writeFile(resolve('docs/cards/page-brand.jpg'), Buffer.from(cardB64, 'base64'))
  console.log('Saved docs/cards/page-brand.jpg')

  // 2. Eased Brand Morph OG Video (1440x756 @ 60fps, 600 frames)
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'brand-morph.mp4'), 60, 1440, 756, 21)
    await runPipe(page, 'brandMorphWide', 600, enc, done, 'brand-morph.mp4')
  }

  // 3. Eased Brand Morph Vertical (1080x1920 @ 60fps, 600 frames)
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'brand-morph-vertical.mp4'), 60, 1080, 1920, 22)
    await runPipe(page, 'brandMorphVert', 600, enc, done, 'brand-morph-vertical.mp4')
  }
  // Save fresh vertical poster frame from Heavy Poster / Cobalt Classic
  const morphVertPoster = await page.evaluate(() => window.brandMorphVert(175))
  await writeFile(resolve(posterDir, 'morph-vertical.jpg'), Buffer.from(morphVertPoster, 'base64'))

  // 4. Vertical Launch Reel (with updated continuous single-line Open Helix!)
  if (!brandOnly) {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'launch-vertical.mp4'), 60, 1080, 1920, 23)
    await runPipe(page, 'launchVert', 600, enc, done, 'launch-vertical.mp4')
    const launchVertPoster = await page.evaluate(() => window.launchVert(192, 600))
    await writeFile(resolve(posterDir, 'launch-vertical.jpg'), Buffer.from(launchVertPoster, 'base64'))
  }
} finally {
  await browser.close()
}
