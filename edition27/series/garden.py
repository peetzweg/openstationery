"""Edition 27 Garden & Botanical calendar series (4 monthly sets + 2 annual).

Six joyful, shop-worthy organic calendars celebrating Mediterranean color,
biomorphic papercuts, fruiting orchard branches, terracotta herbarium vases,
and seasonal botanical tapestries on the fixed 2027 Monday-first calendar.

Pure Python stdlib, drawing solely through the Edition 27 canvas API and each
design's five-color palette.
"""

from datetime import date
import calendar
import math
import random

YEAR = 2027
CAL = calendar.Calendar(firstweekday=0)
DOW_SHORT = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
DOW_TITLE = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
DOW_ONE = ('M', 'T', 'W', 'T', 'F', 'S', 'S')

ORCHARD_TITLES = (
    '',
    'Blood Orange',
    'Meyer Lemon',
    'Almond Blossom',
    'Golden Loquat',
    'Orchard Cherry',
    'Summer Apricot',
    'Amalfi Lemon',
    'Ripe Fig',
    'Pomegranate',
    'Persimmon',
    'Olive Grove',
    'Winter Mandarin',
)

HERBARIUM_TITLES = (
    '',
    'Camellia & Eucalyptus',
    'Mimosa & Rosemary',
    'Tulip & Meadow Grass',
    'Poppy & Chamomile',
    'Anemone & Olive',
    'Lavender & Wheat',
    'Wild Cosmos & Fern',
    'Sunflower & Thyme',
    'Dahlia & Grapevine',
    'Rosehip & Oak Leaf',
    'Honesty & Sage',
    'Hellebore & Cypress',
)

AEGEAN_TITLES = (
    '',
    'Night Jasmine',
    'Mimosa Dusk',
    'Bougainvillea',
    'Prickly Pear',
    'Agave & Poppy',
    'Solstice Palms',
    'Coral Hibiscus',
    'Oleander Moon',
    'Twilight Vine',
    'Marigold Courtyard',
    'Starry Olive',
    'Winter Citrus',
)

MATISSE_TITLES = (
    '',
    'Sea Fan & Camellia',
    'Coral Mimosa',
    'Dancing Tulip',
    'Poppy Paper',
    'Conservatory Leaf',
    'Solstice Sun',
    'Reef Frond',
    'Fig & Petal',
    'Vine Scroll',
    'Autumn Lobe',
    'Olive Spiral',
    'Star Hellebore',
)

DESIGNS = [
    (
        'matisse-cutouts',
        'Paper Conservatory',
        'month',
        'P',
        ('faf6ed', '182438', '1d50b8', 'e64d2e', '2f8f4d'),
        'Joyful biomorphic papercut foliage and coral blooms over an airy cream calendar with bold Cooper typography.',
    ),
    (
        'citrus-orchard',
        'Riviera Orchard',
        'month',
        'L',
        ('fbf4e4', '1e2e22', 'f0a718', '2c7344', 'd6482a'),
        'Sun-drenched Mediterranean fruiting branches and sliced citrus paired with an open Bodoni landscape planner.',
    ),
    (
        'terracotta-herbarium',
        'Terracotta Herbarium',
        'month',
        'P',
        ('f3e8d8', '2b1d17', 'c25536', '4a6c53', 'd9a441'),
        'Calendar-on-top botanical plate anchored by evolving painted terracotta vessels and pressed-flower bouquets.',
    ),
    (
        'aegean-botanica',
        'Cobalt Garden',
        'month',
        'L',
        ('14284d', 'f8f2e4', 'eb6642', 'f4bf38', '2ea080'),
        'Luminous night-garden poster pairing ivory dates on deep Aegean cobalt with exuberant courtyard flora.',
    ),
    (
        'botanical-year-arch',
        'Four Seasons Almanac',
        'year',
        'P',
        ('f9f5eb', '1d261e', 'cc3b2b', '2d6d4c', 'e3a622'),
        'Annual 3x4 botanical almanac framed by a lush clockwise garland of winter, spring, summer, and autumn flora.',
    ),
    (
        'harvest-tapestry',
        'Harvest Tapestry',
        'year',
        'L',
        ('f8ecd6', '1d2436', 'd93f56', '1e7b6e', 'e8a224'),
        'Folk-modern landscape year calendar whose twin six-month wings frame a fruiting Mediterranean tree of life.',
    ),
]


# ---------------------------------------------------------------------------
# Color, geometry, and smooth Bezier path helpers
# ---------------------------------------------------------------------------

def _f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.') or '0'


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _mix(c, col1, col2, t):
    return c.mix(col1, col2, _clamp(t, 0.0, 1.0))


def _rot(x, y, cx, cy, ang_deg):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = x - cx, y - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


def _xform(pts, tx=0, ty=0, scale=1.0, ang_deg=0.0):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in pts:
        sx, sy = x * scale, y * scale
        out.append((tx + sx * ca - sy * sa, ty + sx * sa + sy * ca))
    return out


def _catmull_closed(pts, tension=0.28):
    n = len(pts)
    if n < 3:
        return ''
    parts = [f'M{_f(pts[0][0])} {_f(pts[0][1])}']
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        c1x = p1[0] + (p2[0] - p0[0]) * tension / 2.0
        c1y = p1[1] + (p2[1] - p0[1]) * tension / 2.0
        c2x = p2[0] - (p3[0] - p1[0]) * tension / 2.0
        c2y = p2[1] - (p3[1] - p1[1]) * tension / 2.0
        parts.append(f'C{_f(c1x)} {_f(c1y)} {_f(c2x)} {_f(c2y)} {_f(p2[0])} {_f(p2[1])}')
    parts.append('Z')
    return ''.join(parts)


def _catmull_open(pts, tension=0.28):
    n = len(pts)
    if n < 2:
        return ''
    if n == 2:
        return f'M{_f(pts[0][0])} {_f(pts[0][1])}L{_f(pts[1][0])} {_f(pts[1][1])}'
    parts = [f'M{_f(pts[0][0])} {_f(pts[0][1])}']
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) * tension / 2.0
        c1y = p1[1] + (p2[1] - p0[1]) * tension / 2.0
        c2x = p2[0] - (p3[0] - p1[0]) * tension / 2.0
        c2y = p2[1] - (p3[1] - p1[1]) * tension / 2.0
        parts.append(f'C{_f(c1x)} {_f(c1y)} {_f(c2x)} {_f(c2y)} {_f(p2[0])} {_f(p2[1])}')
    return ''.join(parts)


def _blob_path(cx, cy, rx, ry, lobes=5, amp=0.14, phase=0.0, rot=0.0, steps=18, amp2=0.0, lobes2=3):
    pts = []
    for k in range(steps):
        th = 2.0 * math.pi * k / steps
        r_mod = 1.0 + amp * math.sin(lobes * th + phase) + amp2 * math.cos(lobes2 * th - phase * 0.7)
        px = rx * r_mod * math.cos(th)
        py = ry * r_mod * math.sin(th)
        pts.append(_rot(cx + px, cy + py, cx, cy, rot))
    return _catmull_closed(pts, tension=0.33)


def _sample_bezier(p0, p1, p2, p3, n=12):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def _tapered_stem(c, pts, w_start, w_end, color, rounded_end=True):
    """Draw a smooth tapered organic branch or stem polygon along pts."""
    n = len(pts)
    if n < 2:
        return
    left, right = [], []
    for i, (px, py) in enumerate(pts):
        t = i / (n - 1)
        w = (w_start + (w_end - w_start) * t) * 0.5
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        dx, dy = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        left.append((px + nx * w, py + ny * w))
        right.append((px - nx * w, py - ny * w))
    poly = left + list(reversed(right))
    c.path(_catmull_closed(poly, tension=0.28), color)
    if rounded_end and w_start > 0.6:
        c.circle(pts[0][0], pts[0][1], w_start * 0.5, color)
    if rounded_end and w_end > 0.6:
        c.circle(pts[-1][0], pts[-1][1], w_end * 0.5, color)


def _poly_arc(cx, cy, rx, ry, a0, a1, n=18):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def _ellipse_path(cx, cy, rx, ry, rot=0.0, n=16):
    pts = []
    for i in range(n):
        th = 2.0 * math.pi * i / n
        pts.append(_rot(cx + rx * math.cos(th), cy + ry * math.sin(th), cx, cy, rot))
    return _catmull_closed(pts, tension=0.33)


def _month_days(month):
    return calendar.monthrange(YEAR, month)[1]


# ---------------------------------------------------------------------------
# Botanical illustration primitives
# ---------------------------------------------------------------------------

def _leaf(c, x, y, length, width, angle_deg, color, vein_color=None, shadow_color=None, curve=0.14, tip=0.36, veins=4):
    """Curved botanical leaf with optional shaded half and crisp midrib/veins."""
    hw = width * 0.5
    # Local coords: base at (0,0), growing along +x to (length, 0)
    def pt(u, side):
        # Taper smoothly from base to point; curve bends perpendicular
        bend = math.sin(math.pi * u) * curve * length
        return (u * length, bend + side * hw)

    l1 = pt(0.24, -0.78)
    l2 = pt(0.56, -1.0)
    l3 = pt(0.80, -0.58)
    tip_pt = (length, curve * 0.22 * length)
    r3 = pt(0.80, 0.58)
    r2 = pt(0.56, 1.0)
    r1 = pt(0.24, 0.78)
    base_pt = (0.0, 0.0)

    # Full silhouette via smooth quadratic/cubic Bezier
    pts = _xform([base_pt, l1, l2, l3, tip_pt, r3, r2, r1], x, y, 1.0, angle_deg)
    # Sharp base and tip for authentic botanical contour
    p0, pl1, pl2, pl3, pt_, pr3, pr2, pr1 = pts
    d = (
        f'M{_f(p0[0])} {_f(p0[1])}'
        f'C{_f(pl1[0])} {_f(pl1[1])} {_f(pl2[0])} {_f(pl2[1])} {_f(pt_[0])} {_f(pt_[1])}'
        f'C{_f(pr2[0])} {_f(pr2[1])} {_f(pr1[0])} {_f(pr1[1])} {_f(p0[0])} {_f(p0[1])}Z'
    )
    c.path(d, color)

    mid_local = [(0.0, 0.0), (length * 0.35, curve * length * 0.85), (length * 0.70, curve * length * 0.72), tip_pt]
    mid = _xform(mid_local, x, y, 1.0, angle_deg)

    if shadow_color:
        # Shaded bottom half following midrib
        ds = (
            f'M{_f(p0[0])} {_f(p0[1])}'
            f'C{_f(mid[1][0])} {_f(mid[1][1])} {_f(mid[2][0])} {_f(mid[2][1])} {_f(pt_[0])} {_f(pt_[1])}'
            f'C{_f(pr2[0])} {_f(pr2[1])} {_f(pr1[0])} {_f(pr1[1])} {_f(p0[0])} {_f(p0[1])}Z'
        )
        c.path(ds, shadow_color)

    if vein_color:
        sw = max(0.8, min(3.0, width * 0.036))
        mid_trim = _xform(
            [(0.04 * length, 0.0), (0.35 * length, curve * length * 0.82), (0.68 * length, curve * length * 0.70), (0.90 * length, curve * length * 0.38)],
            x, y, 1.0, angle_deg,
        )
        c.path(_catmull_open(mid_trim, 0.3), None, vein_color, sw)
        for k in range(1, veins + 1):
            u = 0.16 + 0.62 * k / (veins + 1)
            bend = math.sin(math.pi * u) * curve * length
            env = math.sin(math.pi * (u ** 0.82))
            vlen = hw * 0.46 * env
            p_a = _xform([(u * length, bend)], x, y, 1.0, angle_deg)[0]
            p_b1 = _xform([(min(0.92, u + 0.10) * length, bend - vlen)], x, y, 1.0, angle_deg)[0]
            p_b2 = _xform([(min(0.92, u + 0.10) * length, bend + vlen)], x, y, 1.0, angle_deg)[0]
            c.line(p_a[0], p_a[1], p_b1[0], p_b1[1], vein_color, sw * 0.65)
            c.line(p_a[0], p_a[1], p_b2[0], p_b2[1], vein_color, sw * 0.65)


def _scallop_frond(c, x, y, length, width, angle_deg, lobes, color, vein_color=None, curve=0.14):
    """Sculptural Matisse-style lobed seaweed / acanthus / oak papercut frond."""
    left_pts, right_pts = [], []
    steps = lobes * 2 + 1
    for i in range(steps):
        u = i / (steps - 1)
        bend = math.sin(math.pi * u) * curve * length
        env = math.sin(math.pi * (0.08 + 0.86 * u))
        if i % 2 == 1:
            r = width * 0.56 * (0.45 + 0.65 * env)
        else:
            r = width * 0.21 * (0.4 + 0.6 * env)
        if i == 0 or i == steps - 1:
            r = width * 0.04
        left_pts.append((u * length, bend - r))
        right_pts.append((u * length, bend + r))
    local = left_pts + list(reversed(right_pts[1:-1]))
    pts = _xform(local, x, y, 1.0, angle_deg)
    c.path(_catmull_closed(pts, tension=0.33), color)
    if vein_color:
        mid = _xform(
            [(0.08 * length, 0.0), (0.35 * length, curve * length * 0.85), (0.68 * length, curve * length * 0.72), (0.89 * length, curve * length * 0.25)],
            x, y, 1.0, angle_deg,
        )
        c.path(_catmull_open(mid, 0.3), None, vein_color, max(1.2, width * 0.022))
        for i in range(1, steps - 1, 2):
            u = i / (steps - 1)
            if u < 0.14 or u > 0.86:
                continue
            bend = math.sin(math.pi * u) * curve * length
            env = math.sin(math.pi * (0.08 + 0.86 * u))
            vr = width * 0.26 * (0.45 + 0.65 * env)
            p_m = _xform([(u * length, bend)], x, y, 1.0, angle_deg)[0]
            p_ml = _xform([((u + 0.02) * length, bend - vr * 0.55)], x, y, 1.0, angle_deg)[0]
            p_l = _xform([((u + 0.045) * length, bend - vr)], x, y, 1.0, angle_deg)[0]
            p_mr = _xform([((u + 0.02) * length, bend + vr * 0.55)], x, y, 1.0, angle_deg)[0]
            p_r = _xform([((u + 0.045) * length, bend + vr)], x, y, 1.0, angle_deg)[0]
            c.path(_catmull_open([p_m, p_ml, p_l], 0.28), None, vein_color, max(0.8, width * 0.015))
            c.path(_catmull_open([p_m, p_mr, p_r], 0.28), None, vein_color, max(0.8, width * 0.015))


def _monstera_leaf(c, x, y, length, width, angle_deg, color, vein_color=None, lobes=4):
    """True-perimeter split monstera/philodendron leaf (safe over any background)."""
    left_pts, right_pts = [(0.0, 0.0), (0.08 * length, -0.34 * width)], []
    for k in range(lobes):
        u0 = 0.16 + k * (0.70 / lobes)
        u_mid = u0 + (0.38 / lobes)
        u_in = u0 + (0.64 / lobes)
        env0 = math.sin(math.pi * min(0.95, 0.15 + u0 * 0.85))
        envm = math.sin(math.pi * min(0.95, 0.15 + u_mid * 0.85))
        left_pts.append((u0 * length, -0.52 * width * env0))
        left_pts.append((u_mid * length, -0.56 * width * envm))
        if k < lobes - 1:
            left_pts.append((u_in * length, -0.17 * width * envm))
            left_pts.append(((u_in + 0.025) * length, -0.49 * width * envm))
    tip = (length, 0.0)
    right_pts.append((0.08 * length, 0.34 * width))
    for k in range(lobes):
        u0 = 0.16 + k * (0.70 / lobes)
        u_mid = u0 + (0.38 / lobes)
        u_in = u0 + (0.64 / lobes)
        env0 = math.sin(math.pi * min(0.95, 0.15 + u0 * 0.85))
        envm = math.sin(math.pi * min(0.95, 0.15 + u_mid * 0.85))
        right_pts.append((u0 * length, 0.52 * width * env0))
        right_pts.append((u_mid * length, 0.56 * width * envm))
        if k < lobes - 1:
            right_pts.append((u_in * length, 0.17 * width * envm))
            right_pts.append(((u_in + 0.025) * length, 0.49 * width * envm))
    local = left_pts + [tip] + list(reversed(right_pts))
    c.path(_catmull_closed(_xform(local, x, y, 1.0, angle_deg), 0.24), color)
    if vein_color:
        p0, p1 = _xform([(0.02 * length, 0.0), (0.88 * length, 0.0)], x, y, 1.0, angle_deg)
        c.line(p0[0], p0[1], p1[0], p1[1], vein_color, max(1.2, width * 0.022))


