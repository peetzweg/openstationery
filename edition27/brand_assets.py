"""Generate outlined vector SVGs, PNGs, press mockups, subsetted font CSS, and ZIP for /brand/."""
import base64
import io
import json
import subprocess
import zipfile
from html import escape
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

from engine import FACES, HERE, ROOT, outline, shape

BRAND_DIR = ROOT / 'docs' / 'brand'
LOGOS_DIR = BRAND_DIR / 'logos'
MARKS_DIR = BRAND_DIR / 'marks'
PRESS_DIR = BRAND_DIR / 'press'

HELIX = [(6.4, 7.4), (11.2, 10.37), (16.0, 11.6), (20.8, 10.37), (25.6, 7.4)]

# 10 optically-locked brand lockups using Open Stationery's own SIL OFL bundled fonts.
VERSIONS = [
    dict(
        id='01', slug='cobalt-classic', name='Cobalt Classic',
        font_label='Cooper Bold Italic', fit='Hero · Cobalt · Editorial',
        bg='#073fce', fg='#fffdf4', accent='#fffdf4', helix='classic',
        parts=[('cooper-i', 'Open Stationery', 48.0, -1.5, 0.0, False)],
    ),
    dict(
        id='02', slug='swiss-grid', name='Swiss Grid',
        font_label='Inter Bold', fit='Minimal · Swiss · Planners',
        bg='#ffffff', fg='#111214', accent='#d9381e', helix='swiss',
        parts=[('bold', 'Open Stationery', 44.0, -1.5, 0.0, False)],
    ),
    dict(
        id='03', slug='paper-terminal', name='Paper Terminal',
        font_label='IBM Plex Mono', fit='Console · Carriage · Fanfold',
        bg='#f4f3ee', fg='#16191d', accent='#16191d', helix='terminal',
        parts=[('mono', 'OPEN STATIONERY', 39.0, -0.78, -6.5, False)],
    ),
    dict(
        id='04', slug='didone-folio', name='Didone Folio',
        font_label='Bodoni Moda + Italic', fit='Bookplate · Folio · Literary',
        bg='#faf6ee', fg='#691b2e', accent='#691b2e', helix='didone',
        parts=[('serif', 'OPEN', 41.0, 2.05, 0.0, False), ('italic', ' Stationery', 50.0, -0.6, 0.0, False)],
    ),
    dict(
        id='05', slug='heavy-poster', name='Heavy Poster',
        font_label='Archivo Black', fit='Posters · Brutalist · Bauhaus',
        bg='#ffd24c', fg='#0c0c0d', accent='#0c0c0d', helix='heavy',
        parts=[('black', 'Open Stationery', 39.5, -1.4, 0.0, False)],
    ),
    dict(
        id='06', slug='railway-timetable', name='Railway Timetable',
        font_label='Barlow Condensed ExtraBold', fit='Day-train · Schedules · Transit',
        bg='#f5f7f3', fg='#0c593c', accent='#0c593c', helix='timetable',
        parts=[('narrow', 'OPEN STATIONERY', 52.0, 3.9, 0.0, False)],
    ),
    dict(
        id='07', slug='sticker-press', name='Sticker Press',
        font_label='Bagel Fat One', fit='Off-duty · Playful · Weekend',
        bg='#fff7ea', fg='#073fce', accent='#ff5a26', helix='sticker',
        parts=[('bounce', 'Open ', 42.5, -0.2, 0.0, False), ('bounce', 'Stationery', 42.5, -0.2, 0.0, True)],
    ),
    dict(
        id='08', slug='ballpoint-note', name='Ballpoint Note',
        font_label='Kalam', fit='A5 Notebooks · Sidenote · Write-in',
        bg='#fcfbf6', fg='#1842b3', accent='#1842b3', helix='pen',
        parts=[('pen', 'Open Stationery', 51.0, -0.4, 0.0, False)],
    ),
    dict(
        id='09', slug='blueprint-plotter', name='Blueprint Plotter',
        font_label='Inter Regular', fit='Blueprint 21 · Plotter · Forms',
        bg='#0b2b73', fg='#eef5ff', accent='#eef5ff', helix='blueprint',
        parts=[('sans', 'OPEN STATIONERY', 36.0, 3.06, -3.5, False)],
    ),
    dict(
        id='10', slug='riso-letterpress', name='Riso Letterpress',
        font_label='Cooper Bold', fit='Material · Risograph · Specimens',
        bg='#f6f1e6', fg='#073fce', accent='#e03c28', helix='riso',
        parts=[('slab', 'Open ', 46.5, -1.3, 0.0, False), ('slab', 'Stationery', 46.5, -1.3, 0.0, True)],
    ),
]


