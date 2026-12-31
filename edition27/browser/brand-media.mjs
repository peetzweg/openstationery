/**
 * Generate 60fps Brand OG video, vertical 9:16 Reels/TikTok editions,
 * Brand OG card, and press-ready studio mockup stills.
 */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {mkdir, readFile, writeFile} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const outDir = resolve('docs/brand')
const pressDir = resolve('docs/brand/press')
await mkdir(outDir, {recursive: true})
await mkdir(pressDir, {recursive: true})
await mkdir(resolve('docs/cards'), {recursive: true})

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

  // Load desk textures for studio press stills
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

    const HELIX = [[6.4, 7.4], [11.2, 10.37], [16.0, 11.6], [20.8, 10.37], [25.6, 7.4]]
    const VERSIONS = [
      {id:'01', name:'Cobalt Classic', font:'Cooper Bold Italic', bg:'#073fce', fg:'#fffdf4', acc:'#fffdf4', mode:'classic',
       style:'48px BrandCooperItalic', text:'Open Stationery', track:-1.5, yOff:0},
      {id:'02', name:'Swiss Grid', font:'Inter Bold', bg:'#ffffff', fg:'#111214', acc:'#d9381e', mode:'swiss',
       style:'44px BrandInterBold', text:'Open Stationery', track:-1.5, yOff:0},
      {id:'03', name:'Paper Terminal', font:'IBM Plex Mono', bg:'#f4f3ee', fg:'#16191d', acc:'#16191d', mode:'terminal', pattern:'dots',
       style:'39px BrandPlexMono', text:'OPEN STATIONERY', track:-0.8, yOff:0},
      {id:'04', name:'Didone Folio', font:'Bodoni Moda + Italic', bg:'#faf6ee', fg:'#691b2e', acc:'#691b2e', mode:'didone',
       parts:[{style:'41px BrandBodoni', text:'OPEN', track:2.0}, {style:'50px BrandBodoniItalic', text:' Stationery', track:-0.6}], yOff:0},
      {id:'05', name:'Heavy Poster', font:'Archivo Black', bg:'#ffd24c', fg:'#0c0c0d', acc:'#0c0c0d', mode:'heavy',
       style:'39.5px BrandArchivoBlack', text:'Open Stationery', track:-1.4, yOff:0},
      {id:'06', name:'Railway Timetable', font:'Barlow Condensed', bg:'#f5f7f3', fg:'#0c593c', acc:'#0c593c', mode:'timetable',
       style:'52px BrandBarlowCondensed', text:'OPEN STATIONERY', track:3.8, yOff:1},
      {id:'07', name:'Sticker Press', font:'Bagel Fat One', bg:'#fff7ea', fg:'#073fce', acc:'#ff5a26', mode:'sticker',
       parts:[{style:'42.5px BrandBagelFat', text:'Open ', track:-0.2}, {style:'42.5px BrandBagelFat', text:'Stationery', track:-0.2, accent:true}], yOff:0},
      {id:'08', name:'Ballpoint Note', font:'Kalam', bg:'#fcfbf6', fg:'#1842b3', acc:'#1842b3', mode:'pen', pattern:'bluedots',
       style:'51px BrandKalam', text:'Open Stationery', track:-0.4, yOff:3},
      {id:'09', name:'Blueprint Plotter', font:'Inter Regular', bg:'#0b2b73', fg:'#eef5ff', acc:'#eef5ff', mode:'blueprint', pattern:'grid',
       style:'36px BrandInterRegular', text:'OPEN STATIONERY', track:3.1, yOff:0},
      {id:'10', name:'Riso Letterpress', font:'Cooper Bold', bg:'#f6f1e6', fg:'#073fce', acc:'#e03c28', mode:'riso',
       parts:[{style:'46.5px BrandCooperBold', text:'Open ', track:-1.3}, {style:'46.5px BrandCooperBold', text:'Stationery', track:-1.3, accent:true}], yOff:0},
    ]

    // Calibrate exact uniform wordmark scale so every single font locks to width = 388px!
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

    function drawHelix(ctx, mode, x, y, size, fg, acc, cutout, useAccent) {
      const s = size / 32
      ctx.save()
      ctx.translate(x, y)
      ctx.scale(s, s)
      ctx.fillStyle = 'none'
      const drawEllipses = (list, stroke, lw, dash = null, offset = 0, rxScale = 1, ryDelta = 0, angleDeg = 20, cap = 'butt') => {
        ctx.save()
        ctx.strokeStyle = stroke
        ctx.lineWidth = lw
        ctx.lineCap = cap
        if (dash) { ctx.setLineDash(dash); ctx.lineDashOffset = offset }
        const rad = angleDeg * Math.PI / 180
        for (const [cx, ry] of list) {
          ctx.beginPath()
          ctx.ellipse(cx, 16, 3.7 * rxScale, ry + ryDelta, rad, 0, Math.PI * 2)
          ctx.stroke()
        }
        ctx.restore()
      }
      if (mode === 'classic') drawEllipses(HELIX, fg, 1.85)
      else if (mode === 'swiss') drawEllipses(HELIX, fg, 2.05, null, 0, 0.96, 0, 14)
      else if (mode === 'terminal') drawEllipses(HELIX, fg, 1.7, [0.4, 2.25], 0, 1, 0, 20, 'round')
      else if (mode === 'didone') {
        drawEllipses(HELIX, fg, 0.9, null, 0, 1.02, 0, 22)
        drawEllipses(HELIX, fg, 2.15, [14, 28], 4, 0.95, -0.4, 22)
      } else if (mode === 'heavy') drawEllipses(HELIX, fg, 2.55, null, 0, 0.97, -0.3, 18)
      else if (mode === 'timetable') drawEllipses(HELIX, fg, 1.95, null, 0, 0.74, 0.3, 11)
      else if (mode === 'sticker') {
        drawEllipses(HELIX, fg, 3.45, null, 0, 1, -0.5, 21)
        drawEllipses(HELIX, cutout, 1.05, null, 0, 1, -0.5, 21)
      } else if (mode === 'pen') {
        const jit = [[6.3,7.6,22],[11.1,10.1,18],[16.2,11.7,21],[20.7,10.5,19],[25.4,7.2,23]]
        ctx.strokeStyle = fg; ctx.lineWidth = 1.55; ctx.lineCap = 'round'
        ctx.beginPath(); ctx.moveTo(1.5, 22.5); ctx.quadraticCurveTo(3.8, 19.2, 5.4, 16.4); ctx.stroke()
        for (const [cx, ry, a] of jit) {
          ctx.beginPath(); ctx.ellipse(cx, 16, 3.6, ry, a * Math.PI / 180, 0, Math.PI * 2); ctx.stroke()
        }
        ctx.beginPath(); ctx.moveTo(27.6, 15.2); ctx.quadraticCurveTo(30.2, 12.2, 32.5, 11.4); ctx.stroke()
      } else if (mode === 'blueprint') {
        ctx.save()
        ctx.strokeStyle = fg; ctx.globalAlpha = 0.35; ctx.lineWidth = 0.6; ctx.setLineDash([1.5, 1.5])
        ctx.beginPath(); ctx.moveTo(0, 16); ctx.lineTo(32, 16); ctx.moveTo(16, 1); ctx.lineTo(16, 31); ctx.stroke()
        ctx.restore()
        drawEllipses(HELIX, fg, 1.05)
      } else if (mode === 'riso') {
        ctx.save()
        ctx.translate(1.7, 1.0)
        ctx.globalAlpha = useAccent ? 0.82 : 0.32
        drawEllipses(HELIX, useAccent ? acc : fg, 2.1)
        ctx.restore()
        drawEllipses(HELIX, fg, 2.1)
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

    // Draw optically-locked lockup centered at (cx, cy) with scale S (reference box = 472 x 68)
    function drawLockup(ctx, v, cx, cy, S, fg, acc, cutout, useAccent) {
      ctx.save()
      ctx.translate(cx - 236 * S, cy - 34 * S)
      ctx.scale(S, S)
      // Mark at x=1, y=6, size=56
      drawHelix(ctx, v.mode, 1, 6, 56, fg, acc, cutout, useAccent)
      // Wordmark anchored at x=74, middle y=34
      ctx.save()
      ctx.translate(74, 34 + (v.yOff || 0))
      ctx.scale(v.scale, v.scale)
      ctx.textBaseline = 'middle'
      if (v.parts) {
        let x = 0
        for (const p of v.parts) {
          ctx.font = p.style
          ctx.letterSpacing = (p.track || 0) + 'px'
          ctx.fillStyle = (useAccent && p.accent) ? acc : fg
          ctx.fillText(p.text, x, 0)
          x += ctx.measureText(p.text).width
        }
      } else {
        ctx.font = v.style
        ctx.letterSpacing = (v.track || 0) + 'px'
        ctx.fillStyle = fg
        ctx.fillText(v.text, 0, 0)
      }
      ctx.restore()
      ctx.restore()
    }

    // Helper for cotton paper grain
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
    // 1. BRAND OG CARD (1200x630 -> docs/cards/page-brand.jpg)
    // =========================================================================
    window.renderBrandCard = () => {
      const hi = document.createElement('canvas'); hi.width = 2400; hi.height = 1260
      const c = hi.getContext('2d', {alpha: false}); c.scale(2, 2); c.imageSmoothingQuality = 'high'
      const BLUE = '#073fce', CREAM = '#fffdf4', GOLD = '#ffd24c'
      c.fillStyle = BLUE; c.fillRect(0, 0, 1200, 630)

      // Right side: stacked optically-locked specimen strips showing 6 contrasting styles!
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
        drawLockup(c, v, rx + rw / 2, y + rh / 2, 0.92, v.fg, v.acc, v.bg, true)
        c.restore()
      })

      // Left cobalt editorial block
      c.fillStyle = 'rgba(255,253,244,0.78)'
      c.font = '500 14px Plex'; c.letterSpacing = '1.4px'
      c.fillText('OPENSTATIONERY.COM/BRAND', 52, 54)
      c.fillStyle = 'rgba(255,253,244,0.22)'
      c.fillRect(52, 70, 496, 1.2)

      drawHelix(c, 'classic', 46, 104, 118, CREAM, CREAM, BLUE, false)

      c.fillStyle = CREAM
      c.font = '700 84px Inter'; c.letterSpacing = '-4.5px'
      c.fillText('Brand &', 50, 314)
      c.fillText('Press Kit', 50, 394)

      c.fillStyle = 'rgba(255,253,244,0.24)'
      c.fillRect(52, 434, 496, 1.2)

      c.fillStyle = GOLD
      c.font = '600 17px Plex'; c.letterSpacing = '1.2px'
      c.fillText('10 ADAPTIVE LOGOS · ONE OPEN SHAPE', 52, 476)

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
    // 2. PRESS STUDIO MOCKUPS (4 x 1600x1280 JPEGs in docs/brand/press/)
    // =========================================================================
    const dPort = await loadImg(deskPortrait)
    const dLand = await loadImg(deskLandscape)
    const pressSpecs = [
      ['blueprint-21', true],
      ['date-wheel', true],
      ['sidenote', false],
      ['carriage', false]
    ]
    window.renderPressStills = async () => {
      const out = {}
      for (const [slug, isLand] of pressSpecs) {
        const plate = await renderPlate(slug, isLand ? 1200 : 860, slug === 'sidenote' ? {size: 'a5'} : {})
        const c = document.createElement('canvas'); c.width = 1600; c.height = 1280
        const ctx = c.getContext('2d', {alpha: false}); ctx.imageSmoothingQuality = 'high'
        ctx.drawImage(isLand ? dLand : dPort, 0, 0, 1600, 1280)
        ctx.save()
        ctx.globalCompositeOperation = 'multiply'
        if (isLand) ctx.drawImage(plate, 1600 * 0.181875, 1280 * 0.21875, 1600 * 0.63625, 1280 * 0.5625)
        else ctx.drawImage(plate, 1600 * 0.299375, 1280 * 0.1453125, 1600 * 0.40125, 1280 * 0.709375)
        ctx.restore()
        out[slug] = c.toDataURL('image/jpeg', 0.91).split(',')[1]
      }
      return out
    }

    // =========================================================================
    // 3. BRAND MORPH OG VIDEO (1440x756 @ 60fps, 600 frames = 10.0s seamless loop)
    // =========================================================================
    const morphW = document.createElement('canvas'); morphW.width = 1440; morphW.height = 756
    const mwCtx = morphW.getContext('2d', {alpha: false}); mwCtx.imageSmoothingQuality = 'high'
    function morphState(i, n) {
      // 3 seamless acts over 600 frames (10s @ 60fps):
      // Act 1 (0..220): Paper ground, cobalt ink, 10 styles x 22 frames (0.37s each)
      // Act 2 (220..440): Signature palettes, 10 styles x 22 frames (0.37s each)
      // Act 3 (440..600): Cobalt ground, cream ink, 10 styles x 16 frames (0.27s rapid Amo pulse!)
      if (i < 220) {
        const idx = Math.floor(i / 22) % 10
        return {v: VERSIONS[idx], bg: '#f6f5f0', fg: '#073fce', acc: '#073fce', pat: null, useAcc: false, phase: 'PAPER'}
      }
      if (i < 440) {
        const idx = Math.floor((i - 220) / 22) % 10
        const v = VERSIONS[idx]
        return {v, bg: v.bg, fg: v.fg, acc: v.acc, pat: v.pattern, useAcc: true, phase: 'PALETTE'}
      }
      const idx = Math.floor((i - 440) / 16) % 10
      return {v: VERSIONS[idx], bg: '#073fce', fg: '#fffdf4', acc: '#fffdf4', pat: null, useAcc: false, phase: 'COBALT'}
    }
    window.brandMorphWide = (i, n) => {
      const st = morphState(i, n)
      mwCtx.fillStyle = st.bg; mwCtx.fillRect(0, 0, 1440, 756)
      if (st.pat) drawPattern(mwCtx, 1440, 756, st.pat)
      drawLockup(mwCtx, st.v, 720, 368, 2.22, st.fg, st.acc, st.bg, st.useAcc)
      // Minimal quiet footer caption
      mwCtx.save()
      mwCtx.fillStyle = st.fg; mwCtx.globalAlpha = 0.56
      mwCtx.font = '500 18px BrandPlexMono'; mwCtx.letterSpacing = '1.8px'
      mwCtx.textAlign = 'left'; mwCtx.fillText(`${st.v.id} / 10  ·  ${st.v.name.toUpperCase()}`, 56, 704)
      mwCtx.textAlign = 'right'; mwCtx.fillText('OPENSTATIONERY.COM/BRAND', 1384, 704)
      mwCtx.restore()
      return morphW.toDataURL('image/jpeg', 0.94).split(',')[1]
    }

    // =========================================================================
    // 4. BRAND MORPH VERTICAL (1080x1920 @ 60fps, 600 frames = 10.0s IG/TikTok loop)
    // =========================================================================
    const morphV = document.createElement('canvas'); morphV.width = 1080; morphV.height = 1920
    const mvCtx = morphV.getContext('2d', {alpha: false}); mvCtx.imageSmoothingQuality = 'high'
    window.brandMorphVert = (i, n) => {
      const st = morphState(i, n)
      mvCtx.fillStyle = st.bg; mvCtx.fillRect(0, 0, 1080, 1920)
      if (st.pat) drawPattern(mvCtx, 1080, 1920, st.pat)
      // Centered optically-locked lockup (safe inside IG/TikTok UI chrome)
      drawLockup(mvCtx, st.v, 540, 930, 1.98, st.fg, st.acc, st.bg, st.useAcc)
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
    // 5. VERTICAL MACRO DETAILS REEL (1080x1920 @ 60fps, 540 frames = 9.0s, zero text!)
    // =========================================================================
    const detPlates = {
      blueprint: await renderPlate('blueprint-21', 2600),
      daybook:   await renderPlate('daybook', 2400),
      carriage:  await renderPlate('carriage', 2200),
      parallel:  await renderPlate('parallel', 2400),
      dateWheel: await renderPlate('date-wheel', 2600)
    }
    const detScenes = [
      {im: detPlates.blueprint, sx: 0.22, sy: 0.16, ex: 0.56, ey: 0.46, sz: 0.52, ez: 0.44, rot: -0.045},
      {im: detPlates.dateWheel, sx: 0.48, sy: 0.18, ex: 0.54, ey: 0.42, sz: 0.54, ez: 0.44, rot: 0.035},
      {im: detPlates.daybook,   sx: 0.26, sy: 0.18, ex: 0.52, ey: 0.44, sz: 0.54, ez: 0.46, rot: -0.03},
      {im: detPlates.carriage,  sx: 0.34, sy: 0.18, ex: 0.58, ey: 0.52, sz: 0.58, ez: 0.48, rot: 0.04},
      {im: detPlates.parallel,  sx: 0.28, sy: 0.22, ex: 0.54, ey: 0.50, sz: 0.54, ez: 0.45, rot: -0.035},
    ]
    const detV = document.createElement('canvas'); detV.width = 1080; detV.height = 1920
    const dvCtx = detV.getContext('2d', {alpha: false}); dvCtx.imageSmoothingQuality = 'high'
    const grainPat = dvCtx.createPattern(grain, 'repeat')
    const ease = x => x * x * (3 - 2 * x)
    function paintMacroVert(ctx, sc, u) {
      const e = ease(u)
      const cx = (sc.sx + (sc.ex - sc.sx) * e) * sc.im.width
      const cy = (sc.sy + (sc.ey - sc.sy) * e) * sc.im.height
      const spanW = (sc.sz + (sc.ez - sc.sz) * e) * sc.im.width
      const scale = 1080 / spanW
      ctx.save()
      ctx.fillStyle = grainPat; ctx.fillRect(0, 0, 1080, 1920)
      ctx.fillStyle = 'rgba(247,244,236,0.45)'; ctx.fillRect(0, 0, 1080, 1920)
      ctx.translate(540, 960)
      ctx.rotate(sc.rot * (1 - 0.35 * e))
      ctx.scale(scale, scale)
      ctx.globalCompositeOperation = 'multiply'
      ctx.drawImage(sc.im, -cx, -cy)
      ctx.restore()
      const light = ctx.createLinearGradient(0, 0, 1080, 1920)
      light.addColorStop(0, 'rgba(255,252,244,0.14)')
      light.addColorStop(0.5, 'rgba(255,255,255,0)')
      light.addColorStop(1, 'rgba(18,22,34,0.16)')
      ctx.fillStyle = light; ctx.fillRect(0, 0, 1080, 1920)
    }
    const scratchDet = document.createElement('canvas'); scratchDet.width = 1080; scratchDet.height = 1920
    const sdCtx = scratchDet.getContext('2d', {alpha: false}); sdCtx.imageSmoothingQuality = 'high'
    window.detailsVert = (i, n) => {
      const per = n / detScenes.length
      const idx = Math.floor(i / per) % detScenes.length
      const local = (i % per) / per
      const xfade = 0.14
      paintMacroVert(dvCtx, detScenes[idx], local)
      if (local > 1 - xfade) {
        const next = (idx + 1) % detScenes.length
        const alpha = ease((local - (1 - xfade)) / xfade)
        paintMacroVert(sdCtx, detScenes[next], 0)
        dvCtx.save(); dvCtx.globalAlpha = alpha; dvCtx.drawImage(scratchDet, 0, 0); dvCtx.restore()
      }
      return detV.toDataURL('image/jpeg', 0.90).split(',')[1]
    }

    // =========================================================================
    // 6. VERTICAL LAUNCH LOOP (1080x1920 @ 60fps, 600 frames = 10.0s IG/TikTok loop)
    // =========================================================================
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

    // Precompute continuous 5-loop Open Helix polyline for smooth trace-in & trace-out!
    const helixPts = []
    for (let k = 0; k < HELIX.length; k++) {
      const [cx, ry] = HELIX[k]
      const rot = 20 * Math.PI / 180
      for (let s = 0; s <= 40; s++) {
        const a = -Math.PI / 2 + (s / 40) * Math.PI * 2
        const lx = 3.7 * Math.cos(a), ly = ry * Math.sin(a)
        helixPts.push([cx + lx * Math.cos(rot) - ly * Math.sin(rot), 16 + lx * Math.sin(rot) + ly * Math.cos(rot)])
      }
    }
    function drawTraceHelix(ctx, x, y, scale, startU, endU, color) {
      const i0 = Math.max(0, Math.floor(startU * (helixPts.length - 1)))
      const i1 = Math.min(helixPts.length - 1, Math.ceil(endU * (helixPts.length - 1)))
      if (i1 <= i0) return
      ctx.save()
      ctx.translate(x, y); ctx.scale(scale, scale)
      ctx.strokeStyle = color; ctx.lineWidth = 1.85; ctx.lineCap = 'round'; ctx.lineJoin = 'round'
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

      // Flowing pure-white template grid in lower ~60% (two clean horizontal scrolling rows!)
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

      // Top & bottom cobalt editorial masks
      const topMask = lvCtx.createLinearGradient(0, 620, 0, 810)
      topMask.addColorStop(0, BLUE); topMask.addColorStop(1, 'rgba(7,63,206,0)')
      lvCtx.fillStyle = BLUE; lvCtx.fillRect(0, 0, 1080, 640)
      lvCtx.fillStyle = topMask; lvCtx.fillRect(0, 620, 1080, 190)

      const botMask = lvCtx.createLinearGradient(0, 1640, 0, 1790)
      botMask.addColorStop(0, 'rgba(7,63,206,0)'); botMask.addColorStop(1, BLUE)
      lvCtx.fillStyle = botMask; lvCtx.fillRect(0, 1640, 1080, 150)
      lvCtx.fillStyle = BLUE; lvCtx.fillRect(0, 1780, 1080, 140)

      // Top brand lockup: Open Helix traces in once at start (0..0.11) and traces out cleanly at end (0.89..1.0)
      const traceIn = Math.min(1, t / 0.11)
      const traceOut = t > 0.89 ? (t - 0.89) / 0.11 : 0
      drawTraceHelix(lvCtx, 74, 156, 3.3, ease(traceOut), ease(traceIn), CREAM)
      lvCtx.fillStyle = CREAM; lvCtx.font = '66px BrandCooperItalic'; lvCtx.letterSpacing = '-2.4px'
      lvCtx.fillText('Open Stationery', 196, 228)

      // Chill, clean headline slide transitions (zero overlapping double-text!)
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

      // Clean bottom URL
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

  // 2. Write 4 Press Studio Mockups
  const stills = await page.evaluate(() => window.renderPressStills())
  for (const [slug, b64] of Object.entries(stills)) {
    await writeFile(resolve(pressDir, `${slug}-studio.jpg`), Buffer.from(b64, 'base64'))
  }
  console.log('Saved 4 press studio mockups in docs/brand/press/')

  // 3. Brand Morph OG Video (1440x756 @ 60fps, 600 frames)
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'brand-morph.mp4'), 60, 1440, 756, 21)
    await runPipe(page, 'brandMorphWide', 600, enc, done, 'brand-morph.mp4')
  }

  // 4. Brand Morph Vertical (1080x1920 @ 60fps, 600 frames)
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'brand-morph-vertical.mp4'), 60, 1080, 1920, 22)
    await runPipe(page, 'brandMorphVert', 600, enc, done, 'brand-morph-vertical.mp4')
  }

  // 5. Details Vertical (1080x1920 @ 60fps, 540 frames)
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'details-vertical.mp4'), 60, 1080, 1920, 23)
    await runPipe(page, 'detailsVert', 540, enc, done, 'details-vertical.mp4')
  }

  // 6. Launch Vertical (1080x1920 @ 60fps, 600 frames)
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'launch-vertical.mp4'), 60, 1080, 1920, 23)
    await runPipe(page, 'launchVert', 600, enc, done, 'launch-vertical.mp4')
  }
} finally {
  await browser.close()
}
