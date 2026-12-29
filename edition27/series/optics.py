from datetime import date
import calendar
import math

YEAR = 2027

MONTH_NAMES = (
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December',
)
MONTH_SHORT = (
    'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
    'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC',
)
WD_SHORT = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
WD_ONE = ('M', 'T', 'W', 'T', 'F', 'S', 'S')

DESIGNS = [
    (
        'undula-wave',
        'Undula',
        'month',
        'P',
        ('f7f5f0', '101010', 'e02818', '6d6a63', 'dcd8cf'),
        'Monochrome op-art wave ribbons with an evolving optical crest and a vermilion Sunday accent.',
    ),
    (
        'bauhaus-loom',
        'Warp & Weft',
        'month',
        'L',
        ('f4efe4', '1b1f2a', 'd94f26', '275d7a', 'e0a82e'),
        'Twelve distinct architectural textile weave drafts paired with an editorial serif monthly calendar.',
    ),
    (
        'kinetic-moire',
        'Phase Louver',
        'month',
        'P',
        ('111216', 'f4f3ee', '00c49a', 'ff4d2e', 'ffd12e'),
        'Kinetic screenprint moire interference plates in luminous color on obsidian black stock.',
    ),
    (
        'chroma-vortex',
        'Chromatica',
        'month',
        'L',
        ('fcf4e3', '241338', 'ff2a6d', 'ff9f1c', '1b9aaa'),
        'Psychedelic harmonic contour silkscreen with morphing monthly lobes and bold Cooper slab typography.',
    ),
    (
        'supergraphic-27',
        'Supergraphic 27',
        'year',
        'P',
        ('f6f2e8', '141413', 'e63222', '0057b8', 'f5b800'),
        'Monumental primary-color ribbon supergraphics crowning a crisp Swiss three-by-four annual grid.',
    ),
    (
        'vasarely-matrix',
        'Cubes & Days',
        'year',
        'L',
        ('ebe7df', '161618', '284b63', 'c8553d', '9ab3b8'),
        'Spherically warped isometric tumbling-block optical relief paired with a four-by-three year matrix.',
    ),
    (
        'mono-kinetik',
        'Nocturne Grid',
        'year',
        'P',
        ('0d0d0f', 'f5f4f0', 'f5f4f0', '8e8d88', '28282e'),
        'Arresting black-and-white generative line-rotation frieze over a twelve-column vertical linear calendar.',
    ),
    (
        'psyche-horizon',
        'Solar Horizon',
        'year',
        'L',
        ('fdf6e9', '1d1633', 'ff3b2f', 'ffbe0b', '2640c8'),
        'Screenprint sunburst and warped perspective checkerboard over a weekday-aligned twelve-row annual chart.',
    ),
]


# ---------------------------------------------------------------------------
# Pure-Python geometry & calendar helpers
# ---------------------------------------------------------------------------

def _baseline(cy, size):
    return cy + size * 0.36


def _clip_line(x1, y1, x2, y2, xmin, ymin, xmax, ymax):
    dx = x2 - x1
    dy = y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, x1 - xmin),
        (dx, xmax - x1),
        (-dy, y1 - ymin),
        (dy, ymax - y1),
    ):
        if abs(p) < 1e-12:
            if q < 0.0:
                return None
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return None
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return None
                if r < t1:
                    t1 = r
    return (x1 + t0 * dx, y1 + t0 * dy, x1 + t1 * dx, y1 + t1 * dy)


def _clip_poly(pts, xmin, ymin, xmax, ymax):
    def _clip_edge(poly, inside, intersect):
        if not poly:
            return []
        out = []
        prev = poly[-1]
        prev_in = inside(prev)
        for curr in poly:
            curr_in = inside(curr)
            if curr_in:
                if not prev_in:
                    out.append(intersect(prev, curr))
                out.append(curr)
            elif prev_in:
                out.append(intersect(prev, curr))
            prev, prev_in = curr, curr_in
        return out

    def _ix(a, b, x):
        dx = b[0] - a[0]
        t = 0.0 if abs(dx) < 1e-12 else (x - a[0]) / dx
        return (x, a[1] + t * (b[1] - a[1]))

    def _iy(a, b, y):
        dy = b[1] - a[1]
        t = 0.0 if abs(dy) < 1e-12 else (y - a[1]) / dy
        return (a[0] + t * (b[0] - a[0]), y)

    p = list(pts)
    p = _clip_edge(p, lambda v: v[0] >= xmin, lambda a, b: _ix(a, b, xmin))
    p = _clip_edge(p, lambda v: v[0] <= xmax, lambda a, b: _ix(a, b, xmax))
    p = _clip_edge(p, lambda v: v[1] >= ymin, lambda a, b: _iy(a, b, ymin))
    p = _clip_edge(p, lambda v: v[1] <= ymax, lambda a, b: _iy(a, b, ymax))
    return p


def _arc_pts(cx, cy, r, a0, a1, steps=32):
    return [
        (
            cx + r * math.cos(a0 + (a1 - a0) * k / steps),
            cy + r * math.sin(a0 + (a1 - a0) * k / steps),
        )
        for k in range(steps + 1)
    ]


def _poly_to_path(pts):
    if not pts:
        return ''
    parts = [f'M {pts[0][0]:.2f} {pts[0][1]:.2f}']
    for x, y in pts[1:]:
        parts.append(f'L {x:.2f} {y:.2f}')
    parts.append('Z')
    return ' '.join(parts)


def _draw_clipped_ring(c, cx, cy, r, xmin, ymin, xmax, ymax, color, sw, segs=96):
    if r <= 0:
        return
    if cx - r >= xmin and cx + r <= xmax and cy - r >= ymin and cy + r <= ymax:
        c.circle(cx, cy, r, None, stroke=color, sw=sw)
        return
    step = 2.0 * math.pi / segs
    for k in range(segs):
        a0 = k * step
        a1 = (k + 1) * step
        seg = _clip_line(
            cx + r * math.cos(a0), cy + r * math.sin(a0),
            cx + r * math.cos(a1), cy + r * math.sin(a1),
            xmin, ymin, xmax, ymax,
        )
        if seg:
            c.line(seg[0], seg[1], seg[2], seg[3], color, sw=sw)


# ---------------------------------------------------------------------------
# Design 0: undula-wave (Monthly, Portrait 1000 x 1414)
# Bridget Riley inspired high-contrast monochrome Op-Art wave bands
# ---------------------------------------------------------------------------

def _undula_x(u, t, month):
    # u in [-0.12, 1.12], t in [0, 1] -> warped normalized x in [0, 1]
    # 12 curated optical wave profiles (crest locus, pinch strength, wave freq, amp)
    profiles = (
        # (mode, freq, amp, pinch, phase)
        ('single_s', 2.0, 0.052, 0.42, 0.0),    # Jan: classic vertical current
        ('diag_lr',  2.5, 0.048, 0.46, 0.4),    # Feb: diagonal shear crest
        ('twin_v',   2.0, 0.046, 0.36, 0.0),    # Mar: twin opposing currents
        ('ripple',   3.5, 0.040, 0.44, 0.8),    # Apr: high-frequency spring ripple
        ('arc_r',    1.5, 0.058, 0.48, 1.1),    # May: sweeping C-arc pinch
        ('lens',     2.0, 0.045, 0.50, 0.0),    # Jun: central solstice optical lens
        ('triple',   3.0, 0.042, 0.34, 0.5),    # Jul: triple harmonic standing wave
        ('serpent',  2.5, 0.055, 0.46, 1.6),    # Aug: double-S serpentine vortex
        ('diag_rl',  2.0, 0.050, 0.46, 2.1),    # Sep: reverse diagonal autumn shear
        ('golden',   3.0, 0.046, 0.48, 0.3),    # Oct: asymmetric golden-ratio ridge
        ('swell',    1.5, 0.062, 0.44, 2.5),    # Nov: deep slow low-freq swell
        ('diamond',  2.5, 0.044, 0.42, 0.0),    # Dec: crystalline diamond compression
    )
    mode, freq, amp, pinch, ph = profiles[month - 1]

    if mode == 'single_s':
        crest = 0.50 + 0.16 * math.sin(2.0 * math.pi * t)
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.032)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 3.2 * u) * math.exp(-(d * d) / 0.16)
        return u + comp + wave

    if mode == 'diag_lr':
        crest = 0.22 + 0.56 * t
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.028)
        wave = amp * math.sin(2.0 * math.pi * freq * t - 4.0 * u + ph) * math.exp(-(d * d) / 0.14)
        return u + comp + wave

    if mode == 'twin_v':
        c1 = 0.30 + 0.07 * math.sin(2.0 * math.pi * t)
        c2 = 0.70 - 0.07 * math.sin(2.0 * math.pi * t)
        d1, d2 = u - c1, u - c2
        comp = -pinch * (d1 * math.exp(-(d1 * d1) / 0.018) + d2 * math.exp(-(d2 * d2) / 0.018))
        wave = amp * math.sin(2.0 * math.pi * freq * t + 6.0 * (u - 0.5) * (u - 0.5))
        return u + comp + wave

    if mode == 'ripple':
        crest = 0.50 + 0.24 * math.cos(math.pi * t)
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.025)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 5.0 * u + ph) * (0.45 + 0.55 * math.exp(-(d * d) / 0.12))
        return u + comp + wave

    if mode == 'arc_r':
        crest = 0.34 + 0.36 * math.sin(math.pi * t)
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.030)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 2.8 * u + ph)
        return u + comp + wave

    if mode == 'lens':
        dx = u - 0.50
        dy = (t - 0.50) * 1.15
        r2 = dx * dx + dy * dy
        # Outward optical sphere bulge + concentric phase shimmer
        comp = 0.52 * dx * math.exp(-r2 / 0.085)
        wave = amp * math.sin(2.0 * math.pi * 2.5 * t + 8.0 * r2) * math.exp(-r2 / 0.20)
        return u + comp + wave

    if mode == 'triple':
        comp = 0.0
        for idx, c0 in enumerate((0.22, 0.50, 0.78)):
            cr = c0 + 0.05 * math.sin(2.0 * math.pi * t + idx * 2.1)
            dd = u - cr
            comp -= pinch * dd * math.exp(-(dd * dd) / 0.012)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 4.5 * u + ph)
        return u + comp + wave

    if mode == 'serpent':
        crest = 0.50 + 0.24 * math.sin(2.0 * math.pi * 1.5 * t + 0.4)
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.026)
        wave = amp * math.sin(2.0 * math.pi * freq * t - 3.6 * u + ph) * (0.35 + 0.65 * math.exp(-(d * d) / 0.15))
        return u + comp + wave

    if mode == 'diag_rl':
        crest = 0.78 - 0.56 * t
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.028)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 4.2 * u + ph) * math.exp(-(d * d) / 0.14)
        return u + comp + wave

    if mode == 'golden':
        crest = 0.618 - 0.18 * math.sin(2.0 * math.pi * t + 0.6)
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.028)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 5.2 * d + ph) * (0.4 + 0.6 * math.exp(-(d * d) / 0.14))
        return u + comp + wave

    if mode == 'swell':
        crest = 0.50 + 0.20 * math.cos(2.0 * math.pi * t)
        d = u - crest
        comp = -pinch * d * math.exp(-(d * d) / 0.038)
        wave = amp * math.sin(2.0 * math.pi * freq * t + 2.4 * u + ph)
        return u + comp + wave

    # diamond (Dec)
    c1 = 0.50 - 0.34 * abs(2.0 * t - 1.0)
    c2 = 0.50 + 0.34 * abs(2.0 * t - 1.0)
    d1, d2 = u - c1, u - c2
    comp = -pinch * (d1 * math.exp(-(d1 * d1) / 0.018) + d2 * math.exp(-(d2 * d2) / 0.018))
    wave = amp * math.sin(2.0 * math.pi * freq * t + 5.0 * abs(u - 0.5))
    return u + comp + wave


