"""Nonprinting demo layers and separate digital editions with editable PDF fields."""
import calendar
import datetime as dt
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
from pikepdf import Array, Dictionary, Name
from engine import Canvas, OUT
from press import EDITIONS, catalog, impose, master, oriented, page, pdf, sheet_name, suffix, variants

MODES=('pen','typed')
STUDIES=('blueprint-21','section-21','register','day-train','weekend-index','reservoir','date-wheel','carbon-copy','daybook')


def writable(group,slug):
    return group in ('pocket','forms','plotter','cobalt','weekend') or slug in ('relay','register','big-year')


def secondary(slug,d,rect):
    x,y,w,h=rect
    if slug=='atelier':return (561,y,311,h)
    if slug=='daybook':return (746,y,182,h)


def write_pdf(path,target,canvases):
    with pdf.open(path) as doc:
        fields=Array()
        font=doc.make_indirect(Dictionary(Type=Name.Font, Subtype=Name.Type1,
                              BaseFont=Name.Helvetica, Encoding=Name.WinAnsiEncoding))
        default='/Helv 0 Tf 0 g'
        doc.Root.AcroForm=doc.make_indirect(Dictionary(
            Fields=fields, NeedAppearances=True, DA=default, DR=Dictionary(Font=Dictionary(Helv=font))))
        for c,sheet in zip(canvases,doc.pages,strict=True):
            w,h=map(float,list(sheet.MediaBox)[2:])
            scale=min(w/c.w,h/c.h)
            left,bottom=(w-scale*c.w)/2,(h-scale*c.h)/2
            annots=Array()
            sheet.obj.Annots=annots
            for day,area in sorted(c.fields.items()):
                for idx,box in enumerate((area,secondary(c.slug,day,area),c.memo if day.day==1 else None)):
                    if not box:continue
                    x,y,dx,dy=box
                    x0=left+x*scale
                    y0=bottom+(c.h-y-dy)*scale
                    rect=Array([x0,y0,x0+dx*scale,y0+dy*scale])
                    ident=day.isoformat()+('','-b','-notes')[idx]
                    title=f'{day:%A, %d %B %Y}'+(' / Reminder' if idx else '')
                    if idx==2:title=f'{day:%B %Y} notes'
                    multi=dy>=43
                    item=doc.make_indirect(Dictionary(
                        Type=Name.Annot,Subtype=Name.Widget,FT=Name.Tx,T=ident,TU=title,P=sheet.obj,
                        F=4,Ff=4096 if multi else 0, DA=default, Rect=rect, Border=Array([0,0,0])))
                    annots.append(item)
                    fields.append(item)
            assert len(annots)>=len(c.dates)>0
        doc.docinfo['/Title']=canvases[0].title+'  /  2027  /  Fillable'
        doc.save(target,deterministic_id=True)


def check_fillable(path):
    with pdf.open(path) as doc:
        form=doc.Root.AcroForm
        fields={f.objgen for f in form.Fields}
        all_names=set()
        seen=set()
        for m,sheet in enumerate(doc.pages,1):
            w,h=map(float,list(sheet.MediaBox)[2:])
            for f in sheet.obj.Annots:
                assert f.Subtype=='/Widget' and f.FT=='/Tx' and f.F==4
                assert f.objgen in fields and f.P.objgen==sheet.obj.objgen
                seen.add(f.objgen)
                name=str(f.T)
                assert name not in all_names
                all_names.add(name)
                if len(doc.pages)>1:assert dt.date.fromisoformat(name[:10]).month==m
                x,y,X,Y=map(float,f.Rect)
                assert 0<x<X<w and 0<y<Y<h
        assert seen==fields and len(all_names)==len(fields)
        assert {dt.date.fromisoformat(s[:10]) for s in all_names}=={dt.date(2027,1,1)+dt.timedelta(days=i) for i in range(365)}
        return len(fields)


def examples(c):
    # The same commitments appear across sheets so layouts can be compared.
    for m in ([c.month] if c.month else range(1,13)):
        first=dt.date(2027,m,1)
        sat=1+(5-first.weekday())%7
        outings=['Skating','Cinema','10K run','Bike ride','Hike','Lido','Picnic','Surf','Pottery','Opera','Sauna','Market']
        trip=['Berlin','Paris','Rome','Lyon','Prague','Kyoto','Oslo','Lisbon','Nice','Vienna','Basel','Home']
        plans=[
            (sat,outings[m-1], '10:00',False),
            (sat+1,'Brunch','Jo + Sam',False),
            (sat+4,'Dentist','08:30',False),
            (sat+6,'Train','17:45',True),
            (sat+7,trip[m-1],'',True),
            (sat+8,'Return','21:10',True),
            (sat+12,'Proofs','Pick up',False),
            (sat+15,'Lunch','12:00',False),
            (sat+20,'Opening','19:30',False),
        ]
        if not c.month:
            if m>1:plans=plans[m%3::2]
            if m==1:plans.extend([(29,'Pack','',False),(30,'Cabin','',True),(31,'Walk','',True)])
            elif m==2:plans.append((1,'Return','',True))
        for day,what,when,away in plans:
            yield dt.date(2027,m,day),what,when,away


