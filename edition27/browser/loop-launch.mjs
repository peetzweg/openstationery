/**
 * Render a chill, silent, seamlessly looping 24-second 1920x1080 social launch loop for Open Stationery.
 * - Pure plain-white (#ffffff) templates only, rendered live via window.Stationery.preview()
 * - Bold ink-heavy templates timed right onto Slide 4 (Any Ink) so color wipes pop dramatically
 * - Live language switches, Monday<->Sunday flips, and smooth diagonal ink wipes on scrolling sheets
 * - Staggered per-line baseline-masked title transitions (zero overlap, clean breath between slides)
 * - Open Helix logo before "Open Stationery" with NO ghost trace: traces in once at start, traces out at end
 * Output: build/openstationery-loop.mp4 (plus keyframe proofs when --stills is passed).
 */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {writeFile,mkdir} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const stillsOnly=process.argv.includes('--stills')
const outFile=resolve(process.argv.find(a=>a.endsWith('.mp4'))||'build/openstationery-loop.mp4')
const stillsDir=resolve('build/loop-stills')

const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
try{
  const page=await browser.newPage({viewport:{width:1920,height:1080}})
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  await page.waitForSelector('#grid article')

  // 100% verified pure plain-white (#ffffff) templates, choreographed to match each slide:
  // Slide 1 (0.00-0.17): carriage + date-wheel
  // Slide 2 (0.17-0.33, Languages): date-wheel + sidenote (huge month names & weekdays)
  // Slide 3 (0.33-0.50, Mon/Sun): sidenote + blueprint-21 (clear weekday columns & weekend tint)
  // Slide 4 (0.50-0.67, Any Ink): blueprint-21 + day-train + slipcase + reservoir (bold heavy-ink plates!)
  // Slide 5 (0.67-0.83, Metric & Imperial): square-grid-metric + lined-metric
  // Slide 6 (0.83-1.00, Vector PDF & SVG): carriage + tabstop
  const lanes=[
    {
      width:670, dir:1, phaseOffset:0.95,
      cards:[
        {id:'carriage',   slug:'carriage',           isPaper:false},
        {id:'date-wheel', slug:'date-wheel',         isPaper:false},
        {id:'sidenote',   slug:'sidenote',           isPaper:false, size:'a5'},
        {id:'blueprint',  slug:'blueprint-21',       isPaper:false},
        {id:'day-train',  slug:'day-train',          isPaper:false},
        {id:'sq-metric',  slug:'square-grid-metric', isPaper:true,  size:'a5'}
      ]
    },
    {
      width:540, dir:-1, phaseOffset:0.42,
      cards:[
        {id:'slipcase',    slug:'slipcase',     isPaper:false},
        {id:'reservoir',   slug:'reservoir',    isPaper:false},
        {id:'tabstop',     slug:'tabstop',      isPaper:false},
        {id:'seven-lines', slug:'seven-lines',  isPaper:false},
        {id:'lined-m',     slug:'lined-metric', isPaper:true, size:'a5'}
      ]
    }
  ]

  const langCycle=['en','es','fr','de','hi','ja','ko']
  const inkCycle=[
    {name:'COBALT',    hex:'#073fce', ink:'original'},
    {name:'VERMILION', hex:'#c6402a', ink:'#c6402a'},
    {name:'FOREST',    hex:'#15704a', ink:'#15704a'},
    {name:'PLUM',      hex:'#6e3494', ink:'#6e3494'},
    {name:'CARBON',    hex:'#131414', ink:'carbon'},
    {name:'COBALT',    hex:'#073fce', ink:'original'}
  ]

  await page.evaluate(async({lanes,langCycle,inkCycle})=>{
    await Promise.all([
      '700 104px Inter','600 38px Inter','500 38px Inter',
      '84px Cooper','700 36px Plex','600 32px Plex','600 28px Plex','600 26px Plex','500 26px Plex'
    ].map(s=>document.fonts.load(s)))

    const loadImg=async src=>{
      const im=new Image()
      im.src=src
      await im.decode()
      return im
    }

    const renderPlate=async(card,targetW,opts={})=>{
      const item=items.find(v=>v.id===card.slug)
      const size=card.size||item.wall
      const dims=item.landscape?[...papers[size]].reverse():papers[size]
      const job={
        attribution:item.attribution,author:item.author.name,
        lang:card.isPaper?'en':(opts.lang||'en'),
        photos:null,sheetSpec:item.sheetSpec||null,
        slug:item.id,title:item.title,dims,size,
        set:item.kind==='month'||item.kind==='week',pages:item.kind==='week'?53:12,roll:false,page:1,
        extra:card.isPaper?'':(opts.extra||''),
        ink:opts.ink||'original'
      }
      const svg=await window.Stationery.preview(job)
      const blob=new Blob([svg],{type:'image/svg+xml'})
      const url=URL.createObjectURL(blob)
      try{
        const im=await loadImg(url)
        const w=Math.round(targetW*1.45)
        const h=Math.round(w*dims[1]/dims[0])
        const off=document.createElement('canvas')
        off.width=w;off.height=h
        const ctx=off.getContext('2d',{alpha:false})
        ctx.fillStyle='#ffffff'
        ctx.fillRect(0,0,w,h)
        ctx.drawImage(im,0,0,w,h)
        return off
      }finally{URL.revokeObjectURL(url)}
    }

    const uniqueInks=[...new Set(inkCycle.map(x=>x.ink).filter(x=>x!=='original'))]
    const variants={}
    for(const lane of lanes){
      for(const card of lane.cards){
        const v={langs:{},sun:null,inks:{}}
        v.langs.en=await renderPlate(card,lane.width,{lang:'en',extra:'',ink:'original'})
        if(!card.isPaper){
          for(const lang of langCycle){
            if(lang==='en')continue
            v.langs[lang]=await renderPlate(card,lane.width,{lang,extra:'',ink:'original'})
          }
          v.sun=await renderPlate(card,lane.width,{lang:'en',extra:'-sun',ink:'original'})
        }
        for(const ink of uniqueInks){
          v.inks[ink]=await renderPlate(card,lane.width,{lang:'en',extra:'',ink})
        }
        variants[card.id]=v
      }
    }

    const W=1920,H=1080,TAU=Math.PI*2
    const BLUE='#073fce',CREAM='#fffdf4',GOLD='#ffd24c'
    const canvas=document.createElement('canvas')
    canvas.width=W;canvas.height=H
    const c=canvas.getContext('2d',{alpha:false})
    c.imageSmoothingQuality='high'

    const vGap=26,hGap=28
    const packedLanes=lanes.map(lane=>{
      let y=0
      const cards=lane.cards.map(card=>{
        const im=variants[card.id].langs.en
        const ratio=im.width/im.height
        const w=lane.width
        const h=Math.round(w/ratio)
        const entry={...card,w,h,y}
        y+=h+vGap
        return entry
      })
      return {...lane,cards,totalH:y}
    })

    const slides=[
      {kicker:'01 / 06 · 2027 COLLECTION', line1:'Open Source', line2:'Templates',  sub:'133 calendars, planners & paper'},
      {kicker:'02 / 06 · GLOBAL PRINT',    line1:'10 Print',    line2:'Languages',  sub:'EN · DE · ES · FR · PT · JA · KO · ZH · HI · VI'},
      {kicker:'03 / 06 · YOUR SCHEDULE',   line1:'Monday or',   line2:'Sunday',     sub:'Switch week start in one click'},
      {kicker:'04 / 06 · CUSTOMISE',       line1:'Any Ink.',    line2:'Any Paper.', sub:'Custom hex · A5–A0 & US sizes'},
      {kicker:'05 / 06 · TRUE 1:1 SCALE',  line1:'Metric &',    line2:'Imperial',   sub:'Dot grid, square & lined paper'},
      {kicker:'06 / 06 · PRINT READY',     line1:'Vector PDF',  line2:'& SVG',      sub:'100% in browser · CC BY 4.0'}
    ]

    const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x))
    const ease=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2}
    const easeOut=t=>1-Math.pow(1-clamp(t),4)
    const easeIn=t=>{t=clamp(t);return t*t*t}
    const subProg=(u,a,b)=>clamp((u-a)/(b-a))

    function drawLiveSheet(imgA,imgB,mix,mode,x,y,w,h){
      c.save()
      c.shadowBlur=40
      c.shadowOffsetX=6
      c.shadowOffsetY=18
      c.shadowColor='rgba(2,10,48,0.46)'
      c.fillStyle='#ffffff'
      c.fillRect(x,y,w,h)
      c.shadowColor='transparent'

      c.drawImage(imgA,x,y,w,h)

      if(imgB&&imgB!==imgA&&mix>0.001){
        if(mode==='wipe'){
          c.save()
          const slant=h*0.18
          const cutX=x-slant+(w+slant*2)*mix
          c.beginPath()
          c.moveTo(x-4,y-4)
          c.lineTo(cutX,y-4)
          c.lineTo(cutX-slant,y+h+4)
          c.lineTo(x-4,y+h+4)
          c.closePath()
          c.clip()
          c.drawImage(imgB,x,y,w,h)
          c.restore()
        }else{
          c.save()
          c.globalAlpha=mix
          c.drawImage(imgB,x,y,w,h)
          c.restore()
        }
      }

      const sheen=c.createLinearGradient(x,y+h,x+w,y)
      sheen.addColorStop(0,'rgba(24,18,8,0.045)')
      sheen.addColorStop(0.42,'rgba(255,255,255,0)')
      sheen.addColorStop(1,'rgba(255,255,255,0.045)')
      c.fillStyle=sheen
      c.fillRect(x,y,w,h)
      c.restore()
    }

    // Continuous 5-loop Open Helix pen path matching favicon.svg geometry
    const HELIX_SAMPLES=480
    const helixPts=[]
    const rot=20*Math.PI/180,cosR=Math.cos(rot),sinR=Math.sin(rot)
    for(let i=0;i<=HELIX_SAMPLES;i++){
      const s=i/HELIX_SAMPLES
      const theta=s*5*TAU+Math.PI*0.62
      const cx=6.8+18.4*s
      const ry=7.6+4.0*Math.sin(Math.PI*s)
      const rx=3.6
      const lx=rx*Math.cos(theta)
      const ly=ry*Math.sin(theta)
      const px=cx+lx*cosR-ly*sinR
      const py=16+lx*sinR+ly*cosR
      helixPts.push([px,py])
    }

    function strokeHelixSlice(s0,s1,scale,ox,oy,lw,color){
      if(s1<=s0)return
      const i0=Math.max(0,Math.floor(s0*HELIX_SAMPLES))
      const i1=Math.min(HELIX_SAMPLES,Math.ceil(s1*HELIX_SAMPLES))
      if(i1<=i0)return
      c.save()
      c.strokeStyle=color
      c.lineWidth=lw
      c.lineCap='round'
      c.lineJoin='round'
      c.beginPath()
      for(let i=i0;i<=i1;i++){
        const x=ox+helixPts[i][0]*scale
        const y=oy+helixPts[i][1]*scale
        if(i===i0)c.moveTo(x,y)
        else c.lineTo(x,y)
      }
      c.stroke()
      c.restore()
    }

    // Traces in ONCE at the beginning (0 -> 0.075), holds solid, traces out ONCE at the end (0.925 -> 1.0)
    // NO faded ghost version behind it!
    function drawOpenHelixOnce(ox,oy,scale,tGlobal){
      let sStart=0,sEnd=1,showTip=false
      if(tGlobal<0.075){
        sStart=0
        sEnd=ease(tGlobal/0.075)
        showTip=true
      }else if(tGlobal>0.925){
        sStart=ease((tGlobal-0.925)/0.075)
        sEnd=1
        showTip=false
      }

      if(sEnd-sStart>0.002){
        strokeHelixSlice(sStart,sEnd,scale,ox,oy,1.9*scale,CREAM)
      }

      if(showTip&&sEnd>0.015&&sEnd<0.99){
        const idx=Math.min(HELIX_SAMPLES,Math.round(sEnd*HELIX_SAMPLES))
        const tx=ox+helixPts[idx][0]*scale
        const ty=oy+helixPts[idx][1]*scale
        c.save()
        c.fillStyle=CREAM
        c.shadowBlur=16
        c.shadowColor='rgba(255,253,244,0.9)'
        c.beginPath()
        c.arc(tx,ty,5.2,0,TAU)
        c.fill()
        c.restore()
      }
    }

    // Compute what live plate state each card shows at global time t
    function resolveCardState(card,slideIdx,slidePhase){
      const v=variants[card.id]
      const base=v.langs.en

      // Slide 1 (idx 1): Chill live Language cycling EN -> ES -> FR -> DE -> HI -> JA -> KO -> EN
      if(slideIdx===1&&!card.isPaper){
        const seq=['en','es','fr','de','hi','ja','ko','en']
        // Active during the calm hold window (0.04..0.82)
        const p=clamp((slidePhase-0.02)/0.80)
        const stepPos=p*(seq.length-1)
        const si=Math.min(seq.length-2,Math.floor(stepPos))
        const lp=stepPos-si
        const mix=lp>0.68?ease((lp-0.68)/0.32):0
        return {imgA:v.langs[seq[si]],imgB:v.langs[seq[si+1]],mix,mode:'fade',activeLang:seq[mix>0.5?si+1:si]}
      }

      // Slide 2 (idx 2): Calm Monday <-> Sunday toggle (MON -> SUN -> MON -> SUN -> MON)
      if(slideIdx===2&&!card.isPaper){
        const seq=[false,true,false,true,false]
        const p=clamp((slidePhase-0.02)/0.80)
        const stepPos=p*(seq.length-1)
        const si=Math.min(seq.length-2,Math.floor(stepPos))
        const lp=stepPos-si
        const mix=lp>0.70?ease((lp-0.70)/0.30):0
        const a=seq[si]?v.sun:base
        const b=seq[si+1]?v.sun:base
        return {imgA:a,imgB:b,mix,mode:'fade',isSun:seq[mix>0.5?si+1:si]}
      }

      // Slide 3 (idx 3): Dramatic diagonal Custom Ink color wipes across ALL bold sheets
      if(slideIdx===3){
        const p=clamp((slidePhase-0.01)/0.82)
        const stepPos=p*(inkCycle.length-1)
        const si=Math.min(inkCycle.length-2,Math.floor(stepPos))
        const lp=stepPos-si
        const getImg=k=>k==='original'?base:v.inks[k]
        const a=getImg(inkCycle[si].ink)
        const b=getImg(inkCycle[si+1].ink)
        const wipe=lp<0.55?ease(lp/0.55):1
        return {imgA:a,imgB:b,mix:wipe,mode:'wipe',activeInk:inkCycle[wipe>0.42?si+1:si]}
      }

      return {imgA:base,imgB:null,mix:0,mode:'fade'}
    }

    // Draw one masked horizontal band so each line glides cleanly out/in behind its own baseline!
    function drawMaskedLine(clipTop,clipH,shiftY,alpha,drawFn){
      if(alpha<=0.004)return
      c.save()
      c.beginPath()
      c.rect(50,clipTop,860,clipH)
      c.clip()
      c.globalAlpha=alpha
      c.translate(0,shiftY)
      drawFn()
      c.restore()
    }

    // Render a single slide with staggered per-line masked motion (NEVER overlaps two slides!)
    // mode: 'hold' | 'exit' (p: 0->1) | 'enter' (p: 0->1)
    function drawTitleSlide(slideIdx,mode,p,leftX,liveMeta){
      const slide=slides[slideIdx]

      // Compute staggered (shiftY, alpha) for 4 bands: 0=kicker, 1=line1, 2=line2, 3=sub
      const band=(i,travel)=>{
        if(mode==='hold')return {y:0,a:1}
        if(mode==='exit'){
          // Staggered smooth exit UP behind mask with clean rapid dissolve
          const st=i*0.10
          const u=subProg(p,st,st+0.66)
          const e=easeIn(u)
          return {y:-travel*0.55*e,a:Math.pow(1-u,2.0)}
        }
        // mode === 'enter': silky staggered rise UP from below baseline mask
        const st=i*0.09
        const u=subProg(p,st,st+0.72)
        const e=easeOut(u)
        return {y:travel*0.65*(1-e),a:Math.pow(u,0.65)}
      }

      // Band 0: Kicker (baseline y=444)
      const b0=band(0,44)
      drawMaskedLine(404,54,b0.y,b0.a,()=>{
        c.fillStyle=GOLD
        c.font='600 28px Plex'
        c.letterSpacing='1.4px'
        c.fillText(slide.kicker,leftX,442)
      })

      // Band 1: Headline Line 1 (baseline y=564)
      const b1=band(1,116)
      drawMaskedLine(462,120,b1.y,b1.a,()=>{
        c.font='700 104px Inter'
        c.letterSpacing='-4.6px'
        if(slideIdx===2&&liveMeta.isSun!==undefined){
          c.fillStyle=liveMeta.isSun?'rgba(255,253,244,0.48)':CREAM
          c.fillText('Monday',leftX-4,562)
          const mw=c.measureText('Monday ').width
          c.fillStyle='rgba(255,253,244,0.48)'
          c.fillText('or',leftX-4+mw,562)
        }else{
          c.fillStyle=CREAM
          c.fillText(slide.line1,leftX-4,562)
        }
      })

      // Band 2: Headline Line 2 (baseline y=668)
      const b2=band(2,116)
      drawMaskedLine(576,120,b2.y,b2.a,()=>{
        c.font='700 104px Inter'
        c.letterSpacing='-4.6px'
        if(slideIdx===2&&liveMeta.isSun!==undefined){
          c.fillStyle=liveMeta.isSun?GOLD:'rgba(255,253,244,0.48)'
          c.fillText('Sunday',leftX-4,666)
        }else{
          c.fillStyle=CREAM
          c.fillText(slide.line2,leftX-4,666)
        }
      })

      // Band 3: Subline / Interactive bar (baseline y=748)
      const b3=band(3,56)
      drawMaskedLine(704,64,b3.y,b3.a,()=>{
        if(slideIdx===1){
          const codes=['EN','DE','ES','FR','PT','JA','KO','ZH','HI','VI']
          const active=(liveMeta.activeLang||'en').toUpperCase()
          c.font='600 26px Plex'
          c.letterSpacing='0px'
          let cx=leftX
          for(let i=0;i<codes.length;i++){
            const code=codes[i]
            const isOn=code===active
            const tw=c.measureText(code).width
            if(isOn){
              c.fillStyle=GOLD
              c.fillRect(cx-6,718,tw+12,38)
              c.fillStyle='#0c1a4d'
              c.fillText(code,cx,746)
            }else{
              c.fillStyle='rgba(255,253,244,0.88)'
              c.fillText(code,cx,746)
            }
            cx+=tw
            if(i<codes.length-1){
              c.fillStyle='rgba(255,253,244,0.40)'
              c.fillText(' · ',cx,746)
              cx+=c.measureText(' · ').width
            }
          }
        }else if(slideIdx===3){
          const sw=liveMeta.activeInk||inkCycle[0]
          c.fillStyle='#ffffff'
          c.beginPath()
          c.arc(leftX+18,735,17,0,TAU)
          c.fill()
          c.fillStyle=sw.hex
          c.beginPath()
          c.arc(leftX+18,735,13,0,TAU)
          c.fill()
          c.fillStyle=CREAM
          c.font='600 32px Plex'
          c.letterSpacing='1.0px'
          c.fillText(`${sw.name} ${sw.hex.toUpperCase()}`,leftX+48,746)
        }else{
          c.fillStyle='rgba(255,253,244,0.92)'
          c.font='500 38px Inter'
          c.letterSpacing='-0.8px'
          c.fillText(slide.sub,leftX,748)
        }
      })
    }

    window.renderFrame=(t,asPng=false)=>{
      c.fillStyle=BLUE
      c.fillRect(0,0,W,H)

      const count=slides.length
      const pos=t*count
      const idx=Math.floor(pos)%count
      const nextIdx=(idx+1)%count
      const phase=pos-Math.floor(pos)

      const sampleState=resolveCardState(packedLanes[0].cards[0],idx,phase)

      // 1. Right side: macro-zoomed pure-white templates with choreographed live transforms
      c.save()
      c.translate(972,540)
      c.rotate(0.115)

      let laneX=0
      for(const lane of packedLanes){
        const rawShift=((t+lane.phaseOffset)*lane.totalH*lane.dir)%lane.totalH
        const shift=((rawShift%lane.totalH)+lane.totalH)%lane.totalH
        for(let rep=-1;rep<=1;rep++){
          const baseY=rep*lane.totalH-shift-lane.totalH*0.20
          for(const card of lane.cards){
            const y=baseY+card.y
            if(y>1050||y+card.h<-1050)continue
            const st=resolveCardState(card,idx,phase)
            drawLiveSheet(st.imgA,st.imgB,st.mix,st.mode,laneX,y,card.w,card.h)
          }
        }
        laneX+=lane.width+hGap
      }
      c.restore()

      // 2. Sharp cobalt mask protecting the left title-slide column
      const mask=c.createLinearGradient(0,0,938,0)
      mask.addColorStop(0,BLUE)
      mask.addColorStop(0.86,BLUE)
      mask.addColorStop(0.95,'rgba(7,63,206,0.92)')
      mask.addColorStop(1,'rgba(7,63,206,0)')
      c.fillStyle=mask
      c.fillRect(0,0,938,H)

      // 3. Persistent Top Brand Lockup: Open Helix BEFORE "Open Stationery" (no ghost!)
      const leftX=74,colW=760
      drawOpenHelixOnce(leftX-10,72,5.65,t)

      c.fillStyle=CREAM
      c.font='84px Cooper'
      c.letterSpacing='-4.0px'
      c.fillText('Open',leftX+196,152)
      c.fillText('Stationery',leftX+196,228)

      c.fillStyle='rgba(255,253,244,0.26)'
      c.fillRect(leftX,292,colW,2)

      // 4. Center Stage: Chill, Zero-Overlap Staggered Masked Title Transitions
      // 0.00 -> 0.72 (2.88s): calm solid hold
      // 0.72 -> 0.84 (0.48s): staggered masked exit UP (previous text leaves completely!)
      // 0.84 -> 0.87 (0.12s): crisp clean breath (zero overlap!)
      // 0.87 -> 1.00 (0.52s): staggered masked rise UP of next slide (lands at 1.00 === 0.00!)
      if(phase<0.72){
        drawTitleSlide(idx,'hold',0,leftX,sampleState)
      }else if(phase<0.84){
        drawTitleSlide(idx,'exit',(phase-0.72)/0.12,leftX,sampleState)
      }else if(phase>=0.87){
        const nextMeta=resolveCardState(packedLanes[0].cards[0],nextIdx,0)
        drawTitleSlide(nextIdx,'enter',(phase-0.87)/0.13,leftX,nextMeta)
      }

      // 5. Persistent Bottom Bar: 6-step progress bar + HUGE domain URL
      const barY=888,segGap=12,segW=(colW-segGap*(count-1))/count
      for(let i=0;i<count;i++){
        const sx=leftX+i*(segW+segGap)
        c.fillStyle='rgba(255,253,244,0.22)'
        c.fillRect(sx,barY,segW,6)
        if(i===idx){
          c.fillStyle=GOLD
          c.fillRect(sx,barY,segW*clamp(phase/0.84),6)
        }else if(i<idx){
          c.fillStyle='rgba(255,253,244,0.55)'
          c.fillRect(sx,barY,segW,6)
        }
      }

      c.fillStyle=CREAM
      c.font='700 36px Plex'
      c.letterSpacing='1.5px'
      c.fillText('OPENSTATIONERY.COM',leftX,962)

      c.fillStyle='rgba(255,253,244,0.82)'
      c.font='500 26px Plex'
      c.letterSpacing='1.0px'
      c.fillText('2027 · OPEN SOURCE · NO SIGN-UP',leftX,1010)

      return (asPng?canvas.toDataURL('image/png'):canvas.toDataURL('image/jpeg',0.97)).split(',')[1]
    }
  },{lanes,langCycle,inkCycle})

  const capture=async(t,asPng=false)=>Buffer.from(await page.evaluate(([u,p])=>window.renderFrame(u,p),[t,asPng]),'base64')

  await mkdir(resolve('build'),{recursive:true})
  if(stillsOnly){
    await mkdir(stillsDir,{recursive:true})
    const marks=[0.56,0.75]
    for(const m of marks){
      const name=`v4-${String(Math.round(m*1000)).padStart(3,'0')}.png`
      await writeFile(resolve(stillsDir,name),await capture(m,true))
      console.log('Saved still',name)
    }
  }else{
    const fps=60,seconds=24,totalFrames=fps*seconds
    const encoder=spawn('ffmpeg',[
      '-hide_banner','-loglevel','error','-y',
      '-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-',
      '-vf','scale=in_range=full:out_range=tv,format=yuv420p',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-vcodec','libx264','-preset','slow','-crf','17',
      '-pix_fmt','yuv420p','-an','-movflags','+faststart',
      outFile
    ],{stdio:['pipe','ignore','inherit']})
    const closed=once(encoder,'close')
    for(let i=0;i<totalFrames;i++){
      const buf=await capture(i/totalFrames,false)
      if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain')
      if((i+1)%120===0||i+1===totalFrames)console.log(`Encoded ${i+1}/${totalFrames} frames`)
    }
    encoder.stdin.end()
    const [code]=await closed
    if(code)throw Error('ffmpeg exited with code '+code)
    console.log('Rendered seamless loop ->',outFile)
  }
}finally{
  await browser.close()
}