def helix_elements(mode: str, fg: str, accent: str, cutout: str, mono: bool) -> str:
    rot = lambda cx, a=20: f'rotate({a} {cx} 16)'
    if mode == 'classic':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.7" ry="{ry}" transform="{rot(cx)}"/>' for cx, ry in HELIX)
        return f'<g fill="none" stroke="{fg}" stroke-width="1.85">{body}</g>'
    if mode == 'swiss':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.55" ry="{ry}" transform="{rot(cx, 14)}"/>' for cx, ry in HELIX)
        return f'<g fill="none" stroke="{fg}" stroke-width="2.05">{body}</g>'
    if mode == 'terminal':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.7" ry="{ry}" transform="{rot(cx)}"/>' for cx, ry in HELIX)
        return f'<g fill="none" stroke="{fg}" stroke-width="1.7" stroke-linecap="round" stroke-dasharray="0.4 2.25">{body}</g>'
    if mode == 'didone':
        thin = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.8" ry="{ry}" transform="{rot(cx, 22)}"/>' for cx, ry in HELIX)
        thick = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.5" ry="{ry - 0.4:.2f}" transform="{rot(cx, 22)}"/>' for cx, ry in HELIX)
        return (
            f'<g fill="none" stroke="{fg}" stroke-width="0.9">{thin}</g>'
            f'<g fill="none" stroke="{fg}" stroke-width="2.15" stroke-dasharray="14 28" stroke-dashoffset="4">{thick}</g>'
        )
    if mode == 'heavy':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.6" ry="{ry - 0.3:.2f}" transform="{rot(cx, 18)}"/>' for cx, ry in HELIX)
        return f'<g fill="none" stroke="{fg}" stroke-width="2.55">{body}</g>'
    if mode == 'timetable':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="2.75" ry="{ry * 1.03:.2f}" transform="{rot(cx, 11)}"/>' for cx, ry in HELIX)
        return f'<g fill="none" stroke="{fg}" stroke-width="1.95">{body}</g>'
    if mode == 'sticker':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.7" ry="{ry - 0.5:.2f}" transform="{rot(cx, 21)}"/>' for cx, ry in HELIX)
        return (
            f'<g fill="none" stroke="{fg}" stroke-width="3.45">{body}</g>'
            f'<g fill="none" stroke="{cutout}" stroke-width="1.05">{body}</g>'
        )
    if mode == 'pen':
        jitter = [(6.3, 7.6, 22), (11.1, 10.1, 18), (16.2, 11.7, 21), (20.7, 10.5, 19), (25.4, 7.2, 23)]
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.6" ry="{ry}" transform="rotate({a} {cx} 16)"/>' for cx, ry, a in jitter)
        return (
            f'<g fill="none" stroke="{fg}" stroke-width="1.55" stroke-linecap="round">'
            f'<path d="M1.5 22.5 Q3.8 19.2 5.4 16.4"/>{body}<path d="M27.6 15.2 Q30.2 12.2 32.5 11.4"/></g>'
        )
    if mode == 'blueprint':
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.7" ry="{ry}" transform="{rot(cx)}"/>' for cx, ry in HELIX)
        return (
            f'<g fill="none" stroke="{fg}" stroke-opacity="0.35" stroke-width="0.6" stroke-dasharray="1.5 1.5">'
            f'<line x1="0" y1="16" x2="32" y2="16"/><line x1="16" y1="1" x2="16" y2="31"/></g>'
            f'<g fill="none" stroke="{fg}" stroke-width="1.05">{body}</g>'
        )
    if mode == 'riso':
        c2 = fg if mono else accent
        op = '0.32' if mono else '0.82'
        body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.7" ry="{ry}" transform="{rot(cx)}"/>' for cx, ry in HELIX)
        return (
            f'<g fill="none" stroke="{c2}" stroke-opacity="{op}" stroke-width="2.1" transform="translate(1.7 1.0)">{body}</g>'
            f'<g fill="none" stroke="{fg}" stroke-width="2.1">{body}</g>'
        )
    raise ValueError(mode)


def outline_wordmark(parts, fg: str, accent: str, mono: bool, target_w: float = 388.0):
    """Shape and outline text runs into crisp font-independent SVG paths normalized to target_w."""
    runs = []
    cursor_x = 0.0
    for font_key, text, size, tracking, word_adj, use_accent in parts:
        color = fg if (mono or not use_accent) else accent
        # Shape character-by-character when tracking/word_adj is non-zero to preserve exact spacing
        glyphs, _, upem = shape(font_key, text)
        scale = size / upem
        # Check characters for spaces so word_adj applies cleanly
        chars = list(text)
        # Re-shape per glyph with kerning from shape()
        for idx, (gid, gx, gy) in enumerate(glyphs):
            d = outline(font_key, gid)
            if d:
                tx = cursor_x + gx * scale
                ty = -gy * scale
                runs.append((d, tx, ty, scale, color))
            # Advance tracking after each glyph except last
            if idx < len(glyphs) - 1:
                cursor_x += tracking
                if idx < len(chars) and chars[idx] == ' ':
                    cursor_x += word_adj
        # Total advance from HarfBuzz
        _, adv, _ = shape(font_key, text)
        cursor_x += adv * scale
    norm = target_w / cursor_x if cursor_x > 0 else 1.0
    path_tags = []
    for d, tx, ty, sc, color in runs:
        s = sc * norm
        path_tags.append(
            f'<path d="{d}" fill="{color}" transform="translate({tx * norm:.2f} {ty * norm:.2f}) scale({s:.5f} {-s:.5f})"/>'
        )
    return '\n'.join(path_tags)