def _palm_frond(c, x, y, length, width, angle_deg, pairs, color, stem_color=None, curve=0.22):
    """Gracefully arched feather palm / fern frond with slender individual leaflets."""
    spine = []
    for i in range(pairs + 2):
        u = i / (pairs + 1)
        bend = math.sin(math.pi * u * 0.85) * curve * length
        spine.append((u * length, bend))
    spine_w = _xform(spine, x, y, 1.0, angle_deg)
    _tapered_stem(c, spine_w, max(2.0, width * 0.045), max(0.8, width * 0.012), stem_color or color)
    for k in range(1, pairs + 1):
        u = 0.10 + 0.84 * k / (pairs + 1)
        bend = math.sin(math.pi * u * 0.85) * curve * length
        env = math.sin(math.pi * (0.14 + 0.80 * u))
        lf_len = width * 0.56 * env
        lf_w = max(4.0, (length / pairs) * 0.54)
        base = _xform([(u * length, bend)], x, y, 1.0, angle_deg)[0]
        _leaf(c, base[0], base[1], lf_len, lf_w, angle_deg - 58 + u * 26, color, curve=0.18, veins=0)
        _leaf(c, base[0], base[1], lf_len, lf_w, angle_deg + 58 - u * 26, color, curve=-0.18, veins=0)


def _fan_palm(c, x, y, radius, angle_deg, blades, spread, color, hi_color=None):
    """Sculptural Mediterranean fan palm burst."""
    for i in range(blades):
        t = i / max(1, blades - 1) - 0.5
        a = angle_deg + t * spread
        blen = radius * (1.0 - 0.16 * abs(t) * 2.0)
        col = hi_color if (hi_color and i % 2 == 1) else color
        _leaf(c, x, y, blen, radius * 0.19, a, col, curve=t * 0.18, veins=0)


def _fig_leaf(c, x, y, size, angle_deg, color, vein_color=None):
    """Deeply lobed Mediterranean fig leaf silhouette."""
    pts = [
        (0.0, 0.0),
        (0.18, -0.22), (0.16, -0.52), (0.34, -0.58), (0.38, -0.34),
        (0.54, -0.46), (0.60, -0.78), (0.78, -0.68), (0.72, -0.32),
        (0.84, -0.24), (1.0, -0.10), (1.08, 0.0), (1.0, 0.10),
        (0.84, 0.24), (0.72, 0.32), (0.78, 0.68), (0.60, 0.78),
        (0.54, 0.46), (0.38, 0.34), (0.34, 0.58), (0.16, 0.52), (0.18, 0.22),
    ]
    scaled = _xform([(px * size, py * size) for px, py in pts], x, y, 1.0, angle_deg)
    c.path(_catmull_closed(scaled, 0.22), color)
    if vein_color:
        sw = max(1.0, size * 0.022)
        for tip in [(0.92, 0.0), (0.66, -0.58), (0.66, 0.58), (0.28, -0.45), (0.28, 0.45)]:
            p0, p1 = _xform([(0.06 * size, 0.0), (tip[0] * size, tip[1] * size)], x, y, 1.0, angle_deg)
            c.line(p0[0], p0[1], p1[0], p1[1], vein_color, sw)


def _flower(c, cx, cy, n_petals, outer_r, inner_r, petal_w, rot, color, alt_color=None, center_color=None, stamen_color=None, notch=0.0):
    """Layered flat-cut floral illustration with sculpted, distinctly separated petals."""
    # Cap petal width relative to angular chord so petals always show clear sculptural valleys
    max_pw = 2.0 * outer_r * math.sin(math.pi / max(3, n_petals)) * (0.76 if n_petals <= 7 else 0.86)
    eff_pw = min(petal_w, max_pw)
    for ring, (r, pw, ro, col) in enumerate(
        [(outer_r, eff_pw, rot, color)]
        + ([(outer_r * 0.64, eff_pw * 0.72, rot + 180.0 / n_petals, alt_color)] if alt_color else [])
    ):
        for k in range(n_petals):
            a = ro + k * (360.0 / n_petals)
            base_r = inner_r * 0.42
            p_base = (base_r, 0.0)
            p_l1 = (r * 0.36, -pw * 0.22)
            p_l2 = (r * 0.78, -pw * 0.56)
            p_tip = (r * (1.0 - max(notch, 0.04)), 0.0)
            p_r2 = (r * 0.78, pw * 0.56)
            p_r1 = (r * 0.36, pw * 0.22)
            if notch > 0:
                pts = [p_base, p_l1, p_l2, (r, -pw * 0.22), p_tip, (r, pw * 0.22), p_r2, p_r1]
            else:
                pts = [p_base, p_l1, p_l2, (r * 0.98, -pw * 0.20), p_tip, (r * 0.98, pw * 0.20), p_r2, p_r1]
            wpts = _xform(pts, cx, cy, 1.0, a)
            c.path(_catmull_closed(wpts, 0.28), col)
    if center_color:
        c.circle(cx, cy, inner_r, center_color)
    if stamen_color:
        sr = inner_r * 1.46
        ns = max(6, min(14, n_petals * 2))
        for k in range(ns):
            a = math.radians(rot + k * (360.0 / ns))
            sx, sy = cx + sr * math.cos(a), cy + sr * math.sin(a)
            bx, by = cx + inner_r * 0.72 * math.cos(a), cy + inner_r * 0.72 * math.sin(a)
            c.line(bx, by, sx, sy, stamen_color, max(0.8, inner_r * 0.08))
            c.circle(sx, sy, max(1.5, inner_r * 0.14), stamen_color)


def _poppy(c, cx, cy, r, rot, petal_col, shade_col, center_col, stamen_col):
    """Joyful ruffled Mediterranean poppy with dark ink core & golden stamens."""
    for k in range(4):
        a = rot + k * 90 + (8 if k % 2 else -8)
        px = cx + r * 0.34 * math.cos(math.radians(a))
        py = cy + r * 0.34 * math.sin(math.radians(a))
        col = shade_col if k in (1, 2) else petal_col
        c.path(_blob_path(px, py, r * 0.62, r * 0.56, lobes=3, amp=0.12, phase=k * 1.4, rot=a, steps=14), col)
    # Dark basal blotches
    for k in range(4):
        a = math.radians(rot + k * 90)
        bx, by = cx + r * 0.24 * math.cos(a), cy + r * 0.24 * math.sin(a)
        c.circle(bx, by, r * 0.14, center_col)
    c.circle(cx, cy, r * 0.22, center_col)
    for k in range(10):
        a = math.radians(rot + k * 36)
        sx, sy = cx + r * 0.32 * math.cos(a), cy + r * 0.32 * math.sin(a)
        c.line(cx, cy, sx, sy, stamen_col, max(0.9, r * 0.028))
        c.circle(sx, sy, max(1.6, r * 0.042), stamen_col)


def _tulip(c, cx, cy, scale, angle_deg, color, mid_color, dark_color):
    """Overlapping three-petal botanical chalice tulip."""
    left_p = [(0, 12), (-22, 6), (-32, -26), (-18, -56), (-6, -26)]
    right_p = [(0, 12), (22, 6), (32, -26), (18, -56), (6, -26)]
    mid_p = [(0, 12), (-18, 0), (-16, -42), (0, -64), (16, -42), (18, 0)]
    c.path(_catmull_closed(_xform(left_p, cx, cy, scale, angle_deg), 0.32), dark_color)
    c.path(_catmull_closed(_xform(right_p, cx, cy, scale, angle_deg), 0.32), color)
    c.path(_catmull_closed(_xform(mid_p, cx, cy, scale, angle_deg), 0.32), mid_color)


def _citrus(c, cx, cy, rx, ry, angle_deg, skin_col, hi_col, dark_col, pith_col, flesh_col, seed_col, nipple=False, sliced=False, dimple_col=None):
    """Illustrated lemon, orange, or mandarin — whole or radial sliced wheel."""
    if sliced:
        r = (rx + ry) * 0.5
        c.circle(cx, cy, r, skin_col)
        c.circle(cx, cy, r * 0.87, pith_col)
        segs = 8 if r < 45 else 10
        for k in range(segs):
            a0 = angle_deg + k * (360.0 / segs) + 5.5
            a1 = angle_deg + (k + 1) * (360.0 / segs) - 5.5
            am = math.radians((a0 + a1) * 0.5)
            inner = (cx + r * 0.14 * math.cos(am), cy + r * 0.14 * math.sin(am))
            arc = _poly_arc(cx, cy, r * 0.78, r * 0.78, a0, a1, 7)
            c.path(_catmull_closed([inner] + arc, 0.2), flesh_col)
            # Subtle glistening seed near inner tip
            if k % 2 == 0:
                sx = cx + r * 0.30 * math.cos(am)
                sy = cy + r * 0.30 * math.sin(am)
                c.path(_ellipse_path(sx, sy, r * 0.055, r * 0.032, (a0 + a1) * 0.5), seed_col)
        c.circle(cx, cy, r * 0.09, pith_col)
        return

    if nipple:
        pts = [
            (-rx * 1.12, 0), (-rx * 0.88, -ry * 0.34), (-rx * 0.55, -ry * 0.90),
            (0, -ry), (rx * 0.55, -ry * 0.90), (rx * 0.88, -ry * 0.34),
            (rx * 1.14, 0), (rx * 0.88, ry * 0.34), (rx * 0.55, ry * 0.90),
            (0, ry), (-rx * 0.55, ry * 0.90), (-rx * 0.88, ry * 0.34),
        ]
        c.path(_catmull_closed(_xform(pts, cx, cy, 1.0, angle_deg), 0.30), skin_col)
    else:
        c.path(_blob_path(cx, cy, rx, ry, lobes=4, amp=0.025, rot=angle_deg, steps=16), skin_col)

    # Painterly flat side-lit highlight & outer rim shadow hugging the sphere contour
    hi_pts = _xform([
        (-rx * 0.66, -ry * 0.14), (-rx * 0.54, -ry * 0.50), (-rx * 0.24, -ry * 0.72),
        (-rx * 0.06, -ry * 0.64), (-rx * 0.32, -ry * 0.42), (-rx * 0.48, -ry * 0.12),
    ], cx, cy, 1.0, angle_deg)
    c.path(_catmull_closed(hi_pts, 0.30), hi_col)
    sh_out = _poly_arc(0, 0, rx * 0.96, ry * 0.96, 10, 106, 8)
    sh_in = list(reversed(_poly_arc(-rx * 0.08, -ry * 0.08, rx * 0.80, ry * 0.78, 18, 98, 8)))
    c.path(_catmull_closed(_xform(sh_out + sh_in, cx, cy, 1.0, angle_deg), 0.30), dark_col)
    # Soft natural rind dimples scattered loosely on outer quadrants
    dcol = dimple_col or dark_col
    for ux, uy in [(-0.56, 0.24), (-0.42, 0.46), (-0.18, 0.56), (0.36, -0.44), (0.58, -0.18), (0.48, 0.14), (0.24, -0.60), (-0.28, -0.42)]:
        px, py = _xform([(rx * ux, ry * uy)], cx, cy, 1.0, angle_deg)[0]
        c.circle(px, py, max(1.1, rx * 0.020), dcol)
    # Tiny calyx cap
    cap = _xform([(-rx * 0.96, 0)], cx, cy, 1.0, angle_deg)[0] if nipple else _xform([(0, -ry * 0.88)], cx, cy, 1.0, angle_deg)[0]
    c.circle(cap[0], cap[1], max(3.0, rx * 0.075), dark_col)


def _pomegranate(c, cx, cy, r, angle_deg, skin_col, hi_col, dark_col, pith_col, aril_col, aril_hi, sliced=False):
    """Crowned Mediterranean pomegranate, whole or halved revealing jewel arils."""
    crown = [
        (-r * 0.26, -r * 0.86), (-r * 0.32, -r * 1.18), (-r * 0.14, -r * 1.02),
        (0, -r * 1.24), (r * 0.14, -r * 1.02), (r * 0.32, -r * 1.18), (r * 0.26, -r * 0.86),
    ]
    c.path(_catmull_closed(_xform(crown, cx, cy, 1.0, angle_deg), 0.12), dark_col)
    c.path(_blob_path(cx, cy, r * 1.02, r * 0.94, lobes=5, amp=0.045, rot=angle_deg, steps=18), skin_col)

    if sliced:
        c.path(_blob_path(cx, cy, r * 0.86, r * 0.78, lobes=5, amp=0.04, rot=angle_deg, steps=16), pith_col)
        if r <= 44:
            # Crisp simplified halved pomegranate for small-scale clarity
            c.circle(cx, cy, r * 0.64, aril_col)
            for k in range(5):
                a = math.radians(angle_deg + k * 72 - 90)
                c.line(cx, cy, cx + r * 0.68 * math.cos(a), cy + r * 0.68 * math.sin(a), pith_col, max(2.2, r * 0.08))
            for k in range(10):
                a = math.radians(angle_deg + k * 36 + 18)
                rr = r * (0.42 if k % 2 else 0.28)
                c.circle(cx + rr * math.cos(a), cy + rr * math.sin(a), r * 0.10, aril_hi if k % 3 == 0 else dark_col)
            return
        # 5 jewel chambers packed with arils
        chambers = [
            (-0.31, -0.22, 0.27), (0.31, -0.22, 0.27),
            (-0.33, 0.22, 0.25), (0.33, 0.22, 0.25),
            (0.0, 0.04, 0.25),
        ]
        rng = random.Random(int(cx * 13 + cy * 7 + r * 3))
        for ux, uy, cr in chambers:
            ccx, ccy = _xform([(ux * r, uy * r)], cx, cy, 1.0, angle_deg)[0]
            c.path(_blob_path(ccx, ccy, cr * r * 0.88, cr * r * 0.78, lobes=4, amp=0.08, rot=angle_deg + rng.uniform(-20, 20), steps=10), aril_col)
            for j in range(9):
                aa = rng.uniform(0, 2 * math.pi)
                rr = cr * r * 0.56 * math.sqrt(rng.uniform(0.04, 1.0))
                ax, ay = ccx + rr * math.cos(aa), ccy + rr * math.sin(aa)
                ar = r * rng.uniform(0.068, 0.095)
                c.circle(ax, ay, ar, aril_hi if j % 3 == 0 else dark_col)
        return

    hi = _xform([(-r * 0.54, -r * 0.16), (-r * 0.22, -r * 0.62), (r * 0.16, -r * 0.54), (-r * 0.18, -r * 0.18)], cx, cy, 1.0, angle_deg)
    c.path(_catmull_closed(hi, 0.32), hi_col)
    sh = _xform([(r * 0.14, r * 0.64), (r * 0.66, r * 0.28), (r * 0.82, -r * 0.16), (r * 0.68, r * 0.52), (r * 0.22, r * 0.78)], cx, cy, 1.0, angle_deg)
    c.path(_catmull_closed(sh, 0.30), dark_col)


