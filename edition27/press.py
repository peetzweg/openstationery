"""Render one vector master via librsvg, then impose without resampling."""
import colorsys
import json
import re
import subprocess
from collections import Counter
from functools import lru_cache
from importlib import import_module
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import pikepdf as pdf
from manifest import GROUPS, require
from engine import Canvas, ROOT, OUT, HERE, rgb, hexcolor, num

EDITIONS = ('original','carbon','iris')
PAPERS = ('a5','a4','a3','a2','a1','a0','letter','legal','tabloid','arch-c','arch-d')
FAMILIES = {k:v['series'] for k,v in GROUPS.items()}
FORMATS = {
    'a0': (841.0, 1189.0),
    'a1': (594.0, 841.0),
    'a2': (420.0, 594.0),
    'a3': (297.0, 420.0),
    'a4': (210.0, 297.0),
    'a5': (148.0, 210.0),
    'letter': (215.9, 279.4),
    'legal': (215.9, 355.6),
    'tabloid': (279.4, 431.8),
    'arch-c': (457.2, 609.6),
    'arch-d': (609.6, 914.4),
    'panorama': (600.0, 1600.0),
}


@lru_cache(None)
def papers():
    return dict(FORMATS)


def catalog(modules=None):
    seen = set()
    for module in modules or FAMILIES:
        designs=import_module('series.'+module).DESIGNS
        require(set(GROUPS[module]['designs'])=={s[0] for s in designs},module+' metadata and renderer slugs disagree')
        for i,spec in enumerate(designs):
            require(spec[2] in ('year','month','week','sheet') and spec[3] in ('P','L') and spec[1].strip()
                    and spec[5].strip(),'Incomplete template '+spec[0])
            assert spec[0] not in seen and re.fullmatch('[a-z0-9-]+',spec[0])
            seen.add(spec[0])
            yield module,i,spec


def inks(colors,edition):
    if edition=='original': return colors
    result=[]
    for col in colors:
        r,g,b = (v/255 for v in rgb(col))
        h,l,s = colorsys.rgb_to_hls(r,g,b)
        lum = .299*r+.587*g+.114*b
        if edition=='carbon':
            gray = min(1,max(0,(lum-.058)*1.13))
            result.append(hexcolor([gray*255]*3))
        else:
            # Aubergine ink / cool white on neutrals, a second hue wheel for the accents.
            if s<.20 or l<.16 or l>.88:
                result.append(Canvas.mix('#29134b','#fcf8ff',lum))
            else:
                h=(h+.77)%1
                r,g,b=colorsys.hls_to_rgb(h,l,min(.98,s*1.12))
                adj=(lum-(.299*r+.587*g+.114*b))*.75
                result.append(hexcolor(255*(v+adj) for v in (r,g,b)))
    return result


def page(module,i,spec,edition,month,panorama=False,first=0,weekends="hatch",lang="en"):
    dims=(8000/3,1000) if panorama else ((215.9,279.4) if spec[0].endswith('-imperial') else (210,297)) if spec[2]=='sheet' else None
    c=Canvas(spec,month,dims)
    require(lang in GROUPS[module]['designs'][spec[0]].get('languages',['en']), 'Unsupported print language')
    c.first,c.weekends,c.lang=first,weekends,lang
    c.colors=inks(c.colors,edition)
    import_module('series.'+module).draw(c,i,month)
    c.verify()
    return c


def master(c,edition):
    raw=subprocess.run(['rsvg-convert','-f','pdf'],input=c.svg().encode(),capture_output=True,check=True)
    if raw.stderr: raise RuntimeError(raw.stderr.decode())
    doc=pdf.open(BytesIO(raw.stdout))
    p=doc.pages[0]
    if edition=='carbon':
        # Keep the one-ink option in DeviceGray through imposition.
        p.contents_coalesce()
        cmd=p.Contents.read_bytes()
        def gray(m):
            r,g,b=map(float,m.groups()[:3])
            assert abs(r-g)+abs(g-b)<.0001, c.slug
            return m[1]+b' '+m[4][:1]
        cmd=re.sub(rb'([.0-9]+) ([.0-9]+) ([.0-9]+) (rg|RG)\b',gray,cmd)
        p.Contents=doc.make_stream(cmd)
    assert '/Font' not in p.Resources and '/XObject' not in p.Resources, c.slug
    return doc


