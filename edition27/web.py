"""Publish the static gallery and a shareable, crawlable page for every design."""
import base64
import calendar
import pages
import io
import os
import urllib.request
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
ALT = 'Open Stationery 2027 — open-source calendars, planners and stationery templates with the Open Helix mark on cobalt blue'
TEMPLATE = (HERE/'gallery.html').read_text()
CATALOG = '<script>\nconst {items,inkList,papers,series,months,languageNames}=/*CATALOG*/;\n</script>'


def template_title(item):
    kind = item['kind']
    if kind == 'sheet':
        label = 'Free Printable Paper'
    elif item['group'] == 'pocket':
        label = 'A5 Monthly Planner with Notes for 2027'
    elif item['frames']:
        label = 'Free 2027 Photo Calendar'
    elif item['id'] == 'big-year':
        label = 'Free 2027 A3 Year Planner PDF'
    else:
        format_name = {'year':'Year Planner' if item['write'] else 'Wall Calendar',
                       'week':'Weekly Planner','month':'Monthly Calendar'}[kind]
        label = 'Free 2027 ' + format_name
    return f"{item['title']} · {label} | {BRAND}"


def template_description(item):
    if item['id'] == 'big-year':
        return ('Print Big year, a free 2027 A3 landscape calendar with three weeks per row, shaded weekends and 365 writable days. Choose a Monday or Sunday start and export PDF or SVG.')
    info = item['info'].strip()
    formats = 'a fillable PDF or SVG' if item['write'] else 'PDF or SVG'
    suffix = f" Download {formats} for free."
    if item['frames']:
        suffix = ' Add your photos locally and download a free PDF or SVG.'
    return info + suffix if len(info + suffix) <= 180 else info