def _fig(c, cx, cy, r, angle_deg, skin_col, hi_col, dark_col, pith_col, flesh_col, seed_col, sliced=False):
    """Plump teardrop Mediterranean fig, whole or halved revealing seed core."""
    pts = [
        (0, -r * 1.24), (r * 0.18, -r * 0.96), (r * 0.44, -r * 0.46),
        (r * 0.86, r * 0.18), (r * 0.76, r * 0.78), (0, r * 0.96),
        (-r * 0.76, r * 0.78), (-r * 0.86, r * 0.18), (-r * 0.44, -r * 0.46), (-r * 0.18, -r * 0.96),
    ]
    c.path(_catmull_closed(_xform(pts, cx, cy, 1.0, angle_deg), 0.30), skin_col)
    if sliced:
        inner = [(px * 0.80, py * 0.80 + r * 0.04) for px, py in pts]
        c.path(_catmull_closed(_xform(inner, cx, cy, 1.0, angle_deg), 0.30), pith_col)
        core = [(px * 0.62, py * 0.56 + r * 0.16) for px, py in pts]
        c.path(_catmull_closed(_xform(core, cx, cy, 1.0, angle_deg), 0.30), flesh_col)
        for k in range(18):
            a = k * 2.3999
            rr = r * 0.40 * math.sqrt((k + 0.5) / 18.0)
            sx, sy = _xform([(rr * math.cos(a), r * 0.28 + rr * 0.85 * math.sin(a))], cx, cy, 1.0, angle_deg)[0]
            c.circle(sx, sy, max(1.3, r * 0.036), seed_col)
    else:
        for sx in (-0.36, -0.10, 0.16, 0.38):
            p0, p1 = _xform([(sx * r * 0.45, -r * 0.52), (sx * r * 1.15, r * 0.72)], cx, cy, 1.0, angle_deg)
            c.line(p0[0], p0[1], p1[0], p1[1], dark_col, max(1.0, r * 0.03))
        hi = _xform([(-r * 0.42, r * 0.04), (-r * 0.22, -r * 0.30), (-r * 0.10, r * 0.28), (-r * 0.34, r * 0.50)], cx, cy, 1.0, angle_deg)
        c.path(_catmull_closed(hi, 0.3), hi_col)


def _cherry_pair(c, x, y, scale, angle_deg, stem_col, fruit_col, hi_col, dark_col):
    """Graceful paired orchard cherries hanging from a curved twig."""
    s1 = _xform([(0, 0), (-14, 34), (-30, 82)], x, y, scale, angle_deg)
    s2 = _xform([(0, 0), (14, 38), (34, 74)], x, y, scale, angle_deg)
    c.path(_catmull_open(s1, 0.3), None, stem_col, max(2.2, 4.0 * scale))
    c.path(_catmull_open(s2, 0.3), None, stem_col, max(2.2, 4.0 * scale))
    for fx, fy, r in [(-32, 92, 28), (36, 84, 26)]:
        px, py = _xform([(fx, fy)], x, y, scale, angle_deg)[0]
        rs = r * scale
        c.circle(px, py, rs, fruit_col)
        hx, hy = _xform([(fx - 9, fy - 9)], x, y, scale, angle_deg)[0]
        c.path(_ellipse_path(hx, hy, rs * 0.24, rs * 0.14, angle_deg - 35), hi_col)
        c.circle(px + rs * 0.12, py - rs * 0.45, rs * 0.12, dark_col)


def _olive_sprig(c, x, y, length, angle_deg, stem_col, leaf_col, leaf_hi, olive_col, olive_hi, n_pairs=5):
    """Silvery olive branch with opposing slender leaves and glossy olives."""
    spine = [(u * length, math.sin(u * math.pi * 0.9) * length * 0.10) for u in (0.0, 0.35, 0.70, 1.0)]
    _tapered_stem(c, _xform(spine, x, y, 1.0, angle_deg), max(2.2, length * 0.022), max(1.0, length * 0.008), stem_col)
    for k in range(n_pairs):
        u = 0.18 + 0.72 * k / max(1, n_pairs - 1)
        by = math.sin(u * math.pi * 0.9) * length * 0.10
        bx, b_y = _xform([(u * length, by)], x, y, 1.0, angle_deg)[0]
        l_len = length * (0.30 - 0.06 * abs(u - 0.5))
        _leaf(c, bx, b_y, l_len, l_len * 0.25, angle_deg - 42, leaf_col, vein_color=leaf_hi, veins=0)
        _leaf(c, bx, b_y, l_len, l_len * 0.25, angle_deg + 42, leaf_hi, vein_color=leaf_col, veins=0)
        if k % 2 == 0 and k < n_pairs - 1:
            ox, oy = _xform([(u * length + 10, by + (14 if k % 4 == 0 else -14))], x, y, 1.0, angle_deg)[0]
            orx, ory = length * 0.065, length * 0.048
            c.path(_ellipse_path(ox, oy, orx, ory, angle_deg + (35 if k % 4 == 0 else -35)), olive_col)
            hx, hy = _xform([(u * length + 8, by + (12 if k % 4 == 0 else -16))], x, y, 1.0, angle_deg)[0]
            c.circle(hx, hy, ory * 0.28, olive_hi)


def _grape_cluster(c, cx, cy, scale, berry_col, hi_col, dark_col, stem_col):
    """Cascading tapered bunch of overlapping glossy Mediterranean grapes."""
    c.path(_catmull_open(_xform([(0, -40), (-6, -16), (0, 6)], cx, cy, scale, 0), 0.3), None, stem_col, 5 * scale)
    rows = [(-18, -6, 6, 18), (-24, -12, 0, 12, 24), (-18, -6, 6, 18), (-12, 0, 12), (-6, 6), (0,)]
    r = 12.5 * scale
    for ri, row in enumerate(rows):
        for ci, ox in enumerate(row):
            px, py = cx + ox * scale * 1.45, cy + ri * 17 * scale
            col = dark_col if (ri + ci) % 3 == 0 else berry_col
            c.circle(px, py, r, col)
            c.circle(px - r * 0.32, py - r * 0.30, r * 0.26, hi_col)


def _wheat(c, x, y, length, angle_deg, color, hi_color, grains=8):
    """Golden arched wheat stalk with paired teardrop kernels and awns."""
    spine = [(u * length, math.sin(u * math.pi * 0.7) * length * 0.09) for u in (0.0, 0.35, 0.7, 1.0)]
    c.path(_catmull_open(_xform(spine, x, y, 1.0, angle_deg), 0.3), None, color, max(1.4, length * 0.011))
    for k in range(grains):
        u = 0.42 + 0.56 * k / max(1, grains - 1)
        by = math.sin(u * math.pi * 0.7) * length * 0.09
        bx, b_y = _xform([(u * length, by)], x, y, 1.0, angle_deg)[0]
        gl = length * (0.12 - 0.03 * (u - 0.42))
        gw = gl * 0.38
        _leaf(c, bx, b_y, gl, gw, angle_deg - 28, color if k % 2 == 0 else hi_color, veins=0)
        _leaf(c, bx, b_y, gl, gw, angle_deg + 28, hi_color if k % 2 == 0 else color, veins=0)
        tip_l = _xform([(u * length + gl * 1.5, by - gl * 0.65)], x, y, 1.0, angle_deg)[0]
        tip_r = _xform([(u * length + gl * 1.5, by + gl * 0.65)], x, y, 1.0, angle_deg)[0]
        c.line(bx, b_y, tip_l[0], tip_l[1], color, 0.8)
        c.line(bx, b_y, tip_r[0], tip_r[1], color, 0.8)


def _lavender(c, x, y, length, angle_deg, stem_col, flower_col, hi_col, tiers=7):
    spine = [(u * length, math.sin(u * math.pi * 0.75) * length * 0.07) for u in (0.0, 0.4, 0.75, 1.0)]
    c.path(_catmull_open(_xform(spine, x, y, 1.0, angle_deg), 0.3), None, stem_col, max(1.6, length * 0.012))
    for k in range(tiers):
        u = 0.48 + 0.50 * k / max(1, tiers - 1)
        by = math.sin(u * math.pi * 0.75) * length * 0.07
        sz = length * (0.048 - 0.022 * k / tiers)
        for dy in (-sz * 0.65, 0.0, sz * 0.65):
            bx, b_y = _xform([(u * length, by + dy)], x, y, 1.0, angle_deg)[0]
            c.path(_ellipse_path(bx, b_y, sz * 0.9, sz * 0.52, angle_deg + dy * 2.5), hi_col if (k + (dy > 0)) % 2 else flower_col)


def _prickly_pear(c, x, y, scale, angle_deg, pad_col, hi_col, fruit_col, spine_col):
    """Sculptural opuntia cactus pads with tiny spines and coral fruits."""
    pads = [
        (0, 0, 42, 58, 0),
        (-36, -68, 34, 48, -28),
        (38, -66, 32, 46, 26),
        (-16, -130, 26, 38, -8),
    ]
    for px, py, rx, ry, rot in pads:
        wx, wy = _xform([(px, py)], x, y, scale, angle_deg)[0]
        c.path(_blob_path(wx, wy, rx * scale, ry * scale, lobes=3, amp=0.04, rot=angle_deg + rot, steps=12), pad_col)
        hx, hy = _xform([(px - rx * 0.25, py - ry * 0.15)], x, y, scale, angle_deg)[0]
        c.path(_ellipse_path(hx, hy, rx * 0.28 * scale, ry * 0.56 * scale, angle_deg + rot), hi_col)
        for ox, oy in [(-0.4, -0.3), (0.35, -0.25), (0.0, 0.05), (-0.3, 0.35), (0.32, 0.30)]:
            sx, sy = _xform([(px + ox * rx, py + oy * ry)], x, y, scale, angle_deg)[0]
            c.circle(sx, sy, max(1.4, 2.2 * scale), spine_col)
    for fx, fy in [(-58, -104), (-32, -118), (58, -100), (26, -112), (-24, -170), (2, -168)]:
        wx, wy = _xform([(fx, fy)], x, y, scale, angle_deg)[0]
        c.path(_ellipse_path(wx, wy, 10 * scale, 13 * scale, angle_deg + fx * 0.4), fruit_col)


def _tendril(c, x, y, length, angle_deg, turns, color, sw=2.4):
    pts = []
    steps = 22
    for i in range(steps):
        t = i / (steps - 1)
        if t < 0.45:
            lx = t * length
            ly = math.sin(t * 7.0) * length * 0.08
        else:
            s = (t - 0.45) / 0.55
            th = s * turns * 2.0 * math.pi
            rad = length * 0.18 * (1.0 - s * 0.72)
            lx = 0.45 * length + math.sin(th) * rad + s * length * 0.12
            ly = -rad + math.cos(th) * rad
        pts.append((lx, ly))
    c.path(_catmull_open(_xform(pts, x, y, 1.0, angle_deg), 0.30), None, color, sw)


def _star_burst(c, cx, cy, outer_r, inner_r, points, rot, color, center_col=None):
    pts = []
    for k in range(points * 2):
        a = math.radians(rot + k * 180.0 / points)
        r = outer_r if k % 2 == 0 else inner_r
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.path(_catmull_closed(pts, 0.18), color)
    if center_col:
        c.circle(cx, cy, inner_r * 0.48, center_col)


def _bird(c, cx, cy, scale, angle_deg, body_col, wing_col, beak_col, tail_col):
    """Joyful folk-modern Mediterranean songbird."""
    tail = [(-22, 4), (-64, -14), (-58, 4), (-68, 18), (-24, 14)]
    c.path(_catmull_closed(_xform(tail, cx, cy, scale, angle_deg), 0.18), tail_col)
    beak = [(38, -14), (56, -10), (38, -2)]
    c.path(_catmull_closed(_xform(beak, cx, cy, scale, angle_deg), 0.05), beak_col)
    body = [(-32, 8), (-12, -16), (18, -24), (40, -10), (32, 12), (6, 22), (-24, 18)]
    c.path(_catmull_closed(_xform(body, cx, cy, scale, angle_deg), 0.30), body_col)
    wing = [(-18, 2), (4, -14), (16, -2), (-6, 12)]
    c.path(_catmull_closed(_xform(wing, cx, cy, scale, angle_deg), 0.28), wing_col)
    ex, ey = _xform([(26, -11)], cx, cy, scale, angle_deg)[0]
    c.circle(ex, ey, max(1.8, 3.0 * scale), beak_col)


def _butterfly(c, cx, cy, scale, angle_deg, wing_col, hi_col, body_col):
    for sx in (-1, 1):
        top = [(0, -4), (sx * 32, -32), (sx * 44, -8), (sx * 16, 4)]
        bot = [(0, 4), (sx * 28, 10), (sx * 22, 32), (sx * 4, 18)]
        c.path(_catmull_closed(_xform(top, cx, cy, scale, angle_deg), 0.30), wing_col)
        c.path(_catmull_closed(_xform(bot, cx, cy, scale, angle_deg), 0.30), wing_col)
        dx, dy = _xform([(sx * 22, -12)], cx, cy, scale, angle_deg)[0]
        c.circle(dx, dy, 6 * scale, hi_col)
    p0, p1 = _xform([(0, -14), (0, 18)], cx, cy, scale, angle_deg)
    c.line(p0[0], p0[1], p1[0], p1[1], body_col, max(2.0, 4.0 * scale))
    for sx in (-1, 1):
        a0, a1 = _xform([(0, -14), (sx * 11, -30)], cx, cy, scale, angle_deg)
        c.line(a0[0], a0[1], a1[0], a1[1], body_col, max(1.0, 1.5 * scale))


