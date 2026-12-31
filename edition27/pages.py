"""Public reading pages. Each template is complete HTML before the editor starts."""
from html import escape as e
import json
from math import sin, pi
from locales import LANGUAGES
from protocol import VERSION, LICENSE_URL

REPO='https://github.com/peetzweg/openstationery'
DONATE='https://ko-fi.com/peetzweg'
CONTRIBUTE=REPO+'/blob/main/CONTRIBUTING.md'
PAGES={
 'about':('About Open Stationery · Open-Source Print Library',
          'An open-source workshop for printable stationery, from 2027 wall planners to A5 notebook inserts and writing paper. Learn how to contribute a template, translation or print proof.','AboutPage'),
 'protocol':(f'Template Protocol v{VERSION}',
             'Read the open-source stationery catalog as JSON. Find template IDs, print languages, supported paper sizes and file formats, then link to a configured edition.','TechArticle'),
 'privacy':('Privacy & Local Printing',
            'See how Open Stationery processes photos, builds files locally, stores bookmarks and handles optional sharing and site statistics.','WebPage'),
 'calendars':('2027 Calendar & Paper Index',
              'Browse open-source 2027 calendars, planners and writing paper by name. Annual wall sheets, monthly sets, A5 notebook inserts and photo templates in vector PDF and SVG.','CollectionPage'),
 'live':('Print Room · Live Downloads & Saves',
         'Watch the latest 100 downloads and saves across Open Stationery, plus all-time most downloaded designs, saved templates and shared editions.','WebPage'),
 'brand':('Brand & Press Kit · Adaptive Logos, Vectors & 60 fps Reels',
          'Download Open Stationery’s open brand kit: 10 optically-locked logo styles in outlined SVG and PNG, studio press mockups, and 60 fps vertical & widescreen video reels (CC BY 4.0).','WebPage')
}


def frame(meta,body,slug=''):
    root='../../' if slug else '../'
    redirect='''<script>
if(location.hash.startsWith('#design='))location.replace(new URL('index.html'+location.hash,document.baseURI))
</script>''' if slug else ''
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="{root}">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
{redirect}
{meta}
<link rel="alternate" type="application/json" title="Open Stationery templates" href="templates.json">
<link rel="stylesheet" href="studio.css">
<link rel="stylesheet" href="pages.css">
<script defer src="metrics.js"></script>
</head><body class="publication">
<div class="pubbar"><a class="wordmark" href="index.html">Open Stationery</a>
<div><a href="calendars/">Calendars</a><a href="live/">Live</a><a href="brand/">Brand</a><a href="about/">About</a><a href="protocol/">Protocol</a><a href="{REPO}" target="_blank" rel="noopener">GitHub ↗</a><a href="{DONATE}" target="_blank" rel="noopener noreferrer">Donate ↗</a></div></div>
<main>{body}</main>
<div class="pubfoot"><a href="index.html">Browse the collection ↗</a><a href="brand/">Brand &amp; press kit</a><a href="privacy/">Privacy</a>
<a href="{CONTRIBUTE}">Contribute a template ↗</a><a href="{REPO}">GitHub ↗</a></div>
</body></html>
'''


def thumbnail(t):
    label='Paper' if t['period']=='sheet' else ('Annual' if t['period']=='year' else 'Monthly')
    return f'''<a class="specimen" href="{t['href']}"><span><img loading="lazy" src="{t['cover']}" alt=""></span>
<strong>{e(t['title'])}</strong><small>{label} · {e(t['series'])}</small></a>'''


def detail(t,templates,index):
    cap=t['capabilities']
    slug=t['id']
    sheet=t['period']=='sheet'
    annual=t['period']=='year'
    kind='Stationery sheet' if sheet else ('Annual planner' if annual else 'Weekly planner' if t['period']=='week' else 'Monthly calendar')
    name=e(t['title'])
    author=e(t['author']['name'])
    if 'url' in t['author']:
        author=f'<a href="{e(t["author"]["url"])}">{author} ↗</a>'
    size=cap['defaultPaper'].upper()
    fmt='PDF · SVG'+(' · Fillable PDF' if 'pdf-fillable' in cap['formats'] else '')
    paper='A5–A0 · Letter · Legal · Tabloid · ARCH C / D'+(' · Panorama' if 'panorama' in cap['paper'] else '')
    starts='Monday or Sunday' if 'sun' in cap['weekStarts'] else 'Monday'
    edit='index.html#design='+slug
    langs=' · '.join(f'<a lang="{l}" href="{edit}&amp;lang={l}">{LANGUAGES[l]}</a>' for l in t['languages'])
    credits=f'{e(t["series"])} / {author}'
    extra=''
    if cap['photoSlots']:
        slots='one photo' if cap['photoSlots']==1 else 'up to three photos'
        extra=f'Add {slots} and try a halftone or engraving. Photos stay on your device.'
    elif 'pdf-fillable' in cap['formats']:
        extra='Write by hand or open the fillable PDF to type your plans.'
    date='1:1 scale' if sheet else ('2027' if annual else 'Week 01' if t['period']=='week' else 'January 2027')
    proofs='2027-annual.pdf' if annual else '2027-notebooks.pdf' if size=='A5' else '2027-monthly.pdf'
    advice=('Print at 100% scale (no fit-to-page) so the physical spacing stays exact on every paper size.' if sheet
            else 'Print a test page at 100% and check the writing space before binding.' if size=='A5'
            else 'For a wall print, start with '+size+'. Check the smallest labels before choosing a smaller sheet.')
    subtitle=f'{kind} · 1 sheet · true scale' if sheet else f"2027 {kind.lower()} · {t['sheets']} {'sheet' if annual else 'sheets'}"
    extra_rows='' if sheet else f'<dt>First day</dt><dd>{starts}</dd><dt>Language</dt><dd>{langs}</dd>'
    return f'''<div class="detailspread">
