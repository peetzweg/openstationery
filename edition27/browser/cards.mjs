/** Individual, illustrated link cards for the permanent calendar URLs. */
import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {mkdir,readFile,writeFile} from 'node:fs/promises'

const browser=await chromium.launch(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'})
try{
  const page=await browser.newPage()
  await page.goto(pathToFileURL(resolve('docs/index.html')).href)
  await mkdir('docs/cards',{recursive:true})
  const list=await page.evaluate(async()=>{
    await Promise.all(['bold 100px Inter','48px Cooper','14px Plex','16px Inter'].map(s=>document.fonts.load(s)))
    const canvas=document.createElement('canvas'),out=document.createElement('canvas')
    canvas.width=2400;canvas.height=1260
    out.width=1200;out.height=630
    const c=canvas.getContext('2d',{alpha:false}),ctx=out.getContext('2d')
    c.scale(2,2)
    ctx.imageSmoothingQuality='high'
    window.card=async({v,source})=>{
      const im=new Image()
      im.src=source
      await im.decode()
      const ink='#073fce',w=v.landscape?608:372,h=w*im.height/im.width
      c.fillStyle='#eeeDE7';c.fillRect(0,0,1200,630)
      const print=(s,font,x,y,k=0,color=ink)=>{
        c.font=font;c.fillStyle=color;c.letterSpacing=k+'px';c.fillText(s,x,y)
      }
      const col=v.landscape?462:567
      print('Open Stationery','37px Cooper',52,80,-1.7)
      c.fillRect(54,111,col,1.3)
      print(v.section||(v.kind==='sheet'?'STATIONERY PAPER':v.kind==='year'?'ANNUAL':v.kind==='week'?'WEEKLY':'MONTHLY')+(v.write?'    /    FILLABLE PDF':''),'17px Plex',54,149,.4)
      c.save()
      c.translate(54,305)
      for(let j=0;j<53;j++){
        const a=j/52,angle=Math.PI*(a*1.35-.13),phase=Number(v.no)*.5
        c.strokeStyle=ink;c.lineWidth=1.15
        c.beginPath()
        c.ellipse(37+(col-73)*a,18*Math.sin(a*5+phase),20,41+43*Math.sin(Math.PI*a),angle+phase,0,Math.PI*2)
        c.stroke()
      }
      c.restore()
      let size=80,lines=[]
      do {
        lines=['']
        c.font='bold '+size+'px Inter'
        c.letterSpacing=(-size*.071)+'px'
        for(const word of v.title.split(' ')){
          const test=(lines.at(-1)+' '+word).trim()
          if(lines.at(-1)&&c.measureText(test).width>col)lines.push(word)
          else lines[lines.length-1]=test
        }
        if(lines.length<=2&&lines.every(line=>c.measureText(line).width<=col))break
        size--
      }while(size>24)
      lines.forEach((s,i)=>print(s,c.font,49,532-(lines.length-1-i)*size*.94,-size*.071,'#10100f'))
      print(v.section?'OPEN STATIONERY    /    '+v.id.toUpperCase():'2027    /    '+v.no.padStart(3,'0')+' OF '+items.length,'17px Plex',54,581,.4)
      c.save()
      c.translate(v.landscape?861:898,315)
      c.rotate(.115)
      for(const depth of [3,2,1,0]){
        c.save()
        c.rotate(-.05*depth)
        c.translate(-w/2-5*depth,-h/2+depth*3)
        c.shadowBlur=depth===3?62:14;c.shadowColor=depth===3?'#1f1b1880':'#24221c47'
        c.shadowOffsetX=depth===3?15:4;c.shadowOffsetY=depth===3?30:6
        c.fillStyle=['#fff','#fcfcf9','#f8f8f4','#fff'][depth]
        c.fillRect(0,0,w,h)
        c.shadowColor='transparent'
        if(!depth)c.drawImage(im,0,0,w,h)
        c.restore()
      }
      c.restore()
      ctx.drawImage(canvas,0,0,1200,630)
      return out.toDataURL('image/jpeg',.94).split(',')[1]
    }
    return items
  })
  const guides = [
    ['about','About the project','OPEN-SOURCE PRINTABLE STATIONERY','sidenote'],
    ['protocol','Template protocol','DEVELOPER GUIDE    /    V1.2','blueprint-21'],
    ['privacy','Privacy','PHOTOS    /    FILES    /    DATA','contact-strip'],
    ['calendars','Calendar index','2027    /    ANNUAL / MONTHLY / WEEKLY','long-weekend'],
    ['live','Print room','LIVE DOWNLOADS    /    SAVES','carriage']
  ].map(([id,title,section,source])=>({...list.find(v=>v.id===source),id,title,section,source}))
  for(const v of process.argv.includes('--guides')?guides:[...list,...guides]){
    const source='data:image/webp;base64,'+(await readFile('docs/'+(v.source||v.id)+'/original/cover.webp')).toString('base64')
    const data=await page.evaluate(job=>window.card(job),{v,source})
    await writeFile('docs/cards/'+(v.section?'page-':'')+v.id+'.jpg',Buffer.from(data,'base64'))
  }
}finally{await browser.close()}