def _vase(c, cx, base_y, w, h, style, body_col, dark_col, hi_col, pat_col):
    """Painted Mediterranean terracotta/ceramic vessels (6 silhouettes)."""
    style = style % 6
    hw = w * 0.5
    top_y = base_y - h
    if style == 0:  # Classic wide belly pot
        pts = [
            (cx - hw * 0.62, base_y), (cx - hw * 0.98, base_y - h * 0.42),
            (cx - hw * 0.78, base_y - h * 0.80), (cx - hw * 0.62, top_y + 18),
            (cx - hw * 0.72, top_y), (cx + hw * 0.72, top_y),
            (cx + hw * 0.62, top_y + 18), (cx + hw * 0.78, base_y - h * 0.80),
            (cx + hw * 0.98, base_y - h * 0.42), (cx + hw * 0.62, base_y),
        ]
    elif style == 1:  # Dual-handled amphora
        for sx in (-1, 1):
            handle = [
                (cx + sx * hw * 0.44, top_y + h * 0.16),
                (cx + sx * hw * 1.12, top_y + h * 0.22),
                (cx + sx * hw * 1.10, top_y + h * 0.56),
                (cx + sx * hw * 0.78, top_y + h * 0.62),
            ]
            c.path(_catmull_open(handle, 0.30), None, dark_col, max(8.0, w * 0.08))
        pts = [
            (cx - hw * 0.42, base_y), (cx - hw * 0.92, base_y - h * 0.44),
            (cx - hw * 0.82, base_y - h * 0.68), (cx - hw * 0.38, top_y + h * 0.22),
            (cx - hw * 0.56, top_y), (cx + hw * 0.56, top_y),
            (cx + hw * 0.38, top_y + h * 0.22), (cx + hw * 0.82, base_y - h * 0.68),
            (cx + hw * 0.92, base_y - h * 0.44), (cx + hw * 0.42, base_y),
        ]
    elif style == 2:  # Tall fluted carafe
        pts = [
            (cx - hw * 0.68, base_y), (cx - hw * 0.84, base_y - h * 0.38),
            (cx - hw * 0.56, base_y - h * 0.68), (cx - hw * 0.52, top_y + h * 0.14),
            (cx - hw * 0.66, top_y), (cx + hw * 0.66, top_y),
            (cx + hw * 0.52, top_y + h * 0.14), (cx + hw * 0.56, base_y - h * 0.68),
            (cx + hw * 0.84, base_y - h * 0.38), (cx + hw * 0.68, base_y),
        ]
    elif style == 3:  # Footed chalice urn
        pts = [
            (cx - hw * 0.60, base_y), (cx - hw * 0.28, base_y - h * 0.20),
            (cx - hw * 0.86, base_y - h * 0.44), (cx - hw * 1.00, top_y + h * 0.16),
            (cx - hw * 0.88, top_y), (cx + hw * 0.88, top_y),
            (cx + hw * 1.00, top_y + h * 0.16), (cx + hw * 0.86, base_y - h * 0.44),
            (cx + hw * 0.28, base_y - h * 0.20), (cx + hw * 0.60, base_y),
        ]
    elif style == 4:  # Rounded Mediterranean jug
        handle = [
            (cx + hw * 0.42, top_y + h * 0.16),
            (cx + hw * 1.15, top_y + h * 0.10),
            (cx + hw * 1.18, top_y + h * 0.64),
            (cx + hw * 0.74, top_y + h * 0.72),
        ]
        c.path(_catmull_open(handle, 0.30), None, dark_col, max(9.0, w * 0.085))
        pts = [
            (cx - hw * 0.58, base_y), (cx - hw * 0.96, base_y - h * 0.38),
            (cx - hw * 0.84, base_y - h * 0.76), (cx - hw * 0.46, top_y + h * 0.12),
            (cx - hw * 0.62, top_y), (cx + hw * 0.48, top_y),
            (cx + hw * 0.42, top_y + h * 0.22), (cx + hw * 0.84, base_y - h * 0.66),
            (cx + hw * 0.96, base_y - h * 0.38), (cx + hw * 0.58, base_y),
        ]
    else:  # Low generous planter basin
        pts = [
            (cx - hw * 0.64, base_y), (cx - hw * 1.02, base_y - h * 0.52),
            (cx - hw * 0.94, top_y + 18), (cx - hw * 1.00, top_y),
            (cx + hw * 1.00, top_y), (cx + hw * 0.94, top_y + 18),
            (cx + hw * 1.02, base_y - h * 0.52), (cx + hw * 0.64, base_y),
        ]

    c.path(_catmull_closed(pts, 0.20), body_col)
    # Right-side shadow band hugged tightly to the vessel's own right silhouette
    mid_idx = len(pts) // 2
    right_pts = pts[mid_idx:]
    left_inner = [(cx + (px - cx) * 0.18, py) for px, py in reversed(right_pts)]
    shade_poly = [(px - (px - cx) * 0.03, py) for px, py in right_pts] + left_inner
    c.path(_catmull_closed(shade_poly, 0.20), dark_col)
    hi = [
        (cx - hw * 0.56, base_y - h * 0.64), (cx - hw * 0.36, base_y - h * 0.64),
        (cx - hw * 0.40, base_y - h * 0.24), (cx - hw * 0.60, base_y - h * 0.28),
    ]
    c.path(_catmull_closed(hi, 0.30), hi_col)
    # Decorative painted motif matching the vessel style
    band_y = base_y - h * 0.46
    if style in (0, 3):
        wave = [(cx - hw * 0.66 + k * hw * 0.22, band_y + (9 if k % 2 else -9)) for k in range(7)]
        c.path(_catmull_open(wave, 0.32), None, pat_col, max(3.5, h * 0.028))
    elif style == 1:
        for k in range(5):
            px = cx - hw * 0.52 + k * hw * 0.26
            c.circle(px, band_y, max(4.5, w * 0.042), pat_col)
        c.line(cx - hw * 0.64, band_y - h * 0.12, cx + hw * 0.64, band_y - h * 0.12, pat_col, 3.0)
        c.line(cx - hw * 0.64, band_y + h * 0.12, cx + hw * 0.64, band_y + h * 0.12, pat_col, 3.0)
    elif style == 2:
        for off in (-0.36, -0.18, 0.0, 0.18, 0.36):
            c.line(cx + hw * off, top_y + h * 0.26, cx + hw * off, base_y - h * 0.12, pat_col, 3.2)
    elif style == 4:
        for row_off in (-0.10, 0.08):
            wave = [(cx - hw * 0.62 + k * hw * 0.31, band_y + row_off * h + (12 if k % 2 else 0)) for k in range(5)]
            c.path(_catmull_open(wave, 0.06), None, pat_col, 3.2)
    else:
        for k in range(5):
            px = cx - hw * 0.64 + k * hw * 0.32
            c.path(_blob_path(px, band_y, hw * 0.12, h * 0.16, lobes=2, amp=0.05, steps=10), pat_col)
    # Crisp dark rim opening ellipse
    c.path(_ellipse_path(cx, top_y + 2, hw * 0.56, 8.5), dark_col)


def _mini_botanical_icon(c, cx, cy, size, month, primary, secondary, accent):
    """Twelve distinct delicate vector icons for annual calendar headers."""
    m = month
    if m == 1:  # Snow-star hellebore
        _flower(c, cx, cy, 5, size, size * 0.28, size * 0.55, -18, primary, center_color=accent)
    elif m == 2:  # Mimosa cluster
        for ox, oy in [(-0.42, 0.2), (0, -0.25), (0.42, 0.1), (-0.15, 0.35), (0.28, -0.35)]:
            c.circle(cx + ox * size, cy + oy * size, size * 0.30, accent if ox >= 0 else primary)
    elif m == 3:  # Spring tulip
        _tulip(c, cx, cy + size * 0.35, size / 44.0, 0, primary, accent, secondary)
    elif m == 4:  # Poppy bloom
        _flower(c, cx, cy, 4, size, size * 0.26, size * 0.78, 22, primary, center_color=secondary)
    elif m == 5:  # Paired leaves
        _leaf(c, cx, cy + size * 0.45, size * 1.1, size * 0.52, -125, secondary, veins=0)
        _leaf(c, cx, cy + size * 0.45, size * 1.1, size * 0.52, -55, primary, veins=0)
    elif m == 6:  # Summer lemon
        c.path(_blob_path(cx, cy, size * 0.92, size * 0.68, lobes=3, amp=0.05, rot=-20, steps=12), accent)
        _leaf(c, cx - size * 0.35, cy - size * 0.35, size * 0.72, size * 0.32, -135, secondary, veins=0)
    elif m == 7:  # Sunburst daisy
        _flower(c, cx, cy, 8, size, size * 0.34, size * 0.34, 0, accent, center_color=primary)
    elif m == 8:  # Ripe fig
        c.path(_blob_path(cx, cy + size * 0.15, size * 0.68, size * 0.80, lobes=3, amp=0.08, steps=12), primary)
        c.circle(cx, cy - size * 0.60, size * 0.20, secondary)
    elif m == 9:  # Pomegranate
        c.circle(cx, cy + size * 0.10, size * 0.72, primary)
        c.poly([(cx - size * 0.30, cy - size * 0.50), (cx - size * 0.20, cy - size * 0.88), (cx, cy - size * 0.62), (cx + size * 0.20, cy - size * 0.88), (cx + size * 0.30, cy - size * 0.50)], accent)
    elif m == 10:  # Autumn oak lobe
        _scallop_frond(c, cx - size * 0.72, cy + size * 0.55, size * 1.65, size * 0.92, -38, 3, primary)
    elif m == 11:  # Olive pair
        c.path(_ellipse_path(cx - size * 0.34, cy + size * 0.18, size * 0.36, size * 0.26, 25), secondary)
        c.path(_ellipse_path(cx + size * 0.34, cy + size * 0.12, size * 0.36, size * 0.26, -22), secondary)
        _leaf(c, cx, cy - size * 0.25, size * 0.85, size * 0.28, -110, accent, veins=0)
    else:  # Evergreen star sprig
        _star_burst(c, cx, cy, size * 0.95, size * 0.40, 6, -30, secondary, primary)


# ---------------------------------------------------------------------------
# DESIGN 1: matisse-cutouts — Paper Conservatory (month, P)
# ---------------------------------------------------------------------------

def _draw_matisse(c, month):
    W, H = c.w, c.h
    paper, ink, cobalt, coral, green = c.colors
    teal = _mix(c, cobalt, green, 0.46)
    mint = _mix(c, green, paper, 0.58)
    sky = _mix(c, cobalt, paper, 0.68)
    peach = _mix(c, coral, paper, 0.52)
    berry = _mix(c, coral, ink, 0.28)
    deep_green = _mix(c, green, ink, 0.28)
    pale_cobalt = _mix(c, cobalt, paper, 0.89)
    warm_rule = _mix(c, ink, paper, 0.78)

    # Monthly rotating color dominance for the collage backdrop
    bg_shapes = [
        sky, peach, mint, sky, mint, peach,
        sky, peach, mint, peach, sky, mint,
    ]
    hero_a = [cobalt, coral, green, coral, green, coral, cobalt, coral, teal, coral, green, cobalt][month - 1]
    hero_b = [coral, cobalt, coral, cobalt, cobalt, cobalt, coral, green, coral, green, coral, coral][month - 1]
    hero_c = [green, green, cobalt, green, coral, green, green, cobalt, green, cobalt, cobalt, green][month - 1]
    panel_col = bg_shapes[month - 1]
    rng = random.Random(202700 + month * 17)

    # 1. Dynamic sculpted papercut backdrop panels (top art field y = 0..800)
    if month % 4 == 1:
        # Sweeping organic double hill / sea window
        c.path(_blob_path(W * 0.34, 340, 410, 320, lobes=3, amp=0.11, phase=month, rot=-14), panel_col)
        c.path(_blob_path(W * 0.78, 520, 290, 240, lobes=4, amp=0.10, phase=month + 1, rot=22), _mix(c, hero_c, paper, 0.62))
    elif month % 4 == 2:
        # Arched cut-paper Mediterranean niche
        arch = [(110, 745), (110, 270), (240, 95), (500, 42), (760, 95), (890, 270), (890, 745), (710, 730), (500, 755), (290, 732)]
        c.path(_catmull_closed(arch, 0.25), panel_col)
        c.path(_blob_path(780, 170, 185, 165, lobes=3, amp=0.08, phase=month), _mix(c, hero_b, paper, 0.56))
    elif month % 4 == 3:
        # Overlapping asymmetric stacked paper rectangles tilted playfully
        c.poly(_xform([(-380, -250), (320, -280), (360, 250), (-340, 280)], 440, 340, 1.0, -5), panel_col)
        c.poly(_xform([(-220, -180), (250, -160), (220, 220), (-260, 190)], 710, 490, 1.0, 9), _mix(c, hero_a, paper, 0.72))
    else:
        # Giant cut-out scalloped sun-disc / pond
        c.path(_blob_path(500, 370, 420, 330, lobes=7, amp=0.09, phase=month * 0.9, steps=28), panel_col)
        c.path(_blob_path(210, 620, 190, 130, lobes=3, amp=0.10, rot=18), _mix(c, hero_b, paper, 0.60))

    # Intentional floating paper-pebble accents tucked gracefully in open air
    dot_specs = [
        [(135, 455, 22, 18, coral), (855, 240, 28, 22, cobalt)],
        [(825, 190, 26, 21, cobalt), (905, 430, 19, 16, coral)],
        [(185, 195, 24, 19, cobalt), (850, 385, 20, 17, coral)],
        [(835, 185, 26, 22, coral), (165, 585, 22, 18, cobalt)],
    ][month % 4]
    for dx, dy, rx, ry, col in dot_specs:
        c.path(_blob_path(dx, dy, rx, ry, lobes=3, amp=0.10, phase=month, rot=month * 17), col)

    # 2. Monthly evolving hero papercut botanical compositions
    if month == 1:
        # Sea fans & winter camellias
        _scallop_frond(c, 150, 725, 560, 250, -76, 5, hero_a, vein_color=paper, curve=0.22)
        _scallop_frond(c, 845, 710, 480, 215, -108, 4, hero_c, vein_color=paper, curve=-0.20)
        _flower(c, 455, 290, 6, 168, 36, 114, 12, hero_b, alt_color=peach, center_color=ink, stamen_color=paper)
        _flower(c, 690, 515, 6, 98, 22, 66, 28, paper, alt_color=sky, center_color=coral)
        _star_burst(c, 220, 180, 62, 24, 7, 14, coral, paper)
    elif month == 2:
        # Coral mimosa sprays & sweeping kelp spirals
        _scallop_frond(c, 240, 745, 580, 190, -72, 6, cobalt, curve=0.25)
        _scallop_frond(c, 770, 720, 520, 170, -112, 5, green, curve=-0.22)
        _tapered_stem(c, [(470, 745), (495, 520), (540, 290), (620, 120)], 14, 5, ink)
        for ox, oy, r, col in [
            (460, 210, 48, coral), (535, 160, 40, peach), (610, 225, 52, coral),
            (430, 315, 38, coral), (585, 330, 44, peach), (485, 405, 46, coral),
            (370, 255, 32, peach), (655, 145, 34, coral), (530, 258, 30, paper),
        ]:
            c.circle(ox, oy, r, col)
        _tendril(c, 280, 490, 190, -25, 1.8, ink, 5.0)
        _star_burst(c, 770, 220, 52, 20, 6, 8, coral, paper)
    elif month == 3:
        # Dancing tulip chalices & spring acanthus
        _scallop_frond(c, 165, 745, 470, 210, -68, 4, green, vein_color=mint, curve=0.18)
        _scallop_frond(c, 845, 740, 450, 195, -116, 4, teal, vein_color=paper, curve=-0.16)
        _tapered_stem(c, [(380, 750), (350, 520), (310, 295)], 14, 7, deep_green)
        _tapered_stem(c, [(560, 750), (595, 490), (610, 240)], 15, 7, deep_green)
        _tulip(c, 310, 285, 2.7, -14, coral, peach, berry)
        _tulip(c, 590, 250, 2.9, 10, cobalt, sky, ink)
        _tulip(c, 475, 485, 2.1, 4, coral, paper, coral)
        _bird(c, 775, 155, 1.45, -14, ink, cobalt, coral, coral)
    elif month == 4:
        # Giant dancing poppies & arching fern plumes
        _palm_frond(c, 120, 730, 580, 270, -64, 9, green, deep_green, 0.24)
        _palm_frond(c, 880, 730, 520, 230, -122, 8, cobalt, ink, -0.22)
        _tapered_stem(c, [(460, 740), (430, 520), (400, 310)], 13, 6, ink)
        _tapered_stem(c, [(540, 740), (605, 525), (660, 360)], 12, 6, ink)
        _poppy(c, 395, 295, 148, 18, coral, berry, ink, paper)
        _poppy(c, 665, 360, 112, -28, cobalt, ink, coral, paper)
        _star_burst(c, 225, 200, 44, 16, 6, 15, coral, paper)
    elif month == 5:
        # Iconic Matisse monstera conservatory window
        _monstera_leaf(c, 490, 740, 590, 410, -112, green, vein_color=mint, lobes=4)
        _monstera_leaf(c, 535, 745, 520, 360, -64, cobalt, vein_color=sky, lobes=4)
        _flower(c, 240, 285, 5, 112, 26, 78, -10, coral, alt_color=peach, center_color=ink)
        _flower(c, 770, 250, 6, 94, 22, 60, 22, paper, alt_color=peach, center_color=coral)
        _tendril(c, 490, 590, 220, -155, 1.8, coral, 5.5)
    elif month == 6:
        # Solstice sunburst & exuberant fan palms
        _star_burst(c, 500, 275, 205, 122, 12, 8, coral, peach)
        c.circle(500, 275, 102, paper)
        c.circle(500, 275, 68, cobalt)
        _fan_palm(c, 180, 735, 420, -56, 7, 74, green, teal)
        _fan_palm(c, 820, 735, 400, -124, 7, 74, cobalt, green)
        _flower(c, 500, 600, 5, 92, 22, 64, 18, coral, center_color=ink, stamen_color=paper)
    elif month == 7:
        # Coastal reef fronds & cobalt sea coral
        _scallop_frond(c, 195, 735, 590, 260, -72, 6, cobalt, vein_color=sky, curve=0.22)
        _scallop_frond(c, 765, 730, 520, 220, -110, 5, coral, vein_color=peach, curve=-0.24)
        _scallop_frond(c, 480, 740, 420, 175, -88, 5, green, curve=0.14)
        for sx, sy, sr, scol in [(290, 175, 52, coral), (685, 165, 60, cobalt), (510, 250, 40, green)]:
            _star_burst(c, sx, sy, sr, sr * 0.40, 6, sx * 0.2, scol, paper)
        _flower(c, 495, 485, 8, 92, 22, 48, 0, paper, alt_color=peach, center_color=coral)
    elif month == 8:
        # Sculpted fig leaves & split summer figs
        _fig_leaf(c, 465, 740, 430, -116, deep_green, vein_color=mint)
        _fig_leaf(c, 525, 740, 400, -64, green, vein_color=paper)
        _fig(c, 330, 345, 96, -18, cobalt, sky, ink, paper, coral, paper, sliced=True)
        _fig(c, 675, 390, 88, 22, berry, peach, ink, paper, coral, paper, sliced=False)
        _star_burst(c, 515, 155, 68, 28, 8, 12, coral, paper)
        _tendril(c, 640, 260, 165, -35, 1.5, ink, 4.5)
    elif month == 9:
        # Harvest vine scrolls & pomegranate cutouts
        _tendril(c, 180, 260, 320, 12, 2.0, green, 7.0)
        _scallop_frond(c, 815, 725, 540, 240, -118, 5, teal, vein_color=paper, curve=-0.20)
        _fig_leaf(c, 175, 720, 330, -62, green, vein_color=mint)
        _pomegranate(c, 435, 365, 128, -14, coral, peach, berry, paper, coral, peach, sliced=True)
        _pomegranate(c, 680, 250, 82, 20, cobalt, sky, ink, paper, coral, peach, sliced=False)
        _grape_cluster(c, 260, 420, 1.9, cobalt, sky, ink, deep_green)
    elif month == 10:
        # Autumn giant oak lobes & terracotta arcs
        _scallop_frond(c, 250, 740, 600, 265, -74, 5, coral, vein_color=peach, curve=0.22)
        _scallop_frond(c, 770, 740, 560, 240, -112, 5, green, vein_color=mint, curve=-0.20)
        _scallop_frond(c, 505, 745, 420, 195, -90, 4, cobalt, vein_color=sky, curve=0.12)
        _flower(c, 495, 210, 6, 84, 22, 56, 15, paper, alt_color=peach, center_color=coral)
        _bird(c, 240, 205, 1.5, 10, ink, coral, paper, cobalt)
    elif month == 11:
        # Sweeping olive spirals & sculptural branches
        _olive_sprig(c, 120, 645, 620, -44, ink, green, mint, cobalt, sky, 6)
        _olive_sprig(c, 860, 680, 560, -138, ink, teal, paper, coral, peach, 5)
        _star_burst(c, 515, 240, 96, 36, 9, 6, cobalt, paper)
        _tendril(c, 460, 570, 230, -82, 2.0, coral, 5.5)
    else:
        # Winter hellebore star blooms & evergreen cutouts
        _palm_frond(c, 145, 735, 560, 250, -68, 9, deep_green, ink, 0.22)
        _palm_frond(c, 855, 735, 560, 250, -112, 9, teal, ink, -0.22)
        _flower(c, 500, 315, 6, 162, 34, 105, -30, coral, alt_color=paper, center_color=cobalt, stamen_color=ink)
        _star_burst(c, 255, 200, 56, 20, 8, 22, cobalt, paper)
        _star_burst(c, 745, 210, 48, 18, 8, 0, green, paper)

    # Subtle curved white horizon sweep separating collage and calendar cleanly
    c.path(
        f'M-10 742 C240 704 420 770 680 736 C830 716 940 732 1010 746 L1010 {H + 10} L-10 {H + 10} Z',
        paper,
    )

    # 3. Bold sculptural Cooper Bold masthead + organic pebble month badge
    mname = calendar.month_name[month]
    c.text(64, 862, mname, 108, ink, font='slab', align='left', maxw=690)
    c.text(68, 902, f'{MATISSE_TITLES[month].upper()}   ·   {YEAR}', 14.5, _mix(c, ink, paper, 0.28), font='bold', tracking=2.6)

    # Organic hand-cut pebble stamp holding the two-digit month number
    badge_x, badge_y = 874, 826
    badge_col = [coral, cobalt, green][month % 3]
    c.path(_blob_path(badge_x, badge_y, 70, 58, lobes=4, amp=0.11, phase=month * 1.1, rot=month * 11), badge_col)
    c.text(badge_x, badge_y + 20, f'{month:02d}', 58, paper, font='slab', align='center')

    # Thin joyful wave rule above weekday strip
    wave_y = 930
    wave_pts = [(64 + k * 72.5, wave_y + (3.2 if k % 2 else -3.2)) for k in range(13)]
    c.path(_catmull_open(wave_pts, 0.35), None, _mix(c, hero_a, paper, 0.35), 2.2)

    # 4. Crisp airy 7-column Monday-first grid (fixed 6-row pitch for entire series)
    gx, gy = 60, 964
    gw, gh = W - 120, 396
    col_w = gw / 7.0
    row_h = (gh - 36) / 6.0

    for ci, dow in enumerate(c.headings(DOW_SHORT)):
        cx = gx + (ci + 0.5) * col_w
        dcol = badge_col if c.weekday(ci) >= 5 else ink
        c.text(cx, gy + 14, dow, 14, dcol, font='bold', align='center', tracking=1.6)

    weeks = c.weeks(month)
    for ri, wk in enumerate(weeks):
        ry = gy + 36 + ri * row_h
        c.line(gx, ry, gx + gw, ry, warm_rule, 1.0)
        for ci, day in enumerate(wk):
            if not day:
                continue
            cx = gx + (ci + 0.5) * col_w
            cy = ry + row_h * 0.52
            if c.weekday(ci) >= 5:
                c.path(_blob_path(cx, cy, 24, 21, lobes=3, amp=0.06, phase=day * 0.7), pale_cobalt)
            if day == 1:
                c.circle(cx, cy, 21, badge_col)
                num_col = paper
            else:
                num_col = badge_col if c.weekday(ci) >= 5 else ink
            c.text(cx, cy + 9, str(day), 26, num_col, font='slab' if day == 1 else 'bold', align='center')
            c.day(date(YEAR, month, day), cx, cy)

    # Subtle bottom rule & dot cadence
    c.line(gx, gy + 36 + 6 * row_h, gx + gw, gy + 36 + 6 * row_h, warm_rule, 1.0)
    for k in range(12):
        dx = gx + 14 + k * 21
        dy = 1380
        c.circle(dx, dy, 5.2 if k + 1 == month else 3.0, badge_col if k + 1 == month else warm_rule)