<div class="plate"><a href="{edit}"><img fetchpriority="high" src="{t['cover']}" alt="{name} · {date} · {t['orientation']} print"></a>
<small>{date} / Original inks</small></div>
<article class="datablock">
<div class="eyebrow"><a href="calendars/">Templates</a> / {index:03d}</div>
<h1>{name}</h1>
<p class="subtitle">{subtitle}</p>
<p>{e(t['description'])} {extra}</p>
<a class="primary" href="{edit}">Customise &amp; download <span>↗</span></a>
<dl><dt>Files</dt><dd>{fmt}</dd><dt>Paper</dt><dd>{paper}</dd>
<dt>Orientation</dt><dd>{t['orientation'].capitalize()}</dd>
{extra_rows}
<dt>Design</dt><dd>{credits}</dd>
<dt>License</dt><dd><a rel="license" href="{t['licenseUrl']}">CC BY 4.0</a> · <a href="about/#licensing">How to give credit</a></dd></dl>
<p class="fine">{advice}{'' if sheet else f' <a href="{proofs}">Browse the specimen book ↗</a>'}</p>
<noscript><p>Custom downloads need JavaScript. You can still view the print above or open the specimen book.</p></noscript>
</article></div>
<figure class="inprint">
<a href="{edit}" class="desk {t['orientation']}" data-paper="{size}"><img loading="lazy" src="{t['cover']}" alt="{name} on a desk beside a ruler and pencil"></a>
<figcaption>{name} / Studio mockup · {date} · Original inks
<button id="mockup" data-slug="{slug}" hidden>Download mockup PNG ↓</button></figcaption></figure>
<script defer src="mockup.js"></script>
<section class="more"><h2>More like {name}</h2><div class="specimens">
{''.join(thumbnail(templates[r]) for r in t['recommendations'])}</div></section>'''


def coil(offset):
    lines=[]
    for j in range(68):
        u=j/67
        x=77+446*u
        y=157+37*sin(2*pi*u+offset)
        angle=180*u+offset*55
        lines.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="35" ry="{65+48*sin(pi*u):.2f}" transform="rotate({angle:.2f} {x:.2f} {y:.2f})"/>')
    return '<svg class="helix" viewBox="0 0 600 320" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.25">'+''.join(lines)+'</svg>'


def article(key,templates):
    if key=='brand':
        pitch_one='Open Stationery is an open-source library of printable 2027 calendars, planners, notebook inserts, and writing paper—customised locally in the browser and exported as vector PDF or SVG under CC BY 4.0.'
        pitch_short='Open Stationery is an open-source print workshop running entirely in your browser, with no account or file upload. Choose any design, switch between 10 print languages, Monday or Sunday starts, custom inks, and A5–A0 or US paper sizes, then export vector PDF or SVG ready to print or remix under CC BY 4.0.'
        credit_line='Open Stationery (https://openstationery.com), CC BY 4.0.'
        return f'''<link rel="stylesheet" href="brand-fonts.css">
<link rel="stylesheet" href="brand.css">
<div class="brand-page">
<section class="brand-hero">
<div class="eyebrow">Open Stationery / Brand &amp; Press Kit</div>
<h1>One open shape, ten voices.</h1>
<p class="brand-lead">Open Stationery is an open, playful print brand built to fit in anywhere—whether on a minimalist Swiss wall sheet, a risograph zine, a notebook margin, or a blog post. Everything below is ready to download and publish under <a href="{LICENSE_URL}">CC BY 4.0</a>.</p>
<div class="brand-actions">
<a class="primary" href="brand/openstationery-brand-kit.zip" download="openstationery-brand-kit.zip">Download full Brand Kit ZIP <span>↓</span></a>
<a class="secondary" href="brand/brand-morph.mp4" download="openstationery-brand-morph-60fps.mp4">60 fps Brand Reel MP4 ↓</a>
<a class="secondary" href="#videos">Vertical &amp; widescreen videos ↓</a>
<a class="secondary" href="#press">Press facts &amp; copy ↓</a>
</div>
</section>

