"""Publish the static gallery and a shareable, crawlable page for every design."""
import base64
import calendar
import pages
import io
from functools import lru_cache
from fontTools.ttLib import TTFont
import json
import shutil
from html import escape
from pathlib import Path

from engine import FACES, HERE, ROOT
from press import FAMILIES, papers
from swatches import INKS
from activity_catalog import generate
from gallery import entries
from locales import LANGUAGES
from protocol import VERSION, publish_catalog, rights

HOST = 'https://openstationery.com/'
BRAND = 'Open Stationery'
MOVIE = HOST + 'stationery-2027.mp4'
POSTER = HOST + 'stationery-2027.png'
ALT = 'Open Stationery 2027 wall calendars with the Carriage and Overcrank prints on blue'
TEMPLATE = (HERE/'gallery.html').read_text()
CATALOG = '<script>\nconst {items,inkList,papers,series,months,archive,hasArchive,languageNames}=/*CATALOG*/;\n</script>'


def metadata(items, archive, selected, guide=None):
    slug = selected['id'] if selected else ''
    url = HOST + (f'calendars/{slug}/' if slug else 'archive' if archive else '')
    if guide:
        title,desc,kind=pages.PAGES[guide]
        if guide!='about':title+=' | '+BRAND
        url=HOST+guide+'/'
        image,mime,alt=HOST+f'cards/page-{guide}.jpg','image/jpeg',title
        entity={'@type':kind,'image':image,'isPartOf':{'@type':'WebSite','url':HOST,'name':BRAND}}
        if guide=='calendars':
            entity['mainEntity']={'@type':'ItemList','numberOfItems':len(items),'itemListElement':[
                {'@type':'ListItem','position':i,'name':v['title'],'url':HOST+'calendars/'+v['id']+'/'} for i,v in enumerate(items,1)]}
        if guide=='protocol':
            entity['version']=VERSION
            entity['hasPart']=[{'@type':'DigitalDocument','url':HOST+file,'encodingFormat':'application/json'}
                               for file in ('templates.json','template.schema.json')]
    elif selected:
        sheet = selected['kind'] == 'sheet'
        annual = selected['kind'] == 'year'
        kind = 'Stationery Sheet' if sheet else ('Year Planner' if annual else 'Weekly Planner' if selected['kind']=='week' else 'Monthly Calendar')
        title = f"{selected['title']} · Printable Stationery | {BRAND}" if sheet else f"{selected['title']} · 2027 {kind} | {BRAND}"
        if selected['group']=='pocket':
            title = f"{selected['title']} · A5 Monthly Planner with Notes for 2027 | {BRAND}"
        desc = selected['info'] + ' Choose ink and paper. Download vector PDF or SVG.'
        if len(desc) > 200:
            desc = selected['info']
        image, mime = HOST+f'cards/{slug}.jpg', 'image/jpeg'
        alt = f"{selected['title']}, printable stationery by {BRAND}" if sheet else f"{selected['title']}, a 2027 {kind.lower()} by {BRAND}"
        entity = {'@type':'CreativeWork','identifier':slug,'isAccessibleForFree':True,'image':image,'genre':selected['series'],
                  'license':selected['licenseUrl'],'creditText':selected['attribution'],
                  'creator':({'@type':'Organization','name':BRAND,'url':HOST} if selected['author']['name']==BRAND
                             else {'@type':'Person',**selected['author']}),
                  'keywords':selected['styles']+selected['keywords'],
                  'isPartOf':{'@type':'CollectionPage','url':HOST}}
    else:
        image, mime, alt = POSTER, 'image/png', ALT
        title = ('2027 Calendar Archive · Weekly, Monthly & Annual' if archive else 'Open-Source Printable 2027 Wall Calendars & Planners')+' | '+BRAND
        desc = (f'Explore {len(items)} Typst calendars, weekly planners and typographic studies for 2027. Download PDF or SVG files at their original size or choose standard paper.'
                if archive else f'Browse {len(items)} open-source printable 2027 calendars, planners and writing paper. Customise inks, languages and A5–A0 or US paper, then download vector PDF or SVG.')
        entity = {'@type':'CollectionPage','isPartOf':{'@type':'WebSite','url':HOST,'name':BRAND}}
        if not archive:
            entity['mainEntity']={'@type':'ItemList','numberOfItems':len(items),'itemListElement':[
                {'@type':'ListItem','position':i,'name':v['title'],'url':HOST+'calendars/'+v['id']+'/'} for i,v in enumerate(items,1)]}
            entity['video']={'@type':'VideoObject','name':BRAND+' · 2027 wall calendars',
                'description':'Twelve printed calendar designs pass through two moving columns alongside a rotating wire coil.',
                'thumbnailUrl':[POSTER],'uploadDate':'2026-12-29T02:15:00+01:00','duration':'PT12S','contentUrl':MOVIE}
    entity.update({'@context':'https://schema.org','url':url,'name':title,'description':desc,'inLanguage':selected['languages'] if selected else 'en'})
    props = {'og:site_name':BRAND,'og:type':'website','og:locale':'en_US','og:title':title,'og:description':desc,
             'og:url':url,'og:image':image,'og:image:secure_url':image,'og:image:type':mime,'og:image:width':1200,
             'og:image:height':630,'og:image:alt':alt}
    if not selected and not archive and not guide:
        props.update({'og:video':MOVIE,'og:video:secure_url':MOVIE,'og:video:type':'video/mp4',
                      'og:video:width':1440,'og:video:height':756})
    names = {'description':desc,'author':BRAND,'theme-color':'#073fce',
             'robots':'index,follow,max-image-preview:large,max-video-preview:-1',
             'twitter:card':'summary_large_image','twitter:domain':'openstationery.com','twitter:url':url,
             'twitter:title':title,'twitter:description':desc,
             'twitter:image':image,'twitter:image:alt':alt}
    tags = ['<title>'+escape(title)+'</title>',f'<link rel="canonical" href="{url}">']
    for attr, rows in [('name',names), ('property',props)]:
        tags.extend(f'<meta {attr}="{key}" content="{escape(str(value))}">' for key,value in rows.items())
    tags.append('<script type="application/ld+json">'+json.dumps(entity,ensure_ascii=False).replace('<','\\u003c')+'</script>')
    if selected:
        tags.append(f'<link rel="license" href="{selected["licenseUrl"]}">')
        tags.append(f'<link rel="preload" as="image" href="{slug}/original/cover.webp">')
    if selected or guide:return '\n'.join(tags)
    text = f'<h2>{escape(title)}</h2><p>{escape(desc)}</p>'
    if not archive:
        text += '<ul>'+''.join(f'<li><a href="calendars/{v["id"]}/">{escape(v["title"])}</a></li>' for v in items)+'</ul>'
    links = ('<a href="archive-specimens.pdf">Archive</a>' if archive else
             '<a href="2027-annual.pdf">Annual</a> · <a href="2027-monthly.pdf">Monthly and weekly</a> · <a href="2027-notebooks.pdf">A5 notebooks</a>')
    text += '<p>Enable JavaScript to customise a calendar or browse the specimen PDFs below.</p>'+links
    return '\n'.join(tags),text