# ---------------------------------------------------------------------------
# DESIGN 2: citrus-orchard — Riviera Orchard (month, L)
# ---------------------------------------------------------------------------

def _draw_orchard_art(c, month, W, H):
    paper, ink, gold, green, orange = c.colors
    citron = _mix(c, gold, green, 0.36)
    leaf_hi = _mix(c, green, paper, 0.25)
    leaf_dark = _mix(c, green, ink, 0.34)
    butter = _mix(c, gold, paper, 0.58)
    cream_wash = _mix(c, gold, paper, 0.80)
    apricot = _mix(c, orange, gold, 0.45)
    crimson = _mix(c, orange, ink, 0.26)
    blush = _mix(c, orange, paper, 0.62)
    bark = _mix(c, ink, orange, 0.32)

    # Left full-bleed warm sunlit wall panel (x = 0..765)
    c.rect(0, 0, 760, H, cream_wash)
    # Soft arched Riviera plaster opening framing the branch scene
    arch = [
        (38, H + 10), (38, 330), (95, 118), (245, 42), (392, 34),
        (540, 48), (675, 128), (722, 330), (722, H + 10),
    ]
    panel_tone = [blush, butter, blush, butter, blush, butter, butter, blush, blush, butter, _mix(c, green, paper, 0.72), butter][month - 1]
    c.path(_catmull_closed(arch, 0.22), panel_tone)
    # Sun circle peeking inside the arch (position drifts gently with the seasons!)
    sun_x = 185 + (month - 1) * 34
    sun_y = 260 + abs(month - 6.5) * 42
    c.circle(sun_x, sun_y, 130, paper)

    # Shared graceful main orchard branch sweeping diagonally from top-left across panel
    branch_main = [(-30, 120), (140, 225), (345, 295), (545, 405), (675, 535)]
    branch_low = [(90, 200), (195, 415), (255, 585), (295, 690)]
    branch_up = [(315, 285), (435, 195), (595, 165), (710, 205)]
    _tapered_stem(c, branch_main, 34, 10, bark)
    _tapered_stem(c, branch_low, 22, 8, bark)
    _tapered_stem(c, branch_up, 18, 6, bark)
    # Short organic hanging fruit pedicels tucked behind fruit silhouettes (fruiting months only)
    if month in (1, 2, 6, 7, 8, 9, 10, 12):
        for p0, p1 in [
            ((232, 260), (222, 325)), ((468, 362), (458, 430)), ((538, 178), (538, 240)),
        ]:
            c.line(p0[0], p0[1], p1[0], p1[1], bark, 5.5)

    # Rich layered glossy citrus/orchard leaves along all three boughs
    leaf_spots = [
        (95, 165, 138, 62, -48, green, leaf_dark),
        (165, 145, 145, 64, -18, leaf_hi, green),
        (255, 215, 132, 58, -62, green, leaf_dark),
        (365, 235, 150, 68, -28, leaf_hi, green),
        (460, 185, 126, 56, -75, green, leaf_dark),
        (555, 175, 132, 60, -25, citron, green),
        (615, 245, 118, 52, 22, green, leaf_dark),
        (215, 310, 142, 62, 132, leaf_hi, green),
        (320, 345, 148, 64, 108, green, leaf_dark),
        (445, 370, 140, 62, 48, citron, green),
        (540, 465, 136, 58, -14, green, leaf_dark),
        (610, 515, 125, 56, 38, leaf_hi, green),
        (165, 445, 138, 60, 148, green, leaf_dark),
        (250, 515, 130, 58, 22, leaf_hi, green),
        (210, 640, 140, 60, 128, green, leaf_dark),
        (315, 695, 122, 52, 30, citron, green),
        (395, 575, 112, 48, 62, green, leaf_dark),
    ]
    if month in (3, 11):
        # Airier olive / almond leaves
        leaf_spots = [(x, y, ln * 0.92, wd * 0.54, ang, lc, sc) for x, y, ln, wd, ang, lc, sc in leaf_spots]
    for lx, ly, ln, wd, ang, lc, sc in leaf_spots:
        _leaf(c, lx, ly, ln, wd, ang, lc, vein_color=butter, shadow_color=sc, curve=0.14)

    # Monthly fruiting hero illustrations (with authentic cut cross-sections!)
    if month == 1:  # Blood Orange
        _citrus(c, 220, 385, 84, 82, 12, orange, apricot, crimson, paper, crimson, butter)
        _citrus(c, 455, 495, 76, 74, -22, orange, apricot, crimson, paper, crimson, butter)
        _citrus(c, 535, 290, 62, 60, 35, apricot, gold, orange, paper, crimson, butter)
        _citrus(c, 330, 745, 114, 114, 18, orange, apricot, crimson, paper, crimson, butter, sliced=True)
        _citrus(c, 165, 815, 68, 68, -12, crimson, orange, ink, paper, orange, butter, sliced=True)
    elif month == 2:  # Meyer Lemon & blossoms
        _citrus(c, 200, 380, 90, 66, 36, gold, butter, apricot, paper, butter, bark, nipple=True)
        _citrus(c, 465, 485, 84, 62, -28, gold, butter, apricot, paper, butter, bark, nipple=True)
        _citrus(c, 555, 265, 68, 50, 22, citron, butter, green, paper, butter, bark, nipple=True)
        _citrus(c, 285, 745, 108, 108, 10, gold, butter, apricot, paper, butter, bark, sliced=True)
        for bx, by, br in [(145, 235, 36), (395, 295, 40), (630, 415, 32), (370, 565, 34)]:
            _flower(c, bx, by, 5, br, br * 0.24, br * 0.62, bx * 0.3, paper, center_color=gold, stamen_color=orange)
    elif month == 3:  # Almond Blossom
        for bx, by, br in [
            (165, 245, 58), (285, 195, 46), (425, 250, 66), (565, 205, 52),
            (630, 370, 48), (210, 430, 62), (355, 455, 54), (495, 470, 60),
            (255, 625, 58), (345, 735, 50), (520, 625, 44),
        ]:
            _flower(c, bx, by, 5, br, br * 0.24, br * 0.66, bx * 0.4, paper, alt_color=blush, center_color=orange, stamen_color=gold)
        _bird(c, 465, 775, 1.55, -14, green, citron, orange, leaf_dark)
    elif month == 4:  # Golden Loquat clusters
        for cx, cy, r in [
            (225, 385, 46), (295, 415, 42), (245, 455, 44),
            (465, 475, 50), (535, 505, 44), (485, 550, 42),
            (545, 265, 38), (595, 295, 36), (265, 695, 48), (335, 725, 44), (295, 775, 40),
        ]:
            _citrus(c, cx, cy, r * 0.85, r * 1.05, cx * 0.2 - 30, gold, butter, apricot, paper, apricot, bark)
    elif month == 5:  # Orchard Cherries
        _cherry_pair(c, 220, 295, 1.45, -12, bark, crimson, blush, ink)
        _cherry_pair(c, 445, 355, 1.60, 8, bark, orange, butter, crimson)
        _cherry_pair(c, 575, 210, 1.25, -8, bark, crimson, blush, ink)
        _cherry_pair(c, 265, 555, 1.65, 10, bark, crimson, blush, ink)
        for bx, by, br in [(370, 265, 34), (165, 480, 32), (595, 515, 30)]:
            _flower(c, bx, by, 5, br, br * 0.24, br * 0.62, by * 0.3, paper, center_color=gold)
    elif month == 6:  # Summer Apricots
        for cx, cy, r, ang in [
            (235, 375, 76, -15), (465, 480, 82, 18), (545, 285, 68, -24),
            (315, 715, 86, 12), (175, 770, 62, -18),
        ]:
            _citrus(c, cx, cy, r, r * 0.96, ang, apricot, butter, orange, paper, gold, crimson)
            c.circle(cx + r * 0.14, cy - r * 0.10, r * 0.44, _mix(c, orange, apricot, 0.42))
    elif month == 7:  # Amalfi Lemons
        _citrus(c, 210, 375, 102, 74, 28, gold, butter, apricot, paper, butter, bark, nipple=True)
        _citrus(c, 485, 495, 96, 70, -24, gold, butter, apricot, paper, butter, bark, nipple=True)
        _citrus(c, 560, 265, 76, 56, 16, gold, butter, apricot, paper, butter, bark, nipple=True)
        _citrus(c, 330, 765, 122, 122, 0, gold, butter, apricot, paper, butter, bark, sliced=True)
        _citrus(c, 155, 845, 66, 66, 22, citron, butter, green, paper, butter, bark, sliced=True)
        for bx, by, br in [(365, 290, 40), (635, 405, 36)]:
            _flower(c, bx, by, 5, br, br * 0.24, br * 0.64, bx, paper, center_color=gold, stamen_color=orange)
    elif month == 8:  # Ripe Figs
        _fig_leaf(c, 370, 315, 225, -45, green, butter)
        _fig(c, 225, 385, 78, -16, crimson, blush, ink, paper, orange, gold, sliced=False)
        _fig(c, 485, 495, 84, 18, crimson, blush, ink, paper, orange, gold, sliced=True)
        _fig(c, 545, 275, 66, -12, _mix(c, green, gold, 0.35), butter, leaf_dark, paper, crimson, gold, sliced=False)
        _fig(c, 295, 745, 98, -8, crimson, blush, ink, paper, orange, gold, sliced=True)
    elif month == 9:  # Pomegranates
        _pomegranate(c, 220, 380, 88, -16, crimson, orange, ink, paper, orange, butter, sliced=False)
        _pomegranate(c, 485, 485, 94, 18, orange, apricot, crimson, paper, crimson, orange, sliced=True)
        _pomegranate(c, 560, 275, 72, -10, crimson, orange, ink, paper, orange, butter, sliced=False)
        _pomegranate(c, 295, 755, 108, -14, crimson, orange, ink, paper, orange, butter, sliced=True)
    elif month == 10:  # Persimmons
        for cx, cy, rx, ry, ang in [
            (225, 385, 88, 68, 10), (475, 485, 92, 72, -14),
            (555, 275, 70, 56, 18), (305, 745, 98, 76, -6),
        ]:
            _citrus(c, cx, cy, rx, ry, ang, orange, apricot, crimson, paper, apricot, bark)
            _flower(c, cx, cy - ry * 0.80, 4, rx * 0.42, rx * 0.16, rx * 0.30, 45, leaf_dark)
    elif month == 11:  # Olive Grove
        _olive_sprig(c, 95, 185, 460, 18, bark, green, leaf_hi, ink, citron, 6)
        _olive_sprig(c, 165, 360, 430, 42, bark, leaf_hi, green, leaf_dark, gold, 6)
        _olive_sprig(c, 195, 585, 410, 26, bark, green, leaf_hi, crimson, apricot, 5)
        for ox, oy, ang, col in [
            (315, 795, -20, ink), (385, 835, 35, leaf_dark),
            (465, 790, 12, ink), (245, 845, -10, leaf_dark),
        ]:
            c.path(_ellipse_path(ox, oy, 38, 28, ang), col)
            c.circle(ox - 10, oy - 8, 8, leaf_hi)
    else:  # Winter Mandarin
        _citrus(c, 215, 385, 82, 72, -10, orange, gold, crimson, paper, orange, butter)
        _citrus(c, 470, 490, 88, 76, 14, apricot, gold, orange, paper, orange, butter)
        _citrus(c, 555, 275, 68, 58, -16, orange, gold, crimson, paper, orange, butter)
        _citrus(c, 315, 755, 110, 110, 15, orange, gold, crimson, paper, apricot, butter, sliced=True)
        for bx, by, br in [(140, 250, 36), (390, 265, 34), (620, 445, 36)]:
            _flower(c, bx, by, 5, br, br * 0.24, br * 0.64, by, paper, center_color=gold, stamen_color=orange)

    # Subtle falling blossom/leaf accent near bottom right of art panel
    _leaf(c, 560, 885, 88, 36, -15, citron, vein_color=butter, veins=2)
    _butterfly(c, 610, 165, 0.92, 18, gold, orange, ink)


