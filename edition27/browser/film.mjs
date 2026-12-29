/** Draw the jacket and looping title sequence from the published cover proofs. */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {once} from 'node:events'

const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
const preview=process.argv.includes('--still')
try {
  const page=await browser.newPage()
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  const columns=[
    ['quicksilver','field-trip','afterimage','impeller','carbon-copy','day-drum'],
    ['overcrank','perforation','concertina','cantilever-study','fluted-refraction','spore']
  ]
  const data={}
  for(const key of columns.flat()) data[key]='data:image/webp;base64,'+(await readFile('docs/'+key+'/original/cover.webp')).toString('base64')
  await page.evaluate(async({columns,data})=>{
    const images={}
    await Promise.all(columns.flat().map(async key=>{
      const im=new Image()
      im.src=data[key]
      await im.decode()
      images[key]=im
    }))
    await Promise.all(['bold 100px Inter','48px Cooper','14px Plex','16px Inter'].map(s=>document.fonts.load(s)))
    const canvas=document.createElement('canvas'),c=canvas.getContext('2d',{alpha:false})
    const tau=Math.PI*2,stock='#fffdf2'
    window.frame=(t,ratio,still=false)=>{
      canvas.width=1200*ratio;canvas.height=630*ratio
      c.scale(ratio,ratio)
      c.imageSmoothingQuality='high'
      c.fillStyle='#073fce';c.fillRect(0,0,1200,630)
      const print=(s,font,x,y,spacing=0)=>{
        c.font=font;c.letterSpacing=spacing+'px';c.fillStyle=stock;c.fillText(s,x,y)
      }
      print('Peetzweg','95px Cooper',47,120,-4.5)
      print('Stationery','95px Cooper',47,199,-4.5)
      c.save()
      c.translate(60,305)
      c.scale(.95,.74)
      c.strokeStyle=stock;c.lineWidth=1.45
      for(let j=0;j<53;j++){
        const a=j/52
        const phase=t*tau*2+a*tau*.7
        const y=20*Math.sin(phase)
        const r=42+39*Math.sin(a*Math.PI)+9*Math.cos(phase)
        c.beginPath()
        c.ellipse(32+402*a,y,21,r,Math.PI*(a*1.35-.13)+tau*t,0,tau)
        c.stroke()
      }
      c.restore()
      print('2027','bold 203px Inter',39,544,-18)
      print('WALL CALENDARS','20px Plex',54,589,.6)
      print('PDF + SVG','20px Plex',369,589,.6)
      const paper=345,h=paper*1.414,gap=20,pitch=h+gap
      c.save()
      c.translate(802,312)
      c.rotate(.237)
      for(let column=0;column<2;column++){
        const entries=columns[column]
        const pos=t*entries.length
        const step=Math.floor(pos),phase=pos-step
        const easing=phase<.22?0:phase>.96?1:.5-.5*Math.cos((phase-.22)/.74*Math.PI)
        const shift=(step+.06*phase+.94*easing)*(column?-1:1)
        for(let i=Math.floor(shift)-1;i<=Math.floor(shift)+2;i++){
          const index=(i+entries.length*2)%entries.length
          const x=column*(paper+gap)-paper/2,y=(i-shift)*pitch-h/2-(column?131:0)
          if(y>540||y+h< -580)continue
          c.save()
          c.translate(x,y)
          c.shadowBlur=27*ratio;c.shadowOffsetX=5*ratio;c.shadowOffsetY=12*ratio;c.shadowColor='rgba(0,12,65,.56)'
          c.fillStyle='#ddd';c.fillRect(0,0,paper,h+1.6)
          c.shadowColor='transparent'
          c.drawImage(images[entries[index]],0,0,paper,h)
          const light=c.createLinearGradient(0,h,paper,0)
          light.addColorStop(0,'rgba(28,20,6,.085)');light.addColorStop(.42,'rgba(255,255,255,0)');light.addColorStop(1,'rgba(255,255,255,.07)')
          c.fillStyle=light;c.fillRect(0,0,paper,h)
          c.restore()
        }
      }
      c.restore()
      if(still) {
        const jacket=document.createElement('canvas')
        jacket.width=1200;jacket.height=630
        const ctx=jacket.getContext('2d')
        ctx.imageSmoothingQuality='high'
        ctx.drawImage(canvas,0,0,1200,630)
        return jacket.toDataURL('image/png').split(',')[1]
      }
      return canvas.toDataURL('image/png').split(',')[1]
    }
  },{columns,data})
  const frame=async(t,r,still=false)=>Buffer.from(await page.evaluate(a=>window.frame(...a),[t,r,still]),'base64')
  await mkdir('build',{recursive:true})
  await writeFile('docs/stationery-2027.png',await frame(0,3,true))
  if (!preview){
    const fps=30,frames=360
    const encoder=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','png','-i','-','-vf','scale=1440:756:flags=lanczos:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vcodec','libx264','-preset','slow','-crf','21','-an','-movflags','+faststart','docs/stationery-2027.mp4'],{stdio:['pipe','ignore','inherit']})
    const closed=once(encoder,'close')
    for(let i=0;i<frames;i++)if(!encoder.stdin.write(await frame(i/frames,2)))await once(encoder.stdin,'drain')
    encoder.stdin.end()
    if((await closed)[0])throw Error('ffmpeg failed')
  }
} finally { await browser.close() }