SPELLING = '''<section id="spelling">
<h2>Stationery or stationary?</h2>
<p>Stationery is paper for writing, from letterheads to notebook inserts. Stationary means staying still.
If you searched for “stationary templates”, try our <a href="calendars/sidenote/">A5 planner with a dot grid</a>
or <a href="calendars/blueprint-21/">printable year planner</a>.</p></section>'''


def write_pages(site,items,series,archive=False):
    data = dict(languageNames=LANGUAGES,items=items,inkList=INKS,papers=papers(),series=series,months=list(calendar.month_name)[1:],
                archive=archive,hasArchive=(site/'archive/catalog.json').exists())
    source = CATALOG.replace('/*CATALOG*/',json.dumps(data,ensure_ascii=False).replace('<','\\u003c'))
    assert CATALOG in TEMPLATE
    metas,noscript=metadata(items,archive,None)
    html = (TEMPLATE.replace('@@ROOT@@','./').replace('@@DESIGN@@','')
            .replace('@@SPELLING@@',SPELLING if not archive else '')
            .replace('@@META@@',metas).replace('@@STATIC@@',noscript)
            .replace(CATALOG,source))
    (site/('archive.html' if archive else 'index.html')).write_text(html)
    if not archive:
        pages.publish(site,items,metadata)