def build_lockup_svg(v: dict, mono: bool = False, bg_fill: str | None = None, fg_override: str | None = None) -> str:
    fg = fg_override or ('#111214' if mono else v['fg'])
    accent = fg if (mono or fg_override) else v['accent']
    cutout = bg_fill or ('#ffffff' if mono else v['bg'])
    # Canvas: 504 x 100, optically centered 472 x 68 lockup (padding 16px all around)
    # Mark slot: x=16..74 (58x58 centered at y=50), wordmark: x=90..478 (388px wide, baseline y=65)
    bg_rect = f'<rect width="504" height="100" fill="{bg_fill}"/>\n' if bg_fill else ''
    mark_scale = 56.0 / 32.0
    mark_svg = helix_elements(v['helix'], fg, accent, cutout, mono or bool(fg_override))
    word_paths = outline_wordmark(v['parts'], fg, accent, mono or bool(fg_override), target_w=388.0)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 504 100" width="504" height="100" role="img" aria-label="Open Stationery — {escape(v["name"])}">\n'
        f'{bg_rect}'
        f'<g transform="translate(17 22) scale({mark_scale:.4f})">{mark_svg}</g>\n'
        f'<g transform="translate(90 65)">\n{word_paths}\n</g>\n'
        f'</svg>\n'
    )


def build_mark_svg(color: str) -> str:
    body = ''.join(f'<ellipse cx="{cx}" cy="16" rx="3.7" ry="{ry}" transform="rotate(20 {cx} 16)"/>' for cx, ry in HELIX)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512" role="img" aria-label="Open Stationery Open Helix mark">\n'
        f'<g fill="none" stroke="{color}" stroke-width="1.85">{body}</g>\n'
        f'</svg>\n'
    )


def render_png(svg_path: Path, png_path: Path, width: int):
    subprocess.run(
        ['rsvg-convert', '-w', str(width), str(svg_path), '-o', str(png_path)],
        check=True,
    )


def build_brand_fonts_css() -> Path:
    """Create subsetted WOFF2 stylesheet for the live Amo-style morphing stage on /brand/."""
    font_map = {
        'BrandCooperItalic': FACES['cooper-i'],
        'BrandCooperBold': FACES['slab'],
        'BrandInterRegular': FACES['sans'],
        'BrandInterBold': FACES['bold'],
        'BrandPlexMono': FACES['mono'],
        'BrandBodoni': FACES['serif'],
        'BrandBodoniItalic': FACES['italic'],
        'BrandArchivoBlack': FACES['black'],
        'BrandBarlowCondensed': FACES['narrow'],
        'BrandBagelFat': FACES['bounce'],
        'BrandKalam': FACES['pen'],
    }
    subset_text = "Open Stationery OPEN STATIONERY open stationery 0123456789·—–-/[]:.+&*"
    rules = []
    for family, path in font_map.items():
        font = TTFont(path)
        opts = Options()
        opts.layout_features = ['kern', 'liga']
        opts.hinting = False
        sub = Subsetter(options=opts)
        sub.populate(text=subset_text)
        sub.subset(font)
        font.flavor = 'woff2'
        buf = io.BytesIO()
        font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode('ascii')
        rules.append(
            f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{b64}) format('woff2');font-display:block}}"
        )
    out = HERE / 'browser' / 'brand-fonts.css'
    out.write_text('\n'.join(rules) + '\n')
    return out


