"""Generate the server allowlist and client names from the same press catalog."""
import json
from engine import ROOT
from gallery import entries,papers


def generate(site):
    all_items = entries() + json.loads((site/'archive/catalog.json').read_text())
    designs = {v['id']: dict(kind=v['kind'],flex=v['flex'],write=v['write'],forms=v['group']=='forms') for v in all_items}
    catalog = dict(designs=designs,sizes=list(papers()))
    (ROOT/'worker/catalog.json').write_text(json.dumps(catalog,indent=2)+'\n')
    names = {v['id']:[v['title'],v['kind'],v['flex']] for v in all_items}
    (site/'names.js').write_text('window.printNames='+json.dumps(names,ensure_ascii=False)+';\n')


if __name__ == '__main__':
    generate(ROOT/'docs')