<section class="brand-stage-wrap" aria-label="Interactive adaptive logo showcase">
<div id="brandStage" class="brand-stage ground-paper" title="Click to advance through the ten logo voices">
  <div class="brand-slot">
    <div id="brandMount"></div>
    <div class="brand-guides" aria-hidden="true">
      <div class="g-box"></div><div class="g-mark"></div><div class="g-cap"></div><div class="g-base"></div>
    </div>
  </div>
</div>
<div class="brand-bar">
  <div class="brand-bar-meta">
    <span id="bIdx" class="brand-idx">01 / 10</span>
    <span id="bName" class="brand-name">Cobalt Classic</span>
    <span id="bSub" class="brand-sub">Cooper Bold Italic</span>
  </div>
  <div class="brand-ctrls">
    <button id="bPrev" type="button" aria-label="Previous style">←</button>
    <button id="bPlay" type="button" class="active">Pause</button>
    <button id="bNext" type="button" aria-label="Next style">→</button>
    <button id="bSpeed" type="button" title="Cycle playback speed">0.38s</button>
    <button id="bMode" type="button" title="Switch Cut or Morph">Cut</button>
    <button id="bGround" type="button" title="Switch background">Paper</button>
    <button id="bGuides" type="button" title="Show optical alignment guides">Guides</button>
  </div>
</div>
</section>

<section class="brand-sec" id="philosophy">
<div class="brand-sec-head">
  <h2>Design philosophy</h2>
  <p>Why Open Stationery doesn’t lock every page to a single rigid font.</p>
</div>
<div class="brand-pillars">
  <div class="brand-pillar">
    <h3>Just the name and the shape</h3>
    <p>Two things carry the identity: the 5-loop Open Helix (drawn like testing a fresh ballpoint pen on paper) and the name Open Stationery. Change the typeface, ink, or paper stock—it stays unmistakably ours.</p>
  </div>
  <div class="brand-pillar">
    <h3>Built to fit in with anything</h3>
    <p>A railway timetable wants condensed type; a literary folio wants Bodoni; a pocket notebook wants ballpoint handwriting. Every lockup shares the same optical footprint so it drops onto any template, video, or article naturally.</p>
  </div>
  <div class="brand-pillar">
    <h3>Open, playful, and remixable</h3>
    <p>All ten variations use SIL OFL fonts bundled with the project, outlined to pure vector paths so anyone can open, recolor, or stamp them in Figma, Illustrator, Inkscape, or print with zero font setup.</p>
  </div>
</div>
</section>

<section class="brand-sec" id="logos">
<div class="brand-sec-head">
  <h2>Ten optically-locked logos</h2>
  <p>Click any swatch to inspect on stage. Download outlined Color or Single-Ink SVGs (no fonts required).</p>
</div>
<div id="brandGrid" class="brand-grid"></div>
<div class="eyebrow" style="margin-top:28px">Single-ink colophon proof · 1-color stamp check</div>
<div id="brandMono" class="brand-mono-strip"></div>

