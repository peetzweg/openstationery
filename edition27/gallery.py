"""Offline gallery, print index and vector sample book."""
import json
from notes import writable
from manifest import GROUPS
from series.darkroom import FRAMES
from series.paper import SPECS as PAPER_SPECS

from engine import FACES, HERE, OUT
from press import EDITIONS, FAMILIES, catalog, flexible, inks, page, papers, pdf, sheet_name

# Select by slug, so adding a family never silently changes the opening spread.
PICKS=[
    'long-weekend','carriage','day-train','seven-lines','quicksilver','tabstop',
    'blueprint-21','verso','date-wheel','silverprint','fanfold','longhand',
    'section-21','telegrid','reservoir','register','recto','perforation',
    'carbon-copy','orbit-365','side-title','sidenote','running-head','contact-strip',
    'rest-days','impeller','advection','cantilever-study','relay','monolith-axon',
    'overcrank','penrose-foundry','undula-wave','day-slip','linefeed','watermark',
    'drift','woodcut-timberline','bodoni-folio','rationalist-sheet','nocturne-blueprint',
]


def origin(name):
    if name in ('instrument','imprint','cobalt'):return 'Astra'
    if name in ('console','terminal','drafting','optics','architecture','landscapes','sculpt'):return 'Neon'
    if name in ('signal','editorial','planners','volume','garden'):return 'Helium'
    return 'Studio'


def entries():
    items=[]
    for group,i,(slug,title,period,orientation,colors,note) in catalog():
        meta=GROUPS[group]['designs'][slug]
        items.append(dict(origin=origin(group),author=GROUPS[group]['author'],styles=meta['styles'],
                          languages=meta.get('languages',['en']),keywords=meta.get('keywords',[]),related=meta.get('related',[]),
                          frames=FRAMES.get(slug),id=slug,title=title,kind=period,group=group,series=FAMILIES[group],
                          landscape=orientation=='L',info=note,write=writable(group,slug),flex=flexible(group,slug),
                          stocks={e:inks(tuple('#'+k.lstrip('#') for k in colors),e)[0] for e in EDITIONS},
                          wall=('letter' if slug.endswith('-imperial') else 'a4') if period=='sheet' else ('a2' if period in ('month','week') else 'a1'),
                          pick=slug in PICKS))
        if group=='paper':
            items[-1]['sheetSpec']={**PAPER_SPECS[slug],'colors':['#'+k.lstrip('#') for k in colors]}
        if group=='pocket':
            item=items[-1]
            item['wall']='a5'
            # Describe the smallest clear rectangle on the displayed sheet.
            item['writing']={}
            for start in [0,6]:
                sizes=[]
                for m in range(1,13):
                    c=page(group,i,(slug,title,period,orientation,colors,note),'original',m,False,start)
                    areas=list(c.fields.values())
                    sizes.append([min(q[2] for q in areas),min(q[3] for q in areas),*c.memo[2:]])
                item['writing']['sun' if start else 'mon']=sizes
    return sorted(items,key=lambda v:PICKS.index(v['id']) if v['pick'] else 100)


def book(items,filename,title='Archive'):
    doc=pdf.Pdf.new()
    doc.docinfo['/Title']=f'Open Stationery / 2027 / {title}'
    with doc.open_outline() as outline:
        for index,it in enumerate(items):
            name=it['id']
            prefix=sheet_name(it.get('slug',name),None,'original')
            source=OUT/name/'original'/f"{prefix}-{it['wall']}.pdf"
            with pdf.open(source) as pages:
                doc.pages.append(pages.pages[0])
            outline.root.append(pdf.OutlineItem(f"{index+1:02}   {it['title']}  /  {it['kind']}",index))
    doc.save(OUT/filename,deterministic_id=True)


VOLUMES={
    '2027-annual.pdf': ('Annual calendars',lambda it:it['kind']=='year'),
    '2027-monthly.pdf': ('Monthly and weekly calendars',lambda it:it['kind'] in ('month','week')),
    '2027-notebooks.pdf': ('A5 notebook planners',lambda it:it['group']=='pocket'),
}


def volumes(items):
    from compact import compact
    for filename,(title,include) in VOLUMES.items():
        book([it for it in items if include(it)],filename,title)
        compact(OUT/filename)


def gallery():
    items=entries()
    from web import web
    web(OUT)
    volumes(items)
    previous=OUT/'archive/catalog.json'
    if previous.exists():
        book(json.loads(previous.read_text()),'archive-specimens.pdf')
    licences=[FACES['sans'].with_name('Inter-OFL.txt'),HERE/'fonts/ibmplexmono-OFL.txt',FACES['cooper-i'].with_name('Cooper-OFL.txt'),HERE/'fonts/noto-OFL.txt']
    (OUT/'fonts.txt').write_text('\n\n'.join(path.read_text() for path in licences))
    print(f'{len(items)} designs in {OUT}')
    from swatches import swatches, ink_proof
    for paper in ['a4','letter']:
        swatches(paper)
        swatches(paper,writing=True)
        ink_proof(paper)
