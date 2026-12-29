"""Rebuild browser masters for selected series without generating all print sizes."""
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from engine import ROOT, OUT
from notes import make_digital, writable
from press import catalog, variants, export, EDITIONS
from publication import pack_design

def refresh(job):
    group,i,spec=job
    slug=spec[0]
    for first,mark in variants(group,slug):
        export((*job,EDITIONS,['a1' if spec[2]=='year' else 'a2'],first,mark))
    if writable(group,slug):
        for first in sorted({v[0] for v in variants(group,slug)}):
            make_digital((*job,first,False))
            if slug=='relay':
                make_digital((*job,first,True))
    pack_design(job)
    source=OUT/slug
    for pattern in ('art*.js','notes*.svg','*/cover*.webp'):
        for file in source.glob(pattern):
            if file.parent!=source and file.parent.name not in EDITIONS:
                continue
            target=ROOT/'docs'/slug/file.relative_to(source)
            target.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(file,target)

if __name__=='__main__':
    if not sys.argv[1:]:
        sys.exit('Pass one or more series names')
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(refresh,catalog(sys.argv[1:])))
