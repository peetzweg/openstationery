"""Production entry point for the independent wall calendar collection."""
import argparse
import importlib
import io
import subprocess
from PIL import Image, ImageDraw, ImageFont
from engine import Canvas, ROOT, HERE, OUT, FACES


def render(svg, width=880):
    data = subprocess.run(['rsvg-convert','-w',str(width)], input=svg.encode(),stdout=subprocess.PIPE,check=True)
    return Image.open(io.BytesIO(data.stdout)).convert('RGB')


def proof(name, month=1):
    series = importlib.import_module('series.'+name)
    out = ROOT/'build/proofs'
    out.mkdir(exist_ok=True,parents=True)
    sheet = Image.new('RGB',(4*480,((len(series.DESIGNS)+3)//4)*660),'#e3e1dd')
    font = ImageFont.truetype(str(FACES['mono']),17)
    for i, spec in enumerate(series.DESIGNS):
        c = Canvas(spec,month if spec[2] in ('month','week') else None)
        series.draw(c,i,c.month)
        c.verify()
        im = render(c.svg(),1100)
        im.save(out/(spec[0]+'.png'))
        im.thumbnail((448,590),Image.Resampling.LANCZOS)
        x,y = i%4*480,i//4*660
        sheet.paste(im,(x+(480-im.width)//2,y+(610-im.height)//2))
        ImageDraw.Draw(sheet).text((x+25,y+615),spec[0],font=font,fill='#111')
    sheet.save(out/(name+'.jpg'),quality=94)



def main():
    from concurrent.futures import ProcessPoolExecutor
    from press import catalog, export, PAPERS, EDITIONS, variants
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['proof','export','gallery','all','check','notes','archive'])
    p.add_argument('modules',nargs='*')
    p.add_argument('--month',type=int,default=1)
    p.add_argument('--jobs',type=int,default=5)
    p.add_argument('--only',nargs='+')
    p.add_argument('--editions',nargs='+',choices=EDITIONS,default=EDITIONS)
    p.add_argument('--sizes',nargs='+',choices=PAPERS,default=PAPERS)
    p.add_argument('--week-start',choices=['monday','sunday'])
    p.add_argument('--weekends',choices=['hatch','tint','dot'])
    args=p.parse_args()
    if args.action=='proof':
        for name in args.modules:proof(name,args.month)
        return
    if args.action in ('export','all'):
        jobs=[(*entry,args.editions,args.sizes,first,style) for entry in catalog(args.modules)
              if not args.only or entry[-1][0] in args.only
              for first,style in variants(entry[0],entry[-1][0])
              if (not args.week_start or args.week_start==('sunday' if first else 'monday'))
              and (not args.weekends or args.weekends==style)]
        if not jobs:p.error('No matching designs')
        with ProcessPoolExecutor(args.jobs) as pool:
            list(pool.map(export,jobs))
    if args.action in ('notes','all'):
        from notes import build_notes
        build_notes(args.jobs)
    if args.action in ('archive','all'):
        from archive import archive
        archive(args.jobs)
    if args.action in ('gallery','all','archive'):
        from gallery import gallery
        from publication import pack,publish
        gallery()
        pack(args.jobs)
        publish()
    if args.action in ('check','all'):
        from audit import audit
        audit(args.jobs,args.modules or None)


if __name__=='__main__':main()
