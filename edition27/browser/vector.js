// Convert the small, closed drawing vocabulary produced by engine.Canvas.
// Paths and outlined type stay vector, including at the largest print size.
import svgpath from 'svgpath'
import {zlibSync, strToU8} from 'fflate'

const number = v => {
  if (!Number.isFinite(v)) throw Error('Invalid vector coordinate')
  return Math.abs(v)<1e-10?'0':String(+v.toFixed(9)).includes('e')?v.toFixed(9):String(+v.toFixed(9))
}
const nums = a=>a.map(number).join(' ')
const get = (n,k)=>Number(n.getAttribute(k))
function path(d) {
  const shape=svgpath(d).abs().unshort().unarc()
  if(shape.err)throw Error(shape.err)
  const out=[]
  shape.iterate((s,i,x,y)=>{
    const [op,u,v,a,b]=s
    switch(op.toUpperCase()){
      case 'M': case 'L': out.push(nums([u,v])+' '+op.toLowerCase());break
      case 'H': out.push(nums([u,y])+' l');break
      case 'V': out.push(nums([x,u])+' l');break
      case 'C': out.push(nums(s.slice(1))+' c');break
      case 'Q': out.push(nums([(x+2*u)/3,(y+2*v)/3,(a+2*u)/3,(b+2*v)/3,a,b])+' c');break
      case 'Z': out.push('h');break
      default:throw Error('Unsupported path '+op)
    }
  })
  return out.join('\n')
}

function shape(n) {
  if(n.localName==='path')return path(n.getAttribute('d'))
  const circle=n.localName==='circle'
  if(!circle && n.localName!=='rect')throw Error('Unexpected shape '+n.localName)
  const r=circle?get(n,'r'):Math.min(get(n,'rx'),get(n,'width')/2,get(n,'height')/2)
  const x=circle?get(n,'cx')-r:get(n,'x'),y=circle?get(n,'cy')-r:get(n,'y')
  const w=circle?2*r:get(n,'width'),h=circle?2*r:get(n,'height')
  if(!r)return nums([x,y,w,h])+' re'
  const X=x+w,Y=y+h,k=r*(1-4*(Math.sqrt(2)-1)/3)
  return [nums([x+r,y])+' m',nums([X-r,y])+' l',nums([X-k,y,X,y+k,X,y+r])+' c',
    nums([X,Y-r])+' l',nums([X,Y-k,X-k,Y,X-r,Y])+' c',
    nums([x+r,Y])+' l',nums([x+k,Y,x,Y-k,x,Y-r])+' c',
    nums([x,y+r])+' l',nums([x,y+k,x+k,y,x+r,y])+' c h'].join('\n')
}

function color(hex,stroke=false) {
  const [r,g,b]=hex.slice(1).match(/../g).map(h=>parseInt(h,16)/255)
  if (r===g&&g===b)return number(r)+(stroke?' G':' g')
  return nums([r,g,b])+(stroke?' RG':' rg')
}
function transform(t) {
  const commands=[]
  for(const [,op,spec] of t.matchAll(/([a-z]+)\(([^)]*)\)/gi)){
    const [a,b]=spec.split(/[ ,]+/).map(Number)
    if(op==='translate')commands.push(nums([1,0,0,1,a,b||0])+' cm')
    else if(op==='scale')commands.push(nums([a,0,0,b??a,0,0])+' cm')
    else if(op==='rotate'){
      if(a===0)continue
      const t=a*Math.PI/180,u=Math.cos(t),v=Math.sin(t)
      commands.push(nums([u,v,-v,u,0,0])+' cm')
    }else throw Error('Unknown transform '+op)
  }
  return commands.join('\n')
}

function artwork(svg,w,h,pad,photo) {
  const doc=new DOMParser().parseFromString(svg,'image/svg+xml')
  if(doc.querySelector('parsererror'))throw Error('Invalid SVG')
  const root=doc.documentElement,clip=root.querySelector('clipPath rect')
  const width=get(clip,'width'),height=get(clip,'height')
  const k=Math.min((w-2*pad)/width,(h-2*pad)/height)*(1+2*pad/Math.min(w-2*pad,h-2*pad))
  const defs=new Map()
  for(const p of root.querySelectorAll('defs path'))defs.set('#'+p.id,shape(p))
  const bg=root.querySelector(':scope > rect').getAttribute('fill')
  const out=['q',color(bg),nums([0,0,w,h])+' re f',nums([k,0,0,-k,(w-k*width)/2,(h+k*height)/2])+' cm',nums([0,0,width,height])+' re W n']
  function draw(n) {
    const fill=n.getAttribute('fill'),stroke=n.getAttribute('stroke')
    if(n.localName==='g'){
      out.push('q',transform(n.getAttribute('transform')||''))
      if(fill)out.push(color(fill))
      const index=n.getAttribute('data-window')
      const resource=index===null?null:photo(index,width,height)
      if(resource)out.push(resource+' Do')
      else for(const child of n.children)draw(child)
      out.push('Q')
    }else if(n.localName==='use'){
      const d=defs.get(n.getAttribute('xlink:href'))
      if(!d)throw Error('Missing glyph')
      out.push('q',nums([1,0,0,1,get(n,'x'),get(n,'y')])+' cm',d,'f Q')
    }else{
      const paint=fill&&fill!=='none'
      if(paint)out.push(color(fill))
      if(stroke)out.push(color(stroke,true),number(get(n,'stroke-width'))+' w')
      out.push(shape(n),stroke?(paint?'B':'S'):(paint?'f':'n'))
    }
  }
  draw(root.lastElementChild)
  out.push('Q')
  return zlibSync(strToU8(out.join('\n')),{level:5})
}

