/* Opinionated Amo-style eased hero & single-ink specimen showcase for /brand/. */
;(() => {
  const TAU = Math.PI * 2
  function buildHelixPath(opts = {}) {
    const {samples = 220, rx = 3.55, ryBase = 7.4, ryAmp = 4.1, angleDeg = 20, wobble = 0} = opts
    const rot = angleDeg * Math.PI / 180, cosR = Math.cos(rot), sinR = Math.sin(rot)
    let d = ''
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
      const px = cx + lx * cosR - ly * sinR
      const py = 16 + lx * sinR + ly * cosR
      d += (i === 0 ? 'M' : 'L') + px.toFixed(2) + ' ' + py.toFixed(2)
    }
    return d
  }

  const PATHS = {
    classic:   buildHelixPath(),
    swiss:     buildHelixPath({rx: 3.45, angleDeg: 14}),
    terminal:  buildHelixPath(),
    didone:    buildHelixPath({rx: 3.7, angleDeg: 22}),
    heavy:     buildHelixPath({rx: 3.55, ryBase: 7.3, ryAmp: 3.8, angleDeg: 18}),
    timetable: buildHelixPath({rx: 2.7, ryBase: 7.8, ryAmp: 4.2, angleDeg: 11}),
    sticker:   buildHelixPath({rx: 3.6, ryBase: 7.2, ryAmp: 3.7, angleDeg: 21}),
    pen:       buildHelixPath({rx: 3.55, angleDeg: 21, wobble: 0.55}),
    blueprint: buildHelixPath(),
    riso:      buildHelixPath(),
  }

  function helixSvg(mode) {
    const base = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    const d = PATHS[mode]
    if (mode === 'classic') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="1.9"/></svg>`
    if (mode === 'swiss') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="2.05"/></svg>`
    if (mode === 'terminal') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="1.75" stroke-dasharray="0.45 2.4"/></svg>`
    if (mode === 'didone') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="0.92"/><path d="${d}" ${base} stroke="currentColor" stroke-width="2.15" stroke-dasharray="13 29" stroke-dashoffset="4"/></svg>`
    if (mode === 'heavy') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="2.55"/></svg>`
    if (mode === 'timetable') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="1.95"/></svg>`
    if (mode === 'sticker') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="3.45"/><path d="${d}" ${base} stroke="var(--cutout,#fff)" stroke-width="1.05"/></svg>`
    if (mode === 'pen') return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-width="1.55"/></svg>`
    if (mode === 'blueprint') return `<svg viewBox="0 0 32 32" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-opacity="0.35" stroke-width="0.6" stroke-dasharray="1.5 1.5"><line x1="0" y1="16" x2="32" y2="16"/><line x1="16" y1="1" x2="16" y2="31"/></g><path d="${d}" ${base} stroke="currentColor" stroke-width="1.08"/></svg>`
    if (mode === 'riso') return `<svg viewBox="0 0 34 34" aria-hidden="true"><path d="${d}" ${base} stroke="currentColor" stroke-opacity="0.28" stroke-width="2.1" transform="translate(1.6 0.95)"/><path d="${d}" ${base} stroke="currentColor" stroke-width="2.1"/></svg>`
    return ''
  }

  // 10 optically-locked, single-ink brand voices
  const VERSIONS = [
    {id:'01', pal:'pal-01', name:'Cobalt Classic', font:'Cooper Bold Italic', fit:'Hero · Cobalt · Editorial',
     render: () => `<div class="b-lockup bl-01"><div class="b-mark">${helixSvg('classic')}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'02', pal:'pal-02', name:'Swiss Grid', font:'Inter Bold', fit:'Minimal · Swiss · Planners',
     render: () => `<div class="b-lockup bl-02"><div class="b-mark">${helixSvg('swiss')}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'03', pal:'pal-03', name:'Paper Terminal', font:'IBM Plex Mono', fit:'Console · Carriage · Fanfold',
     render: () => `<div class="b-lockup bl-03"><div class="b-mark">${helixSvg('terminal')}</div><div class="b-word-slot"><span class="b-word">OPEN STATIONERY</span></div></div>`},
    {id:'04', pal:'pal-04', name:'Didone Folio', font:'Bodoni Moda + Italic', fit:'Bookplate · Folio · Literary',
     render: () => `<div class="b-lockup bl-04"><div class="b-mark">${helixSvg('didone')}</div><div class="b-word-slot"><span class="b-word"><span class="w1">OPEN</span><span class="w2">Stationery</span></span></div></div>`},
    {id:'05', pal:'pal-05', name:'Heavy Poster', font:'Archivo Black', fit:'Posters · Brutalist · Bauhaus',
     render: () => `<div class="b-lockup bl-05"><div class="b-mark">${helixSvg('heavy')}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'06', pal:'pal-06', name:'Railway Timetable', font:'Barlow Condensed', fit:'Day-train · Schedules · Transit',
     render: () => `<div class="b-lockup bl-06"><div class="b-mark">${helixSvg('timetable')}</div><div class="b-word-slot"><span class="b-word">OPEN STATIONERY</span></div></div>`},
    {id:'07', pal:'pal-07', name:'Sticker Press', font:'Bagel Fat One', fit:'Off-duty · Playful · Weekend',
     render: () => `<div class="b-lockup bl-07"><div class="b-mark">${helixSvg('sticker')}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'08', pal:'pal-08', name:'Ballpoint Note', font:'Kalam', fit:'A5 Notebooks · Sidenote · Write-in',
     render: () => `<div class="b-lockup bl-08"><div class="b-mark">${helixSvg('pen')}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
    {id:'09', pal:'pal-09', name:'Blueprint Plotter', font:'Inter Regular', fit:'Blueprint 21 · Plotter · Forms',
     render: () => `<div class="b-lockup bl-09"><div class="b-mark">${helixSvg('blueprint')}</div><div class="b-word-slot"><span class="b-word">OPEN STATIONERY</span></div></div>`},
    {id:'10', pal:'pal-10', name:'Riso Letterpress', font:'Cooper Bold', fit:'Material · Risograph · Specimens',
     render: () => `<div class="b-lockup bl-10"><div class="b-mark">${helixSvg('riso')}</div><div class="b-word-slot"><span class="b-word">Open Stationery</span></div></div>`},
  ]

  // Opinionated non-linear eased Amo rhythm: breathes on hero voices, accelerates & decelerates through bursts!
  // [versionIndex, durationMs, ground ('pal' | 'paper' | 'cobalt')]
  const CHOREO = [
    [0, 1450, 'pal'],
    [1,  320, 'paper'],
    [2,  210, 'paper'],
    [3,  140, 'paper'],
    [6,  115, 'paper'],
    [7,  125, 'paper'],
    [8,  175, 'paper'],
    [9,  270, 'paper'],
    [4, 1300, 'pal'],
    [5,  300, 'pal'],
    [6,  200, 'pal'],
    [7,  135, 'pal'],
    [8,  115, 'pal'],
    [9,  130, 'pal'],
    [1,  185, 'pal'],
    [2,  290, 'pal'],
    [3, 1300, 'pal'],
    [8, 1150, 'pal'],
    [9,  280, 'cobalt'],
    [7,  190, 'cobalt'],
    [6,  135, 'cobalt'],
    [5,  115, 'cobalt'],
    [4,  115, 'cobalt'],
    [3,  145, 'cobalt'],
    [2,  205, 'cobalt'],
    [1,  310, 'cobalt'],
  ]

  const stage = document.getElementById('brandStage')
  const mount = document.getElementById('brandMount')
  const caption = document.getElementById('brandCaption')
  const grid = document.getElementById('brandGrid')
  const mono = document.getElementById('brandMono')
  if (!stage || !mount || !grid || !mono) return

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  let step = 0, hovered = false, timer = null

  VERSIONS.forEach((v, i) => {
    const card = document.createElement('div')
    card.className = 'brand-card'
    card.innerHTML = `
      <div class="brand-swatch ${v.pal}">${v.render()}</div>
      <div class="brand-card-foot">
        <span class="brand-card-title"><em>${v.id}</em>${v.name}</span>
        <span class="brand-card-meta">${v.font} · ${v.fit}</span>
      </div>`
    card.addEventListener('click', () => {
      clearTimeout(timer)
      renderFrame(i, 'pal')
      stage.scrollIntoView({behavior: 'smooth', block: 'center'})
      if (!reduced) timer = setTimeout(tick, 2200)
    })
    grid.appendChild(card)

    const cell = document.createElement('div')
    cell.className = 'brand-mono-cell'
    cell.innerHTML = `<span class="num">${v.id}</span>${v.render()}`
    mono.appendChild(cell)
  })

  async function calibrate() {
    if (document.fonts && document.fonts.ready) await document.fonts.ready
    const probe = document.createElement('div')
    probe.style.cssText = 'position:fixed;left:-9999px;top:0;visibility:hidden;pointer-events:none;'
    document.body.appendChild(probe)
    const rules = VERSIONS.map(v => {
      probe.innerHTML = v.render()
      const w = probe.querySelector('.b-word').getBoundingClientRect().width
      const s = w > 0 ? 388 / w : 1
      return `.bl-${v.id} .b-word-slot{transform:scale(${s.toFixed(4)});transform-origin:left center}`
    })
    probe.remove()
    const st = document.createElement('style')
    st.textContent = rules.join('\n')
    document.head.appendChild(st)
  }

  function renderFrame(vIdx, ground) {
    const v = VERSIONS[vIdx]
    const gCls = ground === 'paper' ? 'ground-paper' : ground === 'cobalt' ? 'ground-cobalt' : v.pal
    stage.className = 'brand-hero-stage ' + gCls
    mount.innerHTML = v.render()
    if (caption) caption.textContent = `${v.id} / 10  ·  ${v.name}  —  ${v.font}`
    grid.querySelectorAll('.brand-card').forEach((el, idx) => el.classList.toggle('is-live', idx === vIdx))
  }

  function tick() {
    if (hovered || reduced) return
    const [vIdx, ms, ground] = CHOREO[step]
    renderFrame(vIdx, ground)
    step = (step + 1) % CHOREO.length
    timer = setTimeout(tick, ms)
  }

  // Hover gently lingers on the current voice; click triggers an immediate burst!
  stage.addEventListener('pointerenter', () => { hovered = true; clearTimeout(timer) })
  stage.addEventListener('pointerleave', () => {
    hovered = false
    if (!reduced) { clearTimeout(timer); timer = setTimeout(tick, 420) }
  })
  stage.addEventListener('click', () => {
    hovered = false
    clearTimeout(timer)
    // Jump into the next burst step so clicking always feels responsive
    if (CHOREO[step][1] > 600) step = (step + 1) % CHOREO.length
    tick()
  })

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

  calibrate().then(() => {
    renderFrame(0, 'pal')
    if (!reduced) timer = setTimeout(() => { step = 1; tick() }, 1450)
  })
})()
