"""Reissue existing calendar layouts and their historical studies in the same viewer."""
import datetime as dt
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from engine import OUT, ROOT
from press import PAPERS, impose, pdf, sheet_name

GROUPS={'classic':'Original layouts','explore':'Grid studies','lines':'Linear studies','type':'Editorial studies'}


def sources():
    classics=[
        ('cal01-month-grid-v1','Month grid','month'),
        ('cal02-week-planner-v1','Week planner','week'),
        ('cal03-year-overview-v1','Year at a glance','year'),
        ('cal04-year-grid-v1','Big year','year'),
        ('cal05-year-columns-v1','Month columns','year'),
        ('cal06-year-linear-v1','Linear year','year'),
        ('cal06-year-linear-v2','Linear masthead','year'),
        ('cal06-year-linear-v3','Aligned fortnights','year'),
        ('cal07-year-poster-portrait-v1','Six by two','year'),
        ('cal08-month-strip-v1','Month strip','month'),
        ('cal08-month-strip-v2','Month strip II','month')]
    for stem,title,period in classics:
        yield 'classic',stem,title,period,{}
    for cols in (3,4):
        yield 'classic','cal09-year-strips-12up-v1',f'Twelve-up {cols} × {12//cols}','year',dict(columns=cols)
    for i,title in enumerate(['Two Tides','The Scroll','The Ring','Swiss Index','Year Log',
                              'Red-Letter Days','Riso Orange','Colour Wheel Year','Navy & Vermilion',
                              'Wochenspalten','Week Ledger','Year Ledger']):
        yield 'explore',f'prototype-grid-x{"ABCD"[i//3]}{i%3+1}',title,'year',{}
    for layout in ['run','bands','months']:
        yield 'explore','prototype-grid-tiles','Tiles / '+layout.title(),'year',dict(layout=layout)
    yield 'explore','prototype-year-quarter-tiles','Quarter tiles','year',{}
    yield 'explore','prototype-year-quarter-tiles-editorial','Quarter tiles II','year',{}
    for i in range(1,9):
        yield 'lines','prototype-year-grid-variants',f'Linear study {i:02}','year',dict(variant=i)
    for i in range(1,81):
        yield 'type','prototype-year-editorial-variants',f'Editorial study {i:02}','year',dict(variant=i)


def compile_one(job):
    from build import render
    group,stem,title,kind,config=job
    ident='archive/'+stem.lower()+''.join('-'+str(v) for v in config.values())
    slug=ident.split('/')[-1]
    root=OUT/ident/'original'
    root.mkdir(exist_ok=True,parents=True)
    file=root/sheet_name(slug,None,'original')
    source=ROOT/'layouts'/f'{stem}.typ'
    params=[{'month':i+1} for i in range(12)] if kind=='month' else [
        {'date':dt.date(2026,12,28)+dt.timedelta(weeks=i)} for i in range(53)] if kind=='week' else [{}]
    combined=pdf.Pdf.new()
    svg_pages=[]
    with TemporaryDirectory() as work:
        for i,extra in enumerate(params,1):
            flags=['typst','compile','--root','.', '--font-path','edition27/fonts','--input','year=2027']
            for name,val in dict(config,**extra).items():flags+=['--input',f'{name}={val}']
            svg=root/(sheet_name(slug,i if len(params)>1 else None,'original')+'.svg')
            svg_pages.append(svg)
            page=Path(work)/'sheet.pdf'
            for output in (page,svg):
                proc=subprocess.run([*flags,str(source),str(output)],cwd=ROOT,capture_output=True,text=True)
                if proc.returncode:raise ValueError((slug,proc.stderr))
                if proc.stderr and i==1 and output==page:print(slug,proc.stderr[:125],flush=True)
            with pdf.open(page) as original:
                assert len(original.pages)==1,slug
                combined.pages.append(original.pages[0])
            assert ET.parse(svg).getroot().tag.endswith('svg')
        w,h=map(float,list(combined.pages[0].MediaBox)[2:])
        landscape=w>h
        # The archive keeps a native cut for the two twelve-up sheets.
        combined.docinfo['/Title']=title+' / 2027'
        combined.save(f'{file}-native.pdf')
        if len(params)>1:
            with ZipFile(f'{file}-svg.zip','w',ZIP_DEFLATED) as z:
                for s in svg_pages:z.write(s,s.name)
        render(svg_pages[0].read_text(),960 if landscape else 710).save(root/'cover.webp',quality=92)
        stack=[]
        for item in combined.pages:
            sheet=pdf.Pdf.new()
            sheet.pages.append(item)
            stack.append((sheet,'#ffffff'))
        for size in PAPERS:
            spec=(slug,title,kind,'L' if landscape else 'P')
            impose(stack,spec,'original',size,f'{file}-{size}.pdf',0)
            with pdf.open(f'{file}-{size}.pdf') as check:assert len(check.pages)==len(params)
    dimensions=[round(t*25.4/72,1) for t in (w,h)]
    return dict(id=ident,slug=slug,origin='Typst',title=title,kind=kind,series=GROUPS[group],group=group,
                landscape=landscape,native=dimensions,wall='native',flex=False,write=False,
                info='From the existing Typst collection. '+('Covers every week touching 2027.' if kind=='week'
                else 'The native edition keeps the original margins and type scale.'))


def archive(jobs):
    # The standalone site has an immutable snapshot of the earlier Typst studies.
    if not (ROOT/'layouts/cal01-month-grid-v1.typ').exists():
        from shutil import copytree
        copytree(ROOT/'docs/archive',OUT/'archive',dirs_exist_ok=True)
        return
    work=list(sources())
    with ThreadPoolExecutor(jobs) as pool:
        items=list(pool.map(compile_one,work))
    (OUT/'archive/catalog.json').write_text(json.dumps(items,ensure_ascii=False))
    print(len(items),'existing layouts and studies')


def verify_archive():
    from press import papers
    items=json.loads((OUT/'archive/catalog.json').read_text())
    assert len(items)==len(set(it['id'] for it in items))==len(list(sources()))
    tally=dict(archive_items=len(items),archive_svg=0,archive_pdf=0)
    for it in items:
        root=OUT/it['id']/'original'
        file=root/sheet_name(it['slug'],None,'original')
        assert (root/'cover.webp').stat().st_size>1000
        count={'week':53,'month':12,'year':1}[it['kind']]
        paths=[root/(sheet_name(it['slug'],i if count>1 else None,'original')+'.svg') for i in range(1,count+1)]
        for path in paths:
            node=ET.parse(path).getroot()
            assert node.tag.endswith('svg')
            assert all(abs(float(a)*25.4/72-b)<.1 for a,b in zip(node.attrib['viewBox'].split()[2:],it['native']))
            tally['archive_svg']+=1
        if count>1:
            with ZipFile(f'{file}-svg.zip') as bundle:
                assert bundle.namelist()==[p.name for p in paths]
                assert all(bundle.read(p.name)==p.read_bytes() for p in paths)
        for size in ('native',*PAPERS):
            expected=it['native'] if size=='native' else sorted(papers()[size],reverse=it['landscape'])
            with pdf.open(f'{file}-{size}.pdf') as doc:
                assert len(doc.pages)==count
                for sheet in doc.pages:
                    assert all(abs(float(a)*25.4/72-b)<.1 for a,b in zip(list(sheet.MediaBox)[2:],expected))
                assert not doc.get_warnings()
            tally['archive_pdf']+=1
    return tally