// A UTF-16BE hex string handles author names in any script and PDF delimiters.
function pdfText(value){
  let hex='feff'
  for(let i=0;i<value.length;i++)hex+=value.charCodeAt(i).toString(16).padStart(4,'0')
  return '<'+hex+'>'
}

// Emit one compressed content stream per sheet. Widgets use the normalized
// rectangles of the original wall PDF so they stay aligned on every size.
export class PrintDocument {
  objects=[null,null,null]
  pages=[]
  fields=[]
  photoForms=new Map()
  add(...chunks){
    this.objects.push(chunks)
    return (this.objects.length-1)+' 0 R'
  }
  sheet(svg,dims,bleed,fields,photos) {
    const pad=bleed*72/25.4
    const [w,h]=dims.map(mm=>mm*72/25.4+2*pad)
    // A repeated plate inherits the ink and transform of each frame. Cache
    // by the immutable path array, never by a filename or the original pixels.
    const resources=[]
    const stream=artwork(svg,w,h,pad,(index,width,height)=>{
      const rows=photos?.[index]
      if(!rows)return null
      if(!this.photoForms.has(rows)){
        const marks=rows.map(d=>path(d)+' f').join('\n')
        const bytes=zlibSync(strToU8(marks),{level:5})
        const form=this.add('<< /Type /XObject /Subtype /Form /BBox [0 0 '+nums([width,height])+'] /Resources << >> /Length '+
          bytes.length+' /Filter /FlateDecode >>\nstream\n',bytes,'\nendstream')
        this.photoForms.set(rows,form)
      }
      const name='/Plate'+index
      resources.push(name+' '+this.photoForms.get(rows))
      return name
    })
    const resourceDict=resources.length?'/XObject << '+resources.join(' ')+' >>':''
    const content=this.add('<< /Length '+stream.length+' /Filter /FlateDecode >>\nstream\n',stream,'\nendstream')
    const ref=this.add()
    this.pages.push(ref)
    const widgets=[]
    if(fields){
      if(!fields.length)throw Error('No form coordinates')
      // Unproject wall-stock coordinates and use the artwork's uniform scale.
      const [,a,b]=svg.match(/width="([.\d]+)mm" height="([.\d]+)mm"/).map(Number)
      const [,cw,ch]=svg.match(/<clipPath id="sheet"><rect width="([.\d]+)" height="([.\d]+)"/).map(Number)
      const k=Math.min(w/cw,h/ch)/Math.min(a/cw,b/ch)
      const dx=(w-k*a)/2,dy=(h-k*b)/2
      for(const [id,x,y,X,Y,flags] of fields){
        const rect=nums([dx+k*a*x,dy+k*b*y,dx+k*a*X,dy+k*b*Y])
        const obj=this.add('<< /Type /Annot /Subtype /Widget /FT /Tx /P '+ref+' /F 4 /Ff '+flags+' /Rect ['+rect+'] /T ('+id+') /TU ('+id+') /DA (/Helv 0 Tf 0 g) /Border [0 0 0] >>')
        widgets.push(obj);this.fields.push(obj)
      }
    }
    const media='[0 0 '+nums([w,h])+']'
    this.objects[parseInt(ref,10)]=['<< /Type /Page /Parent 2 0 R /Resources << '+resourceDict+' >> /MediaBox '+media+
      ' /TrimBox ['+nums([pad,pad,w-pad,h-pad])+'] /BleedBox '+media+' /Contents '+content+
      (widgets.length?' /Annots ['+widgets.join(' ')+']':'')+' >>']
  }
  save({title,author,attribution}={}) {
    const info=attribution?this.add('<< /Title '+pdfText(title)+' /Author '+pdfText(author)+
      ' /Subject '+pdfText('Template design: '+attribution)+' >>'):null
    const form=this.fields.length?this.add('<< /Fields ['+this.fields.join(' ')+'] /NeedAppearances true /DA (/Helv 0 Tf 0 g) /DR << /Font << /Helv << /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >> >> >> >>'):null
    this.objects[1]=['<< /Type /Catalog /Pages 2 0 R '+(form?'/AcroForm '+form:'')+' >>']
    this.objects[2]=['<< /Type /Pages /Count '+this.pages.length+' /Kids ['+this.pages.join(' ')+'] >>']
    const chunks=[],offsets=['0000000000 65535 f ']
    let length=0
    function push(chunk){const data=typeof chunk==='string'?strToU8(chunk):chunk;chunks.push(data);length+=data.length}
    push('%PDF-1.7\n%\u00e2\u00e3\u00cf\u00d3\n')
    this.objects.forEach((parts,i)=>{
      if(!i)return
      offsets.push(String(length).padStart(10,'0')+' 00000 n ')
      push(i+' 0 obj\n');parts.forEach(push);push('\nendobj\n')
    })
    push('xref\n0 '+offsets.length+'\n'+offsets.join('\n')+'\ntrailer\n<< /Size '+offsets.length+' /Root 1 0 R '+(info?'/Info '+info:'')+' >>\nstartxref\n'+length+'\n%%EOF\n')
    return new Blob(chunks,{type:'application/pdf'})
  }
}
