"""Generate continuous single-line Open Helix icons, 10 single-ink outlined vector SVGs, PNGs, font CSS, and Brand Kit ZIP."""
import base64
import io
import math
import struct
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
BROWSER_DIR = HERE / 'browser'


def continuous_helix_path(
    samples: int = 360,
    rx: float = 3.55,
    ry_base: float = 7.4,
    ry_amp: float = 4.1,
    angle_deg: float = 20.0,
    wobble: float = 0.0,
) -> str:
    """Single continuous 5-loop ballpoint-pen Open Helix path with defined open start and end."""
    rot = math.radians(angle_deg)
    cos_r, sin_r = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(samples + 1):
        s = i / samples
        theta = s * 4.62 * math.tau + math.pi * 0.72
        cx = 6.6 + 18.6 * s
        ry = ry_base + ry_amp * math.sin(math.pi * s)
        if wobble:
            ry += wobble * math.sin(s * 17.3)
            cx += wobble * 0.35 * math.cos(s * 11.7)
        lx = rx * math.cos(theta)
        ly = ry * math.sin(theta)
        px = cx + lx * cos_r - ly * sin_r
        py = 16.0 + lx * sin_r + ly * cos_r
        pts.append((px, py))
    return f'M{pts[0][0]:.2f} {pts[0][1]:.2f}' + ''.join(f'L{x:.2f} {y:.2f}' for x, y in pts[1:])


MASTER_HELIX_D = continuous_helix_path()

# 10 optically-locked, single-ink brand lockups using Open Stationery's own SIL OFL bundled fonts.
VERSIONS = [
    dict(
        id='01', slug='cobalt-classic', name='Cobalt Classic',
        font_label='Cooper Bold Italic', fit='Hero · Cobalt · Editorial',
        bg='#073fce', fg='#fffdf4', helix='classic',
        parts=[('cooper-i', 'Open Stationery', 48.0, -1.5, 0.0)],
    ),
    dict(
        id='02', slug='swiss-grid', name='Swiss Grid',
        font_label='Inter Bold', fit='Minimal · Swiss · Planners',
        bg='#ffffff', fg='#111214', helix='swiss',
        parts=[('bold', 'Open Stationery', 44.0, -1.5, 0.0)],
    ),
    dict(
        id='03', slug='paper-terminal', name='Paper Terminal',
        font_label='IBM Plex Mono', fit='Console · Carriage · Fanfold',
        bg='#f4f3ee', fg='#16191d', helix='terminal',
        parts=[('mono', 'OPEN STATIONERY', 39.0, -0.78, -6.5)],
    ),
    dict(
        id='04', slug='didone-folio', name='Didone Folio',
        font_label='Bodoni Moda + Italic', fit='Bookplate · Folio · Literary',
        bg='#faf6ee', fg='#691b2e', helix='didone',
        parts=[('serif', 'OPEN', 41.0, 2.05, 0.0), ('italic', ' Stationery', 50.0, -0.6, 0.0)],
    ),
    dict(
        id='05', slug='heavy-poster', name='Heavy Poster',
        font_label='Archivo Black', fit='Posters · Brutalist · Bauhaus',
        bg='#ffd24c', fg='#0c0c0d', helix='heavy',
        parts=[('black', 'Open Stationery', 39.5, -1.4, 0.0)],
    ),
    dict(
        id='06', slug='railway-timetable', name='Railway Timetable',
        font_label='Barlow Condensed ExtraBold', fit='Day-train · Schedules · Transit',
        bg='#f5f7f3', fg='#0c593c', helix='timetable',
        parts=[('narrow', 'OPEN STATIONERY', 52.0, 3.9, 0.0)],
    ),
    dict(
        id='07', slug='sticker-press', name='Sticker Press',
        font_label='Bagel Fat One', fit='Off-duty · Playful · Weekend',
        bg='#fff7ea', fg='#e03c28', helix='sticker',
        parts=[('bounce', 'Open Stationery', 42.5, -0.2, 0.0)],
    ),
    dict(
        id='08', slug='ballpoint-note', name='Ballpoint Note',
        font_label='Kalam', fit='A5 Notebooks · Sidenote · Write-in',
        bg='#fcfbf6', fg='#1842b3', helix='pen',
        parts=[('pen', 'Open Stationery', 51.0, -0.4, 0.0)],
    ),
    dict(
        id='09', slug='blueprint-plotter', name='Blueprint Plotter',
        font_label='Inter Regular', fit='Blueprint 21 · Plotter · Forms',
        bg='#0b2b73', fg='#eef5ff', helix='blueprint',
        parts=[('sans', 'OPEN STATIONERY', 36.0, 3.06, -3.5)],
    ),
    dict(
        id='10', slug='riso-letterpress', name='Riso Letterpress',
        font_label='Cooper Bold', fit='Material · Risograph · Specimens',
        bg='#f6f1e6', fg='#073fce', helix='riso',
        parts=[('slab', 'Open Stationery', 46.5, -1.3, 0.0)],
    ),
]