def _draw_orchard(c, month):
    W, H = c.w, c.h
    paper, ink, gold, green, orange = c.colors
    rule_col = _mix(c, ink, paper, 0.78)
    wknd_tint = _mix(c, gold, paper, 0.88)
    muted = _mix(c, ink, paper, 0.45)

    _draw_orchard_art(c, month, W, H)

    # Clean hairline separator between art wall and cream calendar folio
    c.line(760, 48, 760, H - 48, _mix(c, ink, paper, 0.82), 1.0)

    # Right editorial calendar sheet (x = 804..1360)
    rx = 806
    rw = W - rx - 54  # 554
    mname = calendar.month_name[month]

    # Masthead: luminous italic serif month + refined botanical subtitle
    c.text(rx, 100, f'{month:02d}  /  {YEAR}', 14.5, orange, font='mono', tracking=2.6)
    c.text(rx, 188, mname, 88, ink, font='italic', maxw=rw)
    c.text(rx, 232, ORCHARD_TITLES[month], 20, green, font='italic')

    # Delicate sprig divider
    dy = 250
    c.line(rx, dy, rx + rw * 0.76, dy, rule_col, 1.0)
    _leaf(c, rx + rw * 0.81, dy, 34, 14, -18, green, veins=0)
    _leaf(c, rx + rw * 0.81, dy, 28, 12, 18, gold, veins=0)
    c.circle(rx + rw * 0.91, dy, 4.5, orange)

    # Open-ruled Bodoni calendar grid (fixed 6-row pitch for all 12 months)
    gx, gy = rx, 294
    col_w = rw / 7.0
    row_h = 84.0

    for ci, dow in enumerate(c.headings(DOW_TITLE)):
        cx = gx + (ci + 0.5) * col_w
        c.text(cx, gy + 14, dow, 14, orange if c.weekday(ci) >= 5 else muted, font='italic' if c.weekday(ci) < 5 else 'bold', align='center')

    c.line(gx, gy + 30, gx + rw, gy + 30, ink, 1.2)
    weeks = c.weeks(month)
    for ri, wk in enumerate(weeks):
        ry = gy + 30 + ri * row_h
        if ri > 0:
            c.line(gx, ry, gx + rw, ry, rule_col, 0.9)
        for ci, day in enumerate(wk):
            if not day:
                continue
            cx = gx + (ci + 0.5) * col_w
            cy = ry + row_h * 0.52
            if c.weekday(ci) >= 5:
                c.rect(gx + ci * col_w + 5, ry + 7, col_w - 10, row_h - 14, wknd_tint, r=10)
            if day == 1:
                c.circle(cx, cy, 24, orange)
                ncol = paper
            else:
                ncol = orange if c.weekday(ci) >= 5 else ink
            c.text(cx, cy + 10, str(day), 30, ncol, font='serif', align='center')
            c.day(date(YEAR, month, day), cx, cy)
    c.line(gx, gy + 30 + 6 * row_h, gx + rw, gy + 30 + 6 * row_h, ink, 1.2)

    # Generous quiet bottom notes strip with mini sliced citrus stamp
    ny = 862
    c.text(rx, ny - 6, 'Notes', 16, muted, font='italic')
    c.line(rx, ny + 18, rx + rw - 82, ny + 18, rule_col, 0.9)
    c.line(rx, ny + 54, rx + rw - 82, ny + 54, rule_col, 0.9)
    butter = _mix(c, gold, paper, 0.58)
    _citrus(c, rx + rw - 34, ny + 26, 29, 29, month * 20, gold if month % 2 == 0 else orange, butter, orange, paper, gold if month % 2 else orange, ink, sliced=True)


# ---------------------------------------------------------------------------
# DESIGN 3: terracotta-herbarium — Terracotta Herbarium (month, P)
# ---------------------------------------------------------------------------

def _draw_bouquet(c, month, W, H):
    paper, ink, terra, sage, ochre = c.colors
    blush = _mix(c, terra, paper, 0.52)
    rust = _mix(c, terra, ink, 0.30)
    sage_hi = _mix(c, sage, paper, 0.42)
    sage_dark = _mix(c, sage, ink, 0.34)
    gold_hi = _mix(c, ochre, paper, 0.48)
    sand_mid = _mix(c, ochre, paper, 0.72)
    plaster = _mix(c, terra, paper, 0.80)

    table_y = 1170
    # Warm sunlit arch niche behind still life (taller & richer to ground the folio!)
    arch = [(105, table_y), (105, 720), (255, 575), (500, 548), (745, 575), (895, 720), (895, table_y)]
    c.path(_catmull_closed(arch, 0.22), plaster if month % 2 else sand_mid)
    # Tablecloth / stone plinth horizon strip
    table_col = _mix(c, sage, paper, 0.74) if month % 3 == 0 else (_mix(c, ochre, paper, 0.58) if month % 3 == 1 else _mix(c, terra, paper, 0.68))
    c.rect(0, table_y, W, H - table_y, table_col)
    # Continuous scalloped linen edge along tabletop on odd months
    c.line(0, table_y, W, table_y, _mix(c, ink, paper, 0.65), 1.4)
    if month % 2 == 1:
        sc_w = W / 12.0
        for k in range(12):
            sx0 = k * sc_w
            c.path(f'M{_f(sx0)} {_f(table_y)} A{_f(sc_w * 0.5)} 24 0 0 0 {_f(sx0 + sc_w)} {_f(table_y)} Z', _mix(c, paper, table_col, 0.30))
    # Soft cast shadow ellipse under vase
    vase_cx = 500 + (month % 3 - 1) * 44
    vase_base_y = table_y + 84
    vase_w = 248 if month % 6 != 5 else 298
    vase_h = 286 if month % 6 != 5 else 218
    vase_top_y = vase_base_y - vase_h
    c.path(_ellipse_path(vase_cx + 40, vase_base_y + 4, 174, 28, -2), _mix(c, ink, table_col, 0.78))

    # Every stem originates INSIDE the exact vase opening!
    stem_base = (vase_cx, vase_top_y + 22)

    # Rich evolving bouquet stems behind the vase rim
    rng = random.Random(202730 + month * 29)
    n_stems = 7
    tips = []
    for k in range(n_stems):
        spread = (k - (n_stems - 1) / 2.0) / ((n_stems - 1) / 2.0)
        tx = vase_cx + spread * rng.uniform(230, 320)
        ty = rng.uniform(615, 750) + abs(spread) * 65
        mx = vase_cx + spread * rng.uniform(85, 140)
        my = (vase_top_y + ty) * 0.50
        _tapered_stem(c, [stem_base, (mx, my), (tx, ty)], 9.5, 4.0, sage_dark if k % 2 else sage)
        # Side leaves along each graceful stem
        ang = math.degrees(math.atan2(ty - my, tx - mx))
        _leaf(c, mx, my, 86, 30, ang - 46, sage if k % 2 else sage_hi, vein_color=paper, veins=2)
        _leaf(c, mx, my, 78, 26, ang + 46, sage_hi if k % 2 else sage, vein_color=paper, veins=2)
        tips.append((tx, ty, ang))

    # Species per month
    if month == 1:  # Camellia & Eucalyptus
        for i, (tx, ty, ang) in enumerate(tips):
            if i % 2 == 0:
                _flower(c, tx, ty, 6, 66, 16, 46, i * 18, terra if i == 2 else paper, alt_color=blush, center_color=ochre, stamen_color=ink)
            else:
                for step in (0.28, 0.48, 0.68, 0.88):
                    px, py = stem_base[0] + (tx - stem_base[0]) * step, stem_base[1] + (ty - stem_base[1]) * step
                    _leaf(c, px, py, 36, 28, ang - 68, sage_hi if i == 3 else sage, vein_color=paper, veins=0)
                    _leaf(c, px, py - 4, 36, 28, ang + 68, sage if i == 3 else sage_hi, vein_color=paper, veins=0)
    elif month == 2:  # Mimosa & Rosemary
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (1, 3, 5):
                for d in range(8):
                    c.circle(tx + rng.uniform(-44, 44), ty + rng.uniform(-38, 38), rng.uniform(13, 21), ochre if d % 2 else gold_hi)
            else:
                _olive_sprig(c, stem_base[0], stem_base[1] - 20, 290, ang, sage_dark, sage, sage_hi, terra, blush, 6)
    elif month == 3:  # Tulips & Meadow Grass
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (0, 2, 4, 6):
                _tulip(c, tx, ty + 18, 1.45, ang + 90, terra if i % 4 else ochre, blush if i % 4 else gold_hi, rust)
            else:
                _wheat(c, (stem_base[0] + tx) * 0.5, (stem_base[1] + ty) * 0.5, 195, ang, sage_hi, ochre, 6)
    elif month == 4:  # Poppy & Chamomile
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (1, 3, 5):
                _poppy(c, tx, ty, 68, i * 24, terra, rust, ink, gold_hi)
            else:
                _flower(c, tx, ty, 9, 44, 15, 18, i * 12, paper, center_color=ochre)
    elif month == 5:  # Anemone & Olive
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (0, 2, 4, 6):
                _flower(c, tx, ty, 6, 58, 19, 42, i * 15, paper if i in (0, 6) else blush, alt_color=terra if i == 2 else None, center_color=ink, stamen_color=ochre)
            else:
                _olive_sprig(c, (stem_base[0] + tx) * 0.5, (stem_base[1] + ty) * 0.5, 175, ang, sage_dark, sage, sage_hi, ink, sage_hi, 4)
    elif month == 6:  # Lavender & Wheat
        for i, (tx, ty, ang) in enumerate(tips):
            if i % 2 == 0:
                _lavender(c, stem_base[0], stem_base[1] - 10, math.hypot(tx - stem_base[0], ty - stem_base[1]), ang, sage_dark, rust, blush, 8)
            else:
                _wheat(c, stem_base[0], stem_base[1] - 10, math.hypot(tx - stem_base[0], ty - stem_base[1]), ang, ochre, gold_hi, 8)
    elif month == 7:  # Wild Cosmos & Fern
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (0, 3, 6):
                _palm_frond(c, stem_base[0], stem_base[1] - 10, 285, 118, ang, 7, sage, sage_dark, 0.14)
            else:
                _flower(c, tx, ty, 8, 56, 14, 28, i * 14, terra if i % 2 else blush, alt_color=paper, center_color=ochre)
    elif month == 8:  # Sunflower & Thyme
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (1, 3, 5):
                _flower(c, tx, ty, 12, 74 if i == 3 else 56, 28 if i == 3 else 21, 24, i * 10, ochre, alt_color=gold_hi, center_color=rust, stamen_color=paper)
            else:
                _lavender(c, (stem_base[0] + tx) * 0.5, (stem_base[1] + ty) * 0.5, 165, ang, sage_dark, sage, sage_hi, 6)
    elif month == 9:  # Dahlia & Grapevine
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (0, 2, 4, 6):
                _flower(c, tx, ty, 10, 62, 18, 28, i * 18, terra if i % 4 else rust, alt_color=blush, center_color=ochre)
            else:
                _tendril(c, tx - 30, ty + 30, 120, ang - 40, 1.8, sage_dark, 3.8)
    elif month == 10:  # Rosehip & Oak Leaf
        for i, (tx, ty, ang) in enumerate(tips):
            if i % 2 == 0:
                _scallop_frond(c, (stem_base[0] + tx) * 0.48, (stem_base[1] + ty) * 0.48, 210, 98, ang, 4, ochre if i == 2 else terra, vein_color=rust)
            else:
                for ox, oy in [(-18, 0), (14, -22), (24, 16), (-4, 24)]:
                    c.path(_ellipse_path(tx + ox, ty + oy, 14, 18, ox), terra if oy < 0 else rust)
                    c.circle(tx + ox, ty + oy - 15, 3.5, ink)
    elif month == 11:  # Honesty Seed Discs & Sage
        for i, (tx, ty, ang) in enumerate(tips):
            if i in (1, 3, 5):
                for ox, oy, r in [(-24, 26, 26), (22, 6, 28), (-10, -28, 24), (16, -54, 22)]:
                    c.circle(tx + ox, ty + oy, r, paper)
                    c.circle(tx + ox, ty + oy, r - 2.5, gold_hi)
                    c.circle(tx + ox, ty + oy, r - 6, paper)
            else:
                _leaf(c, (stem_base[0] + tx) * 0.5, (stem_base[1] + ty) * 0.5, 165, 58, ang, sage, vein_color=paper, veins=3)
    else:  # Hellebore & Cypress
        for i, (tx, ty, ang) in enumerate(tips):
            if i % 2 == 0:
                _palm_frond(c, stem_base[0], stem_base[1] - 10, 295, 122, ang, 8, sage_dark, ink, 0.14)
            else:
                _flower(c, tx, ty, 5, 62, 18, 48, i * 20, paper, alt_color=blush, center_color=ochre, stamen_color=rust)

    # Hero vessel sitting solidly on the tabletop
    vase_col = [terra, ochre, sage, terra, rust, ochre][month % 6]
    vase_dark = _mix(c, vase_col, ink, 0.34)
    vase_hi = _mix(c, vase_col, paper, 0.34)
    pat_col = paper if vase_col != ochre else ink
    _vase(c, vase_cx, vase_base_y, vase_w, vase_h, month - 1, vase_col, vase_dark, vase_hi, pat_col)

    # Resting fallen botanical accent on the table beside the vessel
    drop_x = vase_cx - 265 if vase_cx > 495 else vase_cx + 255
    if month % 3 == 0:
        _fig(c, drop_x, table_y + 72, 42, -24, rust, blush, ink, paper, terra, gold_hi, sliced=True)
    elif month % 3 == 1:
        _flower(c, drop_x, table_y + 78, 5, 36, 10, 24, 15, paper, center_color=ochre)
    else:
        _pomegranate(c, drop_x, table_y + 74, 42, 18, terra, blush, rust, paper, rust, terra, sliced=False)