<div class="eyebrow" style="margin-top:34px">Quick hero lockups &amp; standalone Open Helix marks (SVG + high-res transparent PNG)</div>
<div class="brand-quick">
  <div class="brand-quick-card">
    <div class="brand-quick-preview is-paper"><img src="brand/marks/lockup-cobalt.svg" alt="Open Stationery cobalt lockup"></div>
    <div class="brand-quick-foot"><strong>Cobalt Lockup</strong><div class="brand-dl"><a href="brand/marks/lockup-cobalt.svg" download>SVG ↓</a><a href="brand/png/openstationery-lockup-cobalt.png" download>PNG ↓</a></div></div>
  </div>
  <div class="brand-quick-card">
    <div class="brand-quick-preview is-dark"><img src="brand/marks/lockup-white.svg" alt="Open Stationery white lockup on cobalt"></div>
    <div class="brand-quick-foot"><strong>White Lockup</strong><div class="brand-dl"><a href="brand/marks/lockup-white.svg" download>SVG ↓</a><a href="brand/png/openstationery-lockup-white.png" download>PNG ↓</a></div></div>
  </div>
  <div class="brand-quick-card">
    <div class="brand-quick-preview"><img src="brand/marks/lockup-ink.svg" alt="Open Stationery carbon ink lockup"></div>
    <div class="brand-quick-foot"><strong>Carbon Ink Lockup</strong><div class="brand-dl"><a href="brand/marks/lockup-ink.svg" download>SVG ↓</a><a href="brand/png/openstationery-lockup-ink.png" download>PNG ↓</a></div></div>
  </div>
  <div class="brand-quick-card">
    <div class="brand-quick-preview is-paper"><img src="brand/marks/open-helix-cobalt.svg" alt="Open Helix mark in cobalt"></div>
    <div class="brand-quick-foot"><strong>Open Helix · Cobalt</strong><div class="brand-dl"><a href="brand/marks/open-helix-cobalt.svg" download>SVG ↓</a><a href="brand/png/open-helix-cobalt.png" download>PNG ↓</a></div></div>
  </div>
  <div class="brand-quick-card">
    <div class="brand-quick-preview is-dark"><img src="brand/marks/open-helix-white.svg" alt="Open Helix mark in white"></div>
    <div class="brand-quick-foot"><strong>Open Helix · White</strong><div class="brand-dl"><a href="brand/marks/open-helix-white.svg" download>SVG ↓</a><a href="brand/png/open-helix-white.png" download>PNG ↓</a></div></div>
  </div>
  <div class="brand-quick-card">
    <div class="brand-quick-preview"><img src="brand/marks/open-helix-ink.svg" alt="Open Helix mark in carbon ink"></div>
    <div class="brand-quick-foot"><strong>Open Helix · Ink</strong><div class="brand-dl"><a href="brand/marks/open-helix-ink.svg" download>SVG ↓</a><a href="brand/png/open-helix-ink.png" download>PNG ↓</a></div></div>
  </div>
</div>
</section>

<section class="brand-sec" id="palette">
<div class="brand-sec-head">
  <h2>Core inks &amp; paper stock</h2>
  <p>Click any swatch to copy its HEX code.</p>
</div>
<div class="brand-palette">
  <button type="button" class="brand-chip" data-copy="#073fce"><div class="brand-chip-fill" style="background:#073fce"></div><div class="brand-chip-info"><strong>Cobalt</strong><span class="copy-state">#073fce</span></div></button>
  <button type="button" class="brand-chip" data-copy="#f4f3ee"><div class="brand-chip-fill" style="background:#f4f3ee"></div><div class="brand-chip-info"><strong>Paper Stock</strong><span class="copy-state">#f4f3ee</span></div></button>
  <button type="button" class="brand-chip" data-copy="#fffdf4"><div class="brand-chip-fill" style="background:#fffdf4"></div><div class="brand-chip-info"><strong>Cream Ink</strong><span class="copy-state">#fffdf4</span></div></button>
  <button type="button" class="brand-chip" data-copy="#111214"><div class="brand-chip-fill" style="background:#111214"></div><div class="brand-chip-info"><strong>Carbon Ink</strong><span class="copy-state">#111214</span></div></button>
  <button type="button" class="brand-chip" data-copy="#ffd24c"><div class="brand-chip-fill" style="background:#ffd24c"></div><div class="brand-chip-info"><strong>Signal Gold</strong><span class="copy-state">#ffd24c</span></div></button>
  <button type="button" class="brand-chip" data-copy="#e03c28"><div class="brand-chip-fill" style="background:#e03c28"></div><div class="brand-chip-info"><strong>Riso Vermilion</strong><span class="copy-state">#e03c28</span></div></button>
</div>
</section>

<section class="brand-sec" id="videos">
<div class="brand-sec-head">
  <h2>60 fps video reels &amp; B-roll</h2>
  <p>Silent, looping H.264 MP4s (bt709) ready to embed in articles, X, Bluesky, Instagram Reels, TikTok, and YouTube Shorts.</p>
