"""Generate continuous single-line Open Helix icons, 20 single-ink outlined vector SVGs,
transparent animated README hero SVGs (light + dark), PNGs, font CSS, and Brand Kit ZIP."""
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
    samples: int = 240,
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


MASTER_HELIX_D = continuous_helix_path(samples=320)
COMPACT_HELIX_D = continuous_helix_path(samples=140)

# 20 optically-locked, single-ink brand voices (transparent/white friendly, all SIL OFL bundled fonts).
# Each entry: id, slug, name, font_label, fit, helix, stroke_only (bool), parts
VERSIONS = [
    dict(id='01', slug='cobalt-classic', name='Cobalt Classic', font_label='Cooper Bold Italic',
         fit='Hero · Editorial', helix='classic', stroke_only=False,
         parts=[('cooper-i', 'Open Stationery', 48.0, -1.5, 0.0)]),
    dict(id='02', slug='swiss-grid', name='Swiss Grid', font_label='Inter Bold',
         fit='Minimal · Planners', helix='swiss', stroke_only=False,
         parts=[('bold', 'Open Stationery', 44.0, -1.5, 0.0)]),
    dict(id='03', slug='paper-terminal', name='Paper Terminal', font_label='IBM Plex Mono',
         fit='Console · Carriage', helix='terminal', stroke_only=False,
         parts=[('mono', 'OPEN STATIONERY', 39.0, -0.78, -6.5)]),
    dict(id='04', slug='didone-folio', name='Didone Folio', font_label='Bodoni Moda + Italic',
         fit='Bookplate · Literary', helix='didone', stroke_only=False,
         parts=[('serif', 'OPEN', 41.0, 2.05, 0.0), ('italic', ' Stationery', 50.0, -0.6, 0.0)]),
    dict(id='05', slug='heavy-poster', name='Heavy Poster', font_label='Archivo Black',
         fit='Posters · Bauhaus', helix='heavy', stroke_only=False,
         parts=[('black', 'Open Stationery', 39.5, -1.4, 0.0)]),
    dict(id='06', slug='railway-timetable', name='Railway Timetable', font_label='Barlow Condensed',
         fit='Day-train · Transit', helix='timetable', stroke_only=False,
         parts=[('narrow', 'OPEN STATIONERY', 52.0, 3.9, 0.0)]),
    dict(id='07', slug='sticker-press', name='Sticker Press', font_label='Bagel Fat One',
         fit='Off-duty · Playful', helix='sticker', stroke_only=False,
         parts=[('bounce', 'Open Stationery', 42.5, -0.2, 0.0)]),
    dict(id='08', slug='ballpoint-note', name='Ballpoint Note', font_label='Kalam',
         fit='A5 Notebooks · Write-in', helix='pen', stroke_only=False,
         parts=[('pen', 'Open Stationery', 51.0, -0.4, -5.0)]),
    dict(id='09', slug='blueprint-plotter', name='Blueprint Plotter', font_label='Inter Regular',
         fit='Blueprint 21 · Forms', helix='blueprint', stroke_only=False,
         parts=[('sans', 'OPEN STATIONERY', 36.0, 3.06, -3.5)]),
    dict(id='10', slug='riso-letterpress', name='Riso Letterpress', font_label='Cooper Bold',
         fit='Material · Risograph', helix='riso', stroke_only=False,
         parts=[('slab', 'Open Stationery', 46.5, -1.3, 0.0)]),
    dict(id='11', slug='hollow-poster', name='Hollow Poster', font_label='Archivo Black Outline',
         fit='Wireframe · Display', helix='ribbon', stroke_only=True,
         parts=[('black', 'OPEN STATIONERY', 37.5, -0.6, 0.0)]),
    dict(id='12', slug='italic-bookplate', name='Italic Bookplate', font_label='Bodoni Moda Italic',
         fit='Journal · Literary', helix='gossamer', stroke_only=False,
         parts=[('italic', 'Open Stationery', 50.0, -0.7, 0.0)]),
    dict(id='13', slug='lowercase-swiss', name='Lowercase Swiss', font_label='Inter Bold Lower',
         fit='Modern · Clean', helix='compact', stroke_only=False,
         parts=[('bold', 'open stationery', 46.0, -1.8, 0.0)]),
    dict(id='14', slug='typewriter-code', name='Typewriter Code', font_label='IBM Plex Mono Lower',
         fit='Terminal · Index', helix='dashed', stroke_only=False,
         parts=[('mono', 'open_stationery', 40.0, -0.8, 0.0)]),
    dict(id='15', slug='stencil-timetable', name='Stencil Timetable', font_label='Barlow Outline',
         fit='Architectural · Draft', helix='narrow-thin', stroke_only=True,
         parts=[('narrow', 'OPEN STATIONERY', 52.0, 3.9, 0.0)]),
    dict(id='16', slug='bubble-outline', name='Bubble Outline', font_label='Bagel Fat Outline',
         fit='Zine · Stamp', helix='double-fine', stroke_only=True,
         parts=[('bounce', 'Open Stationery', 42.5, -0.2, 0.0)]),
    dict(id='17', slug='woodtype-caps', name='Woodtype Caps', font_label='Cooper Bold Caps',
         fit='Broadsheet · Press', helix='woodcut', stroke_only=False,
         parts=[('slab', 'OPEN STATIONERY', 41.0, -0.9, 0.0)]),
    dict(id='18', slug='micro-index', name='Micro Index', font_label='Inter Regular Tracked',
         fit='Index · Specimen', helix='hairline', stroke_only=False,
         parts=[('sans', 'OPEN · STATIONERY', 33.0, 2.7, -2.5)]),
    dict(id='19', slug='notebook-caps', name='Notebook Caps', font_label='Kalam Caps',
         fit='Sketch · Margin', helix='sketch2', stroke_only=False,
         parts=[('pen', 'OPEN STATIONERY', 44.0, 0.4, -2.0)]),
    dict(id='20', slug='roman-inscription', name='Roman Inscription', font_label='Bodoni Moda Caps',
         fit='Classic · Colophon', helix='didone', stroke_only=False,
         parts=[('serif', 'OPEN STATIONERY', 41.0, 2.2, 0.0)]),
]

