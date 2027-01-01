/** Draw the Cobalt Editorial social cover and looping title sequence from live templates. */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {writeFile,mkdir} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const preview=process.argv.includes('--still')
try {
  const page=await browser.newPage({viewport:{width:1200,height:630}})
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  await page.waitForSelector('#grid article')
  await page.evaluate(async()=>{
    await Promise.all([
      '700 162px Inter','68px Cooper','600 18px Plex','500 17px Plex','500 15px Plex','500 14px Plex'
    ].map(s=>document.fonts.load(s)))

    const loadImg=async src=>{const im=new Image();im.src=src;await im.decode();return im}
    const renderPlate=async(slug,targetW,opts={})=>{
      const item=items.find(v=>v.id===slug)
      const size=opts.size||item.wall
      const dims=item.landscape?[...papers[size]].reverse():papers[size]
      const job={
        attribution:item.attribution,author:item.author.name,
        lang:opts.lang||'en',photos:null,sheetSpec:item.sheetSpec||null,
        slug:item.id,title:item.title,dims,size,
        set:item.kind==='month'||item.kind==='week',
        pages:item.kind==='week'?53:12,roll:false,page:1,
        extra:opts.extra||'',ink:opts.ink||'original'
      }
      const svg=await window.Stationery.preview(job)
      const blob=new Blob([svg],{type:'image/svg+xml'})
      const url=URL.createObjectURL(blob)
      try{
        const im=await loadImg(url)
        const h=Math.round(targetW*dims[1]/dims[0])
        const c=document.createElement('canvas')
        c.width=targetW;c.height=h
        const ctx=c.getContext('2d',{alpha:false})
        ctx.fillStyle='#ffffff';ctx.fillRect(0,0,targetW,h)
        ctx.drawImage(im,0,0,targetW,h)
        return c
      }finally{URL.revokeObjectURL(url)}
    }

    const landSpecs=[
      ['blueprint-21',1020,{}],
      ['date-wheel',1020,{}],
      ['daybook',1020,{}],
      ['parallel',1020,{}],
    ]
    const portSpecs=[
      ['sidenote',765,{size:'a5'}],
      ['carriage',765,{}],
      ['slipcase',765,{}],
      ['day-train',765,{}],
    ]
    const landPlates=await Promise.all(landSpecs.map(([s,w,o])=>renderPlate(s,w,o)))
    const portPlates=await Promise.all(portSpecs.map(([s,w,o])=>renderPlate(s,w,o)))

    const BLUE='#073fce',CREAM='#fffdf4',GOLD='#ffd24c'
    const canvas=document.createElement('canvas'),c=canvas.getContext('2d',{alpha:false})

    function drawOpenHelix(ctx,x,y,scale,color){
      const TAU=Math.PI*2,rot=20*Math.PI/180,cosR=Math.cos(rot),sinR=Math.sin(rot),N=360
      ctx.save()
      ctx.translate(x,y)
      ctx.scale(scale,scale)
      ctx.strokeStyle=color
      ctx.lineWidth=1.9
      ctx.lineCap='round'
      ctx.lineJoin='round'
      ctx.fillStyle='none'
      ctx.beginPath()
      for(let i=0;i<=N;i++){
        const s=i/N,theta=s*4.62*TAU+Math.PI*0.72
        const cx=6.6+18.6*s,ry=7.4+4.1*Math.sin(Math.PI*s),rx=3.55
        const lx=rx*Math.cos(theta),ly=ry*Math.sin(theta)
        const px=cx+lx*cosR-ly*sinR,py=16+lx*sinR+ly*cosR
        if(i===0)ctx.moveTo(px,py);else ctx.lineTo(px,py)
      }
      ctx.stroke()
      ctx.restore()
    }

    function drawSheet(ctx,im,x,y,w,h,ratio){
      ctx.save()
      ctx.shadowBlur=34*ratio
      ctx.shadowOffsetX=6*ratio
      ctx.shadowOffsetY=14*ratio
      ctx.shadowColor='rgba(2,10,48,0.44)'
      ctx.fillStyle='#ffffff'
      ctx.fillRect(x,y,w,h)
      ctx.shadowColor='transparent'
      ctx.drawImage(im,x,y,w,h)
      const sheen=ctx.createLinearGradient(x,y+h,x+w,y)
      sheen.addColorStop(0,'rgba(22,16,8,0.055)')
      sheen.addColorStop(0.45,'rgba(255,255,255,0)')
      sheen.addColorStop(1,'rgba(255,255,255,0.055)')
      ctx.fillStyle=sheen
      ctx.fillRect(x,y,w,h)
      ctx.restore()
    }

    window.frame=(t,ratio,still=false)=>{
      canvas.width=1200*ratio;canvas.height=630*ratio
      c.scale(ratio,ratio)
      c.imageSmoothingQuality='high'
      c.fillStyle=BLUE;c.fillRect(0,0,1200,630)

      // Right side: tightly packed pure-white angled columns (landscape lane + portrait lane)
      c.save()
      c.translate(658,315)
      c.rotate(0.14)
      const vGap=16,hGap=18

      const drawLane=(plates,x,w,startY,dir)=>{
        const heights=plates.map(im=>Math.round(w*im.height/im.width))
        const cycle=heights.reduce((s,h)=>s+h+vGap,0)
        const offset=((t*cycle*dir)%cycle+cycle)%cycle
        for(let rep=-1;rep<=1;rep++){
          let y=startY+rep*cycle-offset
          for(let i=0;i<plates.length;i++){
            const h=heights[i]
            if(y<560&&y+h>-560)drawSheet(c,plates[i],x,y,w,h,ratio)
            y+=h+vGap
          }
        }
      }

      drawLane(landPlates,0,340,-360,1)
      drawLane(portPlates,340+hGap,255,-440,-1)
      c.restore()

      // Left cobalt mask
      const mask=c.createLinearGradient(0,0,650,0)
      mask.addColorStop(0,BLUE)
      mask.addColorStop(0.84,BLUE)
      mask.addColorStop(0.95,'rgba(7,63,206,0.92)')
      mask.addColorStop(1,'rgba(7,63,206,0)')
      c.fillStyle=mask
      c.fillRect(0,0,650,630)

      // Top bar
      c.fillStyle='rgba(255,253,244,0.78)'
      c.font='500 14px Plex'
      c.letterSpacing='1.4px'
      c.fillText('OPENSTATIONERY.COM',54,52)
      c.fillStyle='rgba(255,253,244,0.22)'
      c.fillRect(54,68,515,1.2)

      // Open Helix mark before "Open Stationery"
      drawOpenHelix(c,48,102,4.15,CREAM)
      c.fillStyle=CREAM
      c.font='68px Cooper'
      c.letterSpacing='-3.2px'
      c.fillText('Open',194,166)
      c.fillText('Stationery',194,228)

      // Bold 2027 display anchor
      c.font='700 162px Inter'
      c.letterSpacing='-14px'
      c.fillStyle=CREAM
      c.fillText('2027',46,444)

      // Open-source feature strip
      c.fillStyle='rgba(255,253,244,0.24)'
      c.fillRect(54,486,515,1.2)

      c.fillStyle=GOLD
      c.font='600 18px Plex'
      c.letterSpacing='1.2px'
      c.fillText('OPEN-SOURCE TEMPLATES',54,526)

      c.fillStyle=CREAM
      c.font='500 17px Plex'
      c.letterSpacing='0.8px'
      c.fillText('CALENDARS · PLANNERS · PAPER',54,558)

      c.fillStyle='rgba(255,253,244,0.76)'
      c.font='500 15px Plex'
      c.letterSpacing='0.9px'
      c.fillText('10 LANGUAGES · PDF + SVG · CC BY 4.0',54,588)

      if(still){
        const jacket=document.createElement('canvas')
        jacket.width=1200;jacket.height=630
        const ctx=jacket.getContext('2d',{alpha:false})
        ctx.imageSmoothingQuality='high'
        ctx.drawImage(canvas,0,0,1200,630)
        return jacket.toDataURL('image/png').split(',')[1]
      }
      return canvas.toDataURL('image/png').split(',')[1]
    }
  })
  const frame=async(t,r,still=false)=>Buffer.from(await page.evaluate(a=>window.frame(...a),[t,r,still]),'base64')
  await mkdir('build',{recursive:true})
  await writeFile('docs/stationery-2027.png',await frame(0,2,true))
  if(!preview){
    const fps=60,frames=720
    const encoder=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','png','-i','-','-vf','scale=1440:756:flags=lanczos:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vcodec','libx264','-preset','slow','-crf','21','-an','-movflags','+faststart','docs/stationery-2027.mp4'],{stdio:['pipe','ignore','inherit']})
    const closed=once(encoder,'close')
    for(let i=0;i<frames;i++)if(!encoder.stdin.write(await frame(i/frames,2)))await once(encoder.stdin,'drain')
    encoder.stdin.end()
    if((await closed)[0])throw Error('ffmpeg failed')
  }
} finally { await browser.close() }