</div>
<div class="eyebrow" style="margin-bottom:14px">Widescreen &amp; social feed (16:9 / OG)</div>
<div class="brand-videos-wide">
  <div class="brand-vid-card wide">
    <video muted playsinline loop controls preload="none" poster="cards/page-brand.jpg" src="brand/brand-morph.mp4"></video>
    <div class="brand-vid-foot"><div><strong>Adaptive Brand Morph</strong><small>1440×756 · 60 fps · 10s loop · All 10 logos</small></div><a href="brand/brand-morph.mp4" download="openstationery-brand-morph-60fps.mp4">Download MP4 ↓</a></div>
  </div>
  <div class="brand-vid-card wide">
    <video muted playsinline loop controls preload="none" poster="stationery-2027.png" src="brand/launch-widescreen.mp4"></video>
    <div class="brand-vid-foot"><div><strong>Launch Showcase Loop</strong><small>1920×1080 · 60 fps · Templates, languages &amp; inks</small></div><a href="brand/launch-widescreen.mp4" download="openstationery-launch-16x9-60fps.mp4">Download MP4 ↓</a></div>
  </div>
  <div class="brand-vid-card wide">
    <video muted playsinline loop controls preload="none" poster="brand/press/blueprint-21-studio.jpg" src="brand/details-widescreen.mp4"></video>
    <div class="brand-vid-foot"><div><strong>Macro Printed-Paper Details</strong><small>1920×1080 · 60 fps · Raw closeups, zero text</small></div><a href="brand/details-widescreen.mp4" download="openstationery-details-16x9-60fps.mp4">Download MP4 ↓</a></div>
  </div>
  <div class="brand-vid-card wide">
    <video muted playsinline loop controls preload="none" poster="stationery-2027.png" src="stationery-2027.mp4"></video>
    <div class="brand-vid-foot"><div><strong>2027 Collection Title Film</strong><small>1440×756 · 12s seamless loop · Original jacket</small></div><a href="stationery-2027.mp4" download="openstationery-collection-2027.mp4">Download MP4 ↓</a></div>
  </div>
</div>

<div class="eyebrow" style="margin:32px 0 14px">Vertical 9:16 editions · Instagram Reels, TikTok &amp; YouTube Shorts</div>
<div class="brand-videos-vert">
  <div class="brand-vid-card vert">
    <video muted playsinline loop controls preload="none" poster="brand/posters/morph-vertical.jpg" src="brand/brand-morph-vertical.mp4"></video>
    <div class="brand-vid-foot"><div><strong>Vertical Brand Morph</strong><small>1080×1920 · 60 fps · 10s loop</small></div><a href="brand/brand-morph-vertical.mp4" download="openstationery-brand-morph-9x16-60fps.mp4">MP4 ↓</a></div>
  </div>
  <div class="brand-vid-card vert">
    <video muted playsinline loop controls preload="none" poster="brand/posters/launch-vertical.jpg" src="brand/launch-vertical.mp4"></video>
    <div class="brand-vid-foot"><div><strong>Vertical Launch Reel</strong><small>1080×1920 · 60 fps · 10s loop</small></div><a href="brand/launch-vertical.mp4" download="openstationery-launch-9x16-60fps.mp4">MP4 ↓</a></div>
  </div>
  <div class="brand-vid-card vert">
    <video muted playsinline loop controls preload="none" poster="brand/posters/details-vertical.jpg" src="brand/details-vertical.mp4"></video>
    <div class="brand-vid-foot"><div><strong>Vertical Macro Paper Details</strong><small>1080×1920 · 60 fps · Zero text</small></div><a href="brand/details-vertical.mp4" download="openstationery-details-9x16-60fps.mp4">MP4 ↓</a></div>
  </div>
</div>
</section>

<section class="brand-sec" id="press-stills">
<div class="brand-sec-head">
  <h2>Press stills &amp; studio mockups</h2>
  <p>Ready-to-publish editorial headers and 1600×1280 desk photography for blogs, newsletters, and reviews. Every individual template page also generates its own 1600×1280 desk mockup.</p>
</div>
<div class="brand-stills">
  <div class="brand-still og"><img loading="lazy" src="stationery-2027.png" alt="Open Stationery 2027 social cover"><div class="brand-still-foot"><span>Social Cover · 1200×630</span><a href="stationery-2027.png" download="openstationery-cover-2027.png">PNG ↓</a></div></div>
  <div class="brand-still og"><img loading="lazy" src="cards/page-brand.jpg" alt="Open Stationery Brand Kit cover"><div class="brand-still-foot"><span>Brand Kit Cover · 1200×630</span><a href="cards/page-brand.jpg" download="openstationery-brand-cover.jpg">JPG ↓</a></div></div>
  <div class="brand-still"><img loading="lazy" src="brand/press/blueprint-21-studio.jpg" alt="Blueprint 21 wall planner studio desk photo"><div class="brand-still-foot"><span>Blueprint 21 · 1600×1280</span><a href="brand/press/blueprint-21-studio.jpg" download>JPG ↓</a></div></div>
  <div class="brand-still"><img loading="lazy" src="brand/press/date-wheel-studio.jpg" alt="Date wheel monthly calendar studio desk photo"><div class="brand-still-foot"><span>Date Wheel · 1600×1280</span><a href="brand/press/date-wheel-studio.jpg" download>JPG ↓</a></div></div>
  <div class="brand-still"><img loading="lazy" src="brand/press/sidenote-studio.jpg" alt="Sidenote A5 notebook planner studio desk photo"><div class="brand-still-foot"><span>Sidenote A5 · 1600×1280</span><a href="brand/press/sidenote-studio.jpg" download>JPG ↓</a></div></div>
  <div class="brand-still"><img loading="lazy" src="brand/press/carriage-studio.jpg" alt="Carriage paper terminal calendar studio desk photo"><div class="brand-still-foot"><span>Carriage · 1600×1280</span><a href="brand/press/carriage-studio.jpg" download>JPG ↓</a></div></div>