def helix_elements(mode: str, fg: str, cutout: str) -> str:
    base = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if mode == 'classic':
        return f'<path d="{MASTER_HELIX_D}" {base} stroke="{fg}" stroke-width="1.9"/>'
    if mode == 'swiss':
        d = continuous_helix_path(rx=3.45, angle_deg=14.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.05"/>'
    if mode == 'terminal':
        return f'<path d="{MASTER_HELIX_D}" {base} stroke="{fg}" stroke-width="1.75" stroke-dasharray="0.45 2.4"/>'
    if mode == 'didone':
        d = continuous_helix_path(rx=3.7, angle_deg=22.0)
        return (
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="0.92"/>'
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.15" stroke-dasharray="13 29" stroke-dashoffset="4"/>'
        )
    if mode == 'heavy':
        d = continuous_helix_path(rx=3.55, ry_base=7.3, ry_amp=3.8, angle_deg=18.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.55"/>'
    if mode == 'timetable':
        d = continuous_helix_path(rx=2.7, ry_base=7.8, ry_amp=4.2, angle_deg=11.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.95"/>'
    if mode == 'sticker':
        d = continuous_helix_path(rx=3.6, ry_base=7.2, ry_amp=3.7, angle_deg=21.0)
        return (
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="3.45"/>'
            f'<path d="{d}" {base} stroke="{cutout}" stroke-width="1.05"/>'
        )
    if mode == 'pen':
        d = continuous_helix_path(rx=3.55, angle_deg=21.0, wobble=0.55)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.55"/>'
    if mode == 'blueprint':
        return (
            f'<g fill="none" stroke="{fg}" stroke-opacity="0.35" stroke-width="0.6" stroke-dasharray="1.5 1.5">'
            f'<line x1="0" y1="16" x2="32" y2="16"/><line x1="16" y1="1" x2="16" y2="31"/></g>'
            f'<path d="{MASTER_HELIX_D}" {base} stroke="{fg}" stroke-width="1.08"/>'
        )
    if mode == 'riso':
        return (
            f'<path d="{MASTER_HELIX_D}" {base} stroke="{fg}" stroke-opacity="0.28" stroke-width="2.1" transform="translate(1.6 0.95)"/>'
            f'<path d="{MASTER_HELIX_D}" {base} stroke="{fg}" stroke-width="2.1"/>'
        )
    raise ValueError(mode)


def outline_wordmark(parts, fg: str, target_w: float = 388.0):
    """Shape and outline text runs into crisp font-independent SVG paths normalized to target_w."""
    runs = []
    cursor_x = 0.0
    for font_key, text, size, tracking, word_adj in parts:
        glyphs, _, upem = shape(font_key, text)
        scale = size / upem
        chars = list(text)
        for idx, (gid, gx, gy) in enumerate(glyphs):
            d = outline(font_key, gid)
            if d:
                runs.append((d, cursor_x + gx * scale, -gy * scale, scale))
            if idx < len(glyphs) - 1:
                cursor_x += tracking
                if idx < len(chars) and chars[idx] == ' ':
                    cursor_x += word_adj
        _, adv, _ = shape(font_key, text)
        cursor_x += adv * scale
    norm = target_w / cursor_x if cursor_x > 0 else 1.0
    return '\n'.join(
        f'<path d="{d}" fill="{fg}" transform="translate({tx * norm:.2f} {ty * norm:.2f}) scale({sc * norm:.5f} {-sc * norm:.5f})"/>'
        for d, tx, ty, sc in runs
    )


def build_lockup_svg(v: dict, mono: bool = False, bg_fill: str | None = None, fg_override: str | None = None) -> str:
    fg = fg_override or ('#111214' if mono else v['fg'])
    cutout = bg_fill or ('#ffffff' if mono else v['bg'])
    bg_rect = f'<rect width="504" height="100" fill="{bg_fill}"/>\n' if bg_fill else ''
    mark_scale = 56.0 / 32.0
    mark_svg = helix_elements(v['helix'], fg, cutout)
    word_paths = outline_wordmark(v['parts'], fg, target_w=388.0)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 504 100" width="504" height="100" role="img" aria-label="Open Stationery — {escape(v["name"])}">\n'
        f'{bg_rect}'
        f'<g transform="translate(17 22) scale({mark_scale:.4f})">{mark_svg}</g>\n'
        f'<g transform="translate(90 65)">\n{word_paths}\n</g>\n'
        f'</svg>\n'
    )


def build_mark_svg(color: str, adaptive: bool = False, size: int | None = 512) -> str:
    dims = f' width="{size}" height="{size}"' if size else ''
    style = '\n<style>path{stroke:#073fce}@media(prefers-color-scheme:dark){path{stroke:#fbfbfa}}</style>' if adaptive else ''
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"{dims}>{style}\n'
        f'<path d="{MASTER_HELIX_D}" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'</svg>\n'
    )


def render_png(svg_path: Path, png_path: Path, width: int, bg: str | None = None):
    cmd = ['rsvg-convert', '-w', str(width)]
    if bg:
        cmd += ['-b', bg]
    cmd += [str(svg_path), '-o', str(png_path)]
    subprocess.run(cmd, check=True)


def write_ico_from_png(png_bytes: bytes, ico_path: Path):
    """Wrap a 32x32 PNG into a valid single-entry ICO container."""
    header = struct.pack('<HHH', 0, 1, 1)
    entry = struct.pack('<BBBBHHII', 32, 32, 0, 0, 1, 32, len(png_bytes), 22)
    ico_path.write_bytes(header + entry + png_bytes)


def build_site_icons():
    """Update favicon.svg, favicon.ico, apple-touch-icon.png, mark-light.svg, mark-dark.svg."""
    (BROWSER_DIR / 'favicon.svg').write_text(build_mark_svg('#073fce', adaptive=True, size=None))
    (BROWSER_DIR / 'mark-light.svg').write_text(build_mark_svg('#073fce', adaptive=False, size=None))
    (BROWSER_DIR / 'mark-dark.svg').write_text(build_mark_svg('#fbfbfa', adaptive=False, size=None))

    # Build 32x32 favicon.ico & 180x180 apple-touch-icon.png (cream mark on rounded cobalt square!)
    tmp_dir = ROOT / 'build'
    tmp_dir.mkdir(exist_ok=True)
    ico_svg = tmp_dir / '_favicon_32.svg'
    ico_svg.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<rect width="32" height="32" rx="6" fill="#073fce"/>'
        f'<g transform="translate(3.2 3.2) scale(0.8)">'
        f'<path d="{MASTER_HELIX_D}" fill="none" stroke="#fffdf4" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g></svg>'
    )
    ico_png = tmp_dir / '_favicon_32.png'
    render_png(ico_svg, ico_png, 32)
    write_ico_from_png(ico_png.read_bytes(), BROWSER_DIR / 'favicon.ico')

    apple_svg = tmp_dir / '_apple_180.svg'
    apple_svg.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<rect width="32" height="32" fill="#073fce"/>'
        f'<g transform="translate(3.8 3.8) scale(0.76)">'
        f'<path d="{MASTER_HELIX_D}" fill="none" stroke="#fffdf4" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g></svg>'
    )
    render_png(apple_svg, BROWSER_DIR / 'apple-touch-icon.png', 180)
    ico_svg.unlink(missing_ok=True)
    ico_png.unlink(missing_ok=True)
    apple_svg.unlink(missing_ok=True)


