"""Small review job for PRs. Verify every month, palette and supported start."""
import argparse
from datetime import date
from collections import Counter
import re
from xml.etree import ElementTree as ET
from press import catalog, variants, page, EDITIONS
from manifest import GROUPS, require

def check(modules):
    total=Counter()
    for group,i,spec in catalog(modules):
        slug=spec[0]
        for first,style in variants(group,slug):
            for m in (range(1,13) if spec[2]=='month' else [None]):
                for ink in EDITIONS:
                    c=page(group,i,spec,ink,m,False,first,style)
                    expected={date.fromordinal(date(2027,1,1).toordinal()+j) for j in range(365)}
                    if m:expected={d for d in expected if d.month==m}
                    require(set(c.dates)==expected,slug+' missing or extra days')
                    for x,y in c.dates.values():
                        require(28<=x<=c.w-28 and 28<=y<=c.h-28,slug+' date outside safe margin')
                    root=ET.fromstring(c.svg())
                    labels=Counter(int(k[1]) for g in root.iter() if
                                   (k:=re.fullmatch(r'(0?[1-9]|[12]\d|3[01])(?: [A-Z]{3})?',g.get('aria-label',''))))
                    require(not Counter(d.day for d in expected)-labels,slug+' missing printed day label')
                    for node in root.iter():
                        require(node.tag.split('}')[-1] in {'svg','title','metadata','defs','clipPath','g','rect','circle','use','path'},slug+' unsupported element')
                        for key,value in node.attrib.items():
                            require(not key.lower().startswith('on') and (not key.endswith('href') or value.startswith('#')),slug+' external or active content')
                    total['pages']+=1
        total['designs']+=1
    print(dict(total))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('series',nargs='*')
    args=parser.parse_args()
    check(args.series or list(GROUPS))