</div>
</section>

<section class="brand-sec" id="press">
<div class="brand-sec-head">
  <h2>Press boilerplate &amp; fact sheet</h2>
  <p>Copy-paste descriptions, links, and attribution for journalists, newsletters, and video descriptions.</p>
</div>
<div class="brand-copy-grid">
  <div class="brand-copy-box">
    <div class="brand-copy-head"><strong>One-sentence pitch</strong><button type="button" class="brand-copy-btn" data-copy="{e(pitch_one)}">Copy</button></div>
    <p>{e(pitch_one)}</p>
  </div>
  <div class="brand-copy-box">
    <div class="brand-copy-head"><strong>Short editorial description</strong><button type="button" class="brand-copy-btn" data-copy="{e(pitch_short)}">Copy</button></div>
    <p>{e(pitch_short)}</p>
  </div>
  <div class="brand-copy-box">
    <div class="brand-copy-head"><strong>CC BY 4.0 credit line</strong><button type="button" class="brand-copy-btn" data-copy="{e(credit_line)}">Copy</button></div>
    <p>{e(credit_line)}</p>
  </div>
  <div class="brand-copy-box">
    <div class="brand-copy-head"><strong>Specimen PDFs</strong><a href="2027-monthly.pdf" target="_blank">Monthly ↗</a></div>
    <p>Download printable specimen books: <a href="2027-annual.pdf">Annual calendars</a> · <a href="2027-monthly.pdf">Monthly &amp; weekly</a> · <a href="2027-notebooks.pdf">A5 notebooks</a> · <a href="in-use.pdf">Writing tests</a>.</p>
  </div>
</div>

<dl class="brand-facts">
  <dt>Project</dt><dd>Open Stationery (<a href="index.html">openstationery.com</a>)</dd>
  <dt>What it is</dt><dd>Open-source browser workshop for printable 2027 calendars, planners, A5 notebook inserts, and metric/imperial writing paper</dd>
  <dt>Print languages</dt><dd>10 languages: English, German, French, Spanish, Portuguese, Hindi, Japanese, Korean, Simplified Chinese, Traditional Chinese</dd>
  <dt>Paper sizes</dt><dd>A5 through A0, US Letter, Legal, Tabloid, ARCH C &amp; D (plus panoramic wall formats)</dd>
  <dt>Exports</dt><dd>Vector PDF, Fillable PDF, and editable SVG—generated locally in the browser with no account or upload</dd>
  <dt>Licensing</dt><dd>Original templates &amp; brand assets: <a rel="license" href="{LICENSE_URL}">CC BY 4.0</a> · Renderer &amp; site code: <a href="licenses/MIT.txt">MIT License</a></dd>
  <dt>Source &amp; catalog</dt><dd><a href="{REPO}" target="_blank" rel="noopener">GitHub repository ↗</a> · <a href="protocol/">Template protocol v{VERSION}</a> · <a href="templates.json">Public JSON catalog</a></dd>
</dl>
</section>
</div>
<script defer src="brand.js"></script>'''
    if key=='live':
        return '''<section id="room" class="live-page" aria-labelledby="roomHeading">
<div class="row live-status-bar"><div class="mono" id="signal" role="status">Connecting…</div><button id="refreshRoom" type="button">Refresh</button><a class="back-gallery" href="index.html">← Browse gallery</a></div>
<div class="roomTitle">
<div><h1 id="roomHeading">Print room</h1>
<p class="intro">Explore the last 100 downloads and saves. Pick a template to open it. Shared prints also let you try the same paper and ink.</p></div>
<div class="roomTotals"><strong id="downloadTotal" aria-live="polite">—</strong><span id="designTotal"></span></div>
</div>
<p class="help" id="trackingInfo"></p>
<div id="streams">
<section><div class="row"><h2>Latest</h2><div class="toggles"><button type="button" id="allPrints" aria-pressed="true">All prints</button><button type="button" id="sharedPrints" aria-pressed="false">Shared settings</button><button type="button" id="liveSaves" aria-pressed="false">Saved</button></div></div>
<div id="feed" aria-label="Latest activity" role="region"><p class="empty">Loading print history…</p></div></section>
<section><div class="row"><h2>All time</h2><div class="toggles"><button type="button" id="rankDesigns" aria-pressed="true">Designs</button><button type="button" id="rankSaved" aria-pressed="false">Saved</button><button type="button" id="rankSettings" aria-pressed="false">Editions</button></div></div><div id="ranks"><p class="empty">Loading rankings…</p></div></section>
</div>
<p class="help">Each counted download or save adds one to the design total. The Editions list shows the ten most popular shared configurations. The main gallery also weighs opens and saves. <a href="privacy/">Privacy ↗</a></p>
</section>
<script src="names.js"></script>
<script src="live.js?live=1"></script>'''
    if key=='calendars':
        sections=[]
        for period,title in [('year','Annual planners'),('month','Monthly calendars'),('week','Weekly planners'),('sheet','Stationery paper')]:
            group=sorted((v for v in templates.values() if v['period']==period),key=lambda t:t['title'].casefold())
            rows=''.join(f'<a href="{v["href"]}">{e(v["title"])} <span>{e(v["series"])}</span></a>' for v in group)
            sections.append(f'<section><h2>{title} <small>({len(group)})</small></h2>{rows}</section>')
        return f'''<div class="booktop"><div><div class="eyebrow">Design index / {len(templates)} templates</div>
