"""Public, data-only discovery contract. No gallery code is needed to read it."""
import json
from pathlib import Path
import shutil
import jsonschema
import subprocess
from locales import LANGUAGES


VERSION='1.2'
LICENSE='CC-BY-4.0'
LICENSE_URL='https://creativecommons.org/licenses/by/4.0/'


def rights(item,host):
    author=item.get('author',{}).get('name','Open Stationery')
    slug=item['id']
    source=host+('archive.html#design='+slug if slug.startswith('archive/') else f'calendars/{slug}/')
    credit=f"{item['title']} by {author} ({source}). CC BY 4.0 ({LICENSE_URL})."
    return dict(license=LICENSE,licenseUrl=LICENSE_URL,attribution=credit)


def describe(item,papers):
    slug=item['id']
    sheet=item['kind']=='sheet'
    common={k:item[k] for k in ('id','title','series','author','styles','languages','keywords','related',
                                     'license','licenseUrl','attribution')}
    return dict(**common,description=item['info'],type='paper' if sheet else 'calendar',year=2027,period=item['kind'],
                sheets=53 if item["kind"]=="week" else 12 if item['kind']=='month' else 1,
                orientation='landscape' if item['landscape'] else 'portrait',
                href=f'calendars/{slug}/',cover=f'{slug}/original/cover.webp',
                capabilities=dict(
                    paper=[p for p in papers if p!='panorama' or slug=='relay'],
                    defaultPaper=item['wall'],
                    weekStarts=[] if sheet else (['mon','sun'] if item['flex'] else ['mon']),
                    weekendStyles=['hatch','tint','dot'] if item['group']=='forms' else [],
                    formats=['pdf','pdf-bleed','svg']+(['pdf-fillable'] if item['write'] else []),
                    customInk=True,photoSlots=len(item['frames'] or [])))


def publish_catalog(site,items,papers):
    schema=Path(__file__).with_name('template.schema.json')
    shutil.copyfile(schema,site/schema.name)
    # Use the gallery scorer itself so external clients get the same neighbours.
    program = """
        require('./browser/related.js')
        const items=JSON.parse(require('node:fs').readFileSync(0,'utf8'))
        console.log(JSON.stringify(items.map(item=>({
          keywords:designKeywords(item), recommendations:relatedDesigns(items,item).map(v=>v.id)
        }))))
    """
    links=json.loads(subprocess.check_output(['node','-e',program],input=json.dumps(items).encode(),cwd=schema.parent))
    data={'$schema':schema.name,'version':VERSION,'languages':LANGUAGES,'paperMM':{k:list(v) for k,v in papers.items()},
          'templates':[describe(item,papers) for item in items]}
    for template,signals in zip(data['templates'],links,strict=True):
        template['recommendations']=signals['recommendations']
        template['keywords']=list(dict.fromkeys(template['keywords']+signals['keywords']))
    jsonschema.validate(data,json.loads(schema.read_text()))
    (site/'templates.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
