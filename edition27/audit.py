"""Check the deliverables on disk, including the actual positions in straight weekday grids."""
import calendar
import datetime as dt
import json
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import pikepdf as pdf
from notes import writable,check_fillable,MODES,note_path
from press import OUT, PAPERS, EDITIONS, variants, catalog, oriented, suffix, sheet_name, flexible, page as draw_page

NS='{http://www.w3.org/2000/svg}'
NUMBER=re.compile(r'^(0?[1-9]|[12]\d|3[01])(?: [A-Z]{3})?$')


def check_svg(path,spec,month,size,first,module):
    root=ET.parse(path).getroot()
    assert root.tag==NS+'svg'
    w,h=oriented(size,spec)
    assert (float(root.attrib['width'][:-2]),float(root.attrib['height'][:-2]))==(w,h)
    assert root.find('.//'+NS+'image') is None and root.find('.//'+NS+'text') is None
    tags=root.findtext(NS+'metadata').split()
    dates={}
    for token in tags:
        iso,xy=token.split('@')
        dates[dt.date.fromisoformat(iso)]=tuple(map(float,xy.split(',')))
    correct=[dt.date(2027,m,d) for m in ([month] if month and spec[2]!='week' else range(1,13))
             for d in range(1,1+calendar.monthrange(2027,m)[1])]
    if spec[2]=='sheet':correct=[]
    if spec[2]=='week':correct=[d for d in correct if (d.timetuple().tm_yday-1+(4-first)%7)//7+1==month]
    assert sorted(dates)==correct and len(set(dates.values()))==len(tags)==len(correct),path
    labels=Counter()
    for element in root.iter(NS+'g'):
        match=NUMBER.fullmatch(element.get('aria-label',''))
        if match:labels[int(match[1])]+=1
    # Some first-day labels are integrated into reversed month flags.
    missing=Counter(d.day for d in correct)-labels
    assert not missing,(path,missing)
    slug=spec[0]
    # Check order against an independent weekday calculation, including six-row months.
    if (flexible(module,slug) and module in ('darkroom','drafting','architecture','optics','garden','landscapes','editorial','posters') and slug!='psyche-horizon') or slug in ('rest-days','concertina','overcrank','silica','glasshouse','afterimage','membrane','section-a','fins','marginalia','drift','track','parallel','reservoir','date-wheel','carbon-copy','long-weekend','field-trip','slipcase','counterfoil','playbook'):
        for m in ([month] if month else range(1,13)):
            slots={d:xy for d,xy in dates.items() if d.month==m}
            xs=sorted(set(x for x,y in slots.values()))
            assert len(xs)==7,(path,xs)
            for d,(x,y) in slots.items():
                col=(d.isoweekday()-1-first)%7
                assert x==xs[col],(path,d,x,col)
                after=d+dt.timedelta(days=7)
                if after in slots:assert slots[after][1]>y,(path,d)
    if slug in ('relay','day-train','tide-21','weekend-index','perforation','blueprint-21','section-21','folio','splices','railway','staves','new-wave','plan-view','typecase'):
        axis=int(slug in ('railway','staves','new-wave','plan-view','typecase'))
        slots=sorted({xy[axis] for xy in dates.values()})
        for d,xy in dates.items():
            pos=slots.index(xy[axis])
            if slug=='typecase':pos%=14
            if slug in ('staves','plan-view','railway'):pos%=7
            if slug=='new-wave':pos%=37
            if slug=='typecase' or slug=='new-wave':continue # blank terminal slots can leave a gap between shelves
            assert pos%7==(d.weekday()-first)%7,(path,d,xy,pos)
    return len(correct)


def check_pdf(path,spec,count,size,gray,bleed):
    w,h=oriented(size,spec)
    def same(box,expected):
        return all(abs(float(a)*25.4/72-b)<.005 for a,b in zip(box,expected))
    with pdf.open(path) as doc:
        assert len(doc.pages)==count,path
        for page in doc.pages:
            assert same(page.MediaBox,(0,0,w+2*bleed,h+2*bleed)),path
            assert same(page.TrimBox,(bleed,bleed,w+bleed,h+bleed)),path
            assert list(page.BleedBox)==list(page.MediaBox),path
            form=page.Resources.XObject.Print
            assert form.Subtype=='/Form' and '/Font' not in form.Resources and '/XObject' not in form.Resources,path
            if gray and size in ('a1','a2') and not bleed:
                assert not re.search(rb'\b(?:rg|RG)\b',form.read_bytes()),path
        assert not doc.get_warnings(),path


def check_variant(job):
    module,i,spec,edition,first,style=job
    slug=spec[0]
    label=edition+suffix(first,style)
    root=OUT/slug/label
    assert (root/'cover.webp').stat().st_size>1000
    prefix=sheet_name(slug,None,label)
    monthly=spec[2] in ('month','week')
    wall='a2' if monthly else 'a1'
    months=range(1,54) if spec[2]=='week' else range(1,13) if monthly else [None]
    count=Counter()
    paths=[]
    for month in months:
        path=root/(sheet_name(slug,month,label)+'.svg')
        paths.append(path)
        count['dates']+=check_svg(path,spec,month,wall,first,module)
        if edition=='original':
            c=draw_page(module,i,spec,edition,month,False,first,style)
            assert c.svg(oriented(wall,spec))==path.read_text(),f'Stale output {path}'
            count['source_comparisons']+=1
        count['svg']+=1
    if monthly:
        with ZipFile(root/(prefix+'-svg.zip')) as z:
            assert z.namelist()==[p.name for p in paths]
            assert all(z.read(p.name)==p.read_bytes() for p in paths)
            count['svg_sets']+=1
    if slug=='relay':
        count['dates']+=check_svg(root/(prefix+'-panorama.svg'),spec,None,'panorama',first,module)
        count['svg']+=1
    sizes=(*PAPERS,'panorama') if slug=='relay' else PAPERS
    for size,extra,bleed in [*((s,'',0) for s in sizes),(wall,'-bleed',3)]:
        check_pdf(root/f'{prefix}-{size}{extra}.pdf',spec,len(months),size,edition=='carbon',bleed)
        count['pdf']+=1
        count['pdf_pages']+=len(months)
    if writable(module,slug):
        for size in ([wall,'panorama'] if slug=='relay' else [wall]):
            count['input_fields']+=check_fillable(root/f'{prefix}-{size}-fillable.pdf')
            count['fillable_pdf']+=1
            if edition=='original' and style=='hatch':
                for month in months:
                    for mode in MODES:
                        layer=ET.parse(note_path(slug,first,month,mode,size=='panorama')).getroot()
                        assert layer.tag==NS+'svg' and layer.find(NS+'rect') is None
                        assert any(g.get('aria-label') for g in layer.iter(NS+'g'))
                        count['example_layers']+=1
    return count


def audit(jobs,modules=None):
    total=Counter()
    work=[]
    for group,i,spec in catalog(modules):
        total[spec[2]]+=1
        total['writable']+=int(writable(group,spec[0]))
        total['adjustable']+=int(flexible(group,spec[0]))
        for first,style in variants(group,spec[0]):
            for edition in EDITIONS:work.append((group,i,spec,edition,first,style))
    with ProcessPoolExecutor(jobs) as pool:
        for report in pool.map(check_variant,work):
            total.update(report)
    if not modules and (OUT/'archive/catalog.json').exists():
        from archive import verify_archive
        total.update(verify_archive())
    print(dict(total))
    if not modules:
        (OUT/'preflight.json').write_text(json.dumps(total,indent=2)+'\n')