def metadata(items, selected=None, guide=None):
    slug = selected['id'] if selected else ''
    url = HOST + (f'calendars/{slug}/' if slug else '')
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
        if guide=='brand':
            brand_movie=HOST+'brand/brand-morph.mp4'
            entity['keywords']='Open Stationery brand kit, press kit, adaptive logo, vector SVG, open-source stationery, media assets, 60fps reels'
            entity['video']={'@type':'VideoObject','name':BRAND+' · Adaptive Brand Morph',
                             'description':'Twenty optically-locked Open Stationery logo voices ramping smoothly through a 60 fps loop on crisp white.',
                             'thumbnailUrl':[image],'uploadDate':'2027-01-01T13:30:00+01:00','duration':'PT7S','contentUrl':brand_movie}
            entity['hasPart']=[{'@type':'DataDownload','name':'Open Stationery Brand & Press Kit ZIP',
                                'contentUrl':HOST+'brand/openstationery-brand-kit.zip','encodingFormat':'application/zip'}]
    elif selected:
        title = template_title(selected)
        desc = template_description(selected)
        image, mime = HOST+f'cards/{slug}.jpg?v=2', 'image/jpeg'
        name = selected['title']
        orientation = 'landscape' if selected['landscape'] else 'portrait'
        kind = {'year':'2027 year planner' if selected['write'] else '2027 wall calendar',
                'month':'January 2027 calendar','week':'2027 weekly planner','sheet':'writing paper'}[selected['kind']]
        alt = f"{name}, {kind} in {orientation} format by {selected['author']['name']}"
        if slug == 'big-year':
            alt = 'Big year, a landscape 2027 planner with a close-up of the August tab and shaded Sunday column.'
        creator = ({'@type':'Organization','name':BRAND,'url':HOST} if selected['author']['name']==BRAND
                   else {'@type':'Person',**selected['author']})
        rights_data = {'license':selected['licenseUrl'],'creditText':selected['attribution'],'creator':creator}
        cover = HOST+slug+'/original/cover.webp'
        breadcrumb = {'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':i,'name':label,'item':href} for i,(label,href) in enumerate(
                [(BRAND,HOST),('Templates',HOST+'calendars/'),(name,url)],1)]}
        entity = {'@type':'CreativeWork','@id':url+'#template','identifier':slug,'isAccessibleForFree':True,
                  'image':{'@type':'ImageObject','contentUrl':cover,'name':name,'encodingFormat':'image/webp',**rights_data},
                  'thumbnailUrl':cover,'genre':selected['series'],'encodingFormat':['application/pdf','image/svg+xml'],
                  'mainEntityOfPage':{'@type':'WebPage','@id':url,'name':title,'inLanguage':'en','breadcrumb':breadcrumb},
                  'keywords':list(dict.fromkeys(selected['styles']+selected['keywords'])),
                  'isPartOf':{'@type':'CollectionPage','url':HOST+'calendars/'},**rights_data}
    else:
        image, mime, alt = POSTER, 'image/png', ALT
        title = f"{BRAND} — Open-Source 2027 Calendars, Planners & Paper"
        desc = f'Open-source library of {len(items)} printable 2027 calendars, planners and stationery paper. Customise inks, languages and A5–A0 or US sizes in your browser, then export vector PDF or SVG.'
        entity = {'@type':'CollectionPage','isPartOf':{'@type':'WebSite','url':HOST,'name':BRAND},
                  'mainEntity':{'@type':'ItemList','numberOfItems':len(items),'itemListElement':[
                      {'@type':'ListItem','position':i,'name':v['title'],'url':HOST+'calendars/'+v['id']+'/'} for i,v in enumerate(items,1)]},
                  'video':{'@type':'VideoObject','name':BRAND+' · 2027 wall calendars',
                           'description':'Twelve printed calendar designs pass through two moving columns alongside a rotating wire coil.',
                           'thumbnailUrl':[POSTER],'uploadDate':'2026-12-29T02:15:00+01:00','duration':'PT12S','contentUrl':MOVIE}}
    entity.update({'@context':'https://schema.org','url':url,'name':selected['title'] if selected else title,'description':desc,'inLanguage':selected['languages'] if selected else 'en'})
    props = {'og:site_name':BRAND,'og:type':'website','og:locale':'en_US','og:title':title,'og:description':desc,
             'og:url':url,'og:image':image,'og:image:secure_url':image,'og:image:type':mime,'og:image:width':1200,
             'og:image:height':630,'og:image:alt':alt}
    if not selected and not guide:
        props.update({'og:video':MOVIE,'og:video:secure_url':MOVIE,'og:video:type':'video/mp4',
                      'og:video:width':1440,'og:video:height':756})
    elif guide=='brand':
        brand_movie=HOST+'brand/brand-morph.mp4'
        props.update({'og:video':brand_movie,'og:video:secure_url':brand_movie,'og:video:type':'video/mp4',
                      'og:video:width':1440,'og:video:height':756})
    names = {'description':desc,'author':selected['author']['name'] if selected else BRAND,'theme-color':'#073fce',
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
    text += '<ul>'+''.join(f'<li><a href="calendars/{v["id"]}/">{escape(v["title"])}</a></li>' for v in items)+'</ul>'
    links = '<a href="2027-annual.pdf">Annual</a> · <a href="2027-monthly.pdf">Monthly and weekly</a> · <a href="2027-notebooks.pdf">A5 notebooks</a>'
    text += '<p>Enable JavaScript to customise a calendar or browse the specimen PDFs below.</p>'+links
    return '\n'.join(tags),text


SPELLING = '''<section id="spelling">
<h2>Stationery or stationary?</h2>
<p>Stationery is paper for writing, from letterheads to notebook inserts. Stationary means staying still.
If you searched for “stationary templates”, try our <a href="calendars/sidenote/">A5 planner with a dot grid</a>
or <a href="calendars/blueprint-21/">printable year planner</a>.</p></section>'''


def github_stars():
    """Fetch the repo's star count at build time so the first paint already has a number."""
    if os.environ.get('OPENSTATIONERY_OFFLINE'):
        return None
    headers={'Accept':'application/vnd.github+json','User-Agent':'openstationery-build'}
    token=os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization']=f'Bearer {token}'
    req=urllib.request.Request('https://api.github.com/repos/peetzweg/openstationery',headers=headers)
    try:
        with urllib.request.urlopen(req,timeout=4) as res:
            if res.status!=200:
                return None
            count=json.loads(res.read()).get('stargazers_count')
            return count if isinstance(count,int) and count>=0 else None
    except Exception:
        return None


def write_pages(site,items,series,stars=None):
    releases=json.loads((HERE/'releases.json').read_text())
    published={slug:stamp for stamp,group in releases.items() for slug in group}
    gallery_items = [dict(item,pageTitle=template_title(item),published=published[item['id']]) for item in items]
    data = dict(languageNames=LANGUAGES,items=gallery_items,inkList=INKS,papers=papers(),series=series,months=list(calendar.month_name)[1:])
    source = CATALOG.replace('/*CATALOG*/',json.dumps(data,ensure_ascii=False).replace('<','\\u003c'))
    assert CATALOG in TEMPLATE
    metas,noscript=metadata(items)
    html = (TEMPLATE.replace('@@ROOT@@','./').replace('@@DESIGN@@','')
            .replace('@@SPELLING@@',SPELLING).replace('@@GITHUB@@',pages.github_link(stars))
            .replace('@@META@@',metas).replace('@@STATIC@@',noscript)
            .replace(CATALOG,source))
    (site/'index.html').write_text(html)
    pages.publish(site,items,metadata,stars)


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
    write_pages(site,items,FAMILIES,github_stars())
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
    for name in ['favicon.svg','favicon.ico','apple-touch-icon.png','mark-light.svg','mark-dark.svg','brand.css','brand-fonts.css','brand.js','live.js','share.js','mockup.js','desk-letter.webp','desk-landscape.webp','desk-portrait.webp','viewer.js','discover.js','preview.js','screens.js','photos.js','related.js','activity.js','studio.js','metrics.html','metrics.js','stars.js','pages.css']:
        shutil.copyfile(HERE/'browser'/name,site/name)
    (site/'studio.css').write_text(stylesheet())
    urls = [f'<url><loc>{HOST}{path}</loc></url>' for path in ['',*(k+'/' for k in pages.PAGES)]]
    for item in items:
        slug=item['id']
        urls.append(f'<url><loc>{HOST}calendars/{slug}/</loc>'
                    f'<image:image><image:loc>{HOST}{slug}/original/cover.webp</image:loc></image:image></url>')
    (site/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+HOST+'sitemap.xml\n')
    (site/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n  '+
        '\n  '.join(urls)+'\n</urlset>\n')
    (site/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/templates.json\n  Access-Control-Allow-Origin: *\n/template.schema.json\n  Access-Control-Allow-Origin: *\n')
    if site != ROOT/'docs':
        for name in ['stationery-2027.png','stationery-2027.mp4']:
            shutil.copyfile(ROOT/'docs'/name,site/name)
        shutil.copytree(ROOT/'docs/cards',site/'cards',dirs_exist_ok=True)
        shutil.copytree(ROOT/'docs/brand',site/'brand',dirs_exist_ok=True)


if __name__ == '__main__':
    web(ROOT/'docs')
