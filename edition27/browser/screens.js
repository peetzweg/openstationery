// Each screen samples an oriented photo once. All output is opaque, single-ink
// path geometry in the calendar's own coordinates, including the text screen.
const printScreens=(()=>{
  const clamp=n=>Math.min(1,Math.max(0,n))
  const f=n=>Math.round(n*100)/100
  function cover(slot,w,h,zoom=slot.scalePhoto/100){
    const {width,height}=slot.image,swap=slot.turn%2
    const a=swap?height:width,b=swap?width:height
    const k=Math.max(w/a,h/b)*zoom
    return {w:a*k,h:b*k,k}
  }
  function sample(slot,w,h,nx,ny,negative){
    const {image}=slot
    const canvas=document.createElement('canvas')
    canvas.width=nx;canvas.height=ny
    const c=canvas.getContext('2d',{alpha:false})
    c.fillStyle='white';c.fillRect(0,0,nx,ny)
    const s=cover(slot,w,h)
    c.scale(nx/w,ny/h)
    c.translate((w-s.w)*slot.offsetX/100+s.w/2,(h-s.h)*slot.offsetY/100+s.h/2)
    c.rotate(slot.turn*Math.PI/2)
    c.scale(s.k,s.k)
    c.imageSmoothingQuality='high'
    c.drawImage(image,-image.width/2,-image.height/2)
    const rgba=c.getImageData(0,0,nx,ny).data
    const tones=new Float32Array(nx*ny)
    for(let i=0;i<tones.length;i++){
      const a=i*4,v=(.2126*rgba[a]+.7152*rgba[a+1]+.0722*rgba[a+2])/255
      tones[i]=clamp((negative?v:1-v)*slot.tone/100)
    }
    return tones
  }
  // Serpentine Floyd–Steinberg. Keep the final black and white cells binary.
  function diffuse(data,nx,ny){
    for(let j=0;j<ny;j++){
      const step=j%2?-1:1
      for(let i=step<0?nx-1:0;i>=0&&i<nx;i+=step){
        const p=j*nx+i,bit=Number(data[p]>=.5),err=(data[p]-bit)/16
        data[p]=bit
        const forward=i+step>=0&&i+step<nx
        if(forward)data[p+step]+=7*err
        if(j+1===ny)continue
        if(i-step>=0&&i-step<nx)data[p+nx-step]+=3*err
        data[p+nx]+=5*err
        if(forward)data[p+nx+step]+=err
      }
    }
  }
  function rect(x,y,w,h){
    return 'M'+f(x)+' '+f(y)+'h'+f(w)+'v'+f(h)+'h-'+f(w)+'Z'
  }
  function dot(x,y,r){
    const b=f(1.33333*r),d=f(2*r)
    return 'M'+f(x-r)+' '+f(y)+'c0 -'+b+' '+d+' -'+b+' '+d+' 0s-'+d+' '+b+' -'+d+' 0Z'
  }
  // Typeset a small hand-pixelled ramp without using fonts or external assets.
  const glyphs=['000000000000100','000000010000100','000010000010000','000000111000000',
    '010010111010010','101010101010101','101111101111101','111101111111111']
  function ascii(x,y,w,h,t){
    const bits=glyphs[Math.round(t*(glyphs.length-1))]
    let path=''
    for(let j=0;j<5;j++)for(let i=0;i<3;i++)if(bits[j*3+i]==='1'){
      const a=i
      while(i<2&&bits[j*3+i+1]==='1')i++
      path+=rect(x+(a+.28)*w/3.56,y+(j+.3)*h/5.6,(i-a+1)*w/3.56,h/5.6)
    }
    return path
  }
  function engrave(slot,frame,{screen,detail,negative},preview=false){
    const [x,y,w,h]=frame
    const res={coarse:.67,normal:1,fine:1.55}[detail]
    const gain={ascii:.61,stencil:2.1,diffuse:1.9,etch:1.15}[screen]||1
    const nx=Math.round((w>400?88:48)*gain*(preview?Math.min(1,res):res))
    const ny=Math.round(nx*h/w*(screen==='ascii' ? .66 : 1))
    const dx=w/nx,dy=h/ny,p=Math.min(dx,dy)
    const data=sample(slot,w,h,nx,ny,negative)
    if(screen==='diffuse')diffuse(data,nx,ny)
    // Keep the same stochastic plate on every page, preview and download.
    let seed=873
    function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
    const paths=[]
    for(let j=0;j<ny;j++){
      let row=''
      const cy=y+(j+.5)*dy
      if(screen==='etch'){
        // Vary the width of one continuous ribbon per scanline.
        const top=[],bottom=[]
        for(let i=0;i<=nx;i++){
          const X=f(x+i*dx)
          const a=data[j*nx+Math.max(0,i-1)],b=data[j*nx+Math.min(i,nx-1)]
          const t=(a+b)/2
          const c=cy+dy*.14*Math.sin(.28*i+.24*j)
          const radius=t<.045?0:dy*(.035+.31*t)
          top.push(X+' '+f(c-radius));bottom.push(X+' '+f(c+radius))
        }
        paths.push('M'+top.join('L')+'L'+bottom.reverse().join('L')+'Z')
        continue
      }
      for(let i=0;i<nx;i++){
        const t=data[j*nx+i],cx=x+(i+.5)*dx
        if(screen==='stencil'||screen==='diffuse'){
          if(t<.5)continue
          const start=i
          while(i+1<nx&&data[j*nx+i+1]>=.5)i++
          row+=rect(x+start*dx,y+j*dy,(i-start+1)*dx,dy)
        }else if(screen==='ascii'){
          row+=ascii(cx-dx/2,cy-dy/2,dx,dy,t)
        }else if(screen==='stipple'){
          for(let sub=0;sub<4;sub++){
            const a=random(),b=random(),v=random()
            if(t>v){
              const r=p*(.095+.155*t)
              const px=cx+((sub%2-.5)*.49+(a-.5)*.18)*p
              const py=cy+(((sub>>1)-.5)*.49+(b-.5)*.18)*p
              row+=dot(Math.max(x+r,Math.min(x+w-r,px)),Math.max(y+r,Math.min(y+h-r,py)),r)
            }
          }
        }else if(t<.035)continue
        else if(screen==='lines'){
          const q=Math.max(.065,t)*dy
          row+=rect(cx-dx/2,cy-q/2,dx,q)
        }else if(screen==='tiles'){
          const d=p*Math.sqrt(t)
          row+=rect(cx-d/2,cy-d/2,d,d)
        }else if(screen==='diamond'){
          // Expand through the midtone diamond into a clipped octagon.
          const a=Math.min(.5,Math.sqrt(t/2)),b=t>.5?.5-Math.sqrt((1-t)/2):0
          row+='M'+[[b,-a],[a,-b],[a,b],[b,a],[-b,a],[-a,b],[-a,-b],[-b,-a]]
            .map(([u,v])=>f(cx+u*dx)+' '+f(cy+v*dy)).join('L')+'Z'
        }else if(screen==='hatch'){
          // Same winding for both diagonals keeps their intersection solid.
          for(const dir of [1,-1]){
            if(dir<0&&t<.42)continue
            const q=dir>0?.05+.27*t:.055+.46*(t-.42)
            row+='M'+[[-.5,-.5],[-.5+q,-.5],[.5,.5-q],[.5,.5],[.5-q,.5],[-.5,-.5+q]]
              .map(([u,v])=>f(cx+(dir>0?u:-v)*dx)+' '+f(cy+(dir>0?v:u)*dy)).join('L')+'Z'
          }
        }else row+=dot(cx,cy,p*.5*Math.sqrt(t))
      }
      if(row)paths.push(row)
    }
    return paths
  }
  return {cover,engrave}
})()
