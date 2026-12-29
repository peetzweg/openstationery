"""Generate the server allowlist and client names from the same press catalog."""
import json
from engine import ROOT
from gallery import entries,papers


def generate(site):
    all_items = entries() + json.loads((site/'archive/catalog.json').read_text())
    designs = {v['id']: dict(kind=v['kind'],flex=v['flex'],write=v['write'],forms=v['group']=='forms') for v in all_items}
    for v in all_items:
        if v.get('frames'):
            designs[v['id']]['photo']=True
    retired=json.loads((ROOT/'edition27/retired.json').read_text())
    assert all(k not in designs and v in designs for k,v in retired.items())
    catalog = dict(designs=designs,sizes=list(papers()))
    (ROOT/'worker/catalog.json').write_text(json.dumps(catalog,indent=2)+'\n')
    lineage=json.loads((ROOT/'edition27/reissues.json').read_text())
    assert set(lineage)=={k for k in designs if k.startswith('archive/')}
    for old,new in lineage.items():
        assert new in designs and designs[new]['kind']==designs[old]['kind'], (old,new)
    lineage.update(retired)
    names = {v['id']:[v['title'],v['kind'],v['flex']] for v in all_items}
    (site/'names.js').write_text('window.reissues='+json.dumps(lineage)+';\nwindow.printNames='+json.dumps(names,ensure_ascii=False)+';\n')
    return retired


if __name__ == '__main__':
    generate(ROOT/'docs')