def _draw_undula(c, month):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 48.0
    CW = W - 2 * M

    # Top Op-Art plate
    px, py, pw, ph = M, M, CW, 764.0
    c.rect(px, py, pw, ph, paper)

    num_bands = 29
    samples = 72
    total_edges = num_bands * 2
    # Pad edges slightly beyond [0, 1] so clipped left/right borders stay flush
    edge_curves = []
    for ei in range(-4, total_edges + 5):
        u = ei / float(total_edges)
        pts = []
        for s in range(samples + 1):
            t = s / float(samples)
            xv = px + _undula_x(u, t, month) * pw
            yv = py + t * ph
            pts.append((xv, yv))
        edge_curves.append(pts)

    for idx in range(0, len(edge_curves) - 1, 2):
        left_c = edge_curves[idx]
        right_c = edge_curves[idx + 1]
        raw_poly = left_c + list(reversed(right_c))
        clipped = _clip_poly(raw_poly, px, py, px + pw, py + ph)
        if len(clipped) >= 3:
            c.path(_poly_to_path(clipped), ink)

    # Crisp frame around optical plate
    c.rect(px, py, pw, ph, None, stroke=ink, sw=2.0)

    # Masthead strip (y = 834 .. 944)
    mh_base = 918.0
    mname = MONTH_NAMES[month - 1].upper()
    c.text(M, mh_base, mname, 56, ink, font='black', align='left', maxw=590, tracking=1.5)

    # Vermilion structural tick & month index + year flush right
    mnum = f'{month:02d}'
    yr_str = str(YEAR)
    yr_w = c.width(yr_str, 24, font='mono', tracking=2.0)
    c.text(W - M, mh_base, yr_str, 24, b, font='mono', align='right', tracking=2.0)
    c.text(W - M - yr_w - 22, mh_base, mnum, 56, a, font='black', align='right', tracking=0)

    # Thin structural vermilion bar under month index
    c.rect(M, 940.0, CW, 2.5, ink)
    c.rect(M, 940.0, 96.0, 2.5, a)

    # Calendar Grid (y = 954 .. 1366)
    gx, gy = M, 954.0
    gw = CW
    col_w = gw / 7.0
    hdr_h = 38.0
    grid_top = gy + hdr_h
    grid_bot = H - M
    row_h = (grid_bot - grid_top) / 6.0  # Fixed 6-row pitch across all 12 months

    # Subtle Sunday vertical column wash
    sun_tint = c.mix(a, paper, 0.93)
    c.rect(gx + c.column(6) * col_w, gy, col_w, grid_bot - gy, sun_tint)

    # Weekday headers
    for ci, lbl in enumerate(c.headings(WD_SHORT)):
        cx = gx + (ci + 0.5) * col_w
        col = a if c.weekday(ci) == 6 else (b if c.weekday(ci) == 5 else ink)
        c.text(cx, _baseline(gy + hdr_h * 0.5, 13), lbl, 13, col, font='mono', align='center', tracking=2.0)

    c.line(gx, grid_top, gx + gw, grid_top, ink, sw=1.2)

    rule_col = c.mix(ink, paper, 0.80)
    weeks = c.weeks(month)
    for ri in range(6):
        ry = grid_top + ri * row_h
        if ri > 0:
            c.line(gx, ry, gx + gw, ry, rule_col, sw=0.8)
        if ri < len(weeks):
            wk = weeks[ri]
            cy = ry + row_h * 0.52
            for ci, day_num in enumerate(wk):
                if day_num == 0:
                    continue
                cx = gx + (ci + 0.5) * col_w
                c.day(date(YEAR, month, day_num), cx, cy)
                col = a if c.weekday(ci) == 6 else (b if c.weekday(ci) == 5 else ink)
                c.text(cx, _baseline(cy, 27), str(day_num), 27, col, font='bold', align='center')

    c.line(gx, grid_bot, gx + gw, grid_bot, ink, sw=1.5)


# ---------------------------------------------------------------------------
# Design 1: bauhaus-loom (Monthly, Landscape 1414 x 1000)
# Anni Albers / Gunta Stoelzl woven textile drafts + editorial serif calendar
# ---------------------------------------------------------------------------

