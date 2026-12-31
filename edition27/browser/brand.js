/* Interactive Amo-style morphing brand showcase & one-click copy helpers for /brand/. */
;(() => {
  const HELIX = [[6.4,7.4],[11.2,10.37],[16.0,11.6],[20.8,10.37],[25.6,7.4]]
  const rot = (cx, a = 20) => `rotate(${a} ${cx} 16)`
  function helixSvg(mode, useAcc = false) {
    if (mode === 'classic') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.85">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry}" transform="${rot(cx)}"/>`).join('')}</g></svg>`
    if (mode === 'swiss') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.05">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.55" ry="${ry}" transform="${rot(cx,14)}"/>`).join('')}</g></svg>`
    if (mode === 'terminal') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-dasharray="0.4 2.25">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry}" transform="${rot(cx)}"/>`).join('')}</g></svg>`
    if (mode === 'didone') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="0.9">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.8" ry="${ry}" transform="${rot(cx,22)}"/>`).join('')}</g><g fill="none" stroke="currentColor" stroke-width="2.15" stroke-dasharray="14 28" stroke-dashoffset="4">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.5" ry="${ry-0.4}" transform="${rot(cx,22)}"/>`).join('')}</g></svg>`
    if (mode === 'heavy') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.55">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.6" ry="${ry-0.3}" transform="${rot(cx,18)}"/>`).join('')}</g></svg>`
    if (mode === 'timetable') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.95">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="2.75" ry="${ry*1.03}" transform="${rot(cx,11)}"/>`).join('')}</g></svg>`
    if (mode === 'sticker') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="3.45">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry-0.5}" transform="${rot(cx,21)}"/>`).join('')}</g><g fill="none" stroke="var(--cutout,#fff)" stroke-width="1.05">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry-0.5}" transform="${rot(cx,21)}"/>`).join('')}</g></svg>`
    if (mode === 'pen') {
      const jit = [[6.3,7.6,22],[11.1,10.1,18],[16.2,11.7,21],[20.7,10.5,19],[25.4,7.2,23]]
      return `<svg viewBox="0 0 34 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"><path d="M1.5 22.5 Q3.8 19.2 5.4 16.4"/>${jit.map(([cx,ry,a]) => `<ellipse cx="${cx}" cy="16" rx="3.6" ry="${ry}" transform="rotate(${a} ${cx} 16)"/>`).join('')}<path d="M27.6 15.2 Q30.2 12.2 32.5 11.4"/></g></svg>`
    }
    if (mode === 'blueprint') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-opacity="0.35" stroke-width="0.6" stroke-dasharray="1.5 1.5"><line x1="0" y1="16" x2="32" y2="16"/><line x1="16" y1="1" x2="16" y2="31"/></g><g fill="none" stroke="currentColor" stroke-width="1.05">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry}" transform="${rot(cx)}"/>`).join('')}</g></svg>`
    if (mode === 'riso') {
      const c2 = useAcc ? 'var(--accent2,currentColor)' : 'currentColor'
      const op = useAcc ? '0.82' : '0.32'
      return `<svg viewBox="0 0 34 34" aria-hidden="true"><g fill="none" stroke="${c2}" stroke-opacity="${op}" stroke-width="2.1" transform="translate(1.7,1.0)">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry}" transform="${rot(cx)}"/>`).join('')}</g><g fill="none" stroke="currentColor" stroke-width="2.1">${HELIX.map(([cx,ry]) => `<ellipse cx="${cx}" cy="16" rx="3.7" ry="${ry}" transform="${rot(cx)}"/>`).join('')}</g></svg>`
    }
    return ''
  }

  const VERSIONS = [
    {id:'01', slug:'cobalt-classic', pal:'pal-01', name:'Cobalt Classic', font:'Cooper Bold Italic', fit:'Hero · Cobalt · Editorial',
     render: acc => `<div class="b-lockup bl-01"><div class="b-mark">${helixSvg('classic',acc)}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'02', slug:'swiss-grid', pal:'pal-02', name:'Swiss Grid', font:'Inter Bold', fit:'Minimal · Swiss · Planners',
     render: acc => `<div class="b-lockup bl-02"><div class="b-mark">${helixSvg('swiss',acc)}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'03', slug:'paper-terminal', pal:'pal-03', name:'Paper Terminal', font:'IBM Plex Mono', fit:'Console · Carriage · Fanfold',
     render: acc => `<div class="b-lockup bl-03"><div class="b-mark">${helixSvg('terminal',acc)}</div><div class="b-word-slot"><span class="b-word">OPEN STATIONERY</span></div></div>`},
    {id:'04', slug:'didone-folio', pal:'pal-04', name:'Didone Folio', font:'Bodoni Moda + Italic', fit:'Bookplate · Folio · Literary',
     render: acc => `<div class="b-lockup bl-04"><div class="b-mark">${helixSvg('didone',acc)}</div><div class="b-word-slot"><span class="b-word"><span class="w1">OPEN</span><span class="w2">Stationery</span></span></div></div>`},
    {id:'05', slug:'heavy-poster', pal:'pal-05', name:'Heavy Poster', font:'Archivo Black', fit:'Posters · Brutalist · Bauhaus',
     render: acc => `<div class="b-lockup bl-05"><div class="b-mark">${helixSvg('heavy',acc)}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'06', slug:'railway-timetable', pal:'pal-06', name:'Railway Timetable', font:'Barlow Condensed', fit:'Day-train · Schedules · Transit',
     render: acc => `<div class="b-lockup bl-06"><div class="b-mark">${helixSvg('timetable',acc)}</div><div class="b-word-slot"><span class="b-word">OPEN STATIONERY</span></div></div>`},
    {id:'07', slug:'sticker-press', pal:'pal-07', name:'Sticker Press', font:'Bagel Fat One', fit:'Off-duty · Playful · Weekend',
     render: acc => `<div class="b-lockup bl-07"><div class="b-mark">${helixSvg('sticker',acc)}</div><div class="b-word-slot"><span class="b-word">Open <span class="b-acc">Stationery</span></span></div></div>`},
    {id:'08', slug:'ballpoint-note', pal:'pal-08', name:'Ballpoint Note', font:'Kalam', fit:'A5 Notebooks · Sidenote · Write-in',
     render: acc => `<div class="b-lockup bl-08"><div class="b-mark">${helixSvg('pen',acc)}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'09', slug:'blueprint-plotter', pal:'pal-09', name:'Blueprint Plotter', font:'Inter Regular', fit:'Blueprint 21 · Plotter · Forms',
     render: acc => `<div class="b-lockup bl-09"><div class="b-mark">${helixSvg('blueprint',acc)}</div><div class="b-word-slot"><span class="b-word">OPEN STATIONERY</span></div></div>`},
    {id:'10', slug:'riso-letterpress', pal:'pal-10', name:'Riso Letterpress', font:'Cooper Bold', fit:'Material · Risograph · Specimens',
     render: acc => `<div class="b-lockup bl-10"><div class="b-mark">${helixSvg('riso',acc)}</div><div class="b-word-slot"><span class="b-word">Open <span class="b-acc">Stationery</span></span></div></div>`},
  ]

  const stage = document.getElementById('brandStage')
  const mount = document.getElementById('brandMount')
  const grid = document.getElementById('brandGrid')
  const mono = document.getElementById('brandMono')
  if (!stage || !mount || !grid || !mono) return

  const idxEl = document.getElementById('bIdx')
  const nameEl = document.getElementById('bName')
  const subEl = document.getElementById('bSub')
  const playBtn = document.getElementById('bPlay')
  const speedBtn = document.getElementById('bSpeed')
  const modeBtn = document.getElementById('bMode')
  const groundBtn = document.getElementById('bGround')
  const guideBtn = document.getElementById('bGuides')

  const SPEEDS = [{ms:380,label:'0.38s'},{ms:650,label:'0.65s'},{ms:1200,label:'1.2s'}]
  const GROUNDS = [
    {cls:'ground-paper',label:'Paper',acc:false},
    {cls:'ground-cobalt',label:'Cobalt',acc:false},
    {cls:'ground-ink',label:'Ink',acc:false},
    {cls:'palette',label:'Palettes',acc:true},
  ]

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  let current = 0, playing = !reduced, speedIdx = 0, morph = false, groundIdx = 0, guides = false, timer = null

  VERSIONS.forEach((v, i) => {
    const stem = `${v.id}-${v.slug}`
    const card = document.createElement('div')
    card.className = 'brand-card'
    card.innerHTML = `
      <div class="brand-swatch ${v.pal}" title="Inspect ${v.name} on stage">${v.render(true)}</div>
      <div class="brand-card-foot">
        <div><span class="brand-card-title"><em>${v.id}</em>${v.name}</span><span class="brand-card-meta">${v.font} · ${v.fit}</span></div>
        <div class="brand-dl">
          <a href="brand/logos/${stem}.svg" download="${stem}.svg">Color SVG ↓</a>
          <a href="brand/logos/${stem}-mono.svg" download="${stem}-mono.svg">Mono SVG ↓</a>
        </div>
      </div>`
    card.querySelector('.brand-swatch').addEventListener('click', () => { setPlaying(false); show(i) })
    grid.appendChild(card)

    const cell = document.createElement('div')
    cell.className = 'brand-mono-cell'
    cell.innerHTML = `<span class="num">${v.id}</span>${v.render(false)}`
    cell.addEventListener('click', () => { setPlaying(false); show(i) })
    mono.appendChild(cell)
  })

  async function calibrate() {
    if (document.fonts && document.fonts.ready) await document.fonts.ready
    const probe = document.createElement('div')
    probe.style.cssText = 'position:fixed;left:-9999px;top:0;visibility:hidden;pointer-events:none;'
    document.body.appendChild(probe)
    const rules = VERSIONS.map(v => {
      probe.innerHTML = v.render(false)
      const w = probe.querySelector('.b-word').getBoundingClientRect().width
      const s = w > 0 ? 388 / w : 1
      return `.bl-${v.id} .b-word-slot{transform:scale(${s.toFixed(4)});transform-origin:left center}`
    })
    probe.remove()
    const st = document.createElement('style')
    st.textContent = rules.join('\n')
    document.head.appendChild(st)
  }

  function applyGround() {
    const g = GROUNDS[groundIdx]
    const v = VERSIONS[current]
    stage.className = 'brand-stage ' + (g.cls === 'palette' ? v.pal : g.cls) + (morph ? ' is-morph' : '') + (guides ? ' show-guides' : '')
  }

  function show(i) {
    current = (i + VERSIONS.length) % VERSIONS.length
    const v = VERSIONS[current]
    const g = GROUNDS[groundIdx]
    applyGround()
    mount.innerHTML = v.render(g.acc)
    idxEl.textContent = `${v.id} / 10`
    nameEl.textContent = v.name
    subEl.textContent = v.font
    grid.querySelectorAll('.brand-card').forEach((el, idx) => el.classList.toggle('is-live', idx === current))
  }

  function schedule() {
    clearInterval(timer)
    if (playing) timer = setInterval(() => show(current + 1), SPEEDS[speedIdx].ms)
  }

  function setPlaying(next) {
    playing = next
    playBtn.textContent = playing ? 'Pause' : 'Play'
    playBtn.classList.toggle('active', playing)
    schedule()
  }

  stage.addEventListener('click', () => show(current + 1))
  document.getElementById('bPrev').addEventListener('click', () => { setPlaying(false); show(current - 1) })
  document.getElementById('bNext').addEventListener('click', () => { setPlaying(false); show(current + 1) })
  playBtn.addEventListener('click', () => setPlaying(!playing))
  speedBtn.addEventListener('click', () => { speedIdx = (speedIdx + 1) % SPEEDS.length; speedBtn.textContent = SPEEDS[speedIdx].label; schedule() })
  modeBtn.addEventListener('click', () => { morph = !morph; modeBtn.textContent = morph ? 'Morph' : 'Cut'; modeBtn.classList.toggle('active', morph); applyGround() })
  groundBtn.addEventListener('click', () => { groundIdx = (groundIdx + 1) % GROUNDS.length; groundBtn.textContent = GROUNDS[groundIdx].label; show(current) })
  guideBtn.addEventListener('click', () => { guides = !guides; guideBtn.classList.toggle('active', guides); applyGround() })

  // One-click copy for palette swatches & press boilerplate
  document.querySelectorAll('[data-copy]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const text = btn.getAttribute('data-copy')
      try { await navigator.clipboard.writeText(text) } catch {}
      const label = btn.querySelector('.copy-state') || btn
      const prev = label.textContent
      label.textContent = 'Copied!'
      setTimeout(() => { label.textContent = prev }, 1400)
    })
  })

  if (reduced) { playBtn.textContent = 'Play'; playBtn.classList.remove('active') }
  calibrate().then(() => { show(0); schedule() })
})()
