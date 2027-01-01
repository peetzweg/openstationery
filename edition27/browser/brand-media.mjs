/**
 * Generate 60fps pure-white 20-voice ramped-speed Brand OG video,
 * vertical 9:16 Brand Morph reel, and Brand OG card directly from the 20 outlined SVGs.
 */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {mkdir, readFile, writeFile} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const outDir = resolve('docs/brand')
const posterDir = resolve('docs/brand/posters')
await mkdir(outDir, {recursive: true})
await mkdir(posterDir, {recursive: true})
await mkdir(resolve('docs/cards'), {recursive: true})

const VERSIONS = [
  ['01','cobalt-classic','Cobalt Classic','Cooper Bold Italic'],
  ['02','swiss-grid','Swiss Grid','Inter Bold'],
  ['03','paper-terminal','Paper Terminal','IBM Plex Mono'],
  ['04','didone-folio','Didone Folio','Bodoni Moda + Italic'],
  ['05','heavy-poster','Heavy Poster','Archivo Black'],
  ['06','railway-timetable','Railway Timetable','Barlow Condensed'],
  ['07','sticker-press','Sticker Press','Bagel Fat One'],
  ['08','ballpoint-note','Ballpoint Note','Kalam'],
  ['09','blueprint-plotter','Blueprint Plotter','Inter Regular'],
  ['10','riso-letterpress','Riso Letterpress','Cooper Bold'],
  ['11','hollow-poster','Hollow Poster','Archivo Black Outline'],
  ['12','italic-bookplate','Italic Bookplate','Bodoni Moda Italic'],
  ['13','lowercase-swiss','Lowercase Swiss','Inter Bold Lower'],
  ['14','typewriter-code','Typewriter Code','IBM Plex Mono Lower'],
  ['15','stencil-timetable','Stencil Timetable','Barlow Outline'],
  ['16','bubble-outline','Bubble Outline','Bagel Fat Outline'],
  ['17','woodtype-caps','Woodtype Caps','Cooper Bold Caps'],
  ['18','micro-index','Micro Index','Inter Regular Tracked'],
  ['19','notebook-caps','Notebook Caps','Kalam Caps'],
  ['20','roman-inscription','Roman Inscription','Bodoni Moda Caps'],
]

// Exact symmetrical ramp-up -> 80ms peak -> ramp-down -> 1.8s hero rest (411 frames = 6.85s @ 60fps!)
const DUR_MS = [1800,460,340,250,190,145,115,95,85,80,80,85,95,115,145,190,250,340,460,620]
const FRAME_IDX = []
for (let i = 0; i < DUR_MS.length; i++) {
  const frames = Math.max(4, Math.round(DUR_MS[i] * 60 / 1000))
  for (let f = 0; f < frames; f++) FRAME_IDX.push(i)
}
const TOTAL_FRAMES = FRAME_IDX.length

const svgDataUrls = await Promise.all(VERSIONS.map(async ([id, slug]) => {
  const svg = await readFile(resolve('docs/brand/logos', `${id}-${slug}.svg`))
  return 'data:image/svg+xml;base64,' + svg.toString('base64')
}))
const markWhiteUrl = 'data:image/svg+xml;base64,' + (await readFile(resolve('docs/brand/marks/open-helix-white.svg'))).toString('base64')

