/**
 * Render a silent, seamlessly looping 20-second 1920x1080 tactile macro-detail promo reel.
 * Showcases ultra-high-resolution (4200px) vector prints of Blueprint 21, Daybook, Carriage,
 * Parallel and Date wheel on textured cotton paper with multiply-blended ink, directional
 * raking studio light, shallow macro depth-of-field, and physical sheet-slide transitions.
 * Output: build/openstationery-details.mp4 (plus keyframe proofs when --stills is passed).
 */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {writeFile,mkdir} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const stillsOnly=process.argv.includes('--stills')
const outFile=resolve(process.argv.find(a=>a.endsWith('.mp4'))||'build/openstationery-details.mp4')
const stillsDir=resolve('build/detail-stills')

const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
try{
  const page=await browser.newPage({viewport:{width:1920,height:1080}})
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  await page.waitForSelector('#grid article')

  // Choreographed macro camera paths in normalized sheet coordinates (0..1, 0..1)
  // zoom = sheet display width in canvas px (e.g. 4200px => ~2.2x-3.5x true macro close-up!)
  const shots=[
    {
      num:'01 / 05', slug:'blueprint-21', title:'Blueprint 21',
      detail:'21-day drafting grid · hairline ticks & weekend checks',
      ink:'original', extra:'', lang:'en',
      renderW:4400,
      // Start tight on "2027" + triple hatch + "01 JANUARY" tab, glide across to "02 FEBRUARY" & "04 APRIL"
      from:{cx:0.20, cy:0.13, zoom:4350, rot:-0.10},
      to:  {cx:0.56, cy:0.24, zoom:4050, rot:-0.05},
      slideDir:'left'
    },
    {
      num:'02 / 05', slug:'daybook', title:'Daybook',
      detail:'Vernier hour ruler · reversed weekend bars & agenda lines',
      ink:'original', extra:'', lang:'en',
      renderW:3600,
      // Frame giant "01 January 2027" + reversed cobalt SAT/SUN pills on left AND vernier hour ruler on right!
      from:{cx:0.35, cy:0.16, zoom:2850, rot:0.075},
      to:  {cx:0.44, cy:0.30, zoom:2750, rot:0.035},
      slideDir:'up'
    },
    {
      num:'03 / 05', slug:'carriage', title:'Carriage',
      detail:'Line-printer dot glyphs · sprocket scale & ASCII rules',
      ink:'original', extra:'', lang:'en',
      renderW:3600,
      // Start tight on ASCII "01" + "JANUARY" + sprocket ticks, glide across MON-FRI-SAT-SUN header & 01 badge
      from:{cx:0.34, cy:0.14, zoom:3500, rot:-0.085},
      to:  {cx:0.56, cy:0.26, zoom:3300, rot:-0.035},
      slideDir:'left'
    },
    {
      num:'04 / 05', slug:'parallel', title:'Parallel',
      detail:'45° weekend hatching · vermilion month-boundary staircase',
      ink:'original', extra:'', lang:'en',
      renderW:3600,
      // Show vermilion Sat/Sun hatched headers + bold vermilion 1 JAN / 1 FEB / 1 MAR / 1 APR staircase in center band
      from:{cx:0.56, cy:0.11, zoom:2950, rot:0.085},
      to:  {cx:0.42, cy:0.26, zoom:2800, rot:0.035},
      slideDir:'up'
    },
    {
      num:'05 / 05', slug:'date-wheel', title:'Date wheel',
      detail:'Radial month dial · twin micro-calendars & day-of-year ticks',
      ink:'original', extra:'', lang:'en',
      renderW:4400,
      // Glide tight from "January" over the circular "01 / 31" radial dial & DEC/FEB mini-calendars to diagonal hatched SAT/SUN
      from:{cx:0.36, cy:0.16, zoom:4550, rot:-0.08},
      to:  {cx:0.68, cy:0.27, zoom:4200, rot:-0.03},
      slideDir:'left'
    }
  ]

  await page.evaluate(async({shots})=>{
    await Promise.all([
      '700 84px Inter','700 44px Inter','600 32px Inter','500 24px Inter',
      '96px Cooper','600 26px Plex','500 22px Plex','500 18px Plex'
    ].map(s=>document.fonts.load(s)))

    const loadImg=async src=>{
      const im=new Image()
      im.src=src
      await im.decode()
      return im
    }

    // Build a realistic, seamless 384x384 uncoated cotton paper fiber tile (warm tooth + subtle fibers)
    function buildPaperGrain(){
      const size=384
      const g=document.createElement('canvas')
      g.width=size;g.height=size
      const gx=g.getContext('2d')
      const img=gx.createImageData(size,size)
      const d=img.data
      // Deterministic PRNG for organic fine cotton paper tooth
      let seed=133791
      const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
      // Subtle low-frequency mottled pulp + high-frequency tooth
      const coarse=new Float32Array(64*64)
      for(let i=0;i<coarse.length;i++)coarse[i]=rand()
      for(let y=0;y<size;y++){
        const cy=(y/size)*64,y0=Math.floor(cy)&63,y1=(y0+1)&63,fy=cy-Math.floor(cy)
        for(let x=0;x<size;x++){
          const cx=(x/size)*64,x0=Math.floor(cx)&63,x1=(x0+1)&63,fx=cx-Math.floor(cx)
          const c00=coarse[y0*64+x0],c10=coarse[y0*64+x1],c01=coarse[y1*64+x0],c11=coarse[y1*64+x1]
          const pulp=(c00*(1-fx)+c10*fx)*(1-fy)+(c01*(1-fx)+c11*fx)*fy
          const fine=rand()
          // Warm uncoated cotton stock base (#f6f4ee) with subtle organic tooth
          const delta=(pulp-0.5)*11+(fine-0.5)*9
          const i=(y*size+x)*4
          d[i]  =Math.min(255,Math.max(0,247+delta))
          d[i+1]=Math.min(255,Math.max(0,245+delta*0.98))
          d[i+2]=Math.min(255,Math.max(0,239+delta*0.94))
          d[i+3]=255
        }
      }
      gx.putImageData(img,0,0)
      // Scatter ultra-faint short paper fibers
      gx.lineCap='round'
      for(let k=0;k<220;k++){
        const x=rand()*size,y=rand()*size,len=3+rand()*9,ang=rand()*Math.PI*2
        const dark=rand()>0.45
        gx.strokeStyle=dark?'rgba(145,136,122,0.08)':'rgba(255,255,255,0.18)'
        gx.lineWidth=0.6+rand()*0.7
        gx.beginPath()
        gx.moveTo(x,y)
        gx.lineTo(x+Math.cos(ang)*len,y+Math.sin(ang)*len)
        gx.stroke()
      }
      return g
    }

    const paperTile=buildPaperGrain()

    // Render each vector plate onto a warm textured cotton sheet using multiply ink blending!
    // Paper texture is baked directly into the plate so the fibers move physically with the print!
    const plates={}
    for(const shot of shots){
      const item=items.find(v=>v.id===shot.slug)
      const size=item.wall
      const dims=item.landscape?[...papers[size]].reverse():papers[size]
      const job={
        attribution:item.attribution,author:item.author.name,
        lang:shot.lang||'en',photos:null,sheetSpec:item.sheetSpec||null,
        slug:item.id,title:item.title,dims,size,
        set:item.kind==='month'||item.kind==='week',pages:item.kind==='week'?53:12,
        roll:false,page:1,extra:shot.extra||'',ink:shot.ink||'original'
      }
      const svg=await window.Stationery.preview(job)
      const blob=new Blob([svg],{type:'image/svg+xml'})
      const url=URL.createObjectURL(blob)
      try{
        const im=await loadImg(url)
        const w=shot.renderW
        const h=Math.round(w*dims[1]/dims[0])
        const off=document.createElement('canvas')
        off.width=w;off.height=h
        const ctx=off.getContext('2d',{alpha:false})
        // 1. Lay down warm uncoated cotton paper grain tiled seamlessly across the whole sheet
        const pat=ctx.createPattern(paperTile,'repeat')
        ctx.fillStyle=pat
        ctx.fillRect(0,0,w,h)
        // 2. Print the high-res vector ink onto the cotton paper with multiply so fibers show through ink!
        ctx.save()
        ctx.globalCompositeOperation='multiply'
        ctx.imageSmoothingQuality='high'
        ctx.drawImage(im,0,0,w,h)
        ctx.restore()
        // 3. Subtle offset ink impression warmth / crisp edge micro-contrast
        plates[shot.slug]=off
      }finally{URL.revokeObjectURL(url)}
    }

    const W=1920,H=1080,TAU=Math.PI*2
    const BLUE='#073fce',CREAM='#fffdf4',INK='#131414',GOLD='#ffd24c'
    const canvas=document.createElement('canvas')
    canvas.width=W;canvas.height=H
    const c=canvas.getContext('2d',{alpha:false})
    c.imageSmoothingQuality='high'

    // Reusable offscreen buffer for shallow macro depth-of-field tilt-shift lens blur
    const sharpBuf=document.createElement('canvas')
    sharpBuf.width=W;sharpBuf.height=H
    const sb=sharpBuf.getContext('2d',{alpha:false})
    sb.imageSmoothingQuality='high'

    const blurBuf=document.createElement('canvas')
    blurBuf.width=W/2;blurBuf.height=H/2
    const bb=blurBuf.getContext('2d',{alpha:false})

    // Soft vertical focus mask for realistic macro shallow depth-of-field (tack sharp center, soft top/bottom edges)
    const dofBuf=document.createElement('canvas')
    dofBuf.width=W;dofBuf.height=H
    const db=dofBuf.getContext('2d')

    const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x))
    const lerp=(a,b,t)=>a+(b-a)*t
    const ease=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2}
    const easeOut=t=>1-Math.pow(1-clamp(t),4)
    const easeInOut=t=>{t=clamp(t);return t<.5?8*t*t*t*t:1-Math.pow(-2*t+2,4)/2}

    // Continuous 5-loop Open Helix pen path matching favicon.svg
    const HELIX_SAMPLES=420
    const helixPts=[]
    const hRot=20*Math.PI/180,cosR=Math.cos(hRot),sinR=Math.sin(hRot)
    for(let i=0;i<=HELIX_SAMPLES;i++){
      const s=i/HELIX_SAMPLES
      const theta=s*5*TAU+Math.PI*0.62
      const cx=6.8+18.4*s
      const ry=7.6+4.0*Math.sin(Math.PI*s)
      const rx=3.6
      const lx=rx*Math.cos(theta),ly=ry*Math.sin(theta)
      helixPts.push([cx+lx*cosR-ly*sinR,16+lx*sinR+ly*cosR])
    }
    function drawOpenHelix(ctx,ox,oy,scale,s0,s1,color){
      if(s1<=s0)return
      const i0=Math.max(0,Math.floor(s0*HELIX_SAMPLES))
      const i1=Math.min(HELIX_SAMPLES,Math.ceil(s1*HELIX_SAMPLES))
      if(i1<=i0)return
      ctx.save()
      ctx.strokeStyle=color
      ctx.lineWidth=1.9*scale
      ctx.lineCap='round'
      ctx.lineJoin='round'
      ctx.beginPath()
      for(let i=i0;i<=i1;i++){
        const x=ox+helixPts[i][0]*scale,y=oy+helixPts[i][1]*scale
        if(i===i0)ctx.moveTo(x,y)
        else ctx.lineTo(x,y)
      }
      ctx.stroke()
      ctx.restore()
    }

    // Render one macro shot onto a target 2D context (full bleed physical printed paper + raking light + macro DoF)
    function renderMacroShot(ctx,shot,u){
      const plate=plates[shot.slug]
      // Silky slow Ken Burns macro glide (slightly eased at edges so motion feels weighty like a real slider)
      const k=u*0.72+ease(u)*0.28
      const cx=lerp(shot.from.cx,shot.to.cx,k)
      const cy=lerp(shot.from.cy,shot.to.cy,k)
      const zoom=lerp(shot.from.zoom,shot.to.zoom,k)
      const rot=lerp(shot.from.rot,shot.to.rot,k)
      const pw=zoom
      const ph=zoom*(plate.height/plate.width)

      // 1. Draw tack-sharp printed sheet into sharpBuf
      sb.fillStyle='#e5e1d8'
      sb.fillRect(0,0,W,H)
      sb.save()
      sb.translate(W*0.5,H*0.5)
      sb.rotate(rot)
      // Draw physical paper sheet with crisp drop shadow (visible if sheet edge enters frame!)
      const dx=-cx*pw,dy=-cy*ph
      sb.shadowBlur=44
      sb.shadowOffsetX=8
      sb.shadowOffsetY=18
      sb.shadowColor='rgba(20,16,10,0.34)'
      sb.fillStyle='#f6f4ee'
      sb.fillRect(dx,dy,pw,ph)
      sb.shadowColor='transparent'
      sb.drawImage(plate,dx,dy,pw,ph)
      sb.restore()

      // 2. Render shallow macro depth-of-field blur (soft optical falloff at very top and bottom edges)
      bb.save()
      bb.filter='blur(3.6px)'
      bb.drawImage(sharpBuf,0,0,W/2,H/2)
      bb.restore()

      // Composite tack-sharp frame first
      ctx.drawImage(sharpBuf,0,0)

      // Mask blurred layer onto top & bottom 22% bands (authentic macro tilt-shift focal plane!)
      db.clearRect(0,0,W,H)
      db.globalCompositeOperation='source-over'
      db.drawImage(blurBuf,0,0,W,H)
      db.globalCompositeOperation='destination-in'
      const dofGrad=db.createLinearGradient(0,0,0,H)
      dofGrad.addColorStop(0.00,'rgba(0,0,0,0.82)')
      dofGrad.addColorStop(0.16,'rgba(0,0,0,0.22)')
      dofGrad.addColorStop(0.28,'rgba(0,0,0,0.0)')
      dofGrad.addColorStop(0.74,'rgba(0,0,0,0.0)')
      dofGrad.addColorStop(0.88,'rgba(0,0,0,0.26)')
      dofGrad.addColorStop(1.00,'rgba(0,0,0,0.86)')
      db.fillStyle=dofGrad
      db.fillRect(0,0,W,H)
      ctx.drawImage(dofBuf,0,0)

      // 3. Directional raking studio daylight (warm upper-left light, gentle cool lower-right falloff)
      const light=ctx.createLinearGradient(0,0,W,H)
      light.addColorStop(0.00,'rgba(255,250,238,0.14)')
      light.addColorStop(0.38,'rgba(255,255,255,0.00)')
      light.addColorStop(0.78,'rgba(18,24,42,0.05)')
      light.addColorStop(1.00,'rgba(14,18,34,0.16)')
      ctx.fillStyle=light
      ctx.fillRect(0,0,W,H)

      // Subtle optical lens vignette around corners
      const vig=ctx.createRadialGradient(W*0.5,H*0.48,W*0.28,W*0.5,H*0.5,W*0.72)
      vig.addColorStop(0,'rgba(0,0,0,0)')
      vig.addColorStop(1,'rgba(15,18,28,0.22)')
      ctx.fillStyle=vig
      ctx.fillRect(0,0,W,H)
    }

    // Minimalist Swiss museum specimen badge (super legible even at 480px X/Bluesky feed width!)
    function drawSpecimenLabel(ctx,shot,u){
      // Smooth staggered enter (0.04..0.20) and exit (0.84..0.96)
      let alpha=1,shiftY=0
      if(u<0.18){
        const p=easeOut(clamp((u-0.02)/0.16))
        alpha=p;shiftY=28*(1-p)
      }else if(u>0.84){
        const p=ease(clamp((u-0.84)/0.12))
        alpha=1-p;shiftY=-16*p
      }
      if(alpha<=0.005)return

      ctx.save()
      ctx.globalAlpha=alpha
      ctx.translate(0,shiftY)

      // Measure dynamic pill width so badge hugs text cleanly
      ctx.font='700 52px Inter'
      ctx.letterSpacing='-1.8px'
      const titleW=ctx.measureText(shot.title).width
      ctx.font='500 26px Inter'
      ctx.letterSpacing='-0.3px'
      const detW=ctx.measureText(shot.detail).width
      const padX=36,boxW=Math.max(titleW+205,detW+padX*2),boxH=142
      const bx=64,by=H-60-boxH

      // Tactile dark ink label card with cobalt left bar (high contrast over white paper!)
      ctx.shadowBlur=32
      ctx.shadowOffsetY=12
      ctx.shadowColor='rgba(10,14,28,0.26)'
      ctx.fillStyle='rgba(17,19,24,0.94)'
      ctx.fillRect(bx,by,boxW,boxH)
      ctx.shadowColor='transparent'

      ctx.fillStyle=BLUE
      ctx.fillRect(bx,by,8,boxH)

      // Kicker + title on top row
      ctx.fillStyle=GOLD
      ctx.font='600 24px Plex'
      ctx.letterSpacing='1.2px'
      ctx.fillText(shot.num,bx+padX,by+62)

      ctx.fillStyle=CREAM
      ctx.font='700 52px Inter'
      ctx.letterSpacing='-1.8px'
      ctx.fillText(shot.title,bx+padX+146,by+68)

      // Crisp detail caption underneath
      ctx.fillStyle='rgba(255,253,244,0.86)'
      ctx.font='500 26px Inter'
      ctx.letterSpacing='-0.3px'
      ctx.fillText(shot.detail,bx+padX,by+112)

      // Top-right subtle studio stamp
      ctx.fillStyle='rgba(17,19,24,0.88)'
      ctx.fillRect(W-64-360,52,360,56)
      ctx.fillStyle=CREAM
      ctx.font='600 24px Plex'
      ctx.letterSpacing='1.3px'
      ctx.fillText('OPENSTATIONERY.COM',W-64-332,89)

      ctx.restore()
    }

    // Cobalt end-card (2.5s) with animated Open Helix pen-trace before "Open Stationery"
    function renderOutro(ctx,u){
      ctx.fillStyle=BLUE
      ctx.fillRect(0,0,W,H)

      // Subtle cobalt drafting rule accents
      ctx.fillStyle='rgba(255,253,244,0.18)'
      ctx.fillRect(140,120,W-280,1.5)
      ctx.fillRect(140,H-120,W-280,1.5)

      ctx.fillStyle='rgba(255,253,244,0.78)'
      ctx.font='500 22px Plex'
      ctx.letterSpacing='1.6px'
      ctx.fillText('1:1 VECTOR PRINT SPECIMENS',140,98)
      ctx.textAlign='right'
      ctx.fillText('OPEN SOURCE · CC BY 4.0',W-140,98)
      ctx.textAlign='left'

      // Animated Open Helix logo before "Open Stationery"
      let s0=0,s1=1
      if(u<0.36)s1=ease(u/0.36)
      else if(u>0.74)s0=ease((u-0.74)/0.26)
      drawOpenHelix(ctx,322,330,7.2,s0,s1,CREAM)

      const textA=u<0.18?easeOut(u/0.18):u>0.84?1-ease((u-0.84)/0.16):1
      ctx.save()
      ctx.globalAlpha=textA
      ctx.fillStyle=CREAM
      ctx.font='120px Cooper'
      ctx.letterSpacing='-5.5px'
      ctx.fillText('Open',596,436)
      ctx.fillText('Stationery',596,544)

      ctx.fillStyle=GOLD
      ctx.font='700 40px Plex'
      ctx.letterSpacing='2.0px'
      ctx.fillText('OPENSTATIONERY.COM',598,644)

      ctx.fillStyle='rgba(255,253,244,0.88)'
      ctx.font='500 32px Inter'
      ctx.letterSpacing='-0.6px'
      ctx.fillText('133 open-source templates · Vector PDF & SVG · No sign-up',598,704)
      ctx.restore()
    }

    // Physical sliding-sheet transition buffer
    const nextBuf=document.createElement('canvas')
    nextBuf.width=W;nextBuf.height=H
    const nb=nextBuf.getContext('2d',{alpha:false})
    nb.imageSmoothingQuality='high'

    // Timeline: 17.5s total at 60 fps (1,050 frames) — 5 pure raw printed-paper macro plates, zero text overlays, seamless loop!
    const segDurs=[3.5,3.5,3.5,3.5,3.5]
    const totalDur=segDurs.reduce((a,b)=>a+b,0)
    const starts=[]
    let acc=0
    for(const d of segDurs){starts.push(acc);acc+=d}
    const transDur=0.62

    function drawSegment(ctx,segIdx,localSec){
      const dur=segDurs[segIdx]
      const u=clamp(localSec/dur)
      renderMacroShot(ctx,shots[segIdx],u)
    }

    window.renderFrame=(t,asPng=false)=>{
      const sec=(t*totalDur)%totalDur
      let segIdx=0
      for(let i=0;i<segDurs.length;i++){
        if(sec>=starts[i]&&sec<starts[i]+segDurs[i]){segIdx=i;break}
      }
      const localSec=sec-starts[segIdx]
      const dur=segDurs[segIdx]

      // Draw current printed sheet cleanly onto main canvas
      drawSegment(c,segIdx,localSec)

      // Physical sheet-slide wipe into the next printed sheet during final transDur seconds
      const remain=dur-localSec
      if(remain<transDur){
        const nextIdx=(segIdx+1)%segDurs.length
        const p=easeInOut(1-remain/transDur)
        drawSegment(nb,nextIdx,0)

        const dir=shots[segIdx].slideDir
        c.save()
        c.fillStyle=`rgba(12,16,28,${(0.18*p).toFixed(3)})`
        c.fillRect(0,0,W,H)

        const tx=dir==='left'?W*(1-p):0
        const ty=dir==='up'?H*(1-p):0
        c.shadowBlur=64
        c.shadowOffsetX=dir==='left'?-22:0
        c.shadowOffsetY=dir==='up'?-22:0
        c.shadowColor='rgba(8,12,24,0.42)'
        c.drawImage(nextBuf,tx,ty)
        c.restore()
      }

      return (asPng?canvas.toDataURL('image/png'):canvas.toDataURL('image/jpeg',0.97)).split(',')[1]
    }
  },{shots})

  const capture=async(t,asPng=false)=>Buffer.from(await page.evaluate(([u,p])=>window.renderFrame(u,p),[t,asPng]),'base64')

  await mkdir(resolve('build'),{recursive:true})
  if(stillsOnly){
    await mkdir(stillsDir,{recursive:true})
    const marks=[
      ['01-blueprint', 1.5/17.5],
      ['02-daybook',   5.0/17.5],
      ['03-carriage',  8.5/17.5],
      ['04-parallel',  12.0/17.5],
      ['05-datewheel', 15.5/17.5]
    ]
    for(const [name,m] of marks){
      await writeFile(resolve(stillsDir,name+'.png'),await capture(m,true))
      console.log('Saved still',name+'.png')
    }
  }else{
    const fps=60,seconds=17.5,totalFrames=Math.round(fps*seconds)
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
    console.log('Rendered 60fps raw macro detail film ->',outFile)
  }
}finally{
  await browser.close()
}