PRESS_README = """OPEN STATIONERY — BRAND & PRESS KIT
====================================
https://openstationery.com/brand/

WHAT IS OPEN STATIONERY?
Open Stationery is an open-source library of printable 2027 calendars, planners,
A5 notebook inserts, and everyday writing paper. Everything runs locally in the
browser with no account or file upload: choose paper size (A5–A0, US Letter,
Legal, Tabloid, ARCH C/D), ink, language (10 print languages), and week start
(Monday or Sunday), then export crisp vector PDF or SVG.

DESIGN PHILOSOPHY
Open Stationery is an open, playful, adaptive brand. Rather than locking every
page to one rigid corporate look, the identity lives in just two invariants:
the 5-loop Open Helix mark (inspired by testing a ballpoint pen on paper) and
the name "Open Stationery". Both adapt across ten typographic styles—from Swiss
grid and blueprint plotter to Didone folio, risograph woodtype, and ballpoint
handwriting—so the brand fits effortlessly onto any template, article, or remix.

CONTENTS OF THIS KIT
- logos/   20 outlined vector SVGs (10 signature colour lockups + 10 single-ink
           monochrome lockups). Text is converted to vector paths—no fonts needed.
- marks/   Standalone Open Helix SVGs in Cobalt (#073fce), Ink (#111214), and
           White (#fffdf4).
- png/     High-resolution transparent PNGs (2000px wide) ready for blogs,
           Substack, Notion, slides, and social media.
- LICENSE  Creative Commons Attribution 4.0 International (CC BY 4.0).

CORE PALETTE
- Cobalt Blue (Primary):  #073fce
- Warm Paper Stock:       #f4f3ee
- Cream Ink (on Cobalt):  #fffdf4
- Carbon Ink:             #111214
- Signal Gold Accent:     #ffd24c
- Vermilion Riso Accent:  #e03c28

CREDIT & LICENSE
Original templates and brand assets are shared under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Software is MIT licensed.
Credit: "Open Stationery (https://openstationery.com), CC BY 4.0."
"""


def main():
    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    MARKS_DIR.mkdir(parents=True, exist_ok=True)
    PRESS_DIR.mkdir(parents=True, exist_ok=True)
    png_dir = BRAND_DIR / 'png'
    png_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate 10 color + 10 single-ink outlined vector SVGs
    for v in VERSIONS:
        stem = f"{v['id']}-{v['slug']}"
        color_svg = LOGOS_DIR / f"{stem}.svg"
        mono_svg = LOGOS_DIR / f"{stem}-mono.svg"
        # For dark-ground lockups (01 Cobalt, 09 Blueprint), include crisp card background in color SVG
        # while keeping transparent mono SVG + dedicated transparent cobalt/white hero lockups!
        bg = v['bg'] if v['id'] in ('01', '05', '09') else None
        color_svg.write_text(build_lockup_svg(v, mono=False, bg_fill=bg))
        mono_svg.write_text(build_lockup_svg(v, mono=True, bg_fill=None))

    # Dedicated transparent hero lockups (Cobalt Classic in cobalt, white, and ink)
    hero = VERSIONS[0]
    for label, fg in [('cobalt', '#073fce'), ('white', '#fffdf4'), ('ink', '#111214')]:
        svg_file = MARKS_DIR / f"lockup-{label}.svg"
        svg_file.write_text(build_lockup_svg(hero, mono=False, bg_fill=None, fg_override=fg))
        render_png(svg_file, png_dir / f"openstationery-lockup-{label}.png", 2000)

    # 2. Standalone Open Helix marks (SVG + 1024px transparent PNG)
    for label, color in [('cobalt', '#073fce'), ('white', '#fffdf4'), ('ink', '#111214')]:
        mark_svg = MARKS_DIR / f"open-helix-{label}.svg"
        mark_svg.write_text(build_mark_svg(color))
        render_png(mark_svg, png_dir / f"open-helix-{label}.png", 1024)

    # 3. Subsetted WOFF2 CSS for live interactive /brand/ page
    css_path = build_brand_fonts_css()
    print(f"Wrote {css_path} ({css_path.stat().st_size // 1024} KB)")

    # 4. Complete downloadable ZIP bundle
    zip_path = BRAND_DIR / 'openstationery-brand-kit.zip'
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr('README.txt', PRESS_README)
        zf.write(ROOT / 'LICENSES' / 'CC-BY-4.0.txt', 'LICENSE-CC-BY-4.0.txt')
        for p in sorted(LOGOS_DIR.glob('*.svg')):
            zf.write(p, f'logos/{p.name}')
        for p in sorted(MARKS_DIR.glob('*.svg')):
            zf.write(p, f'marks/{p.name}')
        for p in sorted(png_dir.glob('*.png')):
            zf.write(p, f'png/{p.name}')
        if (ROOT / 'docs' / 'stationery-2027.png').exists():
            zf.write(ROOT / 'docs' / 'stationery-2027.png', 'press/openstationery-og-cover.png')
        if (ROOT / 'docs' / 'cards' / 'page-brand.jpg').exists():
            zf.write(ROOT / 'docs' / 'cards' / 'page-brand.jpg', 'press/openstationery-brand-cover.jpg')
        for p in sorted(PRESS_DIR.glob('*.jpg')):
            zf.write(p, f'press/{p.name}')
    print(f"Wrote {zip_path} ({zip_path.stat().st_size // 1024} KB)")


if __name__ == '__main__':
    main()