def oriented(size,spec):
    dim=papers()[size]
    return dim if spec[3]=='P' else dim[::-1]


def impose(masters,spec,edition,size,output,bleed):
    doc=pdf.Pdf.new()
    w,h=(x*72/25.4 for x in oriented(size,spec))
    pad=bleed*72/25.4
    W,H=w+2*pad,h+2*pad
    doc.docinfo['/Title']=f'{spec[1]}  /  2027  /  {edition}  /  {size.upper()}'
    for source,paper in masters:
        sheet=doc.add_blank_page(page_size=(W,H))
        sheet.TrimBox=pdf.Array([pad,pad,pad+w,pad+h])
        sheet.BleedBox=pdf.Array([0,0,W,H])
        form=doc.copy_foreign(source.pages[0].as_form_xobject())
        a,b=map(float,list(form.BBox)[2:])
        scale=min(w/a,h/b)*(1+2*pad/min(w,h))
        dx=(W-a*scale)/2
        dy=(H-b*scale)/2
        bg=' '.join(num(v/255) for v in rgb(paper))+' rg'
        if edition=='carbon':bg=bg.split()[0]+' g'
        sheet.Resources=pdf.Dictionary(XObject=pdf.Dictionary(Print=form))
        sheet.Contents=doc.make_stream((f'q {bg} 0 0 {num(W)} {num(H)} re f '
            f'{scale:.10f} 0 0 {scale:.10f} {num(dx)} {num(dy)} cm /Print Do Q').encode())
    doc.save(output,deterministic_id=True)


def sheet_name(slug,month,edition):
    return f'{slug}-2027-{edition}'+(f'-{month:02}' if month else '')


def flexible(module,slug):
    return GROUPS[module]['designs'][slug]['sunday']


def variants(module,slug):
    starts=(0,6) if flexible(module,slug) else (0,)
    for first in starts:
        for style in (('hatch','tint','dot') if module=='forms' else ('hatch',)):
            yield first,style


def suffix(first,style):
    return ('-sun' if first else '')+('' if style=='hatch' else '-'+style)


def export(job):
    module,i,spec,editions,sizes,first,style=job
    slug,title,period,orientation,_,_=spec
    from build import render
    folder=OUT/slug
    folder.mkdir(exist_ok=True,parents=True)
    months=range(1,54) if period=='week' else range(1,13) if period=='month' else [None]
    wall='a2' if period in ('month','week') else 'a1'
    for edition in editions:
        label=edition+suffix(first,style)
        target=folder/label
        target.mkdir(exist_ok=True)
        prefix=sheet_name(slug,None,label)
        stack=[]
        paths=[]
        for month in months:
            c=page(module,i,spec,edition,month,False,first,style)
            base=sheet_name(slug,month,label)
            path=target/(base+'.svg')
            path.write_text(c.svg(oriented(wall,spec)))
            paths.append(path)
            stack.append((master(c,edition),c.colors[0]))
            if month in (None,1):
                render(c.svg(),710 if orientation=='P' else 960).save(target/'cover.webp',quality=92)
        if period in ('month','week'):
            with ZipFile(target/(prefix+'-svg.zip'),'w',ZIP_DEFLATED) as z:
                for path in paths:z.write(path,path.name)
        for size in sizes:
            impose(stack,spec,edition,size,target/f'{prefix}-{size}.pdf',0)
        impose(stack,spec,edition,wall,target/f'{prefix}-{wall}-bleed.pdf',3)
        if slug=='relay':
            c=page(module,i,spec,edition,None,True,first,style)
            (target/f'{prefix}-panorama.svg').write_text(c.svg(oriented('panorama',spec)))
            impose([(master(c,edition),c.colors[0])],spec,edition,'panorama',target/f'{prefix}-panorama.pdf',0)
    print(f'  {title} {first} {style}',flush=True)