def _draw_herbarium(c, month):
    W, H = c.w, c.h
    paper, ink, terra, sage, ochre = c.colors
    rule_col = _mix(c, ink, paper, 0.72)
    wknd_bg = _mix(c, terra, paper, 0.88)

    # Delicate herbarium double border around upper folio
    c.rect(36, 36, W - 72, H - 72, None, rule_col, 1.4, r=14)
    c.rect(46, 46, W - 92, H - 92, None, _mix(c, ink, paper, 0.84), 0.7, r=10)

    # Lower hero terracotta vase bouquet (drawn first so upper title stays crisp)
    _draw_bouquet(c, month, W, H)

    # Top title banner
    mname = calendar.month_name[month]
    c.text(72, 92, f'{calendar.month_name[month].upper()}   ·   {YEAR}', 13.5, terra, font='mono', tracking=2.4)
    c.text(W - 72, 92, HERBARIUM_TITLES[month], 16, sage, font='italic', align='right')
    c.text(70, 178, mname, 94, ink, font='italic', maxw=710)
    c.text(W - 72, 174, f'{month:02d}', 76, _mix(c, terra, paper, 0.25), font='serif', align='right')

    # Date-first calendar matrix neatly placed across upper band (y = 212..546)
    gx, gy = 70, 212
    gw = W - 140
    col_w = gw / 7.0
    row_h = 50.0

    c.line(gx, gy, gx + gw, gy, ink, 1.2)
    for ci, dow in enumerate(c.headings(DOW_SHORT)):
        cx = gx + (ci + 0.5) * col_w
        c.text(cx, gy + 24, dow, 12.5, terra if c.weekday(ci) >= 5 else _mix(c, ink, paper, 0.42), font='mono', align='center', tracking=1.8)
    c.line(gx, gy + 36, gx + gw, gy + 36, rule_col, 0.9)

    weeks = c.weeks(month)
    for ri, wk in enumerate(weeks):
        ry = gy + 36 + ri * row_h
        if ri > 0:
            c.line(gx, ry, gx + gw, ry, _mix(c, ink, paper, 0.85), 0.7)
        for ci, day in enumerate(wk):
            if not day:
                continue
            cx = gx + (ci + 0.5) * col_w
            cy = ry + row_h * 0.52
            if c.weekday(ci) >= 5:
                c.rect(gx + ci * col_w + 10, ry + 5, col_w - 20, row_h - 10, wknd_bg, r=8)
            if day == 1:
                c.circle(cx, cy, 17, terra)
                ncol = paper
            else:
                ncol = terra if c.weekday(ci) >= 5 else ink
            c.text(cx, cy + 8, str(day), 24, ncol, font='bold' if day == 1 else 'serif', align='center')
            c.day(date(YEAR, month, day), cx, cy)
    c.line(gx, gy + 36 + 6 * row_h, gx + gw, gy + 36 + 6 * row_h, ink, 1.2)


# ---------------------------------------------------------------------------
# DESIGN 4: aegean-botanica — Cobalt Garden (month, L)
# ---------------------------------------------------------------------------

def _draw_aegean(c, month):
    W, H = c.w, c.h
    indigo, ivory, coral, gold, jade = c.colors
    sea_teal = _mix(c, jade, indigo, 0.44)
    deep_jade = _mix(c, jade, indigo, 0.62)
    mint = _mix(c, jade, ivory, 0.48)
    blush = _mix(c, coral, ivory, 0.42)
    pale_gold = _mix(c, gold, ivory, 0.52)
    rule_col = _mix(c, ivory, indigo, 0.72)
    muted_iv = _mix(c, ivory, indigo, 0.36)

    # Full-bleed subtle undulating twilight wave contour in the deep cobalt ground
    c.path(f'M845 -10 C780 280 960 560 805 {H + 10} L{W + 10} {H + 10} L{W + 10} -10 Z', _mix(c, jade, indigo, 0.78))

    # Glowing moon / sun orb drifting across right nocturnal garden
    orb_x = 1140 + math.sin(month * 0.9) * 65
    orb_y = 205 + math.cos(month * 0.7) * 52
    c.circle(orb_x, orb_y, 118, gold if month % 2 else blush)
    if month % 2 == 0:
        # Crisp crescent moon cutout matched to deep field
        c.circle(orb_x - 36, orb_y - 26, 98, _mix(c, jade, indigo, 0.78))
    else:
        # Sun corona rays
        _star_burst(c, orb_x, orb_y, 148, 122, 16, month * 7, _mix(c, gold, indigo, 0.35))
        c.circle(orb_x, orb_y, 108, gold)

    # Tiny drifting night stars / fireflies across right sky (clear of sun/moon disc!)
    rng = random.Random(202760 + month * 31)
    for _ in range(18):
        sx = rng.uniform(865, 1375)
        sy = rng.uniform(55, 835)
        if math.hypot(sx - orb_x, sy - orb_y) < 168:
            continue
        sr = rng.uniform(4.5, 11.5)
        _star_burst(c, sx, sy, sr, sr * 0.32, 4, rng.uniform(0, 45), ivory if rng.random() > 0.35 else pale_gold)

    # Rich evolving nocturnal botanical garden exploding on the RIGHT (x = 850..1414)
    if month == 1:  # Night Jasmine & Camellia
        _palm_frond(c, 1390, 920, 620, 240, -122, 9, sea_teal, deep_jade, -0.22)
        _tapered_stem(c, [(1145, 920), (1120, 680), (1065, 420)], 17, 7, jade)
        _flower(c, 1055, 405, 6, 138, 30, 88, 12, ivory, alt_color=blush, center_color=gold, stamen_color=coral)
        _flower(c, 1255, 635, 5, 108, 22, 74, -18, coral, alt_color=blush, center_color=gold)
        _flower(c, 985, 725, 5, 78, 18, 50, 24, pale_gold, center_color=coral)
    elif month == 2:  # Mimosa Dusk
        _fan_palm(c, 1340, 910, 470, -118, 8, 82, jade, sea_teal)
        _tapered_stem(c, [(1060, 930), (1120, 640), (1210, 340)], 18, 8, mint)
        for ox, oy, r, col in [
            (1140, 355, 42, gold), (1220, 295, 48, pale_gold), (1295, 365, 38, gold),
            (1080, 455, 44, pale_gold), (1175, 465, 40, gold), (1250, 505, 44, coral),
            (1020, 560, 38, gold), (1110, 600, 42, pale_gold), (1205, 630, 36, gold),
        ]:
            c.circle(ox, oy, r, col)
    elif month == 3:  # Bougainvillea Arch
        _tapered_stem(c, [(1390, 900), (1260, 610), (1095, 350), (935, 180)], 22, 8, deep_jade)
        for px, py, ang in [(1265, 600, -145), (1175, 475, -130), (1095, 355, -152), (1010, 255, -140), (1245, 745, -120)]:
            _leaf(c, px, py, 108, 48, ang, jade, vein_color=mint, veins=2)
            _flower(c, px - 24, py - 24, 3, 74, 14, 62, ang, coral, alt_color=blush, center_color=ivory)
        _butterfly(c, 1265, 295, 1.35, -24, gold, ivory, coral)
    elif month == 4:  # Prickly Pear & Coral Tunas
        _prickly_pear(c, 1135, 845, 2.35, -6, jade, mint, coral, ivory)
        _flower(c, 1095, 515, 7, 68, 16, 38, 15, gold, center_color=coral)
        _flower(c, 1235, 645, 6, 56, 14, 34, -10, blush, center_color=gold)
    elif month == 5:  # Agave & Coral Poppies
        _fan_palm(c, 1155, 865, 515, -90, 9, 108, jade, mint)
        _tapered_stem(c, [(1060, 865), (1020, 560), (995, 355)], 14, 6, mint)
        _tapered_stem(c, [(1225, 865), (1260, 610), (1285, 435)], 14, 6, mint)
        _poppy(c, 995, 355, 116, 14, coral, blush, indigo, gold)
        _poppy(c, 1285, 435, 92, -20, gold, pale_gold, indigo, coral)
    elif month == 6:  # Solstice Palms & Hibiscus
        _palm_frond(c, 1340, 885, 610, 250, -126, 10, jade, sea_teal, -0.22)
        _palm_frond(c, 985, 895, 520, 215, -68, 9, mint, jade, 0.24)
        _flower(c, 1160, 485, 5, 155, 28, 108, -12, coral, alt_color=blush, center_color=gold, stamen_color=ivory)
        _star_burst(c, 965, 240, 48, 18, 8, 12, gold, coral)
    elif month == 7:  # Giant Coral Hibiscus
        _monstera_leaf(c, 1265, 890, 520, 340, -122, jade, vein_color=mint, lobes=4)
        _flower(c, 1095, 450, 5, 162, 30, 114, 18, coral, alt_color=gold, center_color=indigo, stamen_color=ivory)
        _flower(c, 1275, 665, 5, 104, 20, 74, -22, ivory, alt_color=blush, center_color=coral, stamen_color=gold)
    elif month == 8:  # Mediterranean Oleander Moon
        _tapered_stem(c, [(1345, 915), (1215, 650), (1085, 415)], 18, 8, mint)
        for lx, ly, ang in [(1265, 760, -155), (1205, 650, -45), (1145, 520, -158), (1110, 445, -38), (1295, 710, -28)]:
            _leaf(c, lx, ly, 165, 36, ang, jade, vein_color=mint, veins=0)
        for fx, fy, r in [(1075, 395, 88), (1195, 465, 72), (1035, 540, 66), (1150, 325, 56)]:
            _flower(c, fx, fy, 5, r, r * 0.22, r * 0.62, fx * 0.2, blush, alt_color=ivory, center_color=coral)
    elif month == 9:  # Twilight Grapevine & Figs
        _fig_leaf(c, 1345, 860, 330, -130, jade, mint)
        _grape_cluster(c, 1085, 405, 2.3, coral, blush, indigo, mint)
        _fig(c, 1255, 645, 84, 18, blush, ivory, coral, ivory, coral, gold, sliced=True)
        _tendril(c, 1020, 340, 215, -62, 2.0, gold, 5.0)
    elif month == 10:  # Marigold Courtyard
        _scallop_frond(c, 1335, 910, 560, 225, -124, 5, sea_teal, vein_color=mint, curve=-0.20)
        _flower(c, 1095, 415, 10, 136, 36, 56, 0, gold, alt_color=coral, center_color=indigo)
        _flower(c, 1255, 625, 10, 106, 28, 46, 18, coral, alt_color=gold, center_color=ivory)
        _flower(c, 985, 705, 8, 76, 20, 34, 12, pale_gold, center_color=coral)
    elif month == 11:  # Starry Olive Canopy
        _olive_sprig(c, 1380, 745, 560, -148, ivory, jade, mint, gold, pale_gold, 6)
        _olive_sprig(c, 1365, 900, 520, -120, ivory, sea_teal, mint, coral, blush, 6)
        _bird(c, 1045, 395, 1.55, -8, ivory, gold, coral, coral)
    else:  # Winter Citrus & Hellebores
        _palm_frond(c, 1345, 895, 560, 230, -122, 9, jade, sea_teal, -0.20)
        _citrus(c, 1095, 585, 82, 82, 0, gold, ivory, coral, ivory, coral, indigo, sliced=True)
        _citrus(c, 1265, 455, 74, 56, -24, coral, blush, indigo, ivory, pale_gold, indigo, nipple=True)
        _flower(c, 1065, 345, 6, 86, 20, 52, 10, ivory, alt_color=pale_gold, center_color=coral)

    # Foreground courtyard balustrade ledge drawn AFTER stems so flora grows naturally behind it!
    c.rect(855, 862, W - 845, H - 852, _mix(c, indigo, ivory, 0.14))
    c.line(855, 862, W, 862, mint, 2.4)
    _leaf(c, 920, 866, 68, 26, 148, jade, vein_color=mint, veins=1)
    _leaf(c, 920, 866, 56, 22, 16, mint, veins=0)

    # LEFT SIDE: Tall bold Barlow Condensed masthead + luminous ivory calendar on deep cobalt
    mx = 64
    mname = calendar.month_name[month].upper()
    c.text(mx, 98, f'{YEAR}   ·   {AEGEAN_TITLES[month].upper()}', 14, gold, font='mono', tracking=2.6)
    c.text(mx, 232, mname, 148, ivory, font='narrow', maxw=635)
    c.path(_blob_path(786, 168, 56, 48, lobes=5, amp=0.10, phase=month * 0.9), coral)
    c.text(786, 190, f'{month:02d}', 54, ivory, font='narrow', align='center')

    gx, gy = 64, 294
    gw = 768
    col_w = gw / 7.0
    row_h = 98.0

    for ci, dow in enumerate(c.headings(DOW_SHORT)):
        cx = gx + (ci + 0.5) * col_w
        c.text(cx, gy + 16, dow, 14, gold if c.weekday(ci) >= 5 else mint, font='mono', align='center', tracking=1.6)
    c.line(gx, gy + 34, gx + gw, gy + 34, mint, 1.5)

    weeks = c.weeks(month)
    for ri, wk in enumerate(weeks):
        ry = gy + 34 + ri * row_h
        if ri > 0:
            c.line(gx, ry, gx + gw, ry, rule_col, 0.9)
        for ci, day in enumerate(wk):
            if not day:
                continue
            cx = gx + (ci + 0.5) * col_w
            cy = ry + row_h * 0.52
            if day == 1:
                c.circle(cx, cy, 30, coral)
                ncol = ivory
            elif c.weekday(ci) >= 5:
                c.circle(cx, cy, 29, _mix(c, gold, indigo, 0.72))
                ncol = gold
            else:
                ncol = ivory
            c.text(cx, cy + 12, str(day), 34, ncol, font='narrow', align='center')
            c.day(date(YEAR, month, day), cx, cy)
    c.line(gx, gy + 34 + 6 * row_h, gx + gw, gy + 34 + 6 * row_h, mint, 1.5)

    # Subtle dot trail along bottom-left footer
    for k in range(12):
        c.circle(gx + 10 + k * 24, 950, 5.5 if k + 1 == month else 2.8, gold if k + 1 == month else _mix(c, ivory, indigo, 0.65))


# ---------------------------------------------------------------------------
# DESIGN 5: botanical-year-arch — Four Seasons Almanac (year, P)
# ---------------------------------------------------------------------------

