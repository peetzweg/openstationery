"""Publish the static gallery and a shareable, crawlable page for every design."""
import base64
import calendar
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
from archive import GROUPS
from gallery import entries
from locales import LANGUAGES
from protocol import publish_catalog

HOST = 'https://openstationery.pages.dev/'
BRAND = 'Open Stationery'
MOVIE = HOST + 'stationery-2027.mp4'
POSTER = HOST + 'stationery-2027.png'
ALT = 'Open Stationery 2027 wall calendars with the Quicksilver and Overcrank prints on blue'
TEMPLATE = (HERE/'gallery.html').read_text()
CATALOG = '<script>\nconst {items,inkList,papers,series,months,archive,hasArchive,languageNames}=/*CATALOG*/;\n</script>'


def metadata(items, archive, selected):
    slug = selected['id'] if selected else ''
    url = HOST + (f'calendars/{slug}/' if slug else 'archive' if archive else '')
    if selected:
        annual = selected['kind'] == 'year'
        kind = 'Year Planner' if annual else 'Monthly Calendar'
        title = f"{selected['title']} · 2027 {kind} | {BRAND}"
        if selected['group']=='pocket':
            title = f"{selected['title']} · A5 Monthly Planner with Notes for 2027 | {BRAND}"
        desc = selected['info'] + ' Choose your ink and paper size. Download a vector PDF or SVG.'
        image, mime = HOST+f'cards/{slug}.jpg', 'image/jpeg'
        alt = f"{selected['title']}, a 2027 {kind.lower()} by {BRAND}"
        entity = {'@type':'CreativeWork','image':image,'genre':selected['series'],
                  'creator':({'@type':'Organization','name':BRAND,'url':HOST} if selected['author']['name']==BRAND
                             else {'@type':'Person',**selected['author']}),
                  'keywords':selected['styles']+selected['keywords'],
                  'isPartOf':{'@type':'CollectionPage','url':HOST}}
    else:
        image, mime, alt = POSTER, 'image/png', ALT
        title = ('2027 Calendar Archive · Weekly, Monthly & Annual' if archive else 'Free Printable 2027 Wall Calendars & Planners')+' | '+BRAND
        desc = (f'Explore {len(items)} Typst calendars, weekly planners and typographic studies for 2027. Download PDF or SVG files at their original size or choose standard paper.'
                if archive else f'Browse {len(items)} free 2027 wall calendars. Choose annual or monthly layouts, photo calendars, custom inks and A5 to A0 or US paper. Download vector PDF, fillable PDF and SVG.')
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
    if not selected and not archive:
        props.update({'og:video':MOVIE,'og:video:secure_url':MOVIE,'og:video:type':'video/mp4',
                      'og:video:width':1440,'og:video:height':756})
    names = {'description':desc,'author':BRAND,'theme-color':'#073fce',
             'robots':'index,follow,max-image-preview:large,max-video-preview:-1',
             'twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc,
             'twitter:image':image,'twitter:image:alt':alt}
    tags = ['<title>'+escape(title)+'</title>',f'<link rel="canonical" href="{url}">']
    for attr, rows in [('name',names), ('property',props)]:
        tags.extend(f'<meta {attr}="{key}" content="{escape(str(value))}">' for key,value in rows.items())
    tags.append('<script type="application/ld+json">'+json.dumps(entity,ensure_ascii=False).replace('<','\\u003c')+'</script>')
    if selected:
        tags.append(f'<link rel="preload" as="image" href="{slug}/original/cover.webp">')
    text = f'<h2>{escape(title)}</h2><p>{escape(desc)}</p>'
    if selected:
        text += f'<img src="{slug}/original/cover.webp" width="360" alt="{escape(alt)}"><a href="./">See all calendars</a>'
    elif not archive:
        text += '<ul>'+''.join(f'<li><a href="calendars/{v["id"]}/">{escape(v["title"])}</a></li>' for v in items)+'</ul>'
    links = ('<a href="archive-specimens.pdf">Archive</a>' if archive else
             '<a href="2027-annual.pdf">Annual</a> · <a href="2027-monthly.pdf">Monthly</a> · <a href="2027-notebooks.pdf">A5 notebooks</a>')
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
    if not archive:
        (site/'catalog.js').write_text(source.split('\n')[1]+'\n')
    for v in [None]+([] if archive else items):
        slug = v['id'] if v else ''
        metas,noscript = metadata(items,archive,v)
        html = (TEMPLATE.replace('@@ROOT@@','../../' if v else './').replace('@@DESIGN@@',slug)
                .replace('@@SPELLING@@',SPELLING if not archive and not v else '')
                .replace('@@META@@',metas).replace('@@STATIC@@',noscript)
                .replace(CATALOG,'<script src="catalog.js"></script>' if v else source))
        path = site/(f'calendars/{slug}/index.html' if v else 'archive.html' if archive else 'index.html')
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(html)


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
    publish_catalog(site,items,papers())
    write_pages(site,items,FAMILIES)
    previous = site/'archive/catalog.json'
    if previous.exists():
        write_pages(site,json.loads(previous.read_text()),GROUPS,True)
        generate(site)
    for name in ['viewer.js','preview.js','screens.js','photos.js','related.js','activity.js','studio.js']:
        shutil.copyfile(HERE/'browser'/name,site/name)
    (site/'studio.css').write_text(stylesheet())
    urls = [HOST]+([HOST+'archive'] if previous.exists() else [])+[HOST+'calendars/'+v['id']+'/' for v in items]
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
