"""Offline gallery, print index and vector sample book."""
import base64
import calendar
import json
from notes import writable
from swatches import INKS, ink_proof

from engine import FACES, HERE, OUT
from press import EDITIONS, FAMILIES, catalog, flexible, inks, papers, pdf, sheet_name

# Select by slug, so adding a family never silently changes the opening spread.
PICKS=['long-weekend','tide-21','field-trip','slipcase','carbon-copy','perforation','register','blueprint-21',
       'counterfoil','quicksilver','day-drum','playbook','reservoir','concertina','afterimage','index-twelve','soundings',
       'day-train','section-21','impeller','torsion-sheets','date-wheel','overcrank',
       'weekend-index','spore','helical-torsion',
       'fluted-refraction','molten-meridian','cantilever-study','advection','fins','relay',
       'optical-section','turntable-draft','daybook','signal-wiretower','epicycle','monolith-axon','parallel','atelier-axon',
       'signal-transit','drift','fault','penrose-foundry','section-a','interval','signal-wavefield',
       'plan-view','folio','marginalia','signal-scanline','twelve-faces','new-wave','atelier']


def origin(name):
    if name in ('instrument','imprint','cobalt'):return 'Astra'
    if name in ('drafting','optics','architecture','landscapes','sculpt'):return 'Neon'
    if name in ('signal','editorial','planners','volume','garden'):return 'Helium'
    return 'Studio'


def entries():
    items=[]
    for group,i,(slug,title,period,orientation,colors,note) in catalog():
        items.append(dict(origin=origin(group),id=slug,title=title,kind=period,group=group,series=FAMILIES[group],
                          landscape=orientation=='L',info=note,write=writable(group,slug),flex=flexible(group,slug),
                          stocks={e:inks(tuple('#'+k.lstrip('#') for k in colors),e)[0] for e in EDITIONS},
                          wall='a2' if period=='month' else 'a1',pick=slug in PICKS))
    return sorted(items,key=lambda v:PICKS.index(v['id']) if v['pick'] else 100)


def book(items,filename):
    doc=pdf.Pdf.new()
    doc.docinfo['/Title']='2027 / Wall calendars — specimen book'
    with doc.open_outline() as outline:
        for index,it in enumerate(items):
            name=it['id']
            prefix=sheet_name(it.get('slug',name),None,'original')
            source=OUT/name/'original'/f"{prefix}-{it['wall']}.pdf"
            with pdf.open(source) as pages:
                doc.pages.append(pages.pages[0])
            outline.root.append(pdf.OutlineItem(f"{index+1:02}   {it['title']}  /  {it['kind']}",index))
    doc.save(OUT/filename,deterministic_id=True)


def write_site(items,series,archive=False):
    data=dict(items=items,inkList=INKS,papers=papers(),series=series,months=list(calendar.month_name)[1:],
              archive=archive,hasArchive=(OUT/'archive/catalog.json').exists())
    html=(HERE/'gallery.html').read_text().replace('/*CATALOG*/',json.dumps(data,ensure_ascii=False))
    for font in ['sans','bold','mono','cooper-i']:
        html=html.replace('@'+font+'@',base64.b64encode(FACES[font].read_bytes()).decode())
    (OUT/('archive.html' if archive else 'index.html')).write_text(html)
    book(items,'archive-specimens.pdf' if archive else '2027-specimens.pdf')


def gallery():
    items=entries()
    write_site(items,FAMILIES)
    previous=OUT/'archive/catalog.json'
    if previous.exists():
        from archive import GROUPS
        write_site(json.loads(previous.read_text()),GROUPS,True)
    licences=[FACES['sans'].with_name('Inter-OFL.txt'),HERE/'fonts/ibmplexmono-OFL.txt',FACES['cooper-i'].with_name('Cooper-OFL.txt')]
    (OUT/'fonts.txt').write_text('\n\n'.join(path.read_text() for path in licences))
    print(f'{len(items)} designs in {OUT}')
    from swatches import swatches
    for paper in ['a4','letter']:
        swatches(paper)
        swatches(paper,writing=True)
        ink_proof(paper)