def _draw_almanac(c):
    W, H = c.w, c.h
    paper, ink, poppy, green, gold = c.colors
    spring_green = _mix(c, green, gold, 0.38)
    autumn_rust = _mix(c, poppy, gold, 0.45)
    blush = _mix(c, poppy, paper, 0.46)
    ice_sage = _mix(c, green, paper, 0.68)
    deep_forest = _mix(c, green, ink, 0.42)
    butter = _mix(c, gold, paper, 0.54)
    rule_col = _mix(c, ink, paper, 0.78)
    muted = _mix(c, ink, paper, 0.45)

    # Subtle inner almanac border frame
    c.rect(108, 224, W - 216, 1020, None, _mix(c, green, paper, 0.70), 1.2, r=24)

    # Lush four-corner seasonal botanical wreath framing strictly outside dates & legend!
    # TOP-LEFT: Winter (evergreen fronds, snowdrop hellebores, berries)
    _palm_frond(c, -14, 34, 270, 106, 8, 7, deep_forest, ink, 0.10)
    _palm_frond(c, 22, -14, 220, 88, 78, 6, green, deep_forest, -0.10)
    _leaf(c, 16, 210, 100, 34, 68, ice_sage, vein_color=deep_forest, veins=2)
    _flower(c, 64, 66, 5, 50, 13, 32, 18, paper, alt_color=ice_sage, center_color=gold, stamen_color=ink)
    _flower(c, 178, 48, 5, 32, 9, 22, -12, paper, center_color=gold)
    for bx, by in [(62, 156), (82, 174), (52, 190), (112, 108)]:
        c.circle(bx, by, 8.5, poppy)

    # TOP-RIGHT: Spring (tulips, pink blossoms, fresh moss ferns)
    _palm_frond(c, W + 14, 34, 270, 106, 172, 7, spring_green, green, -0.10)
    _palm_frond(c, W - 22, -14, 220, 88, 102, 6, green, deep_forest, 0.10)
    _tulip(c, W - 76, 78, 1.25, -32, poppy, blush, ink)
    _tulip(c, W - 182, 54, 0.98, -52, gold, butter, autumn_rust)
    _flower(c, W - 56, 188, 5, 38, 11, 26, 22, blush, alt_color=paper, center_color=gold)
    _butterfly(c, W - 138, 146, 0.68, -18, gold, poppy, ink)

    # BOTTOM-RIGHT: Summer (giant poppy, golden daisy, lemon, lush leaves — clear of Dec & legend!)
    _palm_frond(c, W + 14, H - 36, 255, 96, 186, 6, green, deep_forest, 0.08)
    _palm_frond(c, W - 24, H + 12, 220, 86, -102, 6, spring_green, green, -0.08)
    _poppy(c, W - 70, H - 72, 58, 16, poppy, autumn_rust, ink, butter)
    _flower(c, W - 182, H - 48, 10, 36, 13, 14, 0, gold, center_color=autumn_rust)
    _citrus(c, W - 54, H - 208, 34, 26, -22, gold, butter, autumn_rust, paper, butter, ink, nipple=True)

    # BOTTOM-LEFT: Autumn (pomegranate, fig, russet oak lobes, wheat — clear of Oct & legend!)
    _scallop_frond(c, -12, H - 42, 215, 86, -18, 3, autumn_rust, vein_color=gold)
    _scallop_frond(c, 32, H + 12, 210, 80, -82, 3, gold, vein_color=autumn_rust)
    _pomegranate(c, 64, H - 70, 44, -18, poppy, blush, autumn_rust, paper, poppy, blush, sliced=True)
    _wheat(c, 152, H - 22, 138, -10, gold, butter, 5)
    _fig(c, 52, H - 206, 30, 14, deep_forest, ice_sage, ink, paper, poppy, gold, sliced=False)

    # Delicate side margin botanical sprigs along left & right vertical borders
    for sy, flip in [(450, 1), (720, 1), (990, 1)]:
        sx = 44 if flip else W - 44
        _olive_sprig(c, 44, sy + 60, 155, -86, deep_forest, spring_green if sy == 450 else (green if sy == 720 else autumn_rust), ice_sage, poppy if sy == 990 else deep_forest, blush, 3)
        _olive_sprig(c, W - 44, sy + 60, 155, -94, deep_forest, spring_green if sy == 450 else (green if sy == 720 else gold), ice_sage, poppy if sy == 720 else deep_forest, butter, 3)

    # Top & bottom centered floral medallions
    _flower(c, W * 0.5, 50, 6, 32, 9, 20, 0, gold, alt_color=butter, center_color=poppy)
    _flower(c, W * 0.5, H - 52, 6, 34, 10, 22, 30, poppy, alt_color=blush, center_color=gold)

    # Centered classical header crest
    c.text(W * 0.5, 162, str(YEAR), 96, ink, font='serif', align='center', tracking=4.0)
    c.text(W * 0.5, 198, 'ALMANAC OF THE GARDEN', 15, green, font='mono', align='center', tracking=4.0)
    # Flanked symmetrical botanical leaves
    _leaf(c, 308, 134, 62, 22, -162, green, veins=0)
    _leaf(c, 308, 134, 48, 18, 158, gold, veins=0)
    _leaf(c, W - 308, 134, 62, 22, -18, green, veins=0)
    _leaf(c, W - 308, 134, 48, 18, 22, gold, veins=0)

    # Seasonal color lookup: Winter (1,2,12), Spring (3,4,5), Summer (6,7,8), Autumn (9,10,11)
    def season_palette(m):
        if m in (12, 1, 2):
            return deep_forest, ice_sage, poppy
        if m in (3, 4, 5):
            return spring_green, _mix(c, spring_green, paper, 0.80), poppy
        if m in (6, 7, 8):
            return poppy, _mix(c, gold, paper, 0.82), gold
        return autumn_rust, _mix(c, autumn_rust, paper, 0.84), gold

    # Inner 3 x 4 mini-month grid (x = 132..868, y = 250..1225)
    gx, gy = 134, 250
    cell_w, cell_h = 224.0, 222.0
    gap_x, gap_y = 30.0, 24.0

    for m in range(1, 13):
        col = (m - 1) % 3
        row = (m - 1) // 3
        bx = gx + col * (cell_w + gap_x)
        by = gy + row * (cell_h + gap_y)
        scol, stint, sacc = season_palette(m)
        scol = _mix(c, scol, ink, 0.31)

        # Crisp rounded season header capsule + tiny botanical icon
        c.rect(bx, by, cell_w, 34, stint, r=12)
        c.text(bx + 14, by + 23, calendar.month_name[m], 21, ink, font='italic')
        _mini_botanical_icon(c, bx + cell_w - 20, by + 17, 10.5, m, scol, deep_forest, sacc)

        cw = cell_w / 7.0
        for ci, d1 in enumerate(c.headings(DOW_ONE)):
            cx = bx + (ci + 0.5) * cw
            c.text(cx, by + 54, d1, 10.5, scol if c.weekday(ci) >= 5 else muted, font='bold', align='center')
        c.line(bx + 4, by + 61, bx + cell_w - 4, by + 61, rule_col, 0.7)

        weeks = c.weeks(m)
        rh = 25.5
        for ri, wk in enumerate(weeks):
            ry = by + 65 + ri * rh
            for ci, day in enumerate(wk):
                if not day:
                    continue
                cx = bx + (ci + 0.5) * cw
                cy = ry + rh * 0.52
                if c.weekday(ci) >= 5:
                    c.circle(cx, cy, 10.2, stint)
                if day == 1:
                    c.circle(cx, cy, 10.6, scol)
                    ncol = paper
                else:
                    ncol = scol if c.weekday(ci) >= 5 else ink
                c.text(cx, cy + 4.5, str(day), 12.8, ncol, font='bold' if day == 1 or c.weekday(ci) >= 5 else 'sans', align='center')
                c.day(date(YEAR, m, day), cx, cy)

    # Clean centered bottom season legend key
    ky = 1286
    legend = [
        ('WINTER', deep_forest),
        ('SPRING', spring_green),
        ('SUMMER', poppy),
        ('AUTUMN', autumn_rust),
    ]
    start_x = W * 0.5 - 230
    for idx, (label, col) in enumerate(legend):
        lx = start_x + idx * 128
        c.circle(lx, ky - 4, 5.5, col)
        c.text(lx + 13, ky, label, 11.5, ink, font='mono', tracking=2.0)


# ---------------------------------------------------------------------------
# DESIGN 6: harvest-tapestry — Harvest Tapestry (year, L)
# ---------------------------------------------------------------------------

def _draw_tapestry(c):
    W, H = c.w, c.h
    paper, ink, rose, jade, gold = c.colors
    plum = _mix(c, rose, ink, 0.34)
    blush = _mix(c, rose, paper, 0.52)
    sea = _mix(c, jade, paper, 0.48)
    deep_jade = _mix(c, jade, ink, 0.30)
    apricot = _mix(c, rose, gold, 0.44)
    butter = _mix(c, gold, paper, 0.56)
    rule_col = _mix(c, ink, paper, 0.78)
    muted = _mix(c, ink, paper, 0.44)

    # Center decorative Tree of Life panel (x = 532..882)
    tcx = W * 0.5  # 707
    # Soft arched tapestry backdrop behind the tree
    tapestry_arch = [(550, H + 10), (550, 290), (610, 128), (707, 82), (804, 128), (864, 290), (864, H + 10)]
    c.path(_catmull_closed(tapestry_arch, 0.22), _mix(c, gold, paper, 0.68))

    # Radiant symmetrical sunburst behind tree crown
    _star_burst(c, tcx, 355, 195, 148, 16, 11, butter)
    c.circle(tcx, 355, 132, paper)

    # Layered folk hills & ceramic planter at tree base
    hill1 = [(520, H + 10), (520, 845), (615, 795), (707, 825), (800, 790), (894, 845), (894, H + 10)]
    c.path(_catmull_closed(hill1, 0.28), sea)
    hill2 = [(520, H + 10), (520, 900), (640, 868), (707, 882), (780, 864), (894, 900), (894, H + 10)]
    c.path(_catmull_closed(hill2, 0.28), jade)
    _vase(c, tcx, 916, 138, 112, 1, rose, plum, blush, butter)

    # Expressive twisting Tree of Life trunk and outward sweeping branches
    _tapered_stem(c, [(tcx, 815), (tcx - 10, 680), (tcx + 8, 520), (tcx, 355)], 36, 14, ink)
    branches = [
        [(tcx - 6, 650), (tcx - 75, 595), (tcx - 125, 515)],
        [(tcx + 6, 645), (tcx + 76, 590), (tcx + 126, 510)],
        [(tcx - 4, 520), (tcx - 86, 440), (tcx - 132, 340)],
        [(tcx + 4, 515), (tcx + 88, 435), (tcx + 132, 335)],
        [(tcx, 405), (tcx - 46, 265), (tcx - 62, 185)],
        [(tcx, 405), (tcx + 48, 265), (tcx + 62, 185)],
    ]
    for br in branches:
        _tapered_stem(c, br, 16, 6, ink)

    # Layered joyful foliage clouds
    canopy = [
        (tcx, 225, 112, 86, jade),
        (tcx - 98, 325, 86, 76, deep_jade),
        (tcx + 98, 325, 86, 76, deep_jade),
        (tcx - 108, 480, 74, 62, jade),
        (tcx + 108, 480, 74, 62, jade),
        (tcx, 365, 128, 102, jade),
        (tcx - 52, 440, 76, 62, sea),
        (tcx + 52, 440, 76, 62, sea),
    ]
    for bx, by, rx, ry, col in canopy:
        c.path(_blob_path(bx, by, rx, ry, lobes=6, amp=0.10, phase=bx * 0.05, steps=18), col)

    # Lush fruit, flowers, and birds perched naturally inside/on the canopy & branches!
    for f0, f1 in [
        ((tcx, 265), (tcx, 294)),
        ((tcx - 86, 275), (tcx - 86, 305)), ((tcx + 86, 275), (tcx + 86, 305)),
        ((tcx - 98, 425), (tcx - 98, 452)), ((tcx + 98, 425), (tcx + 98, 452)),
    ]:
        c.line(f0[0], f0[1], f1[0], f1[1], ink, 3.0)
    _pomegranate(c, tcx, 325, 36, 0, rose, blush, plum, paper, plum, rose, sliced=True)
    _citrus(c, tcx - 88, 325, 30, 24, -18, gold, butter, apricot, paper, butter, ink, nipple=True)
    _citrus(c, tcx + 88, 325, 30, 24, 18, gold, butter, apricot, paper, butter, ink, nipple=True)
    _fig(c, tcx - 98, 475, 28, -14, plum, blush, ink, paper, rose, gold, sliced=True)
    _fig(c, tcx + 98, 475, 28, 14, plum, blush, ink, paper, rose, gold, sliced=False)
    _flower(c, tcx - 48, 220, 6, 30, 9, 18, 0, blush, alt_color=paper, center_color=gold)
    _flower(c, tcx + 48, 220, 6, 30, 9, 18, 18, gold, alt_color=butter, center_color=rose)
    _flower(c, tcx, 450, 5, 28, 8, 18, 12, paper, center_color=rose)
    # Perched right along the sweeping lower side branches
    _bird(c, tcx - 76, 588, 0.88, -16, rose, blush, gold, plum)
    _bird(c, tcx + 76, 584, 0.88, 16, gold, butter, ink, rose)
    _leaf(c, tcx - 58, 725, 62, 26, -155, deep_jade, vein_color=sea, veins=1)
    _leaf(c, tcx + 58, 725, 62, 26, -25, deep_jade, vein_color=sea, veins=1)
    # Folk dots framed neatly along the lower visible border sides (clear of canopy!)
    for yy in range(560, 770, 52):
        c.circle(550, yy, 5.2, rose if (yy // 52) % 2 else gold)
        c.circle(864, yy, 5.2, gold if (yy // 52) % 2 else rose)
    # Delicate crown dot arc framing the top tapestry arch
    for k in range(7):
        th = math.radians(200 + k * (140 / 6))
        ax, ay = tcx + 150 * math.cos(th), 232 + 135 * math.sin(th)
        c.circle(ax, ay, 4.8, rose if k % 2 == 0 else jade)

    # Corner garlands tying the wings harmoniously to the tapestry
    _leaf(c, 16, 18, 84, 34, 36, jade, veins=0)
    _leaf(c, 16, 18, 66, 26, 72, gold, veins=0)
    _leaf(c, W - 16, 18, 84, 34, 144, jade, veins=0)
    _leaf(c, W - 16, 18, 66, 26, 108, gold, veins=0)
    _leaf(c, 16, H - 18, 84, 34, -36, rose, veins=0)
    _leaf(c, W - 16, H - 18, 84, 34, -144, rose, veins=0)

    # Iconic split oversized year:  20  [TREE]  27
    c.text(516, 128, '20', 112, ink, font='slab', align='right')
    c.text(898, 128, '27', 112, ink, font='slab', align='left')
    c.text(58, 92, 'HARVEST TAPESTRY', 14.5, rose, font='mono', tracking=2.6)
    c.text(58, 120, 'JANUARY - JUNE', 13, jade, font='bold', tracking=2.2)
    c.text(W - 58, 92, 'TWENTY TWENTY-SEVEN', 14.5, rose, font='mono', align='right', tracking=2.2)
    c.text(W - 58, 120, 'JULY - DECEMBER', 13, jade, font='bold', align='right', tracking=2.2)

    # Twin 2x3 mini-month wings framing the central tree
    month_badge_cols = [
        None,
        jade, rose, gold, jade, rose, gold,
        gold, rose, jade, rose, gold, jade,
    ]
    cw_block = 216.0
    ch_block = 236.0
    gap_x = 26.0
    gap_y = 26.0
    top_y = 160.0

    for m in range(1, 13):
        if m <= 6:
            idx = m - 1
            wing_x = 58.0
        else:
            idx = m - 7
            wing_x = 898.0
        col = idx % 2
        row = idx // 2
        bx = wing_x + col * (cw_block + gap_x)
        by = top_y + row * (ch_block + gap_y)
        bcol = month_badge_cols[m]
        btint = _mix(c, bcol, paper, 0.84)

        # Gentle rounded card tint with organic badge header
        c.rect(bx, by, cw_block, ch_block, _mix(c, paper, bcol, 0.05), _mix(c, bcol, paper, 0.60), 1.0, r=16)
        c.rect(bx + 10, by + 10, cw_block - 20, 34, bcol, r=12)
        c.text(bx + 22, by + 33, calendar.month_abbr[m].upper(), 18.5, paper if bcol != gold else ink, font='slab', tracking=1.0)
        c.text(bx + cw_block - 22, by + 32, f'{m:02d}', 13.5, paper if bcol != gold else ink, font='mono', align='right')

        dw = (cw_block - 20) / 7.0
        for ci, d1 in enumerate(c.headings(DOW_ONE)):
            cx = bx + 10 + (ci + 0.5) * dw
            c.text(cx, by + 64, d1, 10.5, _mix(c, bcol, ink, 0.42) if c.weekday(ci) >= 5 else muted, font='bold', align='center')
        c.line(bx + 12, by + 72, bx + cw_block - 12, by + 72, rule_col, 0.8)

        weeks = c.weeks(m)
        rh = 25.0
        for ri, wk in enumerate(weeks):
            ry = by + 76 + ri * rh
            for ci, day in enumerate(wk):
                if not day:
                    continue
                cx = bx + 10 + (ci + 0.5) * dw
                cy = ry + rh * 0.52
                if c.weekday(ci) >= 5:
                    c.circle(cx, cy, 9.8, btint)
                if day == 1:
                    c.circle(cx, cy, 10.2, bcol)
                    ncol = paper if bcol != gold else ink
                else:
                    ncol = plum if (c.weekday(ci) >= 5 and bcol == rose) else (deep_jade if (c.weekday(ci) >= 5 and bcol == jade) else ink)
                c.text(cx, cy + 4.5, str(day), 12.6, ncol, font='bold' if day == 1 else 'sans', align='center')
                c.day(date(YEAR, m, day), cx, cy)

    # Bottom footer dots left & right matching months
    for k in range(6):
        c.circle(68 + k * 20, 958, 4.5, month_badge_cols[k + 1])
        c.circle(W - 68 - (5 - k) * 20, 958, 4.5, month_badge_cols[k + 7])


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def draw(c, i, month):
    if i == 0:
        _draw_matisse(c, month)
    elif i == 1:
        _draw_orchard(c, month)
    elif i == 2:
        _draw_herbarium(c, month)
    elif i == 3:
        _draw_aegean(c, month)
    elif i == 4:
        _draw_almanac(c)
    elif i == 5:
        _draw_tapestry(c)
    else:
        raise ValueError(f'Unknown garden design index: {i}')