@lru_cache(maxsize=1)
def stylesheet():
    # Keep one cacheable sheet with embedded faces so file:// works too.
    style = (HERE/'browser/studio.css').read_text()
    for font in ['sans','bold','mono','cooper-i']:
        face = TTFont(FACES[font],recalcTimestamp=False)
        face.flavor = 'woff2'
        out = io.BytesIO()
        face.save(out)
        style = style.replace('@'+font+'@',base64.b64encode(out.getvalue()).decode())
    return style


def web(site):
    site = Path(site)
    items = entries()
    for item in items:
        item.update(rights(item,HOST))
    licenses=site/'licenses'
    licenses.mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'LICENSE',licenses/'MIT.txt')
    shutil.copyfile(ROOT/'LICENSES/CC-BY-4.0.txt',licenses/'CC-BY-4.0.txt')
    publish_catalog(site,items,papers())
    write_pages(site,items,FAMILIES)
    retired=generate(site)
    for old,new in retired.items():
        dest=site/'calendars'/old
        dest.mkdir(exist_ok=True,parents=True)
        (dest/'index.html').write_text(f"""<!doctype html><meta charset="utf-8">
<meta name="robots" content="noindex,follow"><title>Open Stationery</title>
<link rel="canonical" href="{HOST}calendars/{new}/">
<a href="../{new}/index.html">Open the current design</a>
<script>
const params=new URLSearchParams(location.hash.slice(1))
params.set('design','{new}')
location.replace(location.hash?'../../index.html#'+params:'../{new}/index.html')
</script>""")
    # Keep old bookmarks and saved configurations usable without indexing duplicate studies.
    (site/'archive.html').write_text("""<!doctype html><meta charset="utf-8">
<meta name="robots" content="noindex,follow"><title>Open Stationery</title>
<a href="index.html">Browse calendars</a><script src="names.js"></script>
<script>
const params=new URLSearchParams(location.hash.slice(1))
const id=window.reissues[params.get('design')]
if(typeof id==='string')params.set('design',id)
location.replace('index.html'+(typeof id==='string'?'#'+params:''))
</script>""")
    for name in ['favicon.svg','favicon.ico','apple-touch-icon.png','live.js','mockup.js','desk-letter.webp','desk-landscape.webp','desk-portrait.webp','viewer.js','preview.js','screens.js','photos.js','related.js','activity.js','studio.js','metrics.html','metrics.js','pages.css']:
        shutil.copyfile(HERE/'browser'/name,site/name)
    (site/'studio.css').write_text(stylesheet())
    urls = [HOST]+[HOST+k+'/' for k in pages.PAGES]+[HOST+'calendars/'+v['id']+'/' for v in items]
    (site/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+HOST+'sitemap.xml\n')
    (site/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
                                    ''.join('  <url><loc>'+url+'</loc></url>\n' for url in urls)+'</urlset>\n')
    (site/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/templates.json\n  Access-Control-Allow-Origin: *\n/template.schema.json\n  Access-Control-Allow-Origin: *\n')
    if site != ROOT/'docs':
        for name in ['stationery-2027.png','stationery-2027.mp4']:
            shutil.copyfile(ROOT/'docs'/name,site/name)
        shutil.copytree(ROOT/'docs/cards',site/'cards',dirs_exist_ok=True)


if __name__ == '__main__':
    web(ROOT/'docs')
