/* 20-voice pure-white Cobalt hero with symmetrical ramp-up -> max speed -> ramp-down loop. */
;(() => {
  const VERSIONS = [
    {id:'01', slug:'cobalt-classic', name:'Cobalt Classic', font:'Cooper Bold Italic', fit:'Hero · Editorial'},
    {id:'02', slug:'swiss-grid', name:'Swiss Grid', font:'Inter Bold', fit:'Minimal · Planners'},
    {id:'03', slug:'paper-terminal', name:'Paper Terminal', font:'IBM Plex Mono', fit:'Console · Carriage'},
    {id:'04', slug:'didone-folio', name:'Didone Folio', font:'Bodoni Moda + Italic', fit:'Bookplate · Literary'},
    {id:'05', slug:'heavy-poster', name:'Heavy Poster', font:'Archivo Black', fit:'Posters · Bauhaus'},
    {id:'06', slug:'railway-timetable', name:'Railway Timetable', font:'Barlow Condensed', fit:'Day-train · Transit'},
    {id:'07', slug:'sticker-press', name:'Sticker Press', font:'Bagel Fat One', fit:'Off-duty · Playful'},
    {id:'08', slug:'ballpoint-note', name:'Ballpoint Note', font:'Kalam', fit:'A5 Notebooks · Write-in'},
    {id:'09', slug:'blueprint-plotter', name:'Blueprint Plotter', font:'Inter Regular', fit:'Blueprint 21 · Forms'},
    {id:'10', slug:'riso-letterpress', name:'Riso Letterpress', font:'Cooper Bold', fit:'Material · Risograph'},
    {id:'11', slug:'hollow-poster', name:'Hollow Poster', font:'Archivo Black Outline', fit:'Wireframe · Display'},
    {id:'12', slug:'italic-bookplate', name:'Italic Bookplate', font:'Bodoni Moda Italic', fit:'Journal · Literary'},
    {id:'13', slug:'lowercase-swiss', name:'Lowercase Swiss', font:'Inter Bold Lower', fit:'Modern · Clean'},
    {id:'14', slug:'typewriter-code', name:'Typewriter Code', font:'IBM Plex Mono Lower', fit:'Terminal · Index'},
    {id:'15', slug:'stencil-timetable', name:'Stencil Timetable', font:'Barlow Outline', fit:'Architectural · Draft'},
    {id:'16', slug:'bubble-outline', name:'Bubble Outline', font:'Bagel Fat Outline', fit:'Zine · Stamp'},
    {id:'17', slug:'woodtype-caps', name:'Woodtype Caps', font:'Cooper Bold Caps', fit:'Broadsheet · Press'},
    {id:'18', slug:'micro-index', name:'Micro Index', font:'Inter Regular Tracked', fit:'Index · Specimen'},
    {id:'19', slug:'notebook-caps', name:'Notebook Caps', font:'Kalam Caps', fit:'Sketch · Margin'},
    {id:'20', slug:'roman-inscription', name:'Roman Inscription', font:'Bodoni Moda Caps', fit:'Classic · Colophon'},
  ]

  // Symmetrical speed bell-curve: calm 1.8s hero rest -> accelerate -> 80ms peak -> decelerate -> seamless loop!
  const DURATIONS = [1800,460,340,250,190,145,115,95,85,80,80,85,95,115,145,190,250,340,460,620]

  const stage = document.getElementById('brandStage')
  const mount = document.getElementById('brandMount')
  const caption = document.getElementById('brandCaption')
  const grid = document.getElementById('brandGrid')
  const mono = document.getElementById('brandMono')
  if (!stage || !mount || !grid || !mono) return

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  let idx = 0, hovered = false, timer = null

  // Preload all 20 outlined vector SVGs inside the hero stage so frame flips are 0ms instant!
  const heroImgs = VERSIONS.map((v, i) => {
    const img = document.createElement('img')
    img.src = `brand/logos/${v.id}-${v.slug}.svg`
    img.alt = i === 0 ? 'Open Stationery' : ''
    img.className = 'brand-hero-img' + (i === 0 ? ' is-on' : '')
    img.decoding = 'sync'
    mount.appendChild(img)
    return img
  })

  // Render all 20 transparent/white specimen cards + monochrome colophon strip
  VERSIONS.forEach((v, i) => {
    const card = document.createElement('div')
    card.className = 'brand-card' + (i === 0 ? ' is-live' : '')
    card.innerHTML = `
      <div class="brand-swatch"><img src="brand/logos/${v.id}-${v.slug}.svg" alt="Open Stationery — ${v.name}"></div>
      <div class="brand-card-foot">
        <span class="brand-card-title"><em>${v.id}</em>${v.name}</span>
        <span class="brand-card-meta">${v.font} · ${v.fit}</span>
      </div>`
    card.addEventListener('click', () => {
      clearTimeout(timer)
      show(i)
      stage.scrollIntoView({behavior: 'smooth', block: 'center'})
      if (!reduced) timer = setTimeout(tick, 2000)
    })
    grid.appendChild(card)

    const cell = document.createElement('div')
    cell.className = 'brand-mono-cell'
    cell.innerHTML = `<span class="num">${v.id}</span><img src="brand/logos/${v.id}-${v.slug}-mono.svg" alt="${v.name} monochrome">`
    mono.appendChild(cell)
  })

  const cards = [...grid.querySelectorAll('.brand-card')]
  function show(next) {
    heroImgs[idx].classList.remove('is-on')
    cards[idx].classList.remove('is-live')
    idx = (next + VERSIONS.length) % VERSIONS.length
    heroImgs[idx].classList.add('is-on')
    cards[idx].classList.add('is-live')
    const v = VERSIONS[idx]
    if (caption) caption.textContent = `${v.id} / 20  ·  ${v.name}  —  ${v.font}`
  }

  function tick() {
    if (hovered || reduced) return
    show(idx + 1)
    timer = setTimeout(tick, DURATIONS[idx])
  }

  stage.addEventListener('pointerenter', () => { hovered = true; clearTimeout(timer) })
  stage.addEventListener('pointerleave', () => {
    hovered = false
    if (!reduced) { clearTimeout(timer); timer = setTimeout(tick, 320) }
  })
  stage.addEventListener('click', () => {
    hovered = false
    clearTimeout(timer)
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

  if (!reduced) timer = setTimeout(tick, DURATIONS[0])
})()