<h1>2027 calendars &amp; paper</h1><p>Pick a design by name or <a href="index.html">browse by image</a>. Every template is open source—customise, print, or remix under CC BY 4.0.</p></div>{coil(0)}</div>
<div class="directory">{''.join(sections)}</div>'''
    if key=='about':
        heading='Open Stationery'
        lead='Open-source templates for the things you put on paper.'
        copy=f'''<h2>Start with a sheet</h2>
<p>A year can run across a wall in a single line of weeks. A month can sit on the left of an A5 page and leave the right side for notes. We make both, because a good place to write depends on how you plan.</p>
<div class="specimens">{''.join(thumbnail(templates[k]) for k in ('blueprint-21','sidenote','contact-strip'))}</div>
<p>Choose a design, adjust the ink and paper, then download a PDF to print or an SVG to edit. No account is required. The files are made in your browser. <a href="privacy/">How your data is handled</a>.</p>
<h2>Beyond calendars</h2>
<p>Open Stationery is an open-source library of print and stationery templates in all shapes and sizes. The first collection is <a href="calendars/">2027 calendars</a>. We want to grow it into a home for letter paper, to-do lists, notebook inserts and other everyday forms.</p>
<h2>Make something together</h2>
<p>The source is public on <a href="{REPO}">GitHub</a>. Share a layout, check a translation or send a proof that shows how a design works in print. The <a href="protocol/">template protocol</a> connects designs, lists their print options and credits their authors.</p>
<a class="primary" href="{CONTRIBUTE}">Contribute on GitHub <span>↗</span></a>
<h2 id="licensing">Print, adapt and sell</h2>
<p>Original templates and artwork are available under <a href="{LICENSE_URL}">Creative Commons Attribution 4.0 International</a>. You can use them commercially. When sharing or selling, credit the creator, link to the design and license, keep supplied notices and indicate any changes. Keep previous modifications credited too.</p>
<p>Choose <strong>Copy credit</strong> in the editor. Add a description of your edits if needed. A credit can go in a listing, on packaging or in a colophon, as appropriate for the medium.</p>
<blockquote><a href="calendars/blueprint-21/">Blueprint 21</a> by Open Stationery, <a href="{LICENSE_URL}">CC BY 4.0</a>. Changed the ink and added a logo.</blockquote>
<p>The software is available under the <a href="licenses/MIT.txt">MIT License</a>. Keep its copyright and permission notice with copies or substantial portions of the code. <a href="fonts.txt">Fonts</a> and <a href="credits.txt">libraries</a> keep their own terms. The template license excludes third-party material and your own photos and notes.</p>
<p><a href="licenses/CC-BY-4.0.txt">Read the full CC BY 4.0 license ↗</a></p>'''
    elif key=='protocol':
        heading='Template protocol'
        lead='One catalog for finding designs, checking print options and opening an exact edition.'
        copy=f'''<h2>Read the catalog</h2>