# Symmetrical ramp-up -> max speed (80ms) -> ramp-down -> calm 1.8s hero rest (total 6.85s seamless loop!)
RAMP_DURATIONS_MS = [
    1800,  # 01 Cobalt Classic (hero breath)
     460,  # 02
     340,  # 03
     250,  # 04
     190,  # 05
     145,  # 06
     115,  # 07
      95,  # 08
      85,  # 09
      80,  # 10 (peak speed)
      80,  # 11 (peak speed)
      85,  # 12
      95,  # 13
     115,  # 14
     145,  # 15
     190,  # 16
     250,  # 17
     340,  # 18
     460,  # 19
     620,  # 20 (settles smoothly back into 01!)
]


def helix_elements(mode: str, fg: str, compact: bool = False) -> str:
    n = 140 if compact else 240
    base = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    d_std = COMPACT_HELIX_D if compact else MASTER_HELIX_D
    if mode == 'classic':
        return f'<path d="{d_std}" {base} stroke="{fg}" stroke-width="1.9"/>'
    if mode == 'swiss':
        d = continuous_helix_path(samples=n, rx=3.45, angle_deg=14.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.05"/>'
    if mode == 'terminal':
        return f'<path d="{d_std}" {base} stroke="{fg}" stroke-width="1.75" stroke-dasharray="0.45 2.4"/>'
    if mode == 'didone':
        d = continuous_helix_path(samples=n, rx=3.7, angle_deg=22.0)
        return (
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="0.92"/>'
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.15" stroke-dasharray="13 29" stroke-dashoffset="4"/>'
        )
    if mode == 'heavy':
        d = continuous_helix_path(samples=n, rx=3.55, ry_base=7.3, ry_amp=3.8, angle_deg=18.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.55"/>'
    if mode == 'timetable':
        d = continuous_helix_path(samples=n, rx=2.7, ry_base=7.8, ry_amp=4.2, angle_deg=11.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.95"/>'
    if mode == 'sticker':
        d = continuous_helix_path(samples=n, rx=3.6, ry_base=7.2, ry_amp=3.7, angle_deg=21.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.85"/>'
    if mode == 'pen':
        d = continuous_helix_path(samples=n, rx=3.55, angle_deg=21.0, wobble=0.55)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.55"/>'
    if mode == 'blueprint':
        return (
            f'<g fill="none" stroke="{fg}" stroke-opacity="0.35" stroke-width="0.6" stroke-dasharray="1.5 1.5">'
            f'<line x1="0" y1="16" x2="32" y2="16"/><line x1="16" y1="1" x2="16" y2="31"/></g>'
            f'<path d="{d_std}" {base} stroke="{fg}" stroke-width="1.08"/>'
        )
    if mode == 'riso':
        return (
            f'<path d="{d_std}" {base} stroke="{fg}" stroke-opacity="0.28" stroke-width="2.1" transform="translate(1.6 0.95)"/>'
            f'<path d="{d_std}" {base} stroke="{fg}" stroke-width="2.1"/>'
        )
    if mode == 'ribbon':
        d = continuous_helix_path(samples=n, rx=3.55, angle_deg=18.0)
        return (
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="0.95" transform="translate(-0.55 -0.45)"/>'
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="0.95" transform="translate(0.55 0.45)"/>'
        )
    if mode == 'gossamer':
        d = continuous_helix_path(samples=n, rx=3.8, angle_deg=25.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="0.95"/>'
    if mode == 'compact':
        d = continuous_helix_path(samples=n, rx=3.3, ry_base=6.8, ry_amp=3.6, angle_deg=15.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.25"/>'
    if mode == 'dashed':
        return f'<path d="{d_std}" {base} stroke="{fg}" stroke-width="1.65" stroke-dasharray="2.4 2.1"/>'
    if mode == 'narrow-thin':
        d = continuous_helix_path(samples=n, rx=2.7, ry_base=7.8, ry_amp=4.2, angle_deg=11.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.05"/>'
    if mode == 'double-fine':
        d = continuous_helix_path(samples=n, rx=3.6, ry_base=7.2, ry_amp=3.7, angle_deg=21.0)
        return (
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.15" transform="translate(-0.5 0)"/>'
            f'<path d="{d}" {base} stroke="{fg}" stroke-width="1.15" transform="translate(0.5 0)"/>'
        )
    if mode == 'woodcut':
        d = continuous_helix_path(samples=n, rx=3.5, angle_deg=16.0)
        return f'<path d="{d}" {base} stroke="{fg}" stroke-width="2.4"/>'
    if mode == 'hairline':
        return f'<path d="{d_std}" {base} stroke="{fg}" stroke-width="0.85"/>'
    if mode == 'sketch2':
        d1 = continuous_helix_path(samples=n, rx=3.55, angle_deg=21.0, wobble=0.55)
        d2 = continuous_helix_path(samples=n, rx=3.45, angle_deg=19.0, wobble=0.45)
        return (
            f'<path d="{d1}" {base} stroke="{fg}" stroke-width="1.35"/>'
            f'<path d="{d2}" {base} stroke="{fg}" stroke-opacity="0.45" stroke-width="0.95" transform="translate(0.6 0.4)"/>'
        )
    raise ValueError(mode)


def outline_wordmark(parts, fg: str, stroke_only: bool = False, target_w: float = 388.0) -> str:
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
    tags = []
    for d, tx, ty, sc in runs:
        s = sc * norm
        if stroke_only:
            sw = 1.45 / s
            tags.append(
                f'<path d="{d}" fill="none" stroke="{fg}" stroke-width="{sw:.1f}" stroke-linejoin="round" '
                f'transform="translate({tx * norm:.2f} {ty * norm:.2f}) scale({s:.5f} {-s:.5f})"/>'
            )
        else:
            tags.append(
                f'<path d="{d}" fill="{fg}" transform="translate({tx * norm:.2f} {ty * norm:.2f}) scale({s:.5f} {-s:.5f})"/>'
            )
    return '\n'.join(tags)


def build_lockup_group(v: dict, fg: str, compact: bool = False) -> str:
    mark_scale = 56.0 / 32.0
    mark_svg = helix_elements(v['helix'], fg, compact=compact)
    word_paths = outline_wordmark(v['parts'], fg, stroke_only=v['stroke_only'], target_w=388.0)
    return (
        f'<g transform="translate(17 22) scale({mark_scale:.4f})">{mark_svg}</g>'
        f'<g transform="translate(90 65)">{word_paths}</g>'
    )


def build_lockup_svg(v: dict, fg: str = '#073fce') -> str:
    body = build_lockup_group(v, fg, compact=False)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 504 100" width="504" height="100" '
        f'role="img" aria-label="Open Stationery — {escape(v["name"])}">\n{body}\n</svg>\n'
    )


def build_animated_readme_svg(fg: str, title: str) -> str:
    """Self-contained transparent animated SVG cycling all 20 voices with ramp-up -> max -> ramp-down."""
    total = sum(RAMP_DURATIONS_MS)
    dur_s = total / 1000.0
    css_lines = [f'.v{{opacity:0;animation-duration:{dur_s:.3f}s;animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}']
    cursor = 0
    groups = []
    for idx, (v, ms) in enumerate(zip(VERSIONS, RAMP_DURATIONS_MS)):
        p0 = (cursor / total) * 100.0
        p1 = ((cursor + ms) / total) * 100.0
        cursor += ms
        if idx == 0:
            css_lines.append(f'@keyframes f0{{0%{{opacity:1}}{p1:.3f}%{{opacity:0}}100%{{opacity:0}}}}')
            css_lines.append('.v0{opacity:1;animation-name:f0}')
        else:
            css_lines.append(f'@keyframes f{idx}{{0%{{opacity:0}}{p0:.3f}%{{opacity:1}}{p1:.3f}%{{opacity:0}}100%{{opacity:0}}}}')
            css_lines.append(f'.v{idx}{{animation-name:f{idx}}}')
        groups.append(f'<g class="v v{idx}">{build_lockup_group(v, fg, compact=True)}</g>')
    css_lines.append('@media(prefers-reduced-motion:reduce){.v{animation:none;opacity:0}.v0{opacity:1}}')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="14 14 472 74" width="472" height="74" role="img" aria-label="{escape(title)}">\n'
        f'<style>{"".join(css_lines)}</style>\n'
        + '\n'.join(groups)
        + '\n</svg>\n'
    )


def build_mark_svg(color: str, adaptive: bool = False, size: int | None = 512) -> str:
    dims = f' width="{size}" height="{size}"' if size else ''
    style = '\n<style>path{stroke:#073fce}@media(prefers-color-scheme:dark){path{stroke:#fbfbfa}}</style>' if adaptive else ''
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"{dims}>{style}\n'
        f'<path d="{MASTER_HELIX_D}" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>\n'
        f'</svg>\n'
    )


def render_png(svg_path: Path, png_path: Path, width: int):
    subprocess.run(['rsvg-convert', '-w', str(width), str(svg_path), '-o', str(png_path)], check=True)


def write_ico_from_png(png_bytes: bytes, ico_path: Path):
    header = struct.pack('<HHH', 0, 1, 1)
    entry = struct.pack('<BBBBHHII', 32, 32, 0, 0, 1, 32, len(png_bytes), 22)
    ico_path.write_bytes(header + entry + png_bytes)


def build_site_icons():
    (BROWSER_DIR / 'favicon.svg').write_text(build_mark_svg('#073fce', adaptive=True, size=None))
    (BROWSER_DIR / 'mark-light.svg').write_text(build_mark_svg('#073fce', adaptive=False, size=None))
    (BROWSER_DIR / 'mark-dark.svg').write_text(build_mark_svg('#fbfbfa', adaptive=False, size=None))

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
    subset_text = "Open Stationery OPEN STATIONERY open stationery 0123456789·—–-/[]:.+&*_"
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
page to one rigid corporate font, the identity lives in just two invariants:
the continuous single-stroke Open Helix (drawn like testing a ballpoint pen on
paper, with a defined start and end) and the name "Open Stationery". Both adapt
on transparent backgrounds across twenty typographic voices so the brand fits
effortlessly onto any template, article, or remix.

CONTENTS OF THIS KIT
- logos/   40 transparent outlined vector SVGs (20 Cobalt #073fce + 20 Carbon
           Ink #111214). Text is converted to vector paths—no fonts needed.
- marks/   Standalone continuous-line Open Helix SVGs, transparent hero lockups,
           and animated transparent README hero SVGs (light & dark).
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

    # 1. Update unified site favicons & README marks
    build_site_icons()

    # 2. Generate 20 transparent Cobalt + 20 transparent Carbon Ink outlined vector SVGs
    for old in LOGOS_DIR.glob('*.svg'):
        old.unlink()
    for v in VERSIONS:
        stem = f"{v['id']}-{v['slug']}"
        (LOGOS_DIR / f"{stem}.svg").write_text(build_lockup_svg(v, fg='#073fce'))
        (LOGOS_DIR / f"{stem}-mono.svg").write_text(build_lockup_svg(v, fg='#111214'))

    # 3. Animated transparent README hero SVGs (light Cobalt + dark Chalk!)
    light_anim = BRAND_DIR / 'readme-hero-light.svg'
    dark_anim = BRAND_DIR / 'readme-hero-dark.svg'
    light_anim.write_text(build_animated_readme_svg('#073fce', 'Open Stationery — Adaptive Brand Identity'))
    dark_anim.write_text(build_animated_readme_svg('#fbfbfa', 'Open Stationery — Adaptive Brand Identity'))
    print(f"Wrote animated README SVGs: light={light_anim.stat().st_size // 1024} KB, dark={dark_anim.stat().st_size // 1024} KB")

    # 4. Transparent hero lockups & standalone Open Helix marks (SVG + PNG)
    hero = VERSIONS[0]
    for label, fg in [('cobalt', '#073fce'), ('white', '#fffdf4'), ('ink', '#111214')]:
        svg_file = MARKS_DIR / f"lockup-{label}.svg"
        svg_file.write_text(build_lockup_svg(hero, fg=fg))
        render_png(svg_file, png_dir / f"openstationery-lockup-{label}.png", 2000)

        mark_svg = MARKS_DIR / f"open-helix-{label}.svg"
        mark_svg.write_text(build_mark_svg(fg))
        render_png(mark_svg, png_dir / f"open-helix-{label}.png", 1024)

    # 5. Subsetted WOFF2 CSS for live /brand/ page
    css_path = build_brand_fonts_css()
    print(f"Wrote {css_path} ({css_path.stat().st_size // 1024} KB)")

    # 6. Complete downloadable ZIP bundle
    zip_path = BRAND_DIR / 'openstationery-brand-kit.zip'
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr('README.txt', PRESS_README)
        zf.write(ROOT / 'LICENSES' / 'CC-BY-4.0.txt', 'LICENSE-CC-BY-4.0.txt')
        for p in sorted(LOGOS_DIR.glob('*.svg')):
            zf.write(p, f'logos/{p.name}')
        for p in sorted(MARKS_DIR.glob('*.svg')):
            zf.write(p, f'marks/{p.name}')
        zf.write(light_anim, 'marks/readme-hero-light.svg')
        zf.write(dark_anim, 'marks/readme-hero-dark.svg')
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