def _loom_cell(col, row, month, paper, ink, a, b, d):
    # Returns (warp_on_top: bool, warp_color, weft_color)
    linen_dark = paper
    if month == 1:
        # 2/2 broken twill in indigo-charcoal & Prussian with terracotta bands
        warp_top = ((col + row) % 4) < 2
        if (col // 4) % 2 == 1:
            warp_top = not warp_top
        wc = b if (col % 6) < 3 else ink
        fc = a if (row % 8) in (0, 1) else linen_dark
    elif month == 2:
        # Herringbone chevron reversing every 6 cols
        blk = col // 6
        local = col % 6
        phase = (row + local) if (blk % 2 == 0) else (row - local)
        warp_top = (phase % 4) < 2
        wc = a if blk % 2 == 0 else ink
        fc = d if (row % 6) < 2 else linen_dark
    elif month == 3:
        # Diamond goose-eye lozenge weave
        dx = abs((col % 8) - 4)
        dy = abs((row % 8) - 4)
        warp_top = ((dx + dy) % 4) < 2
        wc = b if (dx + dy) <= 2 else ink
        fc = d if (dx + dy) == 4 else a
    elif month == 4:
        # Bauhaus asymmetric double-cloth color-block composition
        bx = 0 if col < 7 else (1 if col < 15 else 2)
        by = 0 if row < 8 else (1 if row < 18 else 2)
        warp_top = ((col + row) % 2 == 0) if (bx + by) % 2 == 0 else ((col + 2 * row) % 4 < 2)
        palette_w = ((ink, b, a), (d, ink, b), (a, d, ink))
        palette_f = ((linen_dark, d, linen_dark), (b, a, linen_dark), (linen_dark, ink, d))
        wc = palette_w[by][bx]
        fc = palette_f[by][bx]
    elif month == 5:
        # Open 2x2 basket / leno weave
        warp_top = ((col // 2) + (row // 2)) % 2 == 0
        wc = a if (col % 8) < 4 else d
        fc = b if (row % 8) < 4 else linen_dark
    elif month == 6:
        # Waffle / honeycomb weave
        u = col % 6
        v = row % 6
        dist = max(abs(u - 2.5), abs(v - 2.5))
        warp_top = dist < 1.8 or ((u + v) % 2 == 0 and dist > 2.2)
        wc = d if dist < 1.3 else b
        fc = ink if dist > 2.0 else linen_dark
    elif month == 7:
        # Stepped Kilim / diamond tapestry
        cx, cy = 11.5, 13.5
        man = int(abs(col - cx) + abs(row - cy))
        band = (man // 3) % 4
        warp_top = ((col + row) % 3) != 0 if band % 2 == 0 else ((col - row) % 3) == 0
        cols_w = (a, d, b, ink)
        cols_f = (linen_dark, a, d, b)
        wc = cols_w[band]
        fc = cols_f[band]
    elif month == 8:
        # Pied-de-poule (Houndstooth) bold graphic weave
        u, v = col % 8, row % 8
        warp_top = ((u + v) % 4) < 2
        wc = ink if (u < 4) else linen_dark
        fc = a if (v < 4) else d
    elif month == 9:
        # Gunta Stoelzl Bauhaus cross-plaid / tartan
        warp_top = ((col + row) % 4) < 2
        w_pat = (ink, ink, b, b, d, a, ink, linen_dark)
        f_pat = (a, linen_dark, b, b, ink, d, d, linen_dark)
        wc = w_pat[col % len(w_pat)]
        fc = f_pat[row % len(f_pat)]
    elif month == 10:
        # Shaded satin gradient twill top-to-bottom
        thresh = 1 + int(5 * row / 28.0)
        warp_top = ((col + 2 * row) % 6) < thresh
        wc = ink if row < 10 else (b if row < 19 else a)
        fc = d if (row % 4) < 2 else linen_dark
    elif month == 11:
        # Overshot colonial star / cross damask
        u, v = col % 10, row % 10
        star = (abs(u - 5) <= 1 and abs(v - 5) <= 3) or (abs(v - 5) <= 1 and abs(u - 5) <= 3)
        diag = abs(abs(u - 5) - abs(v - 5)) <= 1
        warp_top = star or (not diag and ((u + v) % 2 == 0))
        wc = b if star else ink
        fc = a if diag else linen_dark
    else:
        # Dec: Interlocking labyrinth / meander tapestry
        u, v = col % 8, row % 8
        ring = min(u, v, 7 - u, 7 - v)
        warp_top = (ring % 2 == 0)
        if u == 0 and v == 3:
            warp_top = not warp_top
        wc = ink if ring == 0 else (a if ring == 2 else b)
        fc = d if ring == 1 else linen_dark
    return warp_top, wc, fc


def _draw_loom(c, month):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 48.0

    # Left Woven Tapestry Plate
    px, py, pw, ph = M, M, 736.0, H - 2 * M  # 736 x 904
    ground = c.mix(ink, paper, 0.90)
    c.rect(px, py, pw, ph, ground)

    cols, rows = 24, 28
    pad = 16.0
    ix, iy = px + pad, py + pad
    iw, ih = pw - 2 * pad, ph - 2 * pad
    cw = iw / cols
    ch = ih / rows

    # Subtle woven thread shadow & highlight colors
    for r in range(rows):
        for col in range(cols):
            x = ix + col * cw
            y = iy + r * ch
            warp_top, wc, fc = _loom_cell(col, r, month, paper, ink, a, b, d)
            tw = cw * 0.74
            th = ch * 0.74
            ox = (cw - tw) * 0.5
            oy = (ch - th) * 0.5
            if warp_top:
                # Weft tucked behind (left/right edges)
                c.rect(x, y + oy, cw, th, c.mix(fc, ink, 0.12))
                # Slight shadow gap beside warp
                c.rect(x + ox - 1.2, y, tw + 2.4, ch, ground)
                # Warp floating cleanly over
                c.rect(x + ox, y, tw, ch, wc)
                # Fine spun-yarn sheen line along warp thread
                c.line(x + ox + tw * 0.28, y + 1.5, x + ox + tw * 0.28, y + ch - 1.5,
                       c.mix(wc, paper, 0.22), sw=1.1)
            else:
                # Warp tucked behind
                c.rect(x + ox, y, tw, ch, c.mix(wc, ink, 0.12))
                # Slight shadow gap above/below weft
                c.rect(x, y + oy - 1.2, cw, th + 2.4, ground)
                # Weft floating cleanly over
                c.rect(x, y + oy, cw, th, fc)
                # Fine spun-yarn sheen line along weft thread
                c.line(x + 1.5, y + oy + th * 0.28, x + cw - 1.5, y + oy + th * 0.28,
                       c.mix(fc, paper, 0.22), sw=1.1)

    # Crisp museum border around tapestry
    c.rect(px, py, pw, ph, None, stroke=ink, sw=2.0)

    # Right Editorial Calendar Panel
    rx = px + pw + 46.0
    rw = W - M - rx  # 536 units
    ry = M

    # Top metadata strip: month index + 4 woven ink swatches
    c.text(rx, ry + 16, f'{month:02d} / {YEAR}', 15, b, font='mono', align='left', tracking=2.5)
    sw_sz = 12.0
    sw_gap = 6.0
    for si, scol in enumerate((ink, a, b, d)):
        sx = rx + rw - (4 - si) * sw_sz - (3 - si) * sw_gap
        c.rect(sx, ry + 4, sw_sz, sw_sz, scol)

    # Large Bodoni Moda editorial month title
    mname = MONTH_NAMES[month - 1]
    c.text(rx, ry + 132, mname, 84, ink, font='serif', align='left', maxw=rw - 108.0)
    c.text(rx + rw, ry + 132, str(YEAR), 28, a, font='italic', align='right')

    # Double editorial rule
    c.line(rx, ry + 162, rx + rw, ry + 162, ink, sw=1.8)
    c.line(rx, ry + 167, rx + rw, ry + 167, a, sw=0.9)

    # Calendar Grid (y = 240 .. 876)
    gy = ry + 194.0
    col_w = rw / 7.0
    hdr_h = 34.0
    grid_top = gy + hdr_h
    grid_bot = H - M - 72.0
    row_h = (grid_bot - grid_top) / 6.0  # Fixed 6-row pitch

    # Soft ochre/terracotta weekend textile wash
    c.rect(rx + c.column(5) * col_w, gy, col_w, grid_bot - gy, c.mix(b, paper, 0.93))
    c.rect(rx + c.column(6) * col_w, gy, col_w, grid_bot - gy, c.mix(a, paper, 0.92))

    for ci, lbl in enumerate(c.headings(WD_SHORT)):
        cx = rx + (ci + 0.5) * col_w
        col = a if c.weekday(ci) == 6 else (b if c.weekday(ci) == 5 else ink)
        c.text(cx, _baseline(gy + hdr_h * 0.5, 11.5), lbl, 11.5, col, font='mono', align='center', tracking=1.2)

    c.line(rx, grid_top, rx + rw, grid_top, ink, sw=1.0)
    rule_col = c.mix(ink, paper, 0.78)
    weeks = c.weeks(month)
    for ri in range(6):
        row_y = grid_top + ri * row_h
        if ri > 0:
            c.line(rx, row_y, rx + rw, row_y, rule_col, sw=0.8)
        if ri < len(weeks):
            cy = row_y + row_h * 0.52
            for ci, day_num in enumerate(weeks[ri]):
                if day_num == 0:
                    continue
                cx = rx + (ci + 0.5) * col_w
                c.day(date(YEAR, month, day_num), cx, cy)
                col = a if c.weekday(ci) == 6 else (b if c.weekday(ci) == 5 else ink)
                c.text(cx, _baseline(cy, 24), str(day_num), 24, col, font='bold', align='center')

    c.line(rx, grid_bot, rx + rw, grid_bot, ink, sw=1.4)

    # Bottom Bauhaus weaving-draft notation diagram (12x4 binary tie-up key for this month)
    ky = grid_bot + 18.0
    cell_k = 11.0
    kcols, krows = 12, 4
    kw = kcols * cell_k
    kx = rx + rw - kw
    for kr in range(krows):
        for kc in range(kcols):
            wt, wc, _ = _loom_cell(kc, kr, month, paper, ink, a, b, d)
            fill_k = ink if wt else paper
            c.rect(kx + kc * cell_k, ky + kr * cell_k, cell_k, cell_k, fill_k,
                   stroke=c.mix(ink, paper, 0.55), sw=0.6)
    # Matching seasonal woven color bar on the left side of footer
    bar_y = ky + 16.0
    for bi, bcol in enumerate((b, a, d, ink)):
        c.rect(rx + bi * 46.0, bar_y, 38.0, 6.0, bcol)


# ---------------------------------------------------------------------------
# Design 2: kinetic-moire (Monthly, Portrait 1000 x 1414)
# Cruz-Diez / Soto kinetic moire interference on obsidian black stock
# ---------------------------------------------------------------------------

def _draw_moire(c, month):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 46.0
    CW = W - 2 * M

    px, py, pw, ph = M, M, CW, 742.0
    x2, y2 = px + pw, py + ph
    pcx, pcy = px + pw * 0.5, py + ph * 0.5

    # Subtle obsidian plate backing with fine hairline border
    c.rect(px, py, pw, ph, paper)

    mode = (month - 1) % 4
    phase_idx = (month - 1) // 4  # 0, 1, 2

    if mode == 0:
        # Mode A (Jan, May, Sep): Rotated linear moire grating inside bold geometric aperture
        # Base vertical louvers across entire plate
        n_base = 76
        step = pw / n_base
        base_col = c.mix(a, paper, 0.25)
        for k in range(n_base + 1):
            xv = px + k * step
            c.line(xv, py, xv, y2, base_col if k % 2 == 0 else c.mix(ink, paper, 0.58), sw=2.1)

        # Second grating tilted at small optical interference angle (7, 10, 13 deg)
        deg = (7.0, 10.5, -8.5)[phase_idx]
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        # Intersect lines with circular or octagonal aperture of radius R
        R = 315.0
        ap_cx = pcx + (-45.0, 0.0, 45.0)[phase_idx]
        ap_cy = pcy + (-15.0, 10.0, -10.0)[phase_idx]
        spacing2 = step * 1.03
        n2 = int(R / spacing2) + 2
        hi_col = (b, d, a)[phase_idx]
        alt_col = (d, b, b)[phase_idx]
        for k in range(-n2, n2 + 1):
            offset = k * spacing2
            if abs(offset) >= R:
                continue
            half_len = math.sqrt(max(0.0, R * R - offset * offset))
            # Normal is (ca, sa), direction is (-sa, ca)
            mx = ap_cx + offset * ca
            my = ap_cy + offset * sa
            lx1, ly1 = mx - half_len * sa, my + half_len * ca
            lx2, ly2 = mx + half_len * sa, my - half_len * ca
            seg = _clip_line(lx1, ly1, lx2, ly2, px, py, x2, y2)
            if seg:
                c.line(seg[0], seg[1], seg[2], seg[3], hi_col if k % 3 != 0 else alt_col, sw=2.3)
        c.circle(ap_cx, ap_cy, R, None, stroke=ink, sw=1.6)

    elif mode == 1:
        # Mode B (Feb, Jun, Oct): Concentric zone-plate rings over vertical louvers
        n_base = 68
        step = pw / n_base
        for k in range(n_base + 1):
            xv = px + k * step
            col = c.mix(ink, paper, 0.55) if k % 2 == 0 else c.mix(a, paper, 0.30)
            c.line(xv, py, xv, y2, col, sw=2.0)

        fcx = pcx + (-110.0, 0.0, 110.0)[phase_idx]
        fcy = pcy + (40.0, -20.0, 30.0)[phase_idx]
        ring_step = 13.5
        for k in range(1, 36):
            r = k * ring_step
            rcol = b if k % 3 == 0 else (d if k % 3 == 1 else ink)
            _draw_clipped_ring(c, fcx, fcy, r, px, py, x2, y2, rcol, sw=2.2, segs=96)

    elif mode == 2:
        # Mode C (Mar, Jul, Nov): Twin dipole concentric ring interference
        sep = (165.0, 120.0, 195.0)[phase_idx]
        ang = math.radians((0.0, 28.0, -24.0)[phase_idx])
        c1x, c1y = pcx - sep * math.cos(ang), pcy - sep * math.sin(ang)
        c2x, c2y = pcx + sep * math.cos(ang), pcy + sep * math.sin(ang)
        ring_step = 14.5
        for k in range(1, 34):
            r = k * ring_step
            col1 = a if k % 2 == 0 else c.mix(ink, paper, 0.40)
            col2 = b if k % 2 == 0 else d
            _draw_clipped_ring(c, c1x, c1y, r, px, py, x2, y2, col1, sw=2.2, segs=96)
            _draw_clipped_ring(c, c2x, c2y, r, px, py, x2, y2, col2, sw=2.2, segs=96)

    else:
        # Mode D (Apr, Aug, Dec): Cruz-Diez Physichromie stepped chromatic louvers
        n_bars = 84
        bw = pw / n_bars
        # Floating optical shapes defined by phase-shifted chromatic slats
        c1x = pcx + (-130.0, 0.0, 120.0)[phase_idx]
        c1y = pcy + (-40.0, 0.0, 45.0)[phase_idx]
        rad_shape = 245.0
        rad_inner = 130.0
        for k in range(n_bars):
            xv = px + (k + 0.5) * bw
            # Base vertical chromatic louver
            base_c = (a, ink, b, d)[k % 4]
            c.line(xv, py, xv, y2, c.mix(base_c, paper, 0.55), sw=bw * 0.42)
            # Outer phase-shifted circle louver
            dx = xv - c1x
            if abs(dx) < rad_shape:
                dy = math.sqrt(max(0.0, rad_shape * rad_shape - dx * dx))
                ya = max(py, c1y - dy)
                yb = min(y2, c1y + dy)
                if yb > ya:
                    sh_c = (b, d, a, ink)[(k + 1) % 4]
                    c.line(xv, ya, xv, yb, sh_c, sw=bw * 0.58)
            # Inner counter-shifted diamond/circle accent
            dx2 = xv - (pcx - (c1x - pcx) * 0.8)
            if abs(dx2) < rad_inner:
                dy2 = rad_inner - abs(dx2)
                ya2 = max(py, pcy - dy2)
                yb2 = min(y2, pcy + dy2)
                if yb2 > ya2:
                    in_c = (d, ink, b, a)[(k + 2) % 4]
                    c.line(xv, ya2, xv, yb2, in_c, sw=bw * 0.72)

    c.rect(px, py, pw, ph, None, stroke=c.mix(ink, paper, 0.65), sw=1.5)

    # 12-segment kinetic year progress bar (y = 804 .. 816)
    by = py + ph + 16.0
    bh = 10.0
    seg_gap = 6.0
    seg_w = (CW - 11 * seg_gap) / 12.0
    for mi in range(12):
        sx = M + mi * (seg_w + seg_gap)
        if mi == month - 1:
            scol = d
        elif mi < month - 1:
            scol = a
        else:
            scol = c.mix(ink, paper, 0.80)
        c.rect(sx, by, seg_w, bh, scol)

    # Masthead (y = 834 .. 934)
    mh_base = 918.0
    mname = MONTH_NAMES[month - 1].upper()
    c.text(M, mh_base, mname, 84, ink, font='narrow', align='left', maxw=610, tracking=2.5)
    c.text(W - M, mh_base - 32, str(YEAR), 22, a, font='mono', align='right', tracking=3.0)
    c.text(W - M, mh_base, f'{month:02d} / 12', 28, b, font='mono', align='right', tracking=1.5)

    # Dark-stock luminous calendar grid (y = 950 .. 1368)
    gx, gy = M, 950.0
    gw = CW
    col_w = gw / 7.0
    hdr_h = 36.0
    grid_top = gy + hdr_h
    grid_bot = H - M
    row_h = (grid_bot - grid_top) / 6.0

    c.line(gx, gy, gx + gw, gy, c.mix(ink, paper, 0.60), sw=1.5)
    for ci, lbl in enumerate(c.headings(WD_SHORT)):
        cx = gx + (ci + 0.5) * col_w
        col = b if c.weekday(ci) == 6 else (c.mix(a, ink, 0.26) if c.weekday(ci) == 5 else c.mix(ink, paper, 0.35))
        c.text(cx, _baseline(gy + hdr_h * 0.5, 13), lbl, 13, col, font='mono', align='center', tracking=2.0)

    c.line(gx, grid_top, gx + gw, grid_top, c.mix(ink, paper, 0.72), sw=1.0)
    row_rule = c.mix(ink, paper, 0.84)
    weeks = c.weeks(month)
    for ri in range(6):
        row_y = grid_top + ri * row_h
        if ri > 0:
            c.line(gx, row_y, gx + gw, row_y, row_rule, sw=0.8)
        if ri < len(weeks):
            # Tiny kinetic louver tick on left margin of active week
            tick_col = d if ri % 2 == 0 else a
            c.rect(gx, row_y + row_h * 0.28, 3.5, row_h * 0.44, tick_col)
            cy = row_y + row_h * 0.52
            for ci, day_num in enumerate(weeks[ri]):
                if day_num == 0:
                    continue
                cx = gx + (ci + 0.5) * col_w
                c.day(date(YEAR, month, day_num), cx, cy)
                col = b if c.weekday(ci) == 6 else (c.mix(a, ink, 0.26) if c.weekday(ci) == 5 else ink)
                c.text(cx, _baseline(cy, 26), str(day_num), 26, col, font='bold', align='center')

    c.line(gx, grid_bot, gx + gw, grid_bot, c.mix(ink, paper, 0.65), sw=1.2)


# ---------------------------------------------------------------------------
# Design 3: chroma-vortex (Monthly, Landscape 1414 x 1000)
# Psychedelic concentric harmonic contours + bold Cooper slab calendar card
# ---------------------------------------------------------------------------

def _draw_chroma(c, month):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors

    # 12 evolving psychedelic vortex configurations
    # (lobes1, lobes2, amp1, amp2, twist, cx, cy, col_shift)
    configs = (
        (4, 2, 0.14, 0.05, 0.14, 1080.0, 500.0, 0),  # Jan
        (3, 6, 0.16, 0.04, 0.18, 1060.0, 440.0, 1),  # Feb
        (5, 2, 0.13, 0.05, 0.12, 1090.0, 540.0, 2),  # Mar
        (6, 3, 0.12, 0.04, 0.16, 1050.0, 480.0, 3),  # Apr
        (7, 2, 0.11, 0.04, 0.10, 1075.0, 520.0, 4),  # May
        (8, 4, 0.10, 0.04, 0.14, 1065.0, 460.0, 0),  # Jun
        (5, 10, 0.13, 0.03, 0.19, 1085.0, 500.0, 1), # Jul
        (6, 2, 0.14, 0.05, -0.15, 1060.0, 550.0, 2), # Aug
        (4, 8, 0.13, 0.04, -0.18, 1095.0, 450.0, 3), # Sep
        (7, 3, 0.12, 0.04, 0.15, 1070.0, 510.0, 4),  # Oct
        (3, 5, 0.15, 0.05, -0.12, 1080.0, 470.0, 0), # Nov
        (8, 2, 0.11, 0.05, 0.17, 1065.0, 500.0, 1),  # Dec
    )
    l1, l2, amp1, amp2, twist, vcx, vcy, cshift = configs[month - 1]
    band_cols = (a, b, paper, d, ink)

    # Full-bleed background base in deep aubergine
    c.rect(0, 0, W, H, ink)

    # Paint 26 concentric rippled harmonic contour shells outside-in
    n_shells = 26
    r_max = 1320.0
    r_min = 32.0
    verts = 128
    for si in range(n_shells):
        frac = si / float(n_shells - 1)
        R = r_max * ((r_min / r_max) ** frac)
        ph1 = si * twist + month * 0.45
        ph2 = -si * twist * 0.7
        pts = []
        for vi in range(verts):
            th = 2.0 * math.pi * vi / verts
            mod = 1.0 + amp1 * math.sin(l1 * th + ph1) + amp2 * math.cos(l2 * th + ph2)
            rr = R * mod
            pts.append((vcx + rr * math.cos(th), vcy + rr * math.sin(th)))
        clipped = _clip_poly(pts, 0.0, 0.0, W, H)
        if len(clipped) >= 3:
            col = band_cols[(si + cshift) % len(band_cols)]
            stroke_col = ink if col != ink else paper
            c.path(_poly_to_path(clipped), col, stroke=stroke_col, sw=1.8)

    # Core psychedelic eye dot
    c.circle(vcx, vcy, 22.0, b, stroke=ink, sw=2.5)
    c.circle(vcx, vcy, 9.0, ink)

    # Clean Architectural Calendar Card anchored on left (well inside >= 28 safe margin)
    cx0, cy0, cw, ch = 56.0, 56.0, 668.0, 888.0
    # Crisp 1970s silkscreen offset shadow
    c.rect(cx0 + 14.0, cy0 + 14.0, cw, ch, ink, r=24.0)
    # Main cream card
    c.rect(cx0, cy0, cw, ch, paper, stroke=ink, sw=4.5, r=24.0)

    # Inside card margins
    ix = cx0 + 40.0
    iw = cw - 80.0

    # Grooves & Cooper bold month title with silkscreen echo
    mname = MONTH_NAMES[month - 1]
    title_y = cy0 + 124.0
    c.text(ix + 4.0, title_y + 4.0, mname, 76, b, font='slab', align='left', maxw=iw)
    c.text(ix, title_y, mname, 76, ink, font='slab', align='left', maxw=iw)

    # Color ribbon & year badge directly beneath title
    rib_y = cy0 + 158.0
    c.rect(ix, rib_y, iw * 0.34, 12.0, a, r=6.0)
    c.rect(ix + iw * 0.36, rib_y, iw * 0.22, 12.0, d, r=6.0)
    c.rect(ix + iw * 0.60, rib_y, iw * 0.12, 12.0, b, r=6.0)
    c.text(ix + iw, rib_y + 12.0, f'{month:02d} / {YEAR}', 18, ink, font='mono', align='right', tracking=1.5)

    # Calendar Grid inside card (y = 260 .. 896)
    gy = cy0 + 206.0
    col_w = iw / 7.0
    hdr_h = 44.0
    grid_top = gy + hdr_h + 10.0
    grid_bot = cy0 + ch - 42.0
    row_h = (grid_bot - grid_top) / 6.0

    # Weekday pill headers
    for ci, lbl in enumerate(c.headings(WD_SHORT)):
        cell_cx = ix + (ci + 0.5) * col_w
        pill_w = col_w - 10.0
        pill_h = 28.0
        pill_x = cell_cx - pill_w * 0.5
        pill_y = gy + (hdr_h - pill_h) * 0.5
        if c.weekday(ci) == 6:
            c.rect(pill_x, pill_y, pill_w, pill_h, a, r=14.0)
            tcol = paper
        elif c.weekday(ci) == 5:
            c.rect(pill_x, pill_y, pill_w, pill_h, d, r=14.0)
            tcol = paper
        else:
            c.rect(pill_x, pill_y, pill_w, pill_h, c.mix(ink, paper, 0.90), r=14.0)
            tcol = ink
        c.text(cell_cx, _baseline(gy + hdr_h * 0.5, 11.5), lbl, 11.5, tcol, font='bold', align='center', tracking=1.0)

    rule_col = c.mix(ink, paper, 0.85)
    sun_halo = c.mix(b, paper, 0.78)
    weeks = c.weeks(month)
    for ri in range(6):
        row_y = grid_top + ri * row_h
        if ri > 0:
            c.line(ix, row_y, ix + iw, row_y, rule_col, sw=1.0)
        if ri < len(weeks):
            cy = row_y + row_h * 0.52
            for ci, day_num in enumerate(weeks[ri]):
                if day_num == 0:
                    continue
                cell_cx = ix + (ci + 0.5) * col_w
                c.day(date(YEAR, month, day_num), cell_cx, cy)
                if c.weekday(ci) == 6:
                    c.circle(cell_cx, cy, 24.0, sun_halo)
                    tcol = a
                elif c.weekday(ci) == 5:
                    tcol = d
                else:
                    tcol = ink
                c.text(cell_cx, _baseline(cy, 25), str(day_num), 25, tcol, font='slab', align='center')


# ---------------------------------------------------------------------------
# Design 4: supergraphic-27 (Annual, Portrait 1000 x 1414)
# Sea Ranch / Mexico '68 multi-stripe ribbon supergraphic + 3x4 Swiss year grid
# ---------------------------------------------------------------------------

def _draw_arc_ribbon(c, cx, cy, r_in, r_out, a0, a1, xmin, ymin, xmax, ymax, fill, steps=40):
    if r_out <= r_in or r_in < 0:
        return
    outer = _arc_pts(cx, cy, r_out, a0, a1, steps=steps)
    inner = _arc_pts(cx, cy, r_in, a1, a0, steps=steps)
    poly = _clip_poly(outer + inner, xmin, ymin, xmax, ymax)
    if len(poly) >= 3:
        c.path(_poly_to_path(poly), fill)


def _draw_diag_ribbon(c, x1, y1, x2, y2, w, xmin, ymin, xmax, ymax, fill):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-6 or w <= 0:
        return
    nx, ny = -dy / length * (w * 0.5), dx / length * (w * 0.5)
    pts = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]
    poly = _clip_poly(pts, xmin, ymin, xmax, ymax)
    if len(poly) >= 3:
        c.path(_poly_to_path(poly), fill)


def _draw_supergraphic(c):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 44.0
    CW = W - 2 * M  # 912

    # Monumental Supergraphic Mural Plate (y = 44 .. 512)
    px, py, pw, ph = M, M, CW, 468.0
    x2, y2 = px + pw, py + ph
    c.rect(px, py, pw, ph, paper)

    # 5 parallel contiguous Sea Ranch / Mexico '68 stripes
    stripes = (ink, a, d, b, ink)
    sw_band = 24.0
    n_s = len(stripes)
    bundle_w = sw_band * n_s  # 120

    # Sweep 1: Sweeping 45-degree diagonal ribbon rising cleanly from lower-left to upper-right
    for si, col in enumerate(stripes):
        off = (si - (n_s - 1) * 0.5) * sw_band
        ox = off * 0.70710678
        oy = off * 0.70710678
        _draw_diag_ribbon(c, px + 84 + ox, y2 + 40 + oy, px + 564 + ox, py - 40 + oy,
                          sw_band + 0.6, px, py, x2, y2, col)

    # Sweep 2: Giant concentric semicircle rainbow arch anchored cleanly on bottom-left edge
    acx1, acy1 = px + 236.0, y2
    base_r1 = 108.0
    for si, col in enumerate(stripes):
        r_in = base_r1 + si * sw_band
        _draw_arc_ribbon(c, acx1, acy1, r_in, r_in + sw_band + 0.5,
                         math.pi, 2.0 * math.pi, px, py, x2, y2, col, steps=48)

    # Sweep 3: Tangent-continuous architectural 90-degree ribbon elbow from 2027 box to bottom edge
    box_x, box_y, box_w, box_h = px, py, 392.0, 170.0
    acx2 = x2 - 222.0
    r_inner2 = 76.0
    top_rib_y = py + 28.0
    acy2 = top_rib_y + bundle_w + r_inner2  # py + 224.0
    # Horizontal top segment launching flush from right edge of 2027 box to elbow center
    for si, col in enumerate(stripes):
        ry = top_rib_y + si * sw_band
        c.rect(box_x + box_w - 1.0, ry, acx2 - (box_x + box_w) + 2.0, sw_band + 0.5, col)
    # Tangent 90-degree quarter-circle elbow (-90 deg -> 0 deg)
    for si, col in enumerate(stripes):
        # si=0 is outermost (top_rib_y), si=4 is innermost (top_rib_y + 4*sw_band)
        r_in = r_inner2 + (n_s - 1 - si) * sw_band
        _draw_arc_ribbon(c, acx2, acy2, r_in, r_in + sw_band + 0.5,
                         -0.5 * math.pi, 0.0, px, py, x2, y2, col, steps=36)
    # Vertical downward segment dropping cleanly from elbow to bottom border y2
    for si, col in enumerate(stripes):
        rx = acx2 + r_inner2 + (n_s - 1 - si) * sw_band
        c.rect(rx, acy2 - 0.5, sw_band + 0.5, y2 - acy2 + 0.5, col)

    # Bold graphic negative-space cartouche holding monumental 2027 (top-left)
    c.rect(box_x, box_y, box_w, box_h, paper)
    c.line(box_x, box_y + box_h, box_x + box_w, box_y + box_h, ink, sw=2.5)
    c.line(box_x + box_w, box_y, box_x + box_w, box_y + box_h, ink, sw=2.5)
    c.text(box_x + 22.0, box_y + 132.0, str(YEAR), 116, ink, font='black', align='left', tracking=-3.0)

    # Primary color dot quartet tucked inside the crisp lower-center architectural pocket
    for di, dcol in enumerate((a, d, b, ink)):
        c.circle(acx2 - 84.0 + di * 28.0, y2 - 34.0, 9.5, dcol)

    # Outer bold mural border
    c.rect(px, py, pw, ph, None, stroke=ink, sw=2.5)

    # 3 x 4 Swiss Annual Calendar Matrix (y = 538 .. 1370)
    gy_start = 538.0
    gy_end = H - M
    gh_total = gy_end - gy_start  # 832
    gap_x = 24.0
    gap_y = 22.0
    mw = (CW - 2 * gap_x) / 3.0   # 288
    mh = (gh_total - 3 * gap_y) / 4.0  # 191.5

    quarter_bg = (b, d, a, ink)
    quarter_fg = (paper, ink, paper, paper)

    for m in range(1, 13):
        gc = (m - 1) % 3
        gr = (m - 1) // 3
        mx = M + gc * (mw + gap_x)
        my = gy_start + gr * (mh + gap_y)
        q = (m - 1) // 3

        # Solid seasonal supergraphic month banner
        ban_h = 26.0
        c.rect(mx, my, mw, ban_h, quarter_bg[q])
        c.text(mx + 9.0, _baseline(my + ban_h * 0.5, 16), MONTH_NAMES[m - 1].upper(),
               16, quarter_fg[q], font='narrow', align='left', tracking=1.2)
        c.text(mx + mw - 9.0, _baseline(my + ban_h * 0.5, 12.5), f'{m:02d}',
               12.5, quarter_fg[q], font='mono', align='right')

        # Weekday strip
        wd_y = my + ban_h + 18.0
        col_w = mw / 7.0
        for ci, wl in enumerate(c.headings(WD_ONE)):
            wcx = mx + (ci + 0.5) * col_w
            wcol = a if c.weekday(ci) == 6 else (b if c.weekday(ci) == 5 else c.mix(ink, paper, 0.40))
            c.text(wcx, _baseline(wd_y, 10.5), wl, 10.5, wcol, font='mono', align='center')

        rule_y = my + ban_h + 29.0
        c.line(mx, rule_y, mx + mw, rule_y, c.mix(ink, paper, 0.72), sw=0.8)

        # Fixed 6 week rows
        weeks = c.weeks(m)
        row_h = (mh - ban_h - 38.0) / 6.0
        for ri, wk in enumerate(weeks):
            cy = rule_y + (ri + 0.52) * row_h
            for ci, day_num in enumerate(wk):
                if day_num == 0:
                    continue
                dcx = mx + (ci + 0.5) * col_w
                c.day(date(YEAR, m, day_num), dcx, cy)
                dcol = a if c.weekday(ci) == 6 else (b if c.weekday(ci) == 5 else ink)
                c.text(dcx, _baseline(cy, 13.5), str(day_num), 13.5, dcol, font='bold', align='center')

        c.line(mx, my + mh, mx + mw, my + mh, c.mix(ink, paper, 0.75), sw=0.8)


# ---------------------------------------------------------------------------
# Design 5: vasarely-matrix (Annual, Landscape 1414 x 1000)
# Victor Vasarely Vega spherical isometric tumbling-block relief + 4x3 year
# ---------------------------------------------------------------------------

def _vega_warp(x, y, cx, cy, R):
    dx = x - cx
    dy = y - cy
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        return (x, y), 1.0
    if dist >= R:
        return (x, y), 0.0
    u = dist / R
    # Smooth spherical optical bulge
    bulge = (1.0 - u * u) ** 1.55
    scale = 1.0 + 0.38 * bulge
    return (cx + dx * scale, cy + dy * scale), bulge


def _draw_mini_cube(c, cx, cy, r, top_col, left_col, right_col):
    # Regular isometric hexagon split into 3 convex rhombuses
    s3 = math.sqrt(3.0) * 0.5
    p_c = (cx, cy)
    p_n = (cx, cy - r)
    p_ne = (cx + r * s3, cy - r * 0.5)
    p_se = (cx + r * s3, cy + r * 0.5)
    p_s = (cx, cy + r)
    p_sw = (cx - r * s3, cy + r * 0.5)
    p_nw = (cx - r * s3, cy - r * 0.5)
    c.poly([p_c, p_nw, p_n, p_ne], top_col)
    c.poly([p_c, p_nw, p_sw, p_s], left_col)
    c.poly([p_c, p_ne, p_se, p_s], right_col)


def _draw_vasarely(c):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 46.0

    # Left Optical Panel (x = 46 .. 530, w = 484)
    lx, ly, lw = M, M, 484.0

    # Top Architectural Title Block (y = 46 .. 166)
    c.text(lx, ly + 88.0, str(YEAR), 96, ink, font='black', align='left', tracking=-2.5)
    # Crisp architectural 3-face isometric cube emblem right of 2027
    _draw_mini_cube(c, lx + lw - 42.0, ly + 56.0, 38.0, b, a, ink)
    c.line(lx, ly + 118.0, lx + lw, ly + 118.0, ink, sw=2.0)

    # Vasarely Isometric Tumbling-Block Optical Sphere Plate (y = 180 .. 954)
    px, py = lx, ly + 134.0
    pw, ph = lw, H - M - py  # 484 x 774
    x2, y2 = px + pw, py + ph
    pcx, pcy = px + pw * 0.5, py + ph * 0.5
    c.rect(px, py, pw, ph, ink)

    # Hexagonal lattice of tumbling cubes
    rad = 34.0
    s3 = math.sqrt(3.0)
    dx_step = rad * s3
    dy_step = rad * 1.5
    lens_R = 248.0

    # Generate cubes over padded lattice covering the plate
    row_min = int((py - pcy) / dy_step) - 3
    row_max = int((y2 - pcy) / dy_step) + 3
    col_min = int((px - pcx) / dx_step) - 3
    col_max = int((x2 - pcx) / dx_step) + 3

    # Sort back-to-front by bulge so center apex cubes draw crisp on top
    cubes = []
    for gr in range(row_min, row_max + 1):
        for gc in range(col_min, col_max + 1):
            bx = pcx + gc * dx_step + (0.5 * dx_step if (gr % 2 != 0) else 0.0)
            by = pcy + gr * dy_step
            _, b_val = _vega_warp(bx, by, pcx, pcy, lens_R)
            cubes.append((b_val, bx, by))
    cubes.sort(key=lambda item: item[0])

    s3h = s3 * 0.5
    for b_val, bx, by in cubes:
        raw_pts = (
            (bx, by),
            (bx, by - rad),
            (bx + rad * s3h, by - rad * 0.5),
            (bx + rad * s3h, by + rad * 0.5),
            (bx, by + rad),
            (bx - rad * s3h, by + rad * 0.5),
            (bx - rad * s3h, by - rad * 0.5),
        )
        wpts = [_vega_warp(vx, vy, pcx, pcy, lens_R)[0] for vx, vy in raw_pts]
        vc, vn, vne, vse, vs, vsw, vnw = wpts

        # Luminance & chromatic shift across the Vasarely optical sphere
        if b_val > 0.35:
            t_glow = min(1.0, (b_val - 0.35) / 0.65)
            top_col = c.mix(paper, b, t_glow * 0.85)
            left_col = c.mix(a, d, t_glow * 0.45)
            right_col = c.mix(ink, a, t_glow * 0.42)
        else:
            t_edge = b_val / 0.35
            top_col = c.mix(d, paper, t_edge)
            left_col = c.mix(c.mix(a, ink, 0.35), a, t_edge)
            right_col = ink

        edge_col = c.mix(ink, paper, 0.14)
        for face, fcol in (
            ([vc, vnw, vn, vne], top_col),
            ([vc, vnw, vsw, vs], left_col),
            ([vc, vne, vse, vs], right_col),
        ):
            clipped = _clip_poly(face, px, py, x2, y2)
            if len(clipped) >= 3:
                c.path(_poly_to_path(clipped), fcol, stroke=edge_col, sw=0.7)

    c.rect(px, py, pw, ph, None, stroke=ink, sw=2.2)

    # Right 4 x 3 Annual Calendar Grid (x = 572 .. 1368, w = 796, h = 908)
    rx = px + pw + 42.0
    rw = W - M - rx  # 796
    ry = M
    rh = H - 2 * M   # 908

    gap_x = 22.0
    gap_y = 26.0
    mw = (rw - 3 * gap_x) / 4.0  # 182.5
    mh = (rh - 2 * gap_y) / 3.0  # 285.3

    for m in range(1, 13):
        gc = (m - 1) % 4
        gr = (m - 1) // 4
        mx = rx + gc * (mw + gap_x)
        my = ry + gr * (mh + gap_y)

        # Month header with tiny isometric mini-cube badge
        c.text(mx, my + 24.0, MONTH_NAMES[m - 1].upper(), 21, ink, font='narrow', align='left', tracking=1.0)
        badge_top = b if m in (3, 6, 9, 12) else d
        _draw_mini_cube(c, mx + mw - 10.0, my + 16.0, 9.5, badge_top, a, ink)
        c.line(mx, my + 34.0, mx + mw, my + 34.0, ink, sw=1.6)

        # Weekday header row
        col_w = mw / 7.0
        wd_cy = my + 52.0
        for ci, wl in enumerate(c.headings(WD_ONE)):
            wcx = mx + (ci + 0.5) * col_w
            wcol = b if c.weekday(ci) == 6 else (a if c.weekday(ci) == 5 else c.mix(ink, paper, 0.42))
            c.text(wcx, _baseline(wd_cy, 10.5), wl, 10.5, wcol, font='mono', align='center')

        c.line(mx, my + 65.0, mx + mw, my + 65.0, c.mix(ink, paper, 0.72), sw=0.8)

        # Fixed 6 week rows
        weeks = c.weeks(m)
        row_h = (mh - 74.0) / 6.0  # ~35.2
        sun_bg = c.mix(b, paper, 0.87)
        for ri, wk in enumerate(weeks):
            cy = my + 68.0 + (ri + 0.52) * row_h
            for ci, day_num in enumerate(wk):
                if day_num == 0:
                    continue
                dcx = mx + (ci + 0.5) * col_w
                c.day(date(YEAR, m, day_num), dcx, cy)
                if c.weekday(ci) == 6:
                    c.circle(dcx, cy, 11.5, sun_bg)
                    dcol = b
                elif c.weekday(ci) == 5:
                    dcol = a
                else:
                    dcol = ink
                c.text(dcx, _baseline(cy, 13.0), str(day_num), 13.0, dcol, font='bold', align='center')

        c.line(mx, my + mh, mx + mw, my + mh, c.mix(ink, paper, 0.70), sw=0.9)


# ---------------------------------------------------------------------------
# Design 6: mono-kinetik (Annual, Portrait 1000 x 1414)
# Arresting monochrome generative line-rotation frieze + 12-column linear year
# ---------------------------------------------------------------------------

def _draw_hatched_bay(c, x, y, w, h, angle_deg, spacing, color, sw):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    cx, cy = x + w * 0.5, y + h * 0.5
    diag = math.hypot(w, h) * 0.55
    n = int(diag / spacing) + 2
    for k in range(-n, n + 1):
        off = k * spacing
        mx = cx + off * (-sa)
        my = cy + off * ca
        seg = _clip_line(
            mx - diag * ca, my - diag * sa,
            mx + diag * ca, my + diag * sa,
            x, y, x + w, y + h,
        )
        if seg:
            c.line(seg[0], seg[1], seg[2], seg[3], color, sw=sw)


def _draw_nocturne(c):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 44.0
    CW = W - 2 * M  # 912 exactly divisible by 12 -> 76.0 per column!
    col_w = CW / 12.0  # 76.0

    # Top Masthead (y = 44 .. 134)
    c.text(M, 118.0, str(YEAR), 86, ink, font='serif', align='left', tracking=8.0)

    # Right minimalist 12-tick daylight cadence mark + JAN - DEC
    c.text(W - M, 84.0, 'JAN - DEC', 14, b, font='mono', align='right', tracking=3.5)
    tick_x0 = W - M - 168.0
    for ti in range(12):
        # Smooth seasonal daylight curve height
        day_h = 8.0 + 18.0 * math.sin(math.pi * (ti + 0.5) / 12.0)
        tx = tick_x0 + ti * 14.8
        c.line(tx, 118.0, tx, 118.0 - day_h, ink if 4 <= ti <= 7 else b, sw=2.0)

    # 12-Bay Generative Monochrome Kinetic Line-Rotation Frieze (y = 144 .. 366)
    fy = 144.0
    fh = 222.0
    c.line(M, fy, W - M, fy, ink, sw=1.4)
    c.line(M, fy + fh, W - M, fy + fh, ink, sw=1.4)

    tier_h = fh / 3.0  # 74.0 exact -> 76 x 74 nearly square modular tiles!
    for mi in range(12):
        bx = M + mi * col_w
        # Daylight progress s in [0, 1] peaking in Jun/Jul
        s = math.sin(math.pi * (mi + 0.5) / 12.0)
        # Angle sweeps smoothly from -68 deg in Jan through 0 in summer to +68 in Dec
        ang1 = -66.0 + mi * 12.0
        ang2 = 66.0 - mi * 12.0

        # Tier 0 (top): crisp single parallel grating rotating across the year
        _draw_hatched_bay(c, bx + 4.0, fy + 4.0, col_w - 8.0, tier_h - 8.0,
                          ang1, 7.6 - 1.6 * s, c.mix(ink, paper, 0.25), sw=1.05)

        # Tier 1 (middle): dual-layer cross-hatched optical interference diamond
        ty1 = fy + tier_h
        _draw_hatched_bay(c, bx + 4.0, ty1 + 4.0, col_w - 8.0, tier_h - 8.0,
                          ang1 * 0.5, 8.2, b, sw=0.95)
        _draw_hatched_bay(c, bx + 4.0, ty1 + 4.0, col_w - 8.0, tier_h - 8.0,
                          ang2 * 0.5, 8.2, ink, sw=1.05)

        # Tier 2 (bottom): nested Vera Molnar rotated square frames inside bay
        ty2 = fy + 2.0 * tier_h
        tcx = bx + col_w * 0.5
        tcy = ty2 + tier_h * 0.5
        for sq_k in range(5):
            r_sq = 28.0 - sq_k * 5.0
            rot = math.radians((mi - 5.5) * 4.5 + sq_k * (7.0 + 4.0 * s))
            ca, sa = math.cos(rot), math.sin(rot)
            pts = []
            for sx_u, sy_u in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                pts.append((tcx + (sx_u * ca - sy_u * sa) * r_sq,
                            tcy + (sx_u * sa + sy_u * ca) * r_sq))
            sq_col = ink if sq_k % 2 == 0 else b
            c.poly(pts, None, stroke=sq_col, sw=1.0)

        # Bay divider hairline
        if mi > 0:
            c.line(bx, fy, bx, fy + fh, d, sw=1.0)

    # 12-Column Vertical Linear Annual Calendar (y = 384 .. 1370)
    hdr_y = 384.0
    hdr_h = 44.0
    grid_top = hdr_y + hdr_h + 4.0  # 432.0
    grid_bot = H - M                # 1370.0
    row_h = (grid_bot - grid_top) / 31.0  # 30.26 exact

    # Month headers aligned directly beneath each kinetic bay
    for mi in range(12):
        mx = M + mi * col_w
        mcx = mx + col_w * 0.5
        c.text(mcx, hdr_y + 13.0, f'{mi + 1:02d}', 10, b, font='mono', align='center', tracking=1.0)
        c.text(mcx, hdr_y + 34.0, MONTH_SHORT[mi], 15, ink, font='bold', align='center', tracking=1.5)

    c.line(M, grid_top, W - M, grid_top, ink, sw=1.4)

    # Subtle horizontal row guides across all 31 rows
    row_rule = c.mix(d, paper, 0.38)
    for day_i in range(1, 31):
        ry = grid_top + day_i * row_h
        c.line(M, ry, W - M, ry, row_rule, sw=0.6)

    # Vertical column dividers
    for mi in range(1, 12):
        vx = M + mi * col_w
        c.line(vx, hdr_y, vx, grid_bot, d, sw=0.9)

    # Populate all 365 days across the 12 columns
    for m in range(1, 13):
        mx = M + (m - 1) * col_w
        _, ndays = calendar.monthrange(YEAR, m)
        for day_num in range(1, 32):
            ry = grid_top + (day_num - 1) * row_h
            cy = ry + row_h * 0.5
            cx = mx + col_w * 0.5
            if day_num > ndays:
                c.circle(cx, cy, 1.3, d)
                continue

            dt = date(YEAR, m, day_num)
            wd = dt.weekday()  # 0=Mon .. 6=Sun
            c.day(dt, cx, cy)

            if wd == 6:
                # Inverted museum-white Sunday block -> creates dramatic diagonal weave!
                c.rect(mx + 2.5, ry + 2.0, col_w - 5.0, row_h - 4.0, ink, r=2.0)
                c.text(mx + 10.0, _baseline(cy, 12.5), f'{day_num:02d}', 12.5, paper, font='bold', align='left')
                c.text(mx + col_w - 10.0, _baseline(cy, 10.0), WD_ONE[wd], 10.0, paper, font='mono', align='right')
            elif wd == 5:
                # Deep graphite Saturday step block
                c.rect(mx + 2.5, ry + 2.0, col_w - 5.0, row_h - 4.0, d, r=2.0)
                c.text(mx + 10.0, _baseline(cy, 12.5), f'{day_num:02d}', 12.5, ink, font='bold', align='left')
                c.text(mx + col_w - 10.0, _baseline(cy, 10.0), WD_ONE[wd], 10.0, b, font='mono', align='right')
            else:
                c.text(mx + 10.0, _baseline(cy, 12.0), f'{day_num:02d}', 12.0, ink, font='mono', align='left')
                c.text(mx + col_w - 10.0, _baseline(cy, 9.5), WD_ONE[wd], 9.5, b, font='mono', align='right')

    c.line(M, grid_bot, W - M, grid_bot, ink, sw=1.4)


# ---------------------------------------------------------------------------
# Design 7: psyche-horizon (Annual, Landscape 1414 x 1000)
# 1970s screenprint sunburst & warped checkerboard + 12x37 weekday wall chart
# ---------------------------------------------------------------------------

def _draw_solar_horizon(c):
    W, H = c.w, c.h
    paper, ink, a, b, d = c.colors
    M = 42.0
    CW = W - 2 * M  # 1330

    # Top Panoramic Screenprint Horizon Plate (y = 42 .. 320, h = 278)
    px, py, pw, ph = M, M, CW, 278.0
    x2, y2 = px + pw, py + ph
    horiz_y = py + 174.0  # y = 216
    sun_cx = px + pw * 0.5

    # Upper Sky: midnight indigo base + radiant sunburst wedges
    c.rect(px, py, pw, horiz_y - py, ink)
    n_rays = 28
    ray_r = 900.0
    ray_cols = (b, a, paper, d)
    for k in range(n_rays):
        a0 = math.pi + math.pi * k / n_rays
        a1 = math.pi + math.pi * (k + 1) / n_rays
        if k % 2 == 0:
            col = ray_cols[(k // 2) % len(ray_cols)]
            tri = [
                (sun_cx, horiz_y),
                (sun_cx + ray_r * math.cos(a0), horiz_y + ray_r * math.sin(a0)),
                (sun_cx + ray_r * math.cos(a1), horiz_y + ray_r * math.sin(a1)),
            ]
            clipped = _clip_poly(tri, px, py, x2, horiz_y)
            if len(clipped) >= 3:
                c.path(_poly_to_path(clipped), col)

    # Concentric Op-Art target half-sun rings over the rays
    sun_rings = ((132.0, ink), (120.0, a), (94.0, b), (68.0, paper), (44.0, d), (22.0, b))
    for rr, rcol in sun_rings:
        pts = _arc_pts(sun_cx, horiz_y, rr, math.pi, 2.0 * math.pi, steps=48) + [(sun_cx, horiz_y)]
        clipped = _clip_poly(pts, px, py, x2, horiz_y)
        if len(clipped) >= 3:
            c.path(_poly_to_path(clipped), rcol)

    # Symmetrical solid midnight-indigo cartouches flanking the sun for bold 20 / 27
    badge_w, badge_h = 188.0, 110.0
    badge_y = py + 32.0
    for bx, digits, shadow_col in (
        (px + 34.0, '20', a),
        (x2 - 34.0 - badge_w, '27', b),
    ):
        c.rect(bx + 6.0, badge_y + 6.0, badge_w, badge_h, shadow_col, r=14.0)
        c.rect(bx, badge_y, badge_w, badge_h, ink, stroke=paper, sw=2.5, r=14.0)
        bcx = bx + badge_w * 0.5
        bcy = badge_y + badge_h * 0.52
        c.text(bcx + 3.0, _baseline(bcy, 76) + 3.0, digits, 76, shadow_col, font='slab', align='center')
        c.text(bcx, _baseline(bcy, 76), digits, 76, paper, font='slab', align='center')

    # Lower Horizon Band (y = 216 .. 320, h = 104): Op-Art undulating perspective checkerboard
    checker_h = y2 - horiz_y
    c.rect(px, horiz_y, pw, checker_h, ink)
    n_cols_chk = 26
    n_rows_chk = 5

    # Perspective depth fractions (tight near horizon, expanding toward viewer)
    y_fracs = [0.0, 0.11, 0.26, 0.46, 0.71, 1.0]

    def _chk_pt(ci, ri):
        v = y_fracs[ri]
        # Perspective spread away from center sun_cx
        u_norm = (ci / float(n_cols_chk) - 0.5) * 2.0  # -1 .. +1
        persp = 0.56 + 0.62 * v
        xw = sun_cx + u_norm * (pw * 0.5) * persp
        # Gentle psychedelic horizon wave (zero at top & bottom boundaries for razor edge)
        wave = 7.5 * math.sin(math.pi * v) * math.sin(2.0 * math.pi * 2.0 * (ci / float(n_cols_chk)))
        yw = horiz_y + v * checker_h + wave
        return (xw, yw)

    for ri in range(n_rows_chk):
        for ci in range(-14, n_cols_chk + 14):
            quad = [
                _chk_pt(ci, ri),
                _chk_pt(ci + 1, ri),
                _chk_pt(ci + 1, ri + 1),
                _chk_pt(ci, ri + 1),
            ]
            clipped = _clip_poly(quad, px, horiz_y, x2, y2)
            if len(clipped) >= 3:
                if (ci + ri) % 2 == 0:
                    tile_col = d if ri % 2 == 0 else a
                else:
                    tile_col = b if ri % 2 == 0 else paper
                c.path(_poly_to_path(clipped), tile_col, stroke=ink, sw=0.8)

    c.line(px, horiz_y, x2, horiz_y, ink, sw=2.5)
    c.rect(px, py, pw, ph, None, stroke=ink, sw=2.5)

    # 12-Row x 37-Column Aligned-Weekday Horizontal Year Wall Chart (y = 338 .. 958)
    cy_top = 338.0
    cy_bot = H - M  # 958.0
    lbl_w = 92.0
    grid_x = M + lbl_w
    grid_w = CW - lbl_w  # 1238.0
    col_w = grid_w / 37.0  # 33.46
    hdr_h = 34.0
    rows_top = cy_top + hdr_h
    row_h = (cy_bot - rows_top) / 12.0  # 48.83

    # Full-height vertical weekend rhythm bands (5 Saturday + 5 Sunday columns)
    sat_tint = c.mix(b, paper, 0.82)
    sun_tint = c.mix(a, paper, 0.87)
    for col in range(37):
        wd = c.weekday(col)
        if wd == 5:
            c.rect(grid_x + col * col_w, cy_top, col_w, cy_bot - cy_top, sat_tint)
        elif wd == 6:
            c.rect(grid_x + col * col_w, cy_top, col_w, cy_bot - cy_top, sun_tint)

    # Top header bar & weekday labels across all 37 columns
    c.line(M, cy_top, W - M, cy_top, ink, sw=2.0)
    for col in range(37):
        wd = c.weekday(col)
        cx = grid_x + (col + 0.5) * col_w
        wcol = c.mix(a, ink, 0.3) if wd == 6 else (d if wd == 5 else ink)
        c.text(cx, _baseline(cy_top + hdr_h * 0.5, 11.5), WD_ONE[wd], 11.5, wcol, font='mono', align='center')

    c.line(M, rows_top, W - M, rows_top, ink, sw=1.4)

    # 12 Month Rows
    season_dot = (d, d, d, b, b, b, a, a, a, ink, ink, ink)
    dot_empty = c.mix(ink, paper, 0.76)
    row_rule = c.mix(ink, paper, 0.82)
    q_rule = c.mix(ink, paper, 0.50)

    for m in range(1, 13):
        ry = rows_top + (m - 1) * row_h
        cy = ry + row_h * 0.52

        if m > 1:
            is_q = (m - 1) % 3 == 0
            c.line(M, ry, W - M, ry, q_rule if is_q else row_rule, sw=1.2 if is_q else 0.7)

        # Left month identity: screenprint color square + bold short name + index
        c.rect(M + 2.0, cy - 6.0, 12.0, 12.0, season_dot[m - 1], r=2.0)
        c.text(M + 22.0, _baseline(cy, 16), MONTH_SHORT[m - 1], 16, ink, font='black', align='left', tracking=0.8)
        c.text(grid_x - 10.0, _baseline(cy, 10.5), f'{m:02d}', 10.5, c.mix(ink, paper, 0.45),
               font='mono', align='right')

        start_wd, ndays = calendar.monthrange(YEAR, m)
        for col in range(37):
            cx = grid_x + (col + 0.5) * col_w
            day_num = col - c.column(start_wd) + 1
            if 1 <= day_num <= ndays:
                c.day(date(YEAR, m, day_num), cx, cy)
                wd = c.weekday(col)
                dcol = c.mix(a, ink, 0.3) if wd == 6 else (d if wd == 5 else ink)
                c.text(cx, _baseline(cy, 14.5), str(day_num), 14.5, dcol, font='bold', align='center')
            else:
                c.circle(cx, cy, 1.5, dot_empty)

    c.line(M, cy_bot, W - M, cy_bot, ink, sw=2.0)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def draw(c, i, month):
    if i == 0:
        _draw_undula(c, month)
    elif i == 1:
        _draw_loom(c, month)
    elif i == 2:
        _draw_moire(c, month)
    elif i == 3:
        _draw_chroma(c, month)
    elif i == 4:
        _draw_supergraphic(c)
    elif i == 5:
        _draw_vasarely(c)
    elif i == 6:
        _draw_nocturne(c)
    elif i == 7:
        _draw_solar_horizon(c)
    else:
        raise ValueError(f'Unknown optics design index: {i}')
