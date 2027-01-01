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
  const logo='data:image/svg+xml;base64,'+(await readFile('docs/mark-dark.svg')).toString('base64')
  const list=await page.evaluate(async logo=>{
    await Promise.all(['bold 100px Inter','48px Cooper','14px Plex','16px Inter'].map(s=>document.fonts.load(s)))
    const canvas=document.createElement('canvas'),out=document.createElement('canvas')
    canvas.width=2400;canvas.height=1260
    out.width=1200;out.height=630
    const c=canvas.getContext('2d',{alpha:false}),ctx=out.getContext('2d')
    c.scale(2,2)
    ctx.imageSmoothingQuality='high'
    // Print the original vector plate at card resolution. Neither uploaded
    // photos nor editor preferences take part in the public build.
    const mark=new Image()
    mark.src=logo
    await mark.decode()
    const backgrounds={
      console:'#0c38b8',cobalt:'#003fc8',garden:'#164433',landscapes:'#203749',
      instrument:'#252833',signal:'#191b25',optics:'#4327aa',imprint:'#991d11',
      architecture:'#703021',drafting:'#252930',darkroom:'#432240',pocket:'#124d55',
      planners:'#204846',weekend:'#af340f',posters:'#462f81',paper:'#113883'
    }
    const renderPlate=async v=>{
      const size=v.wall,dims=v.landscape?[...papers[size]].reverse():papers[size]
      const svg=await press.preview({slug:v.id,title:v.title,ink:'original',extra:'',lang:'en',
        sheetSpec:v.sheetSpec,size,dims,page:1,set:v.kind==='month'||v.kind==='week'})
      const width=v.id==='big-year'||v.kind==='sheet'?4500:1600
      const src=svg.replace(/width="[^"]+mm" height="[^"]+mm"/,
        'width="'+width+'" height="'+Math.round(width*dims[1]/dims[0])+'"')
      const im=new Image()
      im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(src)
      await im.decode()
      return im
    }
    window.templateCard=async v=>{
      const im=await renderPlate(v)
      const ground=backgrounds[v.group]||'#073fce'
      c.save()
      c.fillStyle=ground;c.fillRect(0,0,1200,630)
      const light=c.createLinearGradient(360,0,980,630)
      light.addColorStop(0,'#ffffff08');light.addColorStop(1,'#00000036')
      c.fillStyle=light;c.fillRect(0,0,1200,630)
      const type=(s,font,x,y,k=0,color='#fff')=>{
        c.font=font;c.fillStyle=color;c.letterSpacing=k+'px';c.fillText(s,x,y)
      }
      const col=v.landscape?451:568
      c.drawImage(mark,44,40,59,59)
      type('Open Stationery','37px Cooper',114,82,-1.7)
      const category=v.kind==='sheet'?'WRITING PAPER':v.frames?'2027 PHOTO CALENDAR':
        v.kind==='year'?(v.write?'2027 YEAR PLANNER':'2027 WALL CALENDAR'):v.kind==='week'?'2027 WEEKLY PLANNER':'2027 MONTHLY CALENDAR'
      let size=116,lines
      for(;size>=34;size--){
        lines=['']
        c.font='bold '+size+'px Inter'
        c.letterSpacing=(-size*.062)+'px'
        for(const word of v.title.replace(' · ',' ').replace(/ (mm|in)$/, '\u00a0$1').split(' ')){
          const test=(lines.at(-1)+' '+word).trim()
          if(lines.at(-1)&&c.measureText(test).width>col)lines.push(word)
          else lines[lines.length-1]=test
        }
        if(lines.length<=2&&lines.every(line=>c.measureText(line).width<=col))break
      }
      const top=343-(lines.length-1)*size*.48
      lines.forEach((s,i)=>type(s,'bold '+size+'px Inter',47,top+i*size*.96,-size*.062))
      type(category,'22px Plex',54,top-size*.82-28,.45)
      c.fillStyle='#ffffff88';c.fillRect(54,516,col-9,1.5)
      const formats=v.write?'Fillable PDF + SVG':'PDF + SVG'
      type('Free download','bold 23px Inter',53,565,-.7)
      c.textAlign='right'
      type(formats,'23px Inter',45+col,565,-.7)
      c.textAlign='left'
      // The shallow fan keeps the silhouette legible even as a thumbnail.
      c.translate(v.landscape?846:895,308)
      const h=v.landscape?425:522,w=h*im.width/im.height
      for(const depth of [2,1,0]){
        c.save()
        c.rotate(-.083+.066*depth)
        c.translate(-w/2+depth*4,-h/2+depth*7)
        c.shadowBlur=depth===2?54:15;c.shadowColor=depth===2?'#00000075':'#00000055'
        c.shadowOffsetX=depth===2?9:2;c.shadowOffsetY=depth===2?27:4
        c.fillStyle=['#fff','#e8e7e2','#cdced2'][depth]
        c.fillRect(0,0,w,h)
        c.shadowColor='transparent'
        if(!depth)c.drawImage(im,0,0,w,h)
        c.restore()
      }
      if(v.id==='big-year'||v.kind==='sheet'){
        // Show the August flag or the actual ruling at a readable scale.
        c.rotate(-.083)
        c.translate(v.landscape?-192:-144,118)
        c.shadowBlur=36;c.shadowColor='#080c306e';c.shadowOffsetY=12
        c.beginPath();c.arc(0,0,112,0,Math.PI*2);c.fillStyle='#fff';c.fill()
        c.shadowColor='transparent'
        c.beginPath();c.arc(0,0,106,0,Math.PI*2);c.clip()
        const scale=v.landscape?4.1:6
        const x=v.landscape?(5+410/21*6.30)/420:.5,y=v.landscape?(5+287/18*10.06)/297:.5
        c.drawImage(im,-w*x*scale,-h*y*scale,w*scale,h*scale)
      }
      c.restore()
      ctx.drawImage(canvas,0,0,1200,630)
      return out.toDataURL('image/jpeg',.94).split(',')[1]
    }
    window.guideCard=async({v,source})=>{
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
      print(v.section,'17px Plex',54,149,.4)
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
      print('OPEN STATIONERY    /    '+v.id.toUpperCase(),'17px Plex',54,581,.4)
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
  },logo)
  const guides = [
    ['about','About the project','OPEN-SOURCE PRINT LIBRARY','sidenote'],
    ['protocol','Template protocol','OPEN CATALOG SPEC    /    V1.2','blueprint-21'],
    ['privacy','Privacy','LOCAL PRINTING    /    NO ACCOUNTS','contact-strip'],
    ['calendars','2027 index','OPEN-SOURCE CALENDARS · PLANNERS · PAPER','long-weekend'],
    ['live','Print room','LIVE DOWNLOADS    /    SAVES','carriage']
  ].map(([id,title,section,source])=>({...list.find(v=>v.id===source),id,title,section,source}))
  if(!process.argv.includes('--guides')){
    for(const v of list){
      const data=await page.evaluate(v=>window.templateCard(v),v)
      await writeFile('docs/cards/'+v.id+'.jpg',Buffer.from(data,'base64'))
    }
  }
  for(const v of guides){
    const source='data:image/webp;base64,'+(await readFile('docs/'+v.source+'/original/cover.webp')).toString('base64')
    const data=await page.evaluate(job=>window.guideCard(job),{v,source})
    await writeFile('docs/cards/page-'+v.id+'.jpg',Buffer.from(data,'base64'))
  }
}finally{await browser.close()}