def build_brand_fonts_css() -> Path:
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
    out = BROWSER_DIR / 'brand-fonts.css'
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
the single-stroke Open Helix (drawn like testing a ballpoint pen on paper, with
a defined start and end) and the name "Open Stationery". Both adapt in single
ink across ten typographic voices—from Swiss grid and blueprint plotter to
Didone folio, risograph woodtype, and ballpoint handwriting—so the brand fits
effortlessly onto any template, article, or remix.

CONTENTS OF THIS KIT
- logos/   20 outlined vector SVGs (10 signature single-ink colour lockups +
           10 monochrome black lockups). Text is converted to vector paths—
           no fonts needed.
- marks/   Standalone continuous-line Open Helix SVGs & transparent hero lockups
           in Cobalt (#073fce), Ink (#111214), and White (#fffdf4).
- png/     High-resolution transparent PNGs (2000px wide) ready for blogs,
           Substack, Notion, slides, and social media.
- press/   Social covers and 1600x1280 studio desk mockups.
- LICENSE  Creative Commons Attribution 4.0 International (CC BY 4.0).

CORE PALETTE
- Cobalt Blue (Primary):  #073fce
- Warm Paper Stock:       #f4f3ee
- Cream Ink (on Cobalt):  #fffdf4
- Carbon Ink:             #111214
- Signal Gold Accent:     #ffd24c
- Vermilion Accent:       #e03c28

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

    # 1. Update unified site favicons & README marks to continuous single-line Open Helix
    build_site_icons()

    # 2. Generate 10 single-ink color + 10 mono outlined vector SVGs
    for v in VERSIONS:
        stem = f"{v['id']}-{v['slug']}"
        color_svg = LOGOS_DIR / f"{stem}.svg"
        mono_svg = LOGOS_DIR / f"{stem}-mono.svg"
        bg = v['bg'] if v['id'] in ('01', '05', '09') else None
        color_svg.write_text(build_lockup_svg(v, mono=False, bg_fill=bg))
        mono_svg.write_text(build_lockup_svg(v, mono=True, bg_fill=None))

    # 3. Transparent hero lockups & standalone Open Helix marks (SVG + PNG)
    hero = VERSIONS[0]
    for label, fg in [('cobalt', '#073fce'), ('white', '#fffdf4'), ('ink', '#111214')]:
        svg_file = MARKS_DIR / f"lockup-{label}.svg"
        svg_file.write_text(build_lockup_svg(hero, mono=False, bg_fill=None, fg_override=fg))
        render_png(svg_file, png_dir / f"openstationery-lockup-{label}.png", 2000)

        mark_svg = MARKS_DIR / f"open-helix-{label}.svg"
        mark_svg.write_text(build_mark_svg(fg))
        render_png(mark_svg, png_dir / f"open-helix-{label}.png", 1024)

    # 4. Subsetted WOFF2 CSS for live interactive /brand/ page
    css_path = build_brand_fonts_css()
    print(f"Wrote {css_path} ({css_path.stat().st_size // 1024} KB)")

    # 5. Complete downloadable ZIP bundle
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
