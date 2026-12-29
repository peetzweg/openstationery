"""Pack only calendar artwork, templates and proofs into a self-contained static site."""
import base64
import gzip
import json
import re
import shutil
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from engine import HERE,OUT
from press import EDITIONS,catalog,variants,suffix,sheet_name,pdf
from notes import writable
from gallery import VOLUMES
from manifest import GROUPS
from press import page,oriented
from build import render

SITE=OUT.parent/'openstationery'
INK=re.compile(r'#[\da-fA-F]{6}(?=")')
PROOFS=('inks-a4.pdf','inks-letter.pdf',*VOLUMES,'archive-specimens.pdf','in-use.pdf','proof-a4.pdf','proof-letter.pdf',
        'writing-letter.pdf','writing-a4.pdf','fonts.txt','index.html','archive.html','press.js','credits.txt')


def artwork(sources,fields):
    # All editions share the same outlines. A table of colour triples preserves
    # distinctions even when the source assigns the same colour to two inks.
    source=sources[0]
    masks=[INK.sub('#',s) for s in sources]
    if masks[0]!=masks[1] or masks[0]!=masks[2]:
        return {'editions':sources,'fields':fields}
    choices={}
    triples=iter(zip(*(INK.findall(s) for s in sources),strict=True))
    def token(match):
        key=next(triples)
        return '@'+str(choices.setdefault(key,len(choices)))
    template=INK.sub(token,source)
    return dict(svg=template,inks=list(choices),fields=fields)


def field_maps(path):
    with pdf.open(path) as doc:
        for page in doc.pages:
            a,b=map(float,list(page.MediaBox)[2:])
            yield [[str(f.T),*[round(float(v)/(a if j%2==0 else b),8) for j,v in enumerate(f.Rect)],int(f.Ff)]
                   for f in page.Annots]


def pack_design(job,translations_only=False):
    group,_,spec=job
    slug=spec[0]
    monthly=spec[2] in ('month','week')
    result=Counter()
    for first,mark in variants(group,slug):
        extra=suffix(first,mark)
        original=OUT/slug/('original'+extra)
        prefix=sheet_name(slug,None,'original'+extra)
        for roll in ([False,True] if slug=='relay' else [False]):
            size='panorama' if roll else 'a2' if monthly else 'a1'
            fillable=original/f'{prefix}-{size}-fillable.pdf'
            maps=list(field_maps(fillable)) if not translations_only and writable(group,slug) else []
            for n in (range(1,54) if spec[2]=="week" else range(1,13) if monthly else [0]):
                key=('-panorama' if roll else f'-{n:02}' if n else '')
                langs=GROUPS[group]['designs'][slug].get('languages',['en'])
                if translations_only:
                    # Reuse the published, language-independent form rectangles.
                    base=(OUT/(slug+'/art'+extra+key+'.js')).read_text().split('"')[3]
                    fields=json.loads(gzip.decompress(base64.b64decode(base)))['fields']
                    langs=langs[1:]
                else:
                    fields=maps[max(n-1,0)] if maps else []
                for lang in langs:
                    tag='' if lang=='en' else '-'+lang
                    if tag:
                        sources=[page(group,job[1],spec,ed,n or None,roll,first,mark,lang).svg(oriented(size,spec))
                                 for ed in EDITIONS]
                        if not first and mark=='hatch' and n<=1 and not roll:
                            for ed,source in zip(EDITIONS,sources):
                                render(source,600).save(OUT/slug/ed/('cover'+tag+'.webp'),quality=85)
                    else:
                        sources=[(OUT/slug/(ed+extra)/(sheet_name(slug,None,ed+extra)+key+'.svg')).read_text() for ed in EDITIONS]
                    plate=artwork(sources,fields)
                    result['plates']+=1
                    result['exception']+=int('editions' in plate)
                    data=json.dumps(plate,separators=(',',':'),ensure_ascii=False).encode()
                    payload=base64.b64encode(gzip.compress(data,compresslevel=6,mtime=0)).decode()
                    name=slug+'/art'+tag+extra+key
                    # A script wrapper also works when the user opens a local file.
                    (OUT/(name+'.js')).write_text(f'Stationery.register("{name}","{payload}");\n')
    return result


def browser():
    base=HERE/'browser'
    subprocess.run(['npm','run','build'],cwd=base,check=True)
    (OUT/'credits.txt').write_text('\n'.join(name+'\n'+(base/'node_modules'/name/'LICENSE').read_text()
                                           for name in ('fflate','svgpath')))


def pack(jobs):
    browser()
    result=Counter()
    with ProcessPoolExecutor(jobs) as pool:
        for stats in pool.map(pack_design,catalog()):result.update(stats)
    print(dict(result),flush=True)


def publish():
    """Only copy explicitly named outputs. Keep the parent project private."""
    site=SITE
    site.mkdir(exist_ok=True,parents=True)
    def copy(path):
        dest=site/path.relative_to(OUT)
        dest.parent.mkdir(exist_ok=True,parents=True)
        assert not path.is_symlink() and path.is_file(),path
        shutil.copyfile(path,dest)
    for name in PROOFS:copy(OUT/name)
    for _,_,spec in catalog():
        folder=OUT/spec[0]
        for edition in EDITIONS:
            for path in (folder/edition).glob('cover*.webp'):copy(path)
        for pattern in ['art*.js','notes*.svg']:
            for path in folder.glob(pattern):copy(path)
    copy(OUT/'archive/catalog.json')
    for it in json.loads((OUT/'archive/catalog.json').read_text()):
        folder=OUT/it['id']/'original'
        copy(folder/'cover.webp')
        for path in folder.glob(it['slug']+'-2027-original*'):
            if path.suffix in ('.pdf','.zip','.svg'):copy(path)
    from web import web
    web(site)
    (site/'.nojekyll').touch()
    files=list(f for f in site.rglob('*') if f.is_file())
    total=sum(f.stat().st_size for f in files)
    assert total<1_000_000_000 and max(f.stat().st_size for f in files)<=25 * 1024**2
    print(site,len(files),round(total/1e6,1),'MB')


if __name__=='__main__':
    pack(5)
    publish()