<p>Version {VERSION} describes {len(templates)} templates. Each record has a permanent ID, a cover, an author and a set of print capabilities. For reuse, read <code>license</code>, <code>licenseUrl</code> and <code>attribution</code>. Credit the original design and describe any changes. Read the static JSON without an API key.</p>
<div class="resources"><a href="templates.json">Catalog JSON ↗</a><a href="template.schema.json">JSON Schema ↗</a><a href="{REPO}/blob/main/PROTOCOL.md">Full specification ↗</a></div>
<h2>Find a printable planner</h2>
<p>Say you need Korean month names and a fillable PDF for an A5 notebook. Check the template’s print languages and capabilities together. The catalog’s language map gives native names and <code>paperMM</code> gives the short and long edges in millimetres.</p>
<pre><code>const url = new URL("templates.json", document.baseURI)
const catalog = await (await fetch(url)).json()
const matches = catalog.templates.filter(t =&gt;
  t.period === "month" &amp;&amp;
  t.languages.includes("ko") &amp;&amp;
  t.capabilities.paper.includes("a5") &amp;&amp;
  t.capabilities.formats.includes("pdf-fillable")
)</code></pre>
<h2>Link to an edition</h2>
<p>Resolve each <code>href</code> relative to the catalog. Add the design ID, language, sheet number and paper size to the fragment. This example opens May in Korean.</p>
<pre><code>calendars/sidenote/#design=sidenote&amp;lang=ko&amp;sheet=5&amp;size=a5</code></pre>
<a class="primary" href="calendars/sidenote/#design=sidenote&amp;lang=ko&amp;sheet=5&amp;size=a5">Open Sidenote in Korean <span>↗</span></a>
<h2>Choose a sheet</h2>
<p>Check <code>type</code> and <code>period</code> before building a selector. Annual calendars have one sheet, monthly calendars have twelve and weekly planners have 53. Sheet 1 includes January 1 for both week starts. The last sheet ends on December 31. The sheet number can differ from the ISO week number.</p>
<p>Writing paper has type <code>paper</code> and period <code>sheet</code>. It has one page and no week start. Change the paper size to add or remove lines while keeping their physical spacing.</p>
<h2>Connect a new design</h2>
<p>Use <code>styles</code> for shared filters and <code>keywords</code> for details like a dot grid or a typeface. Add up to six sibling IDs under <code>related</code>. The gallery combines those suggestions with layout, use and visual similarity to build <code>recommendations</code>.</p>
<p>Keep IDs stable. Declare only languages you have checked on the actual print. Clients should skip unknown fields in the same major version. <a href="{CONTRIBUTE}">Read the contributor guide ↗</a></p>'''
    else:
        heading='Privacy'
        lead='Your photos, favourites and finished files stay on your device.'
        copy=f'''<h2>What happens on your device</h2>
<p>The browser processes your photos and builds the print files. Photo templates contribute to anonymous design counts. Photos and their settings never appear in the public feed. Favourites and settings are saved in this browser’s local storage and shared between tabs on this site. Clearing site data removes them. Export your saved list first if you want to keep it.</p>
<p>Edition links include settings like the design, month, language, ink and size. They contain no photo or private note. A downloaded print or exported shortlist is yours to share.</p>
<h2>The public Print room &amp; popularity</h2>
<p>The gallery ranks templates using anonymous counts of opens, saves and download starts. Opens and saves count once per template per tab session. Each counted download adds its template name to the last 100 prints and increases its all-time total. Without sharing, the public history shows only the template and its position in the list. The counter receives only a design ID and action. Global Privacy Control and Do Not Track disable this counter.</p>
<p>Sharing settings and the download time in the Print room is separate, optional and off by default for new visitors. If you enable the checkbox by the download buttons, a download can show its design, ink, size, week start, weekend treatment, format and sheet in the public feed. The service records the time and updates rankings. Uncheck the box to stop sharing future downloads.</p>
<h2>Site statistics</h2>
<p>On openstationery.com we use Plausible at analytics.466920160.xyz to count page views, clicks to other sites and links to public files. It runs in a separate sandbox. We send page paths and link destinations without query strings or fragments. The editor’s generated files and shortlist exports are excluded.</p>
<p>Enable Global Privacy Control or Do Not Track to disable these statistics and public download sharing. The site still requests the pages and artwork you open. Hosting and analytics services receive network requests, including an IP address.</p>
<h2>Use it offline</h2>
<p>Download a copy of the <a href="{REPO}">repository</a> and open <code>docs/index.html</code>. Customisation and exports work locally without the activity service or analytics.</p>'''
    return f'''<div class="booktop"><div><div class="eyebrow">Open Stationery / {key}</div>
<h1>{heading}</h1><p>{lead}</p></div>{coil({'about':1,'protocol':2,'privacy':3}[key])}</div>
<article class="reading">{copy}</article>'''


def publish(site,items,metadata):
    templates={v['id']:v for v in json.loads((site/'templates.json').read_text())['templates']}
    for index,item in enumerate(items,1):
        slug=item['id']
        t=templates[slug]
        dest=site/t['href']
        dest.mkdir(exist_ok=True,parents=True)
        meta=metadata(items,item)
        (dest/'index.html').write_text(frame(meta,detail(t,templates,index),slug))
    for key in PAGES:
        dest=site/key
        dest.mkdir(exist_ok=True)
        (dest/'index.html').write_text(frame(metadata(items,None,key),article(key,templates)))