function encodeJpegPipe(outPath, fps, width, height, crf = 20) {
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
    const b64 = await page.evaluate(([fn, idx]) => window[fn](idx), [evalName, i])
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

  await page.evaluate(async ({VERSIONS, FRAME_IDX, svgDataUrls, markWhiteUrl}) => {
    await Promise.all(['700 84px Inter', '600 22px Plex', '500 18px Plex', '500 14px Plex'].map(s => document.fonts.load(s)))
    const loadImg = async src => { const im = new Image(); im.src = src; await im.decode(); return im }
    const logos = await Promise.all(svgDataUrls.map(loadImg))
    const markWhite = await loadImg(markWhiteUrl)

    // 1. Brand OG Card (1200x630): Cobalt editorial left + 6 crisp white single-ink specimen strips right!
    window.renderBrandCard = () => {
      const hi = document.createElement('canvas'); hi.width = 2400; hi.height = 1260
      const c = hi.getContext('2d', {alpha: false}); c.scale(2, 2); c.imageSmoothingQuality = 'high'
      const BLUE = '#073fce', CREAM = '#fffdf4', GOLD = '#ffd24c'
      c.fillStyle = BLUE; c.fillRect(0, 0, 1200, 630)

      const picks = [0, 3, 10, 14, 15, 13]
      const rx = 596, rw = 556, rh = 82, gap = 14, startY = 34
      picks.forEach((vIdx, k) => {
        const y = startY + k * (rh + gap)
        c.save()
        c.shadowBlur = 22; c.shadowOffsetY = 8; c.shadowColor = 'rgba(2,10,48,0.34)'
        c.fillStyle = '#ffffff'
        c.beginPath(); c.roundRect(rx, y, rw, rh, 10); c.fill()
        c.shadowColor = 'transparent'
        const lw = 486, lh = Math.round(lw * 100 / 504)
        c.drawImage(logos[vIdx], rx + (rw - lw) / 2, y + (rh - lh) / 2, lw, lh)
        c.restore()
      })

      c.fillStyle = 'rgba(255,253,244,0.78)'
      c.font = '500 14px Plex'; c.letterSpacing = '1.4px'
      c.fillText('OPENSTATIONERY.COM/BRAND', 52, 54)
      c.fillStyle = 'rgba(255,253,244,0.22)'
      c.fillRect(52, 70, 496, 1.2)

      c.drawImage(markWhite, 46, 102, 120, 120)

      c.fillStyle = CREAM
      c.font = '700 84px Inter'; c.letterSpacing = '-4.5px'
      c.fillText('Brand &', 50, 314)
      c.fillText('Press Kit', 50, 394)

      c.fillStyle = 'rgba(255,253,244,0.24)'
      c.fillRect(52, 434, 496, 1.2)

      c.fillStyle = GOLD
      c.font = '600 17px Plex'; c.letterSpacing = '1.2px'
      c.fillText('ONE OPEN LINE · TWENTY VOICES', 52, 476)

      c.fillStyle = CREAM
      c.font = '500 17px Plex'; c.letterSpacing = '0.7px'
      c.fillText('TRANSPARENT SVGS · PNGS · 60 FPS REELS', 52, 510)

      c.fillStyle = 'rgba(255,253,244,0.76)'
      c.font = '500 15px Plex'; c.letterSpacing = '0.8px'
      c.fillText('OPEN SOURCE · READY FOR PRESS & BLOGS · CC BY 4.0', 52, 544)

      const out = document.createElement('canvas'); out.width = 1200; out.height = 630
      const o = out.getContext('2d', {alpha: false}); o.imageSmoothingQuality = 'high'
      o.drawImage(hi, 0, 0, 1200, 630)
      return out.toDataURL('image/jpeg', 0.94).split(',')[1]
    }

    // 2. Pure-white Widescreen 60fps Brand Morph OG Video (1440x756)
    const cw = document.createElement('canvas'); cw.width = 1440; cw.height = 756
    const wx = cw.getContext('2d', {alpha: false}); wx.imageSmoothingQuality = 'high'
    window.brandMorphWide = (f) => {
      const idx = FRAME_IDX[f % FRAME_IDX.length]
      const [id, , name] = VERSIONS[idx]
      wx.fillStyle = '#ffffff'; wx.fillRect(0, 0, 1440, 756)
      const lw = 1140, lh = Math.round(lw * 100 / 504)
      wx.drawImage(logos[idx], (1440 - lw) / 2, (756 - lh) / 2 - 10, lw, lh)
      wx.save()
      wx.fillStyle = '#5a637a'
      wx.font = '500 18px Plex'; wx.letterSpacing = '1.8px'
      wx.textAlign = 'left'; wx.fillText(`${id} / 20  ·  ${name.toUpperCase()}`, 56, 704)
      wx.textAlign = 'right'; wx.fillText('OPENSTATIONERY.COM/BRAND', 1384, 704)
      wx.restore()
      return cw.toDataURL('image/jpeg', 0.95).split(',')[1]
    }

    // 3. Pure-white Vertical 9:16 60fps Brand Morph Reel (1080x1920)
    const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1920
    const vx = cv.getContext('2d', {alpha: false}); vx.imageSmoothingQuality = 'high'
    window.brandMorphVert = (f) => {
      const idx = FRAME_IDX[f % FRAME_IDX.length]
      const [id, , name, font] = VERSIONS[idx]
      vx.fillStyle = '#ffffff'; vx.fillRect(0, 0, 1080, 1920)
      const lw = 960, lh = Math.round(lw * 100 / 504)
      vx.drawImage(logos[idx], (1080 - lw) / 2, 920 - lh / 2, lw, lh)
      vx.save()
      vx.fillStyle = '#5a637a'
      vx.font = '500 22px Plex'; vx.letterSpacing = '2.4px'
      vx.textAlign = 'center'
      vx.fillText('OPEN-SOURCE PRINT LIBRARY', 540, 310)
      vx.fillText(`${id} / 20  ·  ${name.toUpperCase()}`, 540, 1120)
      vx.globalAlpha = 0.65
      vx.font = '500 18px Plex'; vx.letterSpacing = '1.8px'
      vx.fillText(font.toUpperCase(), 540, 1160)
      vx.globalAlpha = 1
      vx.fillText('OPENSTATIONERY.COM', 540, 1610)
      vx.restore()
      return cv.toDataURL('image/jpeg', 0.94).split(',')[1]
    }
  }, {VERSIONS, FRAME_IDX, svgDataUrls, markWhiteUrl})

  const cardB64 = await page.evaluate(() => window.renderBrandCard())
  await writeFile(resolve('docs/cards/page-brand.jpg'), Buffer.from(cardB64, 'base64'))
  console.log('Saved docs/cards/page-brand.jpg')

  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'brand-morph.mp4'), 60, 1440, 756, 20)
    await runPipe(page, 'brandMorphWide', TOTAL_FRAMES, enc, done, 'brand-morph.mp4')
  }
  {
    const {enc, done} = encodeJpegPipe(resolve(outDir, 'brand-morph-vertical.mp4'), 60, 1080, 1920, 21)
    await runPipe(page, 'brandMorphVert', TOTAL_FRAMES, enc, done, 'brand-morph-vertical.mp4')
  }
  const posterVert = await page.evaluate(() => window.brandMorphVert(0))
  await writeFile(resolve(posterDir, 'morph-vertical.jpg'), Buffer.from(posterVert, 'base64'))
} finally {
  await browser.close()
}