def annotate(c,mode,ink):
    pen=mode=='pen'
    font='pen' if pen else 'sans'
    if c.memo:
        x,y,w,h=c.memo
        for line,text in enumerate(('Book a table for six','Call the printer')):
            pitch={'longhand':48,'sidenote':34,'rest-days':42}[c.slug]
            ink.text(x+4,y+(line+0.84)*pitch,text,26 if pen else 21,'#191a22',font,maxw=w-8,rotate=-1 if pen else 0)
    for d,what,when,away in examples(c):
        x,y,w,h=c.fields[d]
        j=d.timetuple().tm_yday
        two=c.month and h>54
        size=min(23 if pen else 18,h*(.78 if pen else .67),w*.26)
        text=what
        if not two and when and c.width(f'{what}  {when}',size,font)<w-3:text+=f'  {when}'
        width=min(w-3,c.width(text,size,font))
        line_h=size*1.1
        base=y+min(h*.73,size*1.01)
        if pen:
            # Small variations in hand position, plus a double stroke on trips.
            tilt=(-3.8,1.3,-1.7,-.6)[j%4]
            base+=min(h*.05,2)*((j%3)-1)
            if away:
                end=x+width+1
                ink.path(f'M{x} {base+2} Q{x+w*.42} {base+3} {end} {base+1} l{-width*.54} 1.8',None,'#ea4724',1.2)
            ink.text(x+1,base,text,size,'#191a22',font,maxw=w-3,rotate=tilt)
            if two and when:ink.text(x+3,base+line_h,when,size*.86,'#292c3c',font,maxw=w-5,rotate=tilt*.6)
        else:
            if away:ink.rect(x,y+1,2,min(h-2,size*1.2),'#f44324')
            ink.text(x+4,base,text,size,'#181920',font,maxw=w-6)
            if two and when:ink.text(x+4,base+line_h,when,size*.8,'#3b3e50',font,maxw=w-6)
        if when and (box:=secondary(c.slug,d,(x,y,w,h))):
            ink.text(box[0]+3,base,when,size,'#242432',font,maxw=box[2]-6)


def note_path(slug,first,month,mode,roll=False):
    return OUT/slug/('notes'+suffix(first,'hatch')+(f'-{month:02}' if month else '-panorama' if roll else '')+f'-{mode}.svg')


def make_digital(job):
    group,i,spec,first,roll=job
    slug=spec[0]
    monthly=spec[2]=='month'
    wall='panorama' if roll else 'a2' if monthly else 'a1'
    stack=[page(group,i,spec,'original',m,roll,first) for m in (range(1,13) if monthly else [None])]
    for c in stack:
        assert len(c.fields)==len(c.dates)
        for mode in MODES:
            layer=Canvas(spec,c.month,(c.w,c.h))
            annotate(c,mode,layer)
            note_path(slug,first,c.month,mode,roll).write_text(layer.svg(oriented(wall,spec),transparent=True))
    for start,style in variants(group,slug):
        if start!=first:continue
        for edition in EDITIONS:
            label=edition+suffix(first,style)
            base=OUT/slug/label/sheet_name(slug,None,label)
            write_pdf(f'{base}-{wall}.pdf',f'{base}-{wall}-fillable.pdf',stack)
    print(f'  {slug} {first} {wall}',flush=True)


def booklet():
    doc=pdf.Pdf.new()
    doc.docinfo['/Title']='2027 / Writing tests'
    designs={spec[0]:(g,i,spec) for g,i,spec in catalog()}
    with doc.open_outline() as outline,TemporaryDirectory() as work:
        path=Path(work)/'study.pdf'
        for name in STUDIES:
            group,i,spec=designs[name]
            monthly=spec[2]=='month'
            for mode in MODES:
                c=page(group,i,spec,'original',1 if monthly else None)
                annotate(c,mode,c)
                impose([(master(c,'original'),c.colors[0])],spec,'original','a2' if monthly else 'a1',path,0)
                outline.root.append(pdf.OutlineItem(f'{spec[1]}  /  {mode}',len(doc.pages)))
                with pdf.open(path) as source:doc.pages.append(source.pages[0])
    doc.save(OUT/'in-use.pdf',deterministic_id=True)


def build_notes(jobs):
    work=[(g,i,spec,start,roll) for g,i,spec in catalog() if writable(g,spec[0])
          for start,style in variants(g,spec[0]) if style=='hatch'
          for roll in ([False,True] if spec[0]=='relay' else [False])]
    with ProcessPoolExecutor(jobs) as pool:
        list(pool.map(make_digital,work))
    booklet()
