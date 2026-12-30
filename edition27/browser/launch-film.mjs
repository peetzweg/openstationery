/**
 * Render a silent, seamlessly looping 18-second 1920x1080 launch film for Open Stationery.
 * Uses real high-resolution vector plates, pen-note overlays, ink editions and paper templates.
 * Output: build/openstationery-launch.mp4 (plus keyframe proofs when --stills is passed).
 */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const stillsOnly=process.argv.includes('--stills')
const outFile=resolve(process.argv.find(a=>a.endsWith('.mp4'))||'build/openstationery-launch.mp4')
const stillsDir=resolve('build/launch-stills')

const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
try{
  const page=await browser.newPage({viewport:{width:1920,height:1080}})
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  await page.waitForSelector('#grid article')

  // Load high-res covers for the wide range showcase
  const rangeSlugs=[
    'long-weekend','blueprint-21','longhand','silverprint','quicksilver','linefeed',
    'field-trip','register','sidenote','contact-strip','phosphor','tide-21',
    'overcrank','shin-hanga-vista','matisse-cutouts','nocturne-arch',
    'dot-grid-metric','square-grid-imperial','lined-imperial','dot-grid-imperial',
    'square-grid-metric','lined-metric','perforation','concertina'
  ]
  const coverMap={}
  for(const slug of rangeSlugs){
    coverMap[slug]='data:image/webp;base64,'+(await readFile(resolve('docs',slug,'original/cover.webp'))).toString('base64')
  }
  const penNotes={
    'long-weekend':'data:image/svg+xml;base64,'+(await readFile(resolve('docs/long-weekend/notes-01-pen.svg'))).toString('base64'),
    'sidenote':'data:image/svg+xml;base64,'+(await readFile(resolve('docs/sidenote/notes-01-pen.svg'))).toString('base64')
  }

  // Render crisp 2400px+ vector plates directly via the live Stationery press engine
  await page.evaluate(async({coverMap,penNotes})=>{
    await Promise.all([
      'bold 120px Inter','400 40px Inter','700 48px Inter',
      '96px Cooper','24px Plex','18px Plex'
    ].map(s=>document.fonts.load(s)))

    const loadImg=async src=>{
      const im=new Image()
      im.src=src
      await im.decode()
      return im
    }
    const renderPlate=async(slug,opts={})=>{
      const item=items.find(v=>v.id===slug)
      const size=opts.size||item.wall
      const dims=item.landscape?[...papers[size]].reverse():papers[size]
      const job={
        attribution:item.attribution,author:item.author.name,
        lang:opts.lang||'en',photos:null,sheetSpec:item.sheetSpec||null,
        slug:item.id,title:item.title,dims,size,
        set:item.kind==='month',roll:false,page:opts.page||1,
        extra:opts.extra||'',ink:opts.ink||'original'
      }
      const svg=await window.Stationery.preview(job)
      const blob=new Blob([svg],{type:'image/svg+xml'})
      const url=URL.createObjectURL(blob)
      try{
        const im=await loadImg(url)
        const targetW=opts.width||2200
        const targetH=Math.round(targetW*dims[1]/dims[0])
        const c=document.createElement('canvas')
        c.width=targetW;c.height=targetH
        const ctx=c.getContext('2d',{alpha:false})
        ctx.fillStyle='#ffffff'
        ctx.fillRect(0,0,targetW,targetH)
        ctx.drawImage(im,0,0,targetW,targetH)
        return c
      }finally{URL.revokeObjectURL(url)}
    }

    const covers={}
    await Promise.all(Object.entries(coverMap).map(async([k,v])=>{covers[k]=await loadImg(v)}))
    const notes={
      'long-weekend':await loadImg(penNotes['long-weekend']),
      'sidenote':await loadImg(penNotes['sidenote'])
    }

    // High-res vector renders for macro closeups, week-start switch, 10 languages, ink wipes & paper
    const hires={
      lwEnMon:await renderPlate('long-weekend',{width:2400,lang:'en',extra:''}),
      lwEnSun:await renderPlate('long-weekend',{width:2400,lang:'en',extra:'-sun'}),
      lwEs:await renderPlate('long-weekend',{width:2400,lang:'es'}),
      lwFr:await renderPlate('long-weekend',{width:2400,lang:'fr'}),
      lwHi:await renderPlate('long-weekend',{width:2400,lang:'hi'}),
      lwKo:await renderPlate('long-weekend',{width:2400,lang:'ko'}),
      lwJa:await renderPlate('long-weekend',{width:2400,lang:'ja'}),
      sidenoteEn:await renderPlate('sidenote',{width:1800,size:'a5',lang:'en'}),
      sidenoteEs:await renderPlate('sidenote',{width:1800,size:'a5',lang:'es'}),
      sidenoteFr:await renderPlate('sidenote',{width:1800,size:'a5',lang:'fr'}),
      sidenoteHi:await renderPlate('sidenote',{width:1800,size:'a5',lang:'hi'}),
      sidenoteKo:await renderPlate('sidenote',{width:1800,size:'a5',lang:'ko'}),
      sidenoteJa:await renderPlate('sidenote',{width:1800,size:'a5',lang:'ja'}),
      bpOrig:await renderPlate('blueprint-21',{width:2400,ink:'original'}),
      bpCarbon:await renderPlate('blueprint-21',{width:2400,ink:'carbon'}),
      bpIris:await renderPlate('blueprint-21',{width:2400,ink:'iris'}),
      bpPlum:await renderPlate('blueprint-21',{width:2400,ink:'#723699'}),
      bpVermilion:await renderPlate('blueprint-21',{width:2400,ink:'#c6402a'}),
      dotMetric:await renderPlate('dot-grid-metric',{width:1800,size:'a4'}),
      sqImperial:await renderPlate('square-grid-imperial',{width:1800,size:'letter'}),
      linedImp:await renderPlate('lined-imperial',{width:1800,size:'letter'}),
      quicksilver:await renderPlate('quicksilver',{width:2000}),
      phosphor:await renderPlate('phosphor',{width:2200}),
      overcrank:await renderPlate('overcrank',{width:2000}),
      fieldTrip:await renderPlate('field-trip',{width:2000})
    }

    const W=1920,H=1080,TAU=Math.PI*2
    const canvas=document.createElement('canvas')
    canvas.width=W;canvas.height=H
    const c=canvas.getContext('2d',{alpha:false})
    c.imageSmoothingQuality='high'

    const BLUE='#073fce',INK='#131414',STOCK='#fbfbfa',MAT='#eeefec',LINE='#d2d3d0',MUTED='#656665',CREAM='#fffdf4'
    const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x))
    const lerp=(a,b,t)=>a+(b-a)*t
    const ease=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2}
    const easeOut=t=>1-Math.pow(1-clamp(t),3)
    const seg=(t,a,b)=>clamp((t-a)/(b-a))

    function drawCoil(cx,cy,width,scaleY,t,color,lw=1.7){
      c.save()
      c.translate(cx,cy)
      c.strokeStyle=color
      c.lineWidth=lw
      for(let j=0;j<53;j++){
        const a=j/52
        const phase=t*TAU*3+a*TAU*.72
        const y=22*Math.sin(phase)*scaleY
        const r=(44+40*Math.sin(a*Math.PI)+9*Math.cos(phase))*scaleY
        c.beginPath()
        c.ellipse(a*width,y,22*scaleY,r,Math.PI*(a*1.35-.13)+TAU*t,0,TAU)
        c.stroke()
      }
      c.restore()
    }

    function drawSheet(img,x,y,w,h,opts={}){
      c.save()
      c.translate(x+w/2,y+h/2)
      if(opts.rot)c.rotate(opts.rot)
      c.shadowBlur=opts.shadow??34
      c.shadowOffsetX=opts.sx??4
      c.shadowOffsetY=opts.sy??16
      c.shadowColor=opts.shadowColor||'rgba(14,18,32,0.18)'
      c.fillStyle='#ffffff'
      c.fillRect(-w/2,-h/2,w,h)
      c.shadowColor='transparent'
      c.drawImage(img,-w/2,-h/2,w,h)
      if(opts.overlay){
        c.save()
        c.globalAlpha=opts.overlayAlpha??1
        c.drawImage(opts.overlay,-w/2,-h/2,w,h)
        c.restore()
      }
      // Subtle paper sheen
      const sheen=c.createLinearGradient(-w/2,h/2,w/2,-h/2)
      sheen.addColorStop(0,'rgba(20,16,8,0.045)')
      sheen.addColorStop(0.45,'rgba(255,255,255,0)')
      sheen.addColorStop(1,'rgba(255,255,255,0.055)')
      c.fillStyle=sheen
      c.fillRect(-w/2,-h/2,w,h)
      c.restore()
    }

    function drawHud(tag,title,rightText,dark=false,alpha=1){
      if(alpha<=.005)return
      c.save()
      c.globalAlpha=alpha
      const fg=dark?CREAM:INK,sub=dark?'rgba(255,253,244,0.68)':MUTED,rule=dark?'rgba(255,253,244,0.22)':LINE
      c.fillStyle=rule
      c.fillRect(72,72,W-144,1.5)
      c.font='500 18px Plex'
      c.letterSpacing='1.2px'
      c.fillStyle=dark?CREAM:BLUE
      c.fillText(tag,72,54)
      c.fillStyle=sub
      c.textAlign='right'
      c.fillText(rightText,W-72,54)
      c.textAlign='left'
      if(title){
        c.font='700 44px Inter'
        c.letterSpacing='-2.2px'
        c.fillStyle=fg
        c.fillText(title,72,H-54)
      }
      c.restore()
    }

    function drawPill(x,y,label,active,dot=null){
      c.save()
      c.font='500 22px Inter'
      c.letterSpacing='-0.4px'
      const tw=c.measureText(label).width
      const pw=tw+(dot?56:40),ph=48,r=24
      c.beginPath()
      c.roundRect(x,y,pw,ph,r)
      c.fillStyle=active?INK:STOCK
      c.fill()
      c.lineWidth=1.5
      c.strokeStyle=active?INK:LINE
      c.stroke()
      let tx=x+20
      if(dot){
        c.beginPath()
        c.arc(x+24,y+ph/2,7.5,0,TAU)
        c.fillStyle=dot
        c.fill()
        c.strokeStyle=active?'rgba(255,255,255,0.45)':'rgba(0,0,0,0.2)'
        c.lineWidth=1
        c.stroke()
        tx=x+41
      }
      c.fillStyle=active?'#ffffff':INK
      c.textBaseline='middle'
      c.fillText(label,tx,y+ph/2+1)
      c.restore()
      return pw
    }

    // Scene 1 & seamless loop anchor (cobalt masthead + gliding diagonal print columns)
    const heroCols=[
      ['quicksilver','field-trip','dot-grid-metric','longhand','overcrank','perforation'],
      ['blueprint-21','silverprint','lined-imperial','phosphor','sidenote','square-grid-imperial']
    ]
    function renderTitle(tGlobal,localT,closing=false){
      c.fillStyle=BLUE
      c.fillRect(0,0,W,H)
      // Right-side kinetic angled print columns
      c.save()
      c.translate(1335,540)
      c.rotate(0.21)
      for(let col=0;col<2;col++){
        const list=heroCols[col]
        const cw=360,ch=cw*1.414,gap=26,pitch=ch+gap
        // Continuous cyclic position synced to tGlobal so t=0 and t=1 match identically!
        const shift=(tGlobal*list.length)*(col?-1:1)
        for(let i=Math.floor(shift)-2;i<=Math.floor(shift)+2;i++){
          const idx=((i%list.length)+list.length)%list.length
          const slug=list[idx],im=covers[slug]
          const ratio=im.width/im.height
          const w=ratio>1.05?cw*1.08:cw
          const h=w/ratio
          const x=col*(cw+34)-cw*.55+(cw-w)/2
          const y=(i-shift)*pitch-h/2-(col?140:0)
          if(y>920||y+h<-920)continue
          drawSheet(im,x,y,w,h,{shadow:38,sx:6,sy:18,shadowColor:'rgba(2,12,56,0.48)'})
        }
      }
      c.restore()

      // Left-side cobalt gradient vignette so typography stays razor-crisp
      const mask=c.createLinearGradient(0,0,980,0)
      mask.addColorStop(0,BLUE)
      mask.addColorStop(0.72,BLUE)
      mask.addColorStop(1,'rgba(7,63,206,0)')
      c.fillStyle=mask
      c.fillRect(0,0,980,H)

      // Typography + rotating wire coil
      c.fillStyle=CREAM
      c.font='128px Cooper'
      c.letterSpacing='-6px'
      c.fillText('Open',82,226)
      c.fillText('Stationery',82,334)

      drawCoil(96,506,560,1.06,tGlobal,CREAM,1.85)

      c.font='700 228px Inter'
      c.letterSpacing='-19px'
      c.fillStyle=CREAM
      c.fillText('2027',68,856)

      c.font='500 23px Plex'
      c.letterSpacing='1.1px'
      c.fillStyle=CREAM
      c.fillText('133 OPEN-SOURCE TEMPLATES',84,924)
      c.fillStyle='rgba(255,253,244,0.78)'
      c.fillText('CALENDARS · PLANNERS · PAPER',84,962)
      c.fillStyle=CREAM
      c.fillText(closing?'OPENSTATIONERY.COM':'PDF + SVG · CC BY 4.0',84,1004)
    }

    // Scene 2: Wide range masonry gallery panning smoothly across all styles + categories
    const wallRows=[
      ['long-weekend','blueprint-21','longhand'],
      ['quicksilver','silverprint','dot-grid-metric','linefeed'],
      ['sidenote','phosphor','square-grid-imperial','field-trip'],
      ['shin-hanga-vista','tide-21','lined-imperial','overcrank'],
      ['matisse-cutouts','register','contact-strip','nocturne-arch']
    ]
    function renderRange(u){
      c.fillStyle=STOCK
      c.fillRect(0,0,W,H)
      const panY=lerp(130,-760,ease(u))
      const rowH=370,gap=24,margin=72
      c.save()
      c.beginPath()
      c.rect(0,88,W,H-188)
      c.clip()
      for(let r=0;r<wallRows.length;r++){
        const slugs=wallRows[r]
        const weights=slugs.map(s=>covers[s].width/covers[s].height>1.05?1.36:0.74)
        const sum=weights.reduce((a,b)=>a+b,0)
        const availW=W-margin*2-gap*(slugs.length-1)
        const h=Math.min(rowH,availW/sum)
        const driftX=(r%2?1:-1)*lerp(-22,22,u)
        let x=margin+driftX
        const y=110+panY+r*(rowH+52)
        for(let i=0;i<slugs.length;i++){
          const im=covers[slugs[i]],ratio=im.width/im.height
          const cw=h*weights[i]
          c.fillStyle=MAT
          c.fillRect(x,y,cw,h)
          const pad=14
          const pw=Math.min(cw-pad*2,(h-pad*2)*ratio),ph=pw/ratio
          drawSheet(im,x+(cw-pw)/2,y+(h-ph)/2,pw,ph,{shadow:16,sx:0,sy:6,shadowColor:'rgba(0,0,0,0.12)'})
          x+=cw+gap
        }
      }
      c.restore()

      // Bottom pill bar showcasing the range
      c.fillStyle=STOCK
      c.fillRect(0,H-106,W,106)
      c.fillStyle=LINE
      c.fillRect(72,H-106,W-144,1.5)
      const cats=['Annual','Monthly','Write-in','Photos','Paper · Metric','Paper · Imperial','Minimal','Typography']
      const activeIdx=Math.min(cats.length-1,Math.floor(u*cats.length))
      let px=72
      for(let i=0;i<cats.length;i++){
        px+=drawPill(px,H-76,cats[i],i===activeIdx)+12
      }
      drawHud('01 / THE COLLECTION','','133 DESIGNS · OPEN SOURCE',false,1)
    }

    // Scene 3: Macro close-up of print details, handwritten notes & 10 print languages!
    const langShowcase=[
      {lw:hires.lwEnMon,sn:hires.sidenoteEn,label:'English'},
      {lw:hires.lwEs,sn:hires.sidenoteEs,label:'Español'},
      {lw:hires.lwFr,sn:hires.sidenoteFr,label:'Français'},
      {lw:hires.lwHi,sn:hires.sidenoteHi,label:'हिन्दी'},
      {lw:hires.lwKo,sn:hires.sidenoteKo,label:'한국어'},
      {lw:hires.lwJa,sn:hires.sidenoteJa,label:'日本語'}
    ]
    function renderMacro(u){
      c.fillStyle='#e7e7e3'
      c.fillRect(0,0,W,H)
      const langStep=Math.min(langShowcase.length-1,Math.floor(u*langShowcase.length))
      const cur=langShowcase[langStep]
      // Left 62%: Dramatic macro pan across Long weekend cycling through languages with pen notes
      const splitX=1180
      c.save()
      c.beginPath()
      c.rect(72,102,splitX-96,H-210)
      c.clip()
      c.fillStyle='#e2e2de'
      c.fillRect(72,102,splitX-96,H-210)

      const zoom=lerp(1.12,1.34,ease(u))
      const lwW=cur.lw.width*0.64*zoom
      const lwH=cur.lw.height*0.64*zoom
      const panX=lerp(95,-260,ease(u))
      const panY=lerp(112,-95,ease(u))
      const noteAlpha=ease(seg(u,0.08,0.32))
      drawSheet(cur.lw,panX,panY,lwW,lwH,{
        rot:-0.012,shadow:40,sy:20,
        overlay:notes['long-weekend'],overlayAlpha:noteAlpha
      })
      c.restore()

      // Right 38%: Crisp A5 Sidenote cycling in sync through all 6 featured scripts
      const rx=splitX+12,rw=W-72-rx,rh=H-210
      c.fillStyle=MAT
      c.fillRect(rx,102,rw,rh)
      const sh=rh-142,sw=sh*(cur.sn.width/cur.sn.height)
      const sx=rx+(rw-sw)/2,sy=102+24
      drawSheet(cur.sn,sx,sy,sw,sh,{
        shadow:24,sy:12,
        overlay:notes['sidenote'],overlayAlpha:noteAlpha
      })
      // 2 neat rows of language pills under Sidenote
      let lpx=rx+28,lpy=102+rh-104
      for(let i=0;i<langShowcase.length;i++){
        if(i===3){lpx=rx+28;lpy+=56}
        lpx+=drawPill(lpx,lpy,langShowcase[i].label,i===langStep)+10
      }

      drawHud('02 / 10 PRINT LANGUAGES','English, Español, Français, हिन्दी, 한국어, 日本語 & more','FILLABLE PDF + SVG',false,1)
    }

    // Scene 4: Live Monday ↔ Sunday Week-Start Switch (toggling Long weekend cleanly!)
    function renderWeekStart(u){
      c.fillStyle=MAT
      c.fillRect(0,0,W,H)
      // Three beats: hold Monday (0..0.22), wipe to Sunday (0.22..0.52), hold Sunday (0.52..0.72), wipe back to Monday (0.72..0.95)
      let wipe=0,showSun=false
      if(u<0.22){wipe=0;showSun=false}
      else if(u<0.52){wipe=ease(seg(u,0.22,0.52));showSun=wipe>0.5}
      else if(u<0.72){wipe=1;showSun=true}
      else{wipe=1-ease(seg(u,0.72,0.96));showSun=wipe>0.5}

      const scale=lerp(1.0,1.06,u)
      const baseH=740*scale,baseW=baseH*1.414
      const sx=(W-baseW)/2,sy=(H-baseH)/2-14

      drawSheet(hires.lwEnMon,sx,sy,baseW,baseH,{shadow:44,sy:22,shadowColor:'rgba(10,18,44,0.18)'})
      if(wipe>0){
        const wipeX=sx+baseW*wipe
        c.save()
        c.beginPath()
        c.rect(sx,sy,baseW*wipe,baseH)
        c.clip()
        c.drawImage(hires.lwEnSun,sx,sy,baseW,baseH)
        c.restore()
        if(wipe<0.995){
          c.fillStyle=BLUE
          c.fillRect(wipeX-1.5,sy-16,3,baseH+32)
        }
      }

      // Live Monday / Sunday toggle pills at bottom right
      let px=1360
      px+=drawPill(px,H-88,'Monday first',!showSun)+12
      drawPill(px,H-88,'Sunday first',showSun)

      drawHud('03 / FIRST DAY OF WEEK','Switch between Monday-first and Sunday-first layouts','ONE-CLICK REFLOW',false,1)
    }

    // Scene 4: Live ink switching across Blueprint 21 with crisp vertical wipe!
    function renderInks(u){
      c.fillStyle=MAT
      c.fillRect(0,0,W,H)
      const editions=[
        {img:hires.bpOrig,label:'Original',dot:'#073fce'},
        {img:hires.bpCarbon,label:'Carbon · B/W',dot:'#131414'},
        {img:hires.bpIris,label:'Iris · Colour',dot:'#007d3f'},
        {img:hires.bpPlum,label:'Plum #723699',dot:'#723699'},
        {img:hires.bpVermilion,label:'Vermilion #C6402A',dot:'#c6402a'}
      ]
      const stages=editions.length-1
      const pos=u*stages
      const idx=Math.min(stages-1,Math.floor(pos))
      const frac=ease(clamp((pos-idx-0.12)/0.72))

      // Subtle slow zoom-in on Blueprint 21
      const scale=lerp(1.0,1.09,u)
      const baseH=740*scale,baseW=baseH*1.414
      const sx=(W-baseW)/2,sy=(H-baseH)/2-14

      // Draw base card shadow + current edition
      drawSheet(editions[idx].img,sx,sy,baseW,baseH,{shadow:44,sy:22,shadowColor:'rgba(10,18,44,0.18)'})
      // Wipe next edition in from left to right with crisp cobalt hairline!
      if(frac>0){
        const wipeX=sx+baseW*frac
        c.save()
        c.beginPath()
        c.rect(sx,sy,baseW*frac,baseH)
        c.clip()
        c.drawImage(editions[idx+1].img,sx,sy,baseW,baseH)
        c.restore()
        if(frac<0.995){
          c.fillStyle=BLUE
          c.fillRect(wipeX-1.5,sy-16,3,baseH+32)
        }
      }

      // Live ink pills along bottom right
      const activeEdition=frac>0.5?idx+1:idx
      let px=760
      for(let i=0;i<editions.length;i++){
        px+=drawPill(px,H-88,editions[i].label,i===activeEdition,editions[i].dot)+10
      }
      drawHud('04 / LIVE RECOLOURING','Any ink, instant vector print','NO SERVER · RUNS IN BROWSER',false,1)
    }

    // Scene 5: Everyday stationery paper — Metric & Imperial 1:1 true scale + macro loupe!
    function renderPaper(u){
      c.fillStyle=STOCK
      c.fillRect(0,0,W,H)

      // Three crisp full sheets fanned across the left/center
      const sheets=[
        {img:hires.dotMetric,title:'Dot grid · 5 mm',sub:'Metric · A4',x:92,y:160,rot:-0.032},
        {img:hires.sqImperial,title:'Square grid · ¼ in',sub:'Imperial · Letter',x:445,y:145,rot:0.008},
        {img:hires.linedImp,title:'Lined · 9/32 in',sub:'Imperial · College',x:805,y:165,rot:0.032}
      ]
      for(let i=0;i<sheets.length;i++){
        const s=sheets[i]
        const rise=easeOut(seg(u,i*0.08,i*0.08+0.35))
        const sh=625,sw=sh*(s.img.width/s.img.height)
        const yOff=lerp(70,0,rise)
        drawSheet(s.img,s.x,s.y+yOff,sw,sh,{rot:s.rot,shadow:34,sy:16})
        // Clean caption beneath
        c.save()
        c.globalAlpha=rise
        c.font='600 20px Inter'
        c.fillStyle=INK
        c.fillText(s.title,s.x+16,s.y+sh+44)
        c.font='500 14px Plex'
        c.fillStyle=MUTED
        c.fillText(s.sub.toUpperCase(),s.x+16,s.y+sh+68)
        c.restore()
      }

      // Right side: Crisp circular macro loupe zooming into the live dot/grid/line ruling!
      const loupeX=1610,loupeY=460,loupeR=208
      const focusIdx=u<0.34?0:u<0.67?1:2
      const focusImg=sheets[focusIdx].img
      const focusSpec=['5.00 MM EXACT PITCH','0.25 IN · 4 SQ / IN','9/32 IN COLLEGE RULED'][focusIdx]
      const pan=Math.sin(u*Math.PI*2)*45

      c.save()
      c.shadowBlur=40;c.shadowOffsetY=18;c.shadowColor='rgba(7,63,206,0.22)'
      c.beginPath();c.arc(loupeX,loupeY,loupeR,0,TAU)
      c.fillStyle='#ffffff';c.fill()
      c.shadowColor='transparent'
      c.clip()
      const zw=focusImg.width*0.95,zh=focusImg.height*0.95
      c.drawImage(focusImg,loupeX-zw*0.26+pan,loupeY-zh*0.22-pan*0.5,zw,zh)
      // Subtle precision crosshairs
      c.strokeStyle='rgba(7,63,206,0.28)'
      c.lineWidth=1.5
      c.beginPath()
      c.moveTo(loupeX-loupeR,loupeY);c.lineTo(loupeX+loupeR,loupeY)
      c.moveTo(loupeX,loupeY-loupeR);c.lineTo(loupeX,loupeY+loupeR)
      c.stroke()
      c.restore()

      c.beginPath();c.arc(loupeX,loupeY,loupeR,0,TAU)
      c.lineWidth=3;c.strokeStyle=BLUE;c.stroke()

      c.font='500 18px Plex'
      c.fillStyle=BLUE
      c.textAlign='center'
      c.fillText('1:1 MACRO · '+focusSpec,loupeX,loupeY+loupeR+42)
      c.fillStyle=MUTED
      c.fillText('A5 · A4 · A3 · LETTER · LEGAL · TABLOID',loupeX,loupeY+loupeR+72)
      c.textAlign='left'

      drawHud('05 / EVERYDAY STATIONERY','Dot grid, square grid & lined — metric & imperial','TRUE PHYSICAL SCALE',false,1)
    }

    // Scene 6: Fast macro montage of graphic art -> cobalt wipe seamlessly back to Frame 0!
    const montage=[
      {img:hires.quicksilver,label:'QUICKSILVER · MATERIAL STUDIES',dark:false,zoom:1.55,ox:-0.08,oy:-0.16},
      {img:hires.phosphor,label:'PHOSPHOR · TERMINAL',dark:true,zoom:1.45,ox:-0.05,oy:-0.04},
      {img:hires.overcrank,label:'OVERCRANK · TYPE IN RELIEF',dark:false,zoom:1.48,ox:-0.04,oy:-0.12},
      {img:hires.fieldTrip,label:'FIELD TRIP · OFF DUTY',dark:false,zoom:1.52,ox:-0.06,oy:-0.05}
    ]
    function renderClosing(tGlobal,u){
      // First 62% of scene 6: 4 punchy macro beats; final 38%: clean cobalt shutter back to Title!
      const wipeStart=0.62
      const mU=clamp(u/wipeStart)
      const idx=Math.min(montage.length-1,Math.floor(mU*montage.length))
      const subU=(mU*montage.length)-idx
      const m=montage[idx]

      c.fillStyle=m.dark?'#0c0f0d':MAT
      c.fillRect(0,0,W,H)
      const sc=lerp(m.zoom,m.zoom+0.09,subU)
      const iw=W*sc,ih=iw*(m.img.height/m.img.width)
      const ix=(W-iw)/2+W*m.ox,iy=(H-ih)/2+H*m.oy
      c.drawImage(m.img,ix,iy,iw,ih)
      c.fillStyle=m.dark?'rgba(12,15,13,0.88)':'rgba(251,251,250,0.92)'
      c.fillRect(0,0,W,84)
      drawHud('06 / 23 SERIES · 124 TEMPLATES','',m.label,m.dark,1)

      if(u>wipeStart){
        const w=ease(seg(u,wipeStart,1))
        c.save()
        c.beginPath()
        c.rect(0,0,W*w,H)
        c.clip()
        renderTitle(tGlobal,w,true)
        c.restore()
      }
    }

    // Master timeline (21s seamless loop, t in [0, 1))
    window.renderLaunchFrame=t=>{
      // Scene boundaries (exact fractions of 21s):
      // S1 Title:      0.000 -> 0.125 (2.6s)
      // S2 Range:      0.125 -> 0.275 (3.2s)
      // S3 Languages:  0.275 -> 0.465 (4.0s — 6 live languages + pen detail!)
      // S4 Mon/Sun:    0.465 -> 0.615 (3.1s — live Monday ↔ Sunday reflow!)
      // S5 Inks:       0.615 -> 0.755 (2.9s — 5 live ink wipes!)
      // S6 Paper:      0.755 -> 0.880 (2.6s — true 1:1 metric & imperial!)
      // S7 Closing:    0.880 -> 1.000 (2.5s — macro montage -> seamless loop to S1!)
      if(t<0.125){
        renderTitle(t,t/0.125,false)
        if(t>0.100){
          const w=ease(seg(t,0.100,0.125))
          c.save()
          c.beginPath();c.rect(0,H*(1-w),W,H*w);c.clip()
          renderRange(0)
          c.restore()
        }
      }else if(t<0.275){
        renderRange((t-0.125)/0.150)
      }else if(t<0.465){
        renderMacro((t-0.275)/0.190)
      }else if(t<0.615){
        renderWeekStart((t-0.465)/0.150)
      }else if(t<0.755){
        renderInks((t-0.615)/0.140)
      }else if(t<0.880){
        renderPaper((t-0.755)/0.125)
      }else{
        renderClosing(t,(t-0.880)/0.120)
      }
      return canvas.toDataURL('image/jpeg',0.95).split(',')[1]
    }
  },{coverMap,penNotes})

  const frame=async t=>Buffer.from(await page.evaluate(x=>window.renderLaunchFrame(x),t),'base64')
  await mkdir(resolve('build'),{recursive:true})

  if(stillsOnly){
    await mkdir(stillsDir,{recursive:true})
    const checkpoints=[
      ['01-title',0.0],
      ['02-range',0.20],
      ['03-lang-es',0.32],
      ['03-lang-hi',0.39],
      ['04-mon-sun',0.525],
      ['05-inks',0.68],
      ['06-paper',0.82],
      ['07-montage',0.92]
    ]
    for(const [name,t] of checkpoints){
      await writeFile(resolve(stillsDir,name+'.jpg'),await frame(t))
      console.log('Saved still',name)
    }
  }else{
    const fps=30,seconds=21,total=fps*seconds
    const encoder=spawn('ffmpeg',[
      '-hide_banner','-loglevel','error','-y',
      '-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-',
      '-vf','format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-vcodec','libx264','-preset','slow','-crf','19','-an','-movflags','+faststart',
      outFile
    ],{stdio:['pipe','ignore','inherit']})
    const closed=once(encoder,'close')
    for(let i=0;i<total;i++){
      const buf=await frame(i/total)
      if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain')
      if((i+1)%90===0)console.log(`Rendered ${i+1}/${total} frames`)
    }
    encoder.stdin.end()
    if((await closed)[0])throw Error('ffmpeg failed')
    console.log('Saved launch video:',outFile)
  }
}finally{
  await browser.close()
}
