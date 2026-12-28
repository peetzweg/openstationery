"""Edition 27 Landscapes & Printmaking wall calendar series (5 monthly, 1 annual).

Six original 2027 illustrated wall calendars rooted in woodcut, linocut, and
Japanese shin-hanga printmaking: sweeping poetic landscapes, carved mountain
forests, pelagic marine life, luminous sunsets and moon phases, and a continuous
four-season annual frieze. Pure Python stdlib via the Edition 27 Canvas API.
"""

from datetime import date
import calendar
import math
import random

YEAR = 2027
CAL = calendar.Calendar(firstweekday=0)
DOW_SHORT = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
DOW_ONE = ('M', 'T', 'W', 'T', 'F', 'S', 'S')
MONTHS_UPPER = tuple(calendar.month_name[m].upper() for m in range(1, 13))
MONTHS_TITLE = tuple(calendar.month_name[m] for m in range(1, 13))

DESIGNS = [
    (
        'shin-hanga-vista',
        'Shin-Hanga Vista',
        'month',
        'P',
        ('f5efe2', '152840', 'c93b27', '396b5e', 'dfa045'),
        'Stylized Japanese woodblock travel poster with a snow-veiled volcanic peak, waterside torii, gnarled pine, and bokashi sky evolving through the seasons.',
    ),
    (
        'woodcut-timberline',
        'Timberline Woodcut',
        'month',
        'P',
        ('f4efe4', '141412', '3b3a36', '78756e', 'd6d0c4'),
        'Monochrome sumi-ink relief woodcut of steep hatched granite crags, layered conifer valleys, a winding river gorge, and a gouge-carved lunar sky.',
    ),
    (
        'pelagic-nocturne',
        'Pelagic Tides',
        'month',
        'L',
        ('10212d', 'f2ece0', 'e0543a', '4fa397', 'dbb05c'),
        'Dark-ground marine linocut pairing curling surf crests, kelp reefs, and migrating whales, mantas, sea turtles, and jellyfish with a serene vertical calendar.',
    ),
    (
        'dusk-archway',
        'Solstice Archway',
        'month',
        'P',
        ('faf5eb', '261b29', 'd94f2a', 'e6a33e', '6d5673'),
        'Airy museum print framing a glowing horizon sun, twilight headlands, wheeling birds, and shimmering water inside a tall arch above boxless Bodoni dates.',
    ),
    (
        'ridge-panorama',
        'Alpine Tarn',
        'month',
        'L',
        ('f2ead8', '1a2420', 'ba4826', '2f5f4f', 'd99c3a'),
        'Widescreen alpenglow woodcut of faceted alpine peaks mirrored in a mountain tarn above a full-width 31-day horizontal linear calendar strip.',
    ),
    (
        'four-seasons-frieze',
        'Four Seasons Frieze',
        'year',
        'L',
        ('f6f1e6', '1b1e23', 'c44329', '2b5b73', '9e8238'),
        'Annual 2027 printmaker almanac uniting a continuous four-season panoramic woodcut frieze directly above winter, spring, summer, and autumn columns.',
    ),
]


# ---------------------------------------------------------------------------
# Path & printmaking geometry helpers
# ---------------------------------------------------------------------------

def _f(v):
    s = f'{v:.1f}'
    return s[:-2] if s.endswith('.0') else s


def _poly_d(pts, close=True):
    if not pts:
        return ''
    parts = [f'M{_f(pts[0][0])} {_f(pts[0][1])}']
    for x, y in pts[1:]:
        parts.append(f'L{_f(x)} {_f(y)}')
    if close:
        parts.append('Z')
    return ''.join(parts)


def _smooth_open_d(pts, tension=0.22):
    """Smooth cubic Bezier polyline through pts (open)."""
    n = len(pts)
    if n < 2:
        return ''
    if n == 2:
        return f'M{_f(pts[0][0])} {_f(pts[0][1])}L{_f(pts[1][0])} {_f(pts[1][1])}'
    out = [f'M{_f(pts[0][0])} {_f(pts[0][1])}']
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) * tension
        c1y = p1[1] + (p2[1] - p0[1]) * tension
        c2x = p2[0] - (p3[0] - p1[0]) * tension
        c2y = p2[1] - (p3[1] - p1[1]) * tension
        out.append(f'C{_f(c1x)} {_f(c1y)} {_f(c2x)} {_f(c2y)} {_f(p2[0])} {_f(p2[1])}')
    return ''.join(out)


def _smooth_area_d(pts, bottom_y, tension=0.22):
    """Smooth top curve closed cleanly down to bottom_y."""
    if len(pts) < 2:
        return ''
    d = _smooth_open_d(pts, tension)
    return f'{d}L{_f(pts[-1][0])} {_f(bottom_y)}L{_f(pts[0][0])} {_f(bottom_y)}Z'


def _gouge_spindle(x1, y1, x2, y2, half_w, curve=0.0):
    """Single carved linocut gouge stroke (tapered lenticular spindle)."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return ''
    nx, ny = -dy / dist, dx / dist
    mx, my = (x1 + x2) * 0.5 + nx * curve, (y1 + y2) * 0.5 + ny * curve
    ax, ay = mx + nx * half_w, my + ny * half_w
    bx, by = mx - nx * half_w, my - ny * half_w
    return (
        f'M{_f(x1)} {_f(y1)}'
        f'Q{_f(ax)} {_f(ay)} {_f(x2)} {_f(y2)}'
        f'Q{_f(bx)} {_f(by)} {_f(x1)} {_f(y1)}Z'
    )


def _arc_gouge_strokes(cx, cy, radii, color, c, rng, start_deg=-180, end_deg=0,
                       seg_len=46, gap_len=16, half_w=1.8, jitter=0.35):
    """Batched concentric carved linocut arcs radiating around a celestial center."""
    parts = []
    for r in radii:
        if r < 14:
            continue
        circ = math.radians(abs(end_deg - start_deg)) * r
        if circ < 8:
            continue
        step_deg = (end_deg - start_deg) / max(3, int(circ / (seg_len + gap_len)))
        ang = start_deg + rng.uniform(0, abs(step_deg) * 0.6)
        direction = 1 if end_deg >= start_deg else -1
        while (direction > 0 and ang < end_deg - 1) or (direction < 0 and ang > end_deg + 1):
            span = abs(step_deg) * rng.uniform(0.58, 0.86)
            a0 = math.radians(ang)
            a1 = math.radians(ang + direction * span)
            am = (a0 + a1) * 0.5
            rr = r + rng.uniform(-jitter, jitter)
            x1, y1 = cx + math.cos(a0) * rr, cy + math.sin(a0) * rr
            x2, y2 = cx + math.cos(a1) * rr, cy + math.sin(a1) * rr
            chord = math.hypot(x2 - x1, y2 - y1)
            if chord > 4:
                xm_chord, ym_chord = (x1 + x2) * 0.5, (y1 + y2) * 0.5
                xm_arc, ym_arc = cx + math.cos(am) * rr, cy + math.sin(am) * rr
                nx, ny = -(y2 - y1) / chord, (x2 - x1) / chord
                bulge = (xm_arc - xm_chord) * nx + (ym_arc - ym_chord) * ny
                w = half_w * rng.uniform(0.72, 1.32)
                parts.append(_gouge_spindle(x1, y1, x2, y2, w, bulge * 1.8))
            ang += step_deg * rng.uniform(0.85, 1.2)
    if parts:
        c.path(''.join(parts), color)


def _bokashi_gradient(c, x, y, w, h, stops, bands=34):
    """Silky Japanese woodblock bokashi ink gradation across vertical stops."""
    bh = h / bands
    for i in range(bands):
        t = (i + 0.5) / bands
        col = stops[-1][1]
        for j in range(len(stops) - 1):
            t0, c0 = stops[j]
            t1, c1 = stops[j + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                col = c.mix(c0, c1, u)
                break
        c.rect(x, y + i * bh, w, bh + 0.9, col)


def _soft_sun_glow(c, cx, cy, r, sun_col, bg_col, rings=4):
    """Delicate multi-step bokashi solar/lunar aura blending softly into sky."""
    for k in range(rings, 0, -1):
        t = k / rings
        rr = r * (1.0 + 0.52 * t)
        # Stronger blend toward bg_col on outer rings
        blend = 0.42 + 0.50 * (t ** 0.85)
        c.circle(cx, cy, rr, c.mix(sun_col, bg_col, blend))


def _mask_rect_plate(c, px, py, pw, ph, paper):
    """Razor-clean printmaker's mat masking everything outside [px,px+pw]x[py,py+ph]."""
    W, H = c.w, c.h
    if py > 0:
        c.rect(0, 0, W, py, paper)
    if py + ph < H:
        c.rect(0, py + ph, W, H - (py + ph), paper)
    if px > 0:
        c.rect(0, py, px, ph, paper)
    if px + pw < W:
        c.rect(px + pw, py, W - (px + pw), ph, paper)


def _mask_arch_portal(c, cx, cy, r, y_bot, paper):
    """Nonzero-winding mask leaving a clean semicircular arch transparent."""
    W, H = c.w, c.h
    k = 0.55228475 * r
    outer = f'M0 0L{_f(W)} 0L{_f(W)} {_f(H)}L0 {_f(H)}Z'
    inner = (
        f'M{_f(cx - r)} {_f(y_bot)}'
        f'L{_f(cx + r)} {_f(y_bot)}'
        f'L{_f(cx + r)} {_f(cy)}'
        f'C{_f(cx + r)} {_f(cy - k)} {_f(cx + k)} {_f(cy - r)} {_f(cx)} {_f(cy - r)}'
        f'C{_f(cx - k)} {_f(cy - r)} {_f(cx - r)} {_f(cy - k)} {_f(cx - r)} {_f(cy)}'
        f'L{_f(cx - r)} {_f(y_bot)}Z'
    )
    c.path(outer + inner, paper)


def _draw_moon_phase(c, cx, cy, r, lit_col, dark_col, phase_val, tilt_deg=-18):
    """Draws an accurate lunar phase disc.

    phase_val in [0, 1]: 0.5 = full disc, 0.15 = slender waxing crescent (right lit),
    0.85 = slender waning crescent (left lit).
    """
    if dark_col:
        c.circle(cx, cy, r, dark_col)
    if abs(phase_val - 0.5) < 0.04:
        c.circle(cx, cy, r, lit_col)
        return
    rad = math.radians(tilt_deg)
    ct, st = math.cos(rad), math.sin(rad)
    waxing = phase_val < 0.5
    illum = phase_val * 2.0 if waxing else (1.0 - phase_val) * 2.0  # 0 (new) -> 1 (full)
    # +1 = thin crescent hugging lit limb, 0 = quarter, -1 = full disc
    term_scale = math.cos(illum * math.pi)
    pts = []
    steps = 28
    if waxing:
        for i in range(steps + 1):
            a = -math.pi * 0.5 + math.pi * (i / steps)  # cos(a) >= 0 (right limb)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        for i in range(steps, -1, -1):
            a = -math.pi * 0.5 + math.pi * (i / steps)
            pts.append((math.cos(a) * r * term_scale, math.sin(a) * r))
    else:
        for i in range(steps + 1):
            a = math.pi * 0.5 + math.pi * (i / steps)  # cos(a) <= 0 (left limb)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        for i in range(steps, -1, -1):
            a = math.pi * 0.5 + math.pi * (i / steps)
            # Same sign on cos(a) so positive term_scale hugs the left limb as a crescent
            pts.append((math.cos(a) * r * term_scale, math.sin(a) * r))
    rot = [(cx + x * ct - y * st, cy + x * st + y * ct) for x, y in pts]
    c.poly(rot, lit_col)


def _conifer_path(x, base_y, h, w, rng, lean=0.0):
    """Lush organic multi-tiered alpine spruce/fir silhouette."""
    tiers = rng.randint(6, 9)
    left_pts = []
    right_pts = []
    top_x = x + lean * h
    top_y = base_y - h
    trunk_h = h * rng.uniform(0.06, 0.11)
    trunk_w = max(1.8, w * 0.085)

    for i in range(tiers):
        t = (i + 0.55) / tiers
        y_tip = top_y + (h - trunk_h) * (t ** 1.04)
        cx_tier = x + lean * (h * (1.0 - t))
        # Fuller cascading bough envelope (graceful pine/spruce bell curve)
        half_span = w * 0.54 * (0.16 + 0.90 * (t ** 0.86))
        ls = half_span * rng.uniform(0.84, 1.16)
        rs = half_span * rng.uniform(0.84, 1.16)
        droop = h * (0.025 + 0.036 * t)
        in_x_l = cx_tier - ls * rng.uniform(0.32, 0.48)
        in_x_r = cx_tier + rs * rng.uniform(0.32, 0.48)
        y_in = y_tip - (h / tiers) * rng.uniform(0.10, 0.28)
        # Feathered two-step drooping bough tip
        right_pts.append((cx_tier + rs * 0.58, y_tip - droop * 0.35))
        right_pts.append((cx_tier + rs, y_tip + droop))
        right_pts.append((cx_tier + rs * 0.72, y_tip + droop * 1.15))
        right_pts.append((in_x_r, y_in + droop * 0.40))
        left_pts.append((in_x_l, y_in + droop * 0.40))
        left_pts.append((cx_tier - ls * 0.72, y_tip + droop * 1.15))
        left_pts.append((cx_tier - ls, y_tip + droop))
        left_pts.append((cx_tier - ls * 0.58, y_tip - droop * 0.35))

    pts = [(top_x, top_y)] + right_pts
    pts += [
        (x + trunk_w, base_y - trunk_h * 0.8),
        (x + trunk_w * 1.18, base_y),
        (x - trunk_w * 1.18, base_y),
        (x - trunk_w, base_y - trunk_h * 0.8),
    ]
    pts += list(reversed(left_pts))
    return _poly_d(pts, close=True)


def _conifer_highlight_path(x, base_y, h, w, rng, side=-1, lean=0.0):
    """Carved woodcut sunlit rim-strokes cascading along conifer boughs."""
    tiers = 6
    top_y = base_y - h
    trunk_h = h * 0.10
    parts = []
    for i in range(tiers):
        t = (i + 0.6) / tiers
        y_tip = top_y + (h - trunk_h) * (t ** 1.03)
        cx_tier = x + lean * (h * (1.0 - t))
        span = w * 0.50 * (0.18 + 0.86 * (t ** 0.88)) * rng.uniform(0.76, 1.04)
        x_in = cx_tier + side * span * 0.18
        x_out = cx_tier + side * span * 0.94
        y_in = y_tip - h * 0.042
        y_out = y_tip + h * 0.022
        parts.append(_gouge_spindle(x_in, y_in, x_out, y_out, max(1.1, w * 0.036), side * 2.4))
    return ''.join(parts)


def _draw_sculpted_peak(c, x_left, apex_x, apex_y, x_right, base_y,
                        lit_col, sh_col, hatch_col, fissure_col,
                        sun_left=True, snow_col=None, snow_frac=0.0, seed=1):
    """Sculptural jagged alpine peak with natural arête ridge & directional woodcut hatching."""
    rng = random.Random(seed)
    h = base_y - apex_y
    lw = apex_x - x_left
    rw = x_right - apex_x

    # Asymmetric craggy left silhouette (sweeping concave scree apron + shoulder spurs)
    l_pts = [
        (x_left, base_y),
        (x_left + lw * 0.24, base_y - h * 0.26),
        (x_left + lw * 0.42, base_y - h * 0.44),
        (x_left + lw * 0.50, base_y - h * 0.41),
        (x_left + lw * 0.68, base_y - h * 0.68),
        (x_left + lw * 0.82, base_y - h * 0.78),
        (x_left + lw * 0.90, base_y - h * 0.91),
        (apex_x, apex_y),
    ]
    # Asymmetric craggy right silhouette
    r_pts = [
        (apex_x, apex_y),
        (apex_x + rw * 0.12, base_y - h * 0.88),
        (apex_x + rw * 0.25, base_y - h * 0.72),
        (apex_x + rw * 0.34, base_y - h * 0.75),
        (apex_x + rw * 0.54, base_y - h * 0.46),
        (apex_x + rw * 0.74, base_y - h * 0.28),
        (x_right, base_y),
    ]
    # Winding central granite arête ridge spine from summit down to base
    drift = (rw - lw) * 0.12 + rng.uniform(-16, 16)
    arete = [
        (apex_x, apex_y),
        (apex_x + drift * 0.25 + rng.uniform(-10, 10), apex_y + h * 0.20),
        (apex_x + drift * 0.55 + rng.uniform(-14, 14), apex_y + h * 0.44),
        (apex_x + drift * 0.78 + rng.uniform(-16, 16), apex_y + h * 0.72),
        (apex_x + drift, base_y),
    ]

    left_face = l_pts + arete[1:]
    right_face = r_pts + list(reversed(arete[:-1]))

    if sun_left:
        c.poly(left_face, lit_col)
        c.poly(right_face, sh_col)
    else:
        c.poly(left_face, sh_col)
        c.poly(right_face, lit_col)

    # Helper to sample a point along a polyline by normalized y fraction t in [0, 1]
    def sample_poly(pts, t):
        y_target = apex_y + h * t
        for j in range(len(pts) - 1):
            y0, y1 = pts[j][1], pts[j + 1][1]
            if (y0 <= y_target <= y1) or (y1 <= y_target <= y0):
                u = (y_target - y0) / (y1 - y0) if abs(y1 - y0) > 1e-4 else 0.0
                return pts[j][0] + (pts[j + 1][0] - pts[j][0]) * u, y_target
        return pts[-1]

    l_down = list(reversed(l_pts))
    # Directional carved woodcut contour hatching angled steeply along granite fall-line
    sh_strokes = []
    lit_strokes = []
    n_hatch = 15
    for k in range(1, n_hatch):
        t = k / float(n_hatch)
        ax, ay = sample_poly(arete, t)
        t_end = min(0.98, t + 0.22 + rng.uniform(-0.02, 0.03))
        frac = rng.uniform(0.68, 0.92)
        if sun_left:
            ex, ey = sample_poly(r_pts, t_end)
            lx, ly = sample_poly(l_down, min(0.98, t + 0.16))
            sh_strokes.append(_gouge_spindle(ax + 4, ay + 2, ax + (ex - ax) * frac, ay + (ey - ay) * frac, 1.45, 5.5))
            if k % 2 == 0:
                lit_strokes.append(_gouge_spindle(ax - 6, ay + 4, ax + (lx - ax) * 0.52, ay + (ly - ay) * 0.52, 1.05, -3.5))
        else:
            ex, ey = sample_poly(l_down, t_end)
            rx, ry = sample_poly(r_pts, min(0.98, t + 0.16))
            sh_strokes.append(_gouge_spindle(ax - 4, ay + 2, ax + (ex - ax) * frac, ay + (ey - ay) * frac, 1.45, -5.5))
            if k % 2 == 0:
                lit_strokes.append(_gouge_spindle(ax + 6, ay + 4, ax + (rx - ax) * 0.52, ay + (ry - ay) * 0.52, 1.05, 3.5))
    if sh_strokes and hatch_col:
        c.path(''.join(sh_strokes), hatch_col)
    if lit_strokes and fissure_col:
        c.path(''.join(lit_strokes), fissure_col)

    # Organic fingered high snowfield clinging to sunlit crest & gullies
    if snow_col and snow_frac > 0.05:
        sf = snow_frac
        sx_l, sy_l = sample_poly(l_down, sf)
        sx_r, sy_r = sample_poly(r_pts, sf * 0.88)
        sx_m, sy_m = sample_poly(arete, sf * 1.12)
        snow_poly = [
            (apex_x, apex_y),
            sample_poly(r_pts, sf * 0.45),
            (sx_r, sy_r),
            (apex_x + (sx_r - apex_x) * 0.55, sy_r - h * 0.05),
            (sx_m, sy_m),
            (apex_x + (sx_l - apex_x) * 0.48, sy_l - h * 0.06),
            (sx_l, sy_l),
            sample_poly(l_down, sf * 0.48),
        ]
        c.poly(snow_poly, snow_col)


def _draw_woodblock_cloud(c, x, y, w, h, fill, shadow=None, stroke=None):
    """Stylized shin-hanga flat-bottomed billowing cloud ribbon."""
    d = (
        f'M{_f(x)} {_f(y)}'
        f'Q{_f(x + w * 0.05)} {_f(y - h * 0.35)} {_f(x + w * 0.16)} {_f(y - h * 0.32)}'
        f'C{_f(x + w * 0.20)} {_f(y - h * 0.78)} {_f(x + w * 0.36)} {_f(y - h * 0.85)} {_f(x + w * 0.42)} {_f(y - h * 0.56)}'
        f'C{_f(x + w * 0.48)} {_f(y - h * 1.08)} {_f(x + w * 0.68)} {_f(y - h * 1.05)} {_f(x + w * 0.72)} {_f(y - h * 0.54)}'
        f'C{_f(x + w * 0.80)} {_f(y - h * 0.74)} {_f(x + w * 0.94)} {_f(y - h * 0.56)} {_f(x + w * 0.96)} {_f(y - h * 0.16)}'
        f'Q{_f(x + w * 1.01)} {_f(y)} {_f(x + w * 0.94)} {_f(y + h * 0.04)}'
        f'L{_f(x + w * 0.04)} {_f(y + h * 0.04)}'
        f'Q{_f(x - w * 0.02)} {_f(y + h * 0.03)} {_f(x)} {_f(y)}Z'
    )
    c.path(d, fill, stroke, 1.1 if stroke else 0)
    if shadow:
        sd = (
            f'M{_f(x + w * 0.08)} {_f(y + h * 0.03)}'
            f'L{_f(x + w * 0.92)} {_f(y + h * 0.03)}'
            f'Q{_f(x + w * 0.90)} {_f(y - h * 0.12)} {_f(x + w * 0.76)} {_f(y - h * 0.10)}'
            f'Q{_f(x + w * 0.52)} {_f(y - h * 0.18)} {_f(x + w * 0.26)} {_f(y - h * 0.09)}'
            f'Q{_f(x + w * 0.12)} {_f(y - h * 0.12)} {_f(x + w * 0.08)} {_f(y + h * 0.03)}Z'
        )
        c.path(sd, shadow)


def _draw_mist_band(c, x, y, w, h, color):
    """Elongated Japanese suyari-gasumi mist ribbon with rounded tongue ends."""
    d = (
        f'M{_f(x)} {_f(y)}'
        f'C{_f(x + w * 0.18)} {_f(y - h * 0.55)} {_f(x + w * 0.42)} {_f(y - h * 0.45)} {_f(x + w * 0.58)} {_f(y - h * 0.25)}'
        f'C{_f(x + w * 0.76)} {_f(y - h * 0.06)} {_f(x + w * 0.92)} {_f(y - h * 0.28)} {_f(x + w)} {_f(y)}'
        f'C{_f(x + w * 0.92)} {_f(y + h * 0.34)} {_f(x + w * 0.72)} {_f(y + h * 0.24)} {_f(x + w * 0.54)} {_f(y + h * 0.42)}'
        f'C{_f(x + w * 0.32)} {_f(y + h * 0.60)} {_f(x + w * 0.12)} {_f(y + h * 0.36)} {_f(x)} {_f(y)}Z'
    )
    c.path(d, color)


def _draw_birds(c, birds, color):
    """Graceful sweeping crane/seabird silhouettes batched into one path."""
    parts = []
    for cx, cy, s, ang, flap in birds:
        rad = math.radians(ang)
        ct, st = math.cos(rad), math.sin(rad)

        def rot(px, py):
            return cx + px * ct - py * st, cy + px * st + py * ct

        p0 = rot(-s, -s * 0.14 * flap)
        c1 = rot(-s * 0.55, -s * 0.44 * flap)
        c2 = rot(-s * 0.20, -s * 0.12)
        mid = rot(0, s * 0.08)
        c3 = rot(s * 0.20, -s * 0.12)
        c4 = rot(s * 0.55, -s * 0.44 * flap)
        p1 = rot(s, -s * 0.14 * flap)
        c5 = rot(s * 0.52, -s * 0.22 * flap)
        c6 = rot(s * 0.16, s * 0.14)
        mid2 = rot(0, s * 0.22)
        c7 = rot(-s * 0.16, s * 0.14)
        c8 = rot(-s * 0.52, -s * 0.22 * flap)
        parts.append(
            f'M{_f(p0[0])} {_f(p0[1])}'
            f'C{_f(c1[0])} {_f(c1[1])} {_f(c2[0])} {_f(c2[1])} {_f(mid[0])} {_f(mid[1])}'
            f'C{_f(c3[0])} {_f(c3[1])} {_f(c4[0])} {_f(c4[1])} {_f(p1[0])} {_f(p1[1])}'
            f'C{_f(c5[0])} {_f(c5[1])} {_f(c6[0])} {_f(c6[1])} {_f(mid2[0])} {_f(mid2[1])}'
            f'C{_f(c7[0])} {_f(c7[1])} {_f(c8[0])} {_f(c8[1])} {_f(p0[0])} {_f(p0[1])}Z'
        )
    if parts:
        c.path(''.join(parts), color)


def _draw_water_shimmer(c, cx, y0, y1, top_w, bot_w, col, rng, count=20):
    """Carved tapered horizontal reflection ripples shimmering below sun/moon."""
    parts = []
    for i in range(count):
        t = (i + 0.4) / count
        y = y0 + (y1 - y0) * (t ** 1.18)
        span = (top_w + (bot_w - top_w) * (t ** 1.1)) * rng.uniform(0.55, 1.18)
        x_off = rng.uniform(-span * 0.24, span * 0.24)
        hw = (0.9 + 2.4 * t) * rng.uniform(0.75, 1.2)
        parts.append(_gouge_spindle(cx + x_off - span * 0.5, y, cx + x_off + span * 0.5, y, hw))
        if t > 0.35 and i % 2 == 0:
            side = 1 if (i % 4 == 0) else -1
            s2 = span * rng.uniform(0.24, 0.45)
            x2 = cx + side * (span * 0.62 + rng.uniform(6, 26) * t)
            parts.append(_gouge_spindle(x2 - s2 * 0.5, y + 1.5, x2 + s2 * 0.5, y + 1.5, hw * 0.72))
    if parts:
        c.path(''.join(parts), col)


def _draw_torii(c, cx, base_y, scale, color, accent_ink, snow_col=None, reflect_col=None):
    """Authentic Japanese myojin torii silhouette with upturned kasagi lintel."""
    s = scale
    for side in (-1, 1):
        px_bot = cx + side * 0.34 * s
        px_top = cx + side * 0.30 * s
        pw = 0.055 * s
        c.poly([
            (px_bot - pw, base_y),
            (px_bot + pw, base_y),
            (px_top + pw * 0.86, base_y - 0.84 * s),
            (px_top - pw * 0.86, base_y - 0.84 * s),
        ], color)
        c.rect(px_bot - pw * 1.28, base_y - 0.14 * s, pw * 2.56, 0.14 * s, accent_ink, r=1.5)
    c.rect(cx - 0.50 * s, base_y - 0.68 * s, 1.00 * s, 0.068 * s, color)
    c.rect(cx - 0.048 * s, base_y - 0.84 * s, 0.096 * s, 0.17 * s, accent_ink)
    yt = base_y - 0.86 * s
    kasagi = (
        f'M{_f(cx - 0.66 * s)} {_f(yt - 0.07 * s)}'
        f'Q{_f(cx)} {_f(yt + 0.02 * s)} {_f(cx + 0.66 * s)} {_f(yt - 0.07 * s)}'
        f'L{_f(cx + 0.60 * s)} {_f(yt + 0.055 * s)}'
        f'Q{_f(cx)} {_f(yt + 0.10 * s)} {_f(cx - 0.60 * s)} {_f(yt + 0.055 * s)}Z'
    )
    c.path(kasagi, color)
    cap = (
        f'M{_f(cx - 0.68 * s)} {_f(yt - 0.08 * s)}'
        f'Q{_f(cx)} {_f(yt + 0.01 * s)} {_f(cx + 0.68 * s)} {_f(yt - 0.08 * s)}'
        f'L{_f(cx + 0.65 * s)} {_f(yt - 0.03 * s)}'
        f'Q{_f(cx)} {_f(yt + 0.045 * s)} {_f(cx - 0.65 * s)} {_f(yt - 0.03 * s)}Z'
    )
    c.path(cap, snow_col if snow_col else accent_ink)
    if reflect_col:
        parts = []
        for k in range(6):
            t = (k + 1) / 6.0
            ry = base_y + 7 + k * 7.5
            w_pill = 0.075 * s * (1 + t * 0.4)
            wobble = math.sin(k * 1.9) * 4.5 * t
            for side in (-1, 1):
                rx = cx + side * 0.34 * s + wobble
                parts.append(_gouge_spindle(rx - w_pill, ry, rx + w_pill, ry, 1.7))
        parts.append(_gouge_spindle(cx - 0.42 * s, base_y + 42, cx + 0.42 * s, base_y + 42, 1.9))
        c.path(''.join(parts), reflect_col)


def _draw_japanese_pine(c, base_x, base_y, scale, trunk_col, foliage_col, hi_col,
                        flip=1, snow_col=None):
    """Gnarled Japanese black pine (kuromatsu) with scalloped needle pads."""
    s = scale * flip
    h = scale
    trunk = (
        f'M{_f(base_x - 0.08 * scale)} {_f(base_y)}'
        f'C{_f(base_x - 0.04 * s)} {_f(base_y - 0.30 * h)} '
        f'{_f(base_x + 0.24 * s)} {_f(base_y - 0.52 * h)} '
        f'{_f(base_x + 0.14 * s)} {_f(base_y - 0.88 * h)}'
        f'L{_f(base_x + 0.21 * s)} {_f(base_y - 0.88 * h)}'
        f'C{_f(base_x + 0.34 * s)} {_f(base_y - 0.50 * h)} '
        f'{_f(base_x + 0.08 * s)} {_f(base_y - 0.26 * h)} '
        f'{_f(base_x + 0.09 * scale)} {_f(base_y)}Z'
    )
    c.path(trunk, trunk_col)
    boughs = [
        (base_x + 0.15 * s, base_y - 0.42 * h, base_x + 0.68 * s, base_y - 0.50 * h, 0.045 * h),
        (base_x + 0.16 * s, base_y - 0.62 * h, base_x - 0.34 * s, base_y - 0.72 * h, 0.040 * h),
        (base_x + 0.17 * s, base_y - 0.78 * h, base_x + 0.58 * s, base_y - 0.86 * h, 0.036 * h),
        (base_x + 0.16 * s, base_y - 0.84 * h, base_x + 0.10 * s, base_y - 1.04 * h, 0.032 * h),
    ]
    for x1, y1, x2, y2, w in boughs:
        mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5 + 0.06 * h
        bd = (
            f'M{_f(x1)} {_f(y1 - w * 0.5)}'
            f'Q{_f(mx)} {_f(my - w * 0.35)} {_f(x2)} {_f(y2 - w * 0.15)}'
            f'L{_f(x2)} {_f(y2 + w * 0.18)}'
            f'Q{_f(mx)} {_f(my + w * 0.45)} {_f(x1)} {_f(y1 + w * 0.55)}Z'
        )
        c.path(bd, trunk_col)

    pads = [
        (base_x + 0.68 * s, base_y - 0.52 * h, 0.44 * h, 0.16 * h),
        (base_x + 0.44 * s, base_y - 0.47 * h, 0.31 * h, 0.13 * h),
        (base_x - 0.34 * s, base_y - 0.74 * h, 0.39 * h, 0.15 * h),
        (base_x + 0.56 * s, base_y - 0.88 * h, 0.41 * h, 0.15 * h),
        (base_x + 0.10 * s, base_y - 1.05 * h, 0.47 * h, 0.17 * h),
        (base_x - 0.12 * s, base_y - 0.94 * h, 0.33 * h, 0.13 * h),
    ]
    pad_paths, hi_paths, snow_paths = [], [], []
    for px, py, pw, ph in pads:
        d = (
            f'M{_f(px - pw * 0.52)} {_f(py + ph * 0.18)}'
            f'C{_f(px - pw * 0.55)} {_f(py - ph * 0.52)} {_f(px - pw * 0.24)} {_f(py - ph * 0.72)} {_f(px - pw * 0.14)} {_f(py - ph * 0.46)}'
            f'C{_f(px - pw * 0.08)} {_f(py - ph * 0.95)} {_f(px + pw * 0.18)} {_f(py - ph * 0.95)} {_f(px + pw * 0.22)} {_f(py - ph * 0.46)}'
            f'C{_f(px + pw * 0.34)} {_f(py - ph * 0.68)} {_f(px + pw * 0.56)} {_f(py - ph * 0.42)} {_f(px + pw * 0.52)} {_f(py + ph * 0.18)}'
            f'Q{_f(px)} {_f(py + ph * 0.34)} {_f(px - pw * 0.52)} {_f(py + ph * 0.18)}Z'
        )
        pad_paths.append(d)
        # Fine radiating pine-needle woodcut tufts
        for k in range(9):
            u = -0.40 + 0.80 * (k / 8.0)
            nx = px + pw * u
            ny = py - ph * (0.18 + 0.38 * (1 - abs(u * 2.0)))
            hi_paths.append(_gouge_spindle(nx - 1.5, ny + 5, nx + u * 9, ny - 8, 1.3))
        if snow_col:
            sd = (
                f'M{_f(px - pw * 0.36)} {_f(py - ph * 0.26)}'
                f'C{_f(px - pw * 0.16)} {_f(py - ph * 0.84)} {_f(px + pw * 0.16)} {_f(py - ph * 0.84)} {_f(px + pw * 0.36)} {_f(py - ph * 0.26)}'
                f'Q{_f(px)} {_f(py - ph * 0.40)} {_f(px - pw * 0.36)} {_f(py - ph * 0.26)}Z'
            )
            snow_paths.append(sd)
    c.path(''.join(pad_paths), foliage_col)
    if hi_paths:
        c.path(''.join(hi_paths), hi_col)
    if snow_paths and snow_col:
        c.path(''.join(snow_paths), snow_col)


def _draw_sakura_cluster(c, cx, cy, r, petal_col, center_col):
    """Stylized 5-petal woodblock cherry blossom cluster (not a plain circle)."""
    parts = []
    for k in range(5):
        a = math.radians(k * 72 - 18)
        px = cx + math.cos(a) * r * 0.58
        py = cy + math.sin(a) * r * 0.58
        pr = r * 0.48
        parts.append(
            f'M{_f(px - pr)} {_f(py)}a{_f(pr)} {_f(pr)} 0 1 0 {_f(pr * 2)} 0'
            f'a{_f(pr)} {_f(pr)} 0 1 0 {_f(-pr * 2)} 0Z'
        )
    c.path(''.join(parts), petal_col)
    c.circle(cx, cy, r * 0.20, center_col)


def _draw_hokusai_wave_band(c, x0, x1, surf_y, wave_h, body_col, foam_col, rib_col, flip=1):
    """Curved ukiyo-e / linocut breaking wave with volute curl & frothy whitecap lace."""
    w = x1 - x0
    f = flip
    # Place breaking volute smoothly inside the frame
    cx = x0 + w * (0.60 if f > 0 else 0.40)

    def px(u):
        return x0 + w * u if f > 0 else x1 - w * u

    # Sweeping ocean swell curling over into a graceful hollow barrel hook
    body = (
        f'M{_f(px(-0.02))} {_f(surf_y + 18)}'
        f'C{_f(px(0.14))} {_f(surf_y + 24)} {_f(px(0.28))} {_f(surf_y - wave_h * 0.08)} {_f(px(0.38))} {_f(surf_y - wave_h * 0.44)}'
        f'C{_f(px(0.47))} {_f(surf_y - wave_h * 0.96)} {_f(px(0.61))} {_f(surf_y - wave_h * 1.12)} {_f(px(0.69))} {_f(surf_y - wave_h * 0.78)}'
        f'C{_f(px(0.73))} {_f(surf_y - wave_h * 0.60)} {_f(px(0.66))} {_f(surf_y - wave_h * 0.46)} {_f(px(0.61))} {_f(surf_y - wave_h * 0.56)}'
        f'C{_f(px(0.56))} {_f(surf_y - wave_h * 0.66)} {_f(px(0.54))} {_f(surf_y - wave_h * 0.30)} {_f(px(0.63))} {_f(surf_y - wave_h * 0.08)}'
        f'C{_f(px(0.74))} {_f(surf_y + 14)} {_f(px(0.88))} {_f(surf_y - wave_h * 0.28)} {_f(px(1.02))} {_f(surf_y - wave_h * 0.08)}'
        f'L{_f(px(1.02))} {_f(surf_y + 72)}L{_f(px(-0.02))} {_f(surf_y + 72)}Z'
    )
    c.path(body, body_col)

    # Sweeping curved woodblock flow ribs climbing the concave wave belly into the curl
    ribs = []
    for k in range(6):
        dy = k * 9.5
        ribs.append(
            f'M{_f(px(0.02))} {_f(surf_y + 22 + k * 6)}'
            f'C{_f(px(0.26))} {_f(surf_y + 16 + k * 3)} '
            f'{_f(px(0.44))} {_f(surf_y - wave_h * 0.78 + dy)} '
            f'{_f(px(0.62 - k * 0.015))} {_f(surf_y - wave_h * 0.86 + dy * 1.1)}'
        )
    c.path(''.join(ribs), None, rib_col, 1.55)

    # Calligraphic woodcut foam crest ribbon, curling talons & fine sea-spray mist
    foam = []
    lip_pts = [
        (px(0.41), surf_y - wave_h * 0.56),
        (px(0.49), surf_y - wave_h * 0.86),
        (px(0.58), surf_y - wave_h * 1.01),
        (px(0.67), surf_y - wave_h * 0.90),
        (px(0.71), surf_y - wave_h * 0.72),
    ]
    for j in range(len(lip_pts) - 1):
        p1, p2 = lip_pts[j], lip_pts[j + 1]
        foam.append(_gouge_spindle(p1[0], p1[1], p2[0], p2[1], 3.4 - j * 0.35, -f * 2.8))
    talon_anchors = [(0.56, -0.99, 13), (0.61, -1.01, 16), (0.66, -0.94, 18), (0.70, -0.82, 16), (0.68, -0.68, 12)]
    for u, vh, tl in talon_anchors:
        fx, fy = px(u), surf_y + wave_h * vh
        foam.append(_gouge_spindle(fx - f * 2, fy, fx + f * tl * 0.86, fy + tl * 0.58, 2.0, f * 3.8))
    for j in range(13):
        u = 0.48 + j * 0.026
        sx = px(u) + f * (j % 3) * 6
        sy = surf_y - wave_h * (1.06 - abs(j - 5) * 0.055) - (j % 2) * 8
        sr = 1.3 + (j % 3) * 0.75
        foam.append(
            f'M{_f(sx - sr)} {_f(sy)}a{_f(sr)} {_f(sr)} 0 1 0 {_f(sr * 2)} 0'
            f'a{_f(sr)} {_f(sr)} 0 1 0 {_f(-sr * 2)} 0Z'
        )
    c.path(''.join(foam), foam_col)


# ---------------------------------------------------------------------------
# DESIGN 0: SHIN-HANGA VISTA (Monthly, Portrait 1000 x 1414)
# Stylized Japanese woodblock travel poster + crisp monthly grid
# ---------------------------------------------------------------------------

def _draw_shin_hanga_vista(c, month):
    W, H = c.w, c.h
    paper, ink, verm, pine, ochre = c.colors
    rng = random.Random(2700 + month * 37)

    px, py, pw, ph = 54, 48, 892, 872
    p_bot = py + ph
    horizon_y = py + ph * 0.68

    season = (month % 12) // 3
    if season == 0:  # Dec, Jan, Feb — crisp snow twilight
        sky_stops = [
            (0.0, ink),
            (0.36, c.mix(ink, pine, 0.28)),
            (0.70, c.mix(ink, paper, 0.54)),
            (1.0, c.mix(ochre, paper, 0.46)),
        ]
        peak_col = c.mix(ink, pine, 0.20)
        snow_depth = 0.50 if month in (1, 2) else 0.42
        ridge_far = c.mix(ink, paper, 0.48)
        ridge_mid = c.mix(ink, pine, 0.48)
        water_top = c.mix(ink, paper, 0.44)
        water_bot = c.mix(ink, pine, 0.24)
        sun_col = verm
    elif season == 1:  # Mar, Apr, May — sakura blossom dawn
        sky_stops = [
            (0.0, c.mix(ink, pine, 0.42)),
            (0.34, c.mix(pine, paper, 0.55)),
            (0.70, c.mix(verm, paper, 0.72)),
            (1.0, c.mix(ochre, paper, 0.42)),
        ]
        peak_col = c.mix(ink, pine, 0.34)
        snow_depth = 0.36 if month == 3 else (0.26 if month == 4 else 0.18)
        ridge_far = c.mix(pine, paper, 0.35)
        ridge_mid = pine
        water_top = c.mix(pine, paper, 0.36)
        water_bot = c.mix(ink, pine, 0.52)
        sun_col = c.mix(verm, ochre, 0.32)
    elif season == 2:  # Jun, Jul, Aug — luminous indigo summer
        sky_stops = [
            (0.0, ink),
            (0.38, c.mix(ink, pine, 0.48)),
            (0.74, c.mix(pine, paper, 0.44)),
            (1.0, c.mix(ochre, paper, 0.34)),
        ]
        peak_col = c.mix(ink, pine, 0.26)
        snow_depth = 0.14 if month == 6 else 0.11
        ridge_far = c.mix(pine, ink, 0.30)
        ridge_mid = c.mix(pine, ink, 0.54)
        water_top = c.mix(ink, pine, 0.38)
        water_bot = ink
        sun_col = ochre
    else:  # Sep, Oct, Nov — crimson maple autumn dusk
        sky_stops = [
            (0.0, ink),
            (0.34, c.mix(ink, verm, 0.32)),
            (0.68, c.mix(verm, ochre, 0.56)),
            (1.0, c.mix(ochre, paper, 0.22)),
        ]
        peak_col = c.mix(ink, verm, 0.16)
        snow_depth = 0.14 if month == 9 else (0.24 if month == 10 else 0.34)
        ridge_far = c.mix(ink, verm, 0.34)
        ridge_mid = c.mix(verm, ink, 0.48)
        water_top = c.mix(verm, ochre, 0.45)
        water_bot = c.mix(ink, verm, 0.22)
        sun_col = verm

    # 1. Silky bokashi woodblock sky
    _bokashi_gradient(c, px, py, pw, horizon_y - py + 8, sky_stops, bands=36)

    # Subtle horizontal woodblock grain texture lines across sky
    grain_parts = []
    for k in range(18):
        gy = py + 18 + k * 26 + rng.uniform(-5, 5)
        gx1 = px + rng.uniform(18, 250)
        gx2 = gx1 + rng.uniform(180, 520)
        grain_parts.append(_gouge_spindle(gx1, gy, min(px + pw - 18, gx2), gy, 0.8))
    c.path(''.join(grain_parts), c.mix(paper, sky_stops[1][1], 0.87))

    # 2. Radiant Shin-Hanga Sun / Harvest Moon with soft multi-step bokashi glow
    arc_t = (month - 1) / 11.0
    sun_x = px + pw * (0.20 + 0.60 * ((month * 5) % 12) / 11.0)
    apex_x = px + pw * 0.52
    if abs(sun_x - apex_x) < 130:
        sun_x = apex_x + (170 if month % 2 == 0 else -175)
    sun_y = py + ph * (0.25 - 0.08 * math.sin(arc_t * math.pi) + (0.03 if season == 0 else 0.0))
    sun_r = 52 if month in (1, 9, 10) else 44
    disc_col = c.mix(paper, ochre, 0.22) if month in (9, 12) else sun_col
    # Approximate sky tone behind the sun for a seamless soft aura
    bg_at_sun = c.mix(sky_stops[0][1], sky_stops[1][1], 0.85)
    _soft_sun_glow(c, sun_x, sun_y, sun_r, disc_col, bg_at_sun, rings=4)
    c.circle(sun_x, sun_y, sun_r, disc_col)

    # 3. High woodblock clouds drifting behind & partially veiling sun
    cloud_col = c.mix(paper, ochre, 0.16 if season != 0 else 0.05)
    cloud_sh = c.mix(sky_stops[1][1], paper, 0.58)
    _draw_woodblock_cloud(c, px + 55 + (month * 23) % 130, py + 152 + (month % 3) * 18,
                          250, 56, cloud_col, cloud_sh)
    _draw_woodblock_cloud(c, px + 555 - (month * 19) % 120, py + 190 + (month % 4) * 14,
                          275, 60, cloud_col, cloud_sh)
    if season == 2:
        _draw_woodblock_cloud(c, px + 625, py + 292, 235, 92, paper, c.mix(pine, paper, 0.62))

    # 4. Graceful Iconic Volcanic Peak (wide sweeping concave Fuji catenary!)
    peak_top_y = py + ph * 0.25
    peak_base_y = horizon_y + 18
    peak_h = peak_base_y - peak_top_y
    crater_w = 58
    # Concave sweeping catenary flanks spreading gracefully across the horizon
    fuji_d = (
        f'M{_f(px - 36)} {_f(peak_base_y)}'
        f'C{_f(px + pw * 0.22)} {_f(peak_base_y - peak_h * 0.14)} '
        f'{_f(apex_x - crater_w * 2.5)} {_f(peak_top_y + peak_h * 0.34)} '
        f'{_f(apex_x - crater_w * 0.52)} {_f(peak_top_y + 5)}'
        f'L{_f(apex_x - crater_w * 0.14)} {_f(peak_top_y + 12)}'
        f'L{_f(apex_x + crater_w * 0.16)} {_f(peak_top_y + 3)}'
        f'L{_f(apex_x + crater_w * 0.54)} {_f(peak_top_y + 8)}'
        f'C{_f(apex_x + crater_w * 2.6)} {_f(peak_top_y + peak_h * 0.36)} '
        f'{_f(px + pw * 0.80)} {_f(peak_base_y - peak_h * 0.14)} '
        f'{_f(px + pw + 36)} {_f(peak_base_y)}Z'
    )
    c.path(fuji_d, peak_col)

    # Shaded flank & curved volcanic lava-gully ribs
    sun_on_left = sun_x < apex_x
    sh_side = 1 if sun_on_left else -1
    sh_flank = (
        f'M{_f(apex_x)} {_f(peak_top_y + 8)}'
        f'L{_f(apex_x + sh_side * crater_w * 0.53)} {_f(peak_top_y + 8)}'
        f'C{_f(apex_x + sh_side * crater_w * 2.6)} {_f(peak_top_y + peak_h * 0.36)} '
        f'{_f(apex_x + sh_side * pw * 0.32)} {_f(peak_base_y - peak_h * 0.14)} '
        f'{_f(apex_x + sh_side * pw * 0.62)} {_f(peak_base_y)}'
        f'L{_f(apex_x + sh_side * 12)} {_f(peak_base_y)}'
        f'C{_f(apex_x + sh_side * 42)} {_f(peak_top_y + peak_h * 0.50)} '
        f'{_f(apex_x + sh_side * 10)} {_f(peak_top_y + peak_h * 0.25)} '
        f'{_f(apex_x)} {_f(peak_top_y + 8)}Z'
    )
    c.path(sh_flank, c.mix(ink, peak_col, 0.36))

    # Sweeping carved flute ribs radiating smoothly down the cone
    flute_parts = []
    for k in range(13):
        u = -0.46 + 0.92 * (k / 12.0)
        x_t = apex_x + u * crater_w * 1.05
        y_t = peak_top_y + 14 + abs(u) * 18
        x_b = apex_x + u * pw * 0.78
        y_b = peak_base_y - 22 - (1 - abs(u)) * 26
        mx = (x_t + x_b) * 0.5 - u * 54
        my = (y_t + y_b) * 0.5 + 28
        flute_parts.append(f'M{_f(x_t)} {_f(y_t)}Q{_f(mx)} {_f(my)} {_f(x_b)} {_f(y_b)}')
    c.path(''.join(flute_parts), None, c.mix(paper, peak_col, 0.70), 1.15)

    # Organic curved snow-gully cloak hugging the concave volcanic slope
    snow_y_base = peak_top_y + peak_h * snow_depth
    snow_w_half = crater_w * 0.52 + (pw * 0.34) * (snow_depth ** 1.15)
    fingers = 9
    snow_bot = []
    for j in range(fingers + 1):
        t = j / fingers
        sx = (apex_x - snow_w_half) + 2 * snow_w_half * t
        arch = (abs(t - 0.5) * 2.0) ** 1.3
        # Smooth organic snow tongues extending into volcanic ravines
        gully = (16 + 26 * (1 if j % 2 == 1 else 0) + 12 * math.sin(j * 1.9 + month)) * (0.4 + snow_depth)
        if j in (0, fingers):
            gully = 0
        sy = snow_y_base + gully - arch * 24
        snow_bot.append((sx, sy))
    # Smooth curved underside of snow cloak
    snow_d = (
        f'M{_f(apex_x - crater_w * 0.52)} {_f(peak_top_y + 5)}'
        f'L{_f(apex_x - crater_w * 0.14)} {_f(peak_top_y + 12)}'
        f'L{_f(apex_x + crater_w * 0.16)} {_f(peak_top_y + 3)}'
        f'L{_f(apex_x + crater_w * 0.54)} {_f(peak_top_y + 8)}'
        f'C{_f(apex_x + crater_w * 1.3)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.34)} '
        f'{_f(apex_x + snow_w_half * 0.72)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.72)} '
        f'{_f(snow_bot[-1][0])} {_f(snow_bot[-1][1])}'
    )
    rev_sb = list(reversed(snow_bot))
    snow_d += _smooth_open_d(rev_sb, 0.24).replace('M', 'L', 1)
    snow_d += (
        f'C{_f(apex_x - snow_w_half * 0.72)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.72)} '
        f'{_f(apex_x - crater_w * 1.3)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.34)} '
        f'{_f(apex_x - crater_w * 0.52)} {_f(peak_top_y + 5)}Z'
    )
    c.path(snow_d, paper)
    # Soft blue-slate leeward shadow draped cleanly over the shaded half of the snowcap
    c.path(
        f'M{_f(apex_x + sh_side * 3)} {_f(peak_top_y + 8)}'
        f'L{_f(apex_x + sh_side * crater_w * 0.53)} {_f(peak_top_y + 8)}'
        f'C{_f(apex_x + sh_side * crater_w * 1.3)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.34)} '
        f'{_f(apex_x + sh_side * snow_w_half * 0.72)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.72)} '
        f'{_f(apex_x + sh_side * snow_w_half)} {_f(snow_y_base - 22)}'
        f'Q{_f(apex_x + sh_side * snow_w_half * 0.45)} {_f(snow_y_base + 18)} '
        f'{_f(apex_x + sh_side * 10)} {_f(snow_y_base - 6)}'
        f'Q{_f(apex_x + sh_side * 16)} {_f(peak_top_y + (snow_y_base - peak_top_y) * 0.48)} '
        f'{_f(apex_x + sh_side * 3)} {_f(peak_top_y + 8)}Z',
        c.mix(paper, ink, 0.16),
    )

    # 5. Drifting suyari-gasumi mist bands veiling mountain base
    mist_col = c.mix(paper, sky_stops[-1][1], 0.38)
    _draw_mist_band(c, px - 30, horizon_y - 102, 430, 36, mist_col)
    _draw_mist_band(c, px + 460, horizon_y - 80, 480, 40, mist_col)

    # 6. Layered wooded cedar foothills
    far_pts = []
    for k in range(26):
        t = k / 25.0
        x = px - 10 + (pw + 20) * t
        valley = math.exp(-((t - 0.50) / 0.24) ** 2)
        h_val = (114 * (1 - 0.72 * valley)
                 + 22 * math.sin(t * 9.0 + 0.6)
                 + 11 * math.cos(t * 19.0 + month * 0.3))
        far_pts.append((x, horizon_y - h_val + 26))
    c.path(_smooth_area_d(far_pts, horizon_y + 8), ridge_far)

    mid_pts = []
    for k in range(28):
        t = k / 27.0
        x = px - 10 + (pw + 20) * t
        valley = math.exp(-((t - 0.54) / 0.27) ** 2)
        h_val = (82 * (1 - 0.85 * valley)
                 + 16 * math.sin(t * 11.5 + 1.8)
                 + 8 * math.cos(t * 25.0))
        mid_pts.append((x, horizon_y - h_val + 16))
    c.path(_smooth_area_d(mid_pts, horizon_y + 10), ridge_mid)

    crest_trees = []
    for k in range(24):
        tx = px + 14 + k * 36 + rng.uniform(-8, 8)
        u = (tx - px) / pw
        if 0.34 < u < 0.72:
            continue
        idx = min(len(mid_pts) - 1, max(0, int(u * (len(mid_pts) - 1))))
        ty = mid_pts[idx][1] + 8
        crest_trees.append(_conifer_path(tx, ty + 14, rng.uniform(22, 40), rng.uniform(13, 21), rng))
    if crest_trees:
        c.path(''.join(crest_trees), c.mix(ridge_mid, ink, 0.35))

    # 7. Serene Mirror Lake (silky bokashi water + inverted peak + carved ripples)
    lake_h = p_bot - horizon_y
    _bokashi_gradient(c, px, horizon_y, pw, lake_h, [
        (0.0, c.mix(sky_stops[-1][1], water_top, 0.55)),
        (0.28, water_top),
        (0.75, water_bot),
        (1.0, c.mix(water_bot, ink, 0.45)),
    ], bands=26)

    refl_h = lake_h * 0.52
    refl_d = (
        f'M{_f(apex_x - 220)} {_f(horizon_y + 4)}'
        f'Q{_f(apex_x - 75)} {_f(horizon_y + refl_h * 0.48)} {_f(apex_x - 16)} {_f(horizon_y + refl_h)}'
        f'L{_f(apex_x + 18)} {_f(horizon_y + refl_h)}'
        f'Q{_f(apex_x + 82)} {_f(horizon_y + refl_h * 0.48)} {_f(apex_x + 228)} {_f(horizon_y + 4)}Z'
    )
    c.path(refl_d, c.mix(water_top, ink, 0.28))

    w_lines = []
    for k in range(28):
        t = (k + 0.5) / 28.0
        wy = horizon_y + 8 + lake_h * (t ** 1.24)
        wx1 = px + rng.uniform(10, 140)
        wx2 = wx1 + rng.uniform(140, 440)
        w_lines.append(_gouge_spindle(wx1, wy, min(px + pw - 14, wx2), wy, 0.8 + 1.1 * t))
    c.path(''.join(w_lines), c.mix(water_top, paper, 0.25))
    shimmer_col = c.mix(sun_col, paper, 0.35) if season != 2 else c.mix(ochre, paper, 0.30)
    _draw_water_shimmer(c, sun_x, horizon_y + 10, p_bot - 22, 34, 155, shimmer_col, rng, count=22)

    if month in (4, 5, 6, 7, 8, 9):
        bx = px + pw * (0.64 if month % 2 == 0 else 0.34)
        by = horizon_y + lake_h * 0.22
        c.poly([(bx - 16, by), (bx + 18, by), (bx + 11, by + 6), (bx - 12, by + 6)], ink)
        c.poly([(bx - 1, by - 1), (bx - 1, by - 30), (bx + 15, by - 4)], paper, ink, 0.8)
        c.poly([(bx - 3, by - 1), (bx - 3, by - 22), (bx - 13, by - 3)], c.mix(paper, ochre, 0.28))
        c.path(_gouge_spindle(bx - 24, by + 9, bx + 26, by + 9, 1.3), c.mix(paper, water_top, 0.55))

    # 8. Waterside Vermilion Torii Gate
    torii_on_right = (month % 2 == 1)
    tx = px + pw * (0.71 if torii_on_right else 0.29)
    ty = horizon_y + lake_h * 0.62
    _draw_torii(
        c, tx, ty, 128, verm, ink,
        snow_col=(paper if season == 0 else None),
        reflect_col=c.mix(verm, water_bot, 0.45),
    )

    # 9. Foreground Rocky Shore & Sweeping Gnarled Japanese Black Pine
    pine_on_left = torii_on_right
    if pine_on_left:
        shore_pts = [
            (px - 10, p_bot - 115), (px + 95, p_bot - 118),
            (px + 205, p_bot - 82), (px + 335, p_bot - 34), (px + 420, p_bot + 10),
        ]
        pine_x, pine_flip = px + 88, 1
    else:
        shore_pts = [
            (px + pw - 420, p_bot + 10), (px + pw - 335, p_bot - 34),
            (px + pw - 205, p_bot - 82), (px + pw - 95, p_bot - 118), (px + pw + 10, p_bot - 115),
        ]
        pine_x, pine_flip = px + pw - 88, -1
    c.path(_smooth_area_d(shore_pts, p_bot + 14), ink)
    rock_hi = []
    for k in range(6):
        rx = (px + 24 + k * 46) if pine_on_left else (px + pw - 24 - k * 46)
        ry = p_bot - 94 + k * 14
        rock_hi.append(_gouge_spindle(rx - 22, ry, rx + 26, ry + 7, 2.2))
    c.path(''.join(rock_hi), c.mix(ochre, ink, 0.58))

    foliage_col = c.mix(pine, ink, 0.36) if season != 3 else c.mix(verm, ink, 0.24)
    foliage_hi = c.mix(pine, paper, 0.35) if season != 3 else ochre
    _draw_japanese_pine(
        c, pine_x, p_bot - 72, 295, ink, foliage_col, foliage_hi,
        flip=pine_flip, snow_col=(paper if season == 0 else None),
    )

    # 10. Seasonal Atmospheric Motifs
    if season == 0:
        flakes = []
        for _ in range(42):
            fx = rng.uniform(px + 18, px + pw - 18)
            fy = rng.uniform(py + 18, p_bot - 30)
            fr = rng.uniform(1.4, 3.2)
            flakes.append(
                f'M{_f(fx - fr)} {_f(fy)}a{_f(fr)} {_f(fr)} 0 1 0 {_f(fr * 2)} 0'
                f'a{_f(fr)} {_f(fr)} 0 1 0 {_f(-fr * 2)} 0Z'
            )
        c.path(''.join(flakes), c.mix(paper, ochre, 0.08))
    elif season == 1:
        petals = []
        for k in range(38):
            u = k / 37.0
            bx = px + 40 + u * (pw - 80) + rng.uniform(-35, 35)
            by = py + 230 + 275 * math.sin(u * 2.5 + month) + rng.uniform(-85, 85)
            pr = rng.uniform(4.5, 8.2)
            ang = rng.uniform(-0.8, 0.8)
            petals.append(_gouge_spindle(bx - pr * math.cos(ang), by - pr * math.sin(ang),
                                         bx + pr * math.cos(ang), by + pr * math.sin(ang), pr * 0.45))
        c.path(''.join(petals), c.mix(verm, paper, 0.62))
    elif season == 2:
        cranes = [
            (px + 250 + (month - 6) * 45, py + 148, 22, -8, 1.0),
            (px + 298 + (month - 6) * 45, py + 174, 17, -6, 0.75),
            (px + 206 + (month - 6) * 45, py + 188, 15, -10, 1.15),
            (px + 340 + (month - 6) * 45, py + 156, 13, -5, 0.85),
        ]
        _draw_birds(c, cranes, ink)
    else:
        leaves_r, leaves_g = [], []
        for k in range(34):
            u = k / 33.0
            lx = px + 30 + u * (pw - 60) + rng.uniform(-30, 30)
            ly = py + 260 + 240 * math.cos(u * 2.2 + month) + rng.uniform(-95, 95)
            lr = rng.uniform(5.0, 9.2)
            ang = rng.uniform(-1.0, 1.0)
            sp = _gouge_spindle(lx - lr * math.cos(ang), ly - lr * math.sin(ang),
                                lx + lr * math.cos(ang), ly + lr * math.sin(ang), lr * 0.42)
            (leaves_r if k % 2 == 0 else leaves_g).append(sp)
        c.path(''.join(leaves_r), verm)
        c.path(''.join(leaves_g), ochre)

    # 11. Razor-clean printmaker mat & crisp keyblock double frame
    _mask_rect_plate(c, px, py, pw, ph, paper)
    c.rect(px, py, pw, ph, None, ink, 2.8)
    c.rect(px + 5, py + 5, pw - 10, ph - 10, None, c.mix(ink, paper, 0.55), 0.9)

    # 12. Calendar Typography & Structured Monthly Grid (y = 948..1366)
    hdr_y = 994
    c.text(px, hdr_y, MONTHS_UPPER[month - 1], 56, ink, font='narrow', align='left', tracking=3.5)
    c.text(px + pw, hdr_y, str(YEAR), 44, verm, font='serif', align='right', tracking=2.0)
    c.line(px, 1012, px + pw, 1012, ink, 2.2)
    c.line(px, 1017, px + pw, 1017, verm, 0.9)

    col_w = pw / 7.0
    dow_y = 1044
    for col, label in enumerate(c.headings(DOW_SHORT)):
        cx_col = px + (col + 0.5) * col_w
        col_c = verm if c.weekday(col) >= 5 else c.mix(ink, paper, 0.30)
        c.text(cx_col, dow_y, label, 13, col_c, font='bold', align='center', tracking=1.6)
    c.line(px, 1056, px + pw, 1056, c.mix(ink, paper, 0.72), 1.0)

    # Fixed 6-row pitch (consistent typography across all 12 months; draw rules for active rows)
    grid_top = 1062
    grid_h = 304
    row_h = grid_h / 6.0
    weeks = c.weeks(month)

    for r in range(1, len(weeks) + 1):
        ry = grid_top + r * row_h
        c.line(px, ry, px + pw, ry, c.mix(ink, paper, 0.80), 0.9)

    for r, wk in enumerate(weeks):
        for col, day_num in enumerate(wk):
            if not day_num:
                continue
            cell_x = px + col * col_w
            cell_y = grid_top + r * row_h
            cx = cell_x + col_w * 0.5
            cy = cell_y + row_h * 0.5
            c.day(date(YEAR, month, day_num), cx, cy)
            if c.weekday(col) == 6:
                c.rect(cell_x + 4, cell_y + 4, col_w - 8, row_h - 8, c.mix(verm, paper, 0.92), r=2)
            num_col = verm if c.weekday(col) >= 5 else ink
            c.text(cx, cy + 8.5, str(day_num), 24, num_col, font='bold', align='center')


# ---------------------------------------------------------------------------
# DESIGN 1: WOODCUT TIMBERLINE (Monthly, Portrait 1000 x 1414, MONOCHROME)
# Tactile sumi-black & cream relief woodcut/linocut of mountain forests
# ---------------------------------------------------------------------------

def _draw_woodcut_timberline(c, month):
    W, H = c.w, c.h
    paper, ink, dark_g, mid_g, light_g = c.colors
    rng = random.Random(3100 + month * 53)

    fx, fy, fw, fh = 38, 38, W - 76, H - 76
    px, py, pw, ph = fx + 12, fy + 12, fw - 24, 868
    p_bot = py + ph

    # 1. Deep sumi-ink woodblock sky
    c.rect(px, py, pw, ph, ink)

    orb_x = px + pw * (0.26 + 0.48 * ((month - 1) / 11.0))
    orb_y = py + ph * (0.24 - 0.08 * math.sin((month - 3) / 12.0 * math.pi * 2.0))
    orb_r = 56 if month in (1, 8, 11, 12) else 48
    phases = (0.50, 0.34, 0.22, 0.38, 0.50, 0.66, 0.50, 0.78, 0.50, 0.26, 0.62, 0.18)
    phase = phases[month - 1]

    # 2. Radiating hand-carved linocut sky gouge rings
    ring_radii = [orb_r + 18 + k * 21 for k in range(30)]
    _arc_gouge_strokes(
        orb_x, orb_y, ring_radii, paper, c, rng,
        start_deg=-195, end_deg=45, seg_len=54, gap_len=18, half_w=2.1, jitter=1.4,
    )
    ring_mid = [orb_r + 28 + k * 32 for k in range(16)]
    _arc_gouge_strokes(
        orb_x, orb_y, ring_mid, mid_g, c, rng,
        start_deg=-195, end_deg=45, seg_len=38, gap_len=26, half_w=1.3, jitter=1.6,
    )

    if month in (1, 2, 10, 11, 12):
        stars = []
        for _ in range(24):
            sx = rng.uniform(px + 22, px + pw - 22)
            sy = rng.uniform(py + 22, py + ph * 0.38)
            if math.hypot(sx - orb_x, sy - orb_y) < orb_r + 36:
                continue
            sr = rng.uniform(3.2, 6.2)
            stars.append(_gouge_spindle(sx - sr, sy, sx + sr, sy, 1.1))
            stars.append(_gouge_spindle(sx, sy - sr, sx, sy + sr, 1.1))
        c.path(''.join(stars), paper)

    # 3. Carved Moon / Sun Disc with bold crisp ink ring
    c.circle(orb_x, orb_y, orb_r + 7, ink)
    _draw_moon_phase(c, orb_x, orb_y, orb_r, paper, dark_g, phase, tilt_deg=-22)
    c.circle(orb_x, orb_y, orb_r, None, paper, 1.4)

    # 4. Sculptural Craggy Jagged Alpine Massif (NO flat-topped blocks!)
    p_shift = (month % 3 - 1) * 28
    crag_base = py + ph * 0.68
    sun_left = orb_x <= px + pw * 0.52

    # Distant background alpine serrated range in charcoal-ash relief
    _draw_sculpted_peak(
        c, px - 40, px + 160 + p_shift * 0.3, py + 312, px + 385, crag_base + 12,
        light_g, dark_g, paper, ink, sun_left=sun_left, seed=311 + month,
    )
    _draw_sculpted_peak(
        c, px + 520, px + 735 + p_shift * 0.3, py + 296, px + pw + 45, crag_base + 12,
        light_g, dark_g, paper, ink, sun_left=sun_left, seed=312 + month,
    )
    # Monumental central Matterhorn-like granite peak with bold carved arête & striations
    _draw_sculpted_peak(
        c, px + 145 + p_shift * 0.5, px + 448 + p_shift, py + 206, px + 775 + p_shift * 0.5, crag_base + 14,
        paper, ink, paper, ink, sun_left=sun_left, seed=313 + month,
    )
    # Flanking secondary sharp spire overlapping east shoulder
    _draw_sculpted_peak(
        c, px + 470 + p_shift * 0.4, px + 628 + p_shift * 0.4, py + 286, px + 845, crag_base + 14,
        paper, ink, paper, ink, sun_left=sun_left, seed=314 + month,
    )

    # 5. Billowing Organic Valley Mist Plumes weaving around mountain feet
    fog1 = [
        (px - 12, crag_base - 18), (px + 115, crag_base - 48), (px + 255, crag_base - 24),
        (px + 410, crag_base - 56), (px + 565, crag_base - 28), (px + 720, crag_base - 52),
        (px + pw + 12, crag_base - 20),
    ]
    c.path(_smooth_area_d(fog1, crag_base + 54, 0.28), paper)
    # Carved swirling contour lines inside the valley mist
    mist_lines = []
    for k in range(8):
        my = crag_base - 16 + k * 7.5
        mpts = [(px + pw * (j / 6.0), my + math.sin(j * 1.4 + k * 0.6) * 7.5) for j in range(7)]
        mist_lines.append(_smooth_open_d(mpts, 0.25))
    c.path(''.join(mist_lines), None, mid_g, 1.1)

    # 6. Layered Woodcut Conifer Valleys framing the deep river gorge
    left_slope = [
        (px - 10, py + 542), (px + 140, py + 564), (px + 292, py + 602),
        (px + 412, py + 648), (px + 468, py + 694), (px + 468, p_bot + 10),
        (px - 10, p_bot + 10),
    ]
    right_slope = [
        (px + pw + 10, py + 528), (px + pw - 140, py + 554), (px + pw - 290, py + 596),
        (px + pw - 420, py + 642), (px + 440, py + 698), (px + 440, p_bot + 10),
        (px + pw + 10, p_bot + 10),
    ]
    c.poly(left_slope, dark_g)
    c.poly(right_slope, ink)

    mid_trees_d, mid_hi_d = [], []
    for k in range(28):
        tx = px + 14 + k * 32 + rng.uniform(-9, 9)
        u = (tx - px) / pw
        if 0.42 < u < 0.56:
            continue
        if u <= 0.42:
            ty = py + 548 + (u / 0.42) * 112
            side = 1
        else:
            ty = py + 536 + ((1.0 - u) / 0.44) * 116
            side = -1
        th = rng.uniform(66, 124)
        tw = th * rng.uniform(0.38, 0.50)
        mid_trees_d.append(_conifer_path(tx, ty + 28, th, tw, rng, lean=rng.uniform(-0.04, 0.04)))
        mid_hi_d.append(_conifer_highlight_path(tx, ty + 28, th, tw, rng, side=side))
    c.path(''.join(mid_trees_d), ink)
    c.path(''.join(mid_hi_d), light_g)

    # 7. Winding Alpine Gorge River (carved luminous paper channel + flowing currents)
    rv_l = [
        (px + 432, py + 634), (px + 462, py + 670), (px + 372, py + 718),
        (px + 318, py + 764), (px + 418, py + 820), (px + 492, p_bot + 8),
    ]
    rv_r = [
        (px + 464, py + 634), (px + 510, py + 674), (px + 455, py + 722),
        (px + 462, py + 770), (px + 612, py + 826), (px + 712, p_bot + 8),
    ]
    river_d = _smooth_open_d(rv_l, 0.28) + f'L{_f(rv_r[-1][0])} {_f(rv_r[-1][1])}'
    river_d += _smooth_open_d(list(reversed(rv_r)), 0.28).replace('M', 'L', 1) + 'Z'
    c.path(river_d, paper)

    curr = []
    for frac in (0.20, 0.40, 0.62, 0.80):
        cpts = [
            (rv_l[i][0] + (rv_r[i][0] - rv_l[i][0]) * frac,
             rv_l[i][1] + (rv_r[i][1] - rv_l[i][1]) * frac)
            for i in range(len(rv_l))
        ]
        curr.append(_smooth_open_d(cpts, 0.28))
    c.path(''.join(curr), None, ink, 1.8)

    for bx, by, bw, bh in [(px + 432, py + 748, 26, 14), (px + 552, py + 822, 34, 17)]:
        c.poly([
            (bx - bw, by + bh * 0.4), (bx - bw * 0.65, by - bh * 0.7),
            (bx + bw * 0.25, by - bh), (bx + bw, by + bh * 0.3), (bx + bw * 0.4, by + bh * 0.7),
        ], ink)
        c.path(_gouge_spindle(bx - bw * 0.55, by - bh * 0.25, bx + bw * 0.35, by - bh * 0.45, 2.0), paper)

    # 8. Foreground Dramatic Conifer Banks with Lush Carved Boughs
    fg_left = [
        (px - 10, py + 692), (px + 148, py + 714), (px + 290, py + 756),
        (px + 392, py + 824), (px + 445, p_bot + 10), (px - 10, p_bot + 10),
    ]
    fg_right = [
        (px + pw + 10, py + 672), (px + pw - 130, py + 708), (px + pw - 245, py + 762),
        (px + pw - 185, py + 830), (px + pw - 150, p_bot + 10), (px + pw + 10, p_bot + 10),
    ]
    c.poly(fg_left, ink)
    c.poly(fg_right, ink)

    bank_gouges = []
    for k in range(20):
        gx = px + 18 + (k % 10) * 36 + rng.uniform(-8, 8)
        gy = py + 732 + (k // 10) * 56 + (k % 10) * 9
        bank_gouges.append(_gouge_spindle(gx, gy, gx + rng.uniform(28, 52), gy + 10, 1.9))
    for k in range(14):
        gx = px + pw - 36 - (k % 7) * 30
        gy = py + 718 + (k // 7) * 60 + (k % 7) * 10
        bank_gouges.append(_gouge_spindle(gx, gy, gx - rng.uniform(26, 48), gy + 12, 1.9))
    c.path(''.join(bank_gouges), paper if month in (1, 2, 12) else light_g)

    fg_trees = [
        (px + 54, p_bot + 16, 336, 150, 1),
        (px + 150, p_bot + 12, 274, 122, 1),
        (px + 232, p_bot + 18, 214, 98, 1),
        (px + 306, p_bot + 26, 162, 76, 1),
        (px + pw - 58, p_bot + 16, 348, 156, -1),
        (px + pw - 158, p_bot + 14, 258, 118, -1),
        (px + pw - 238, p_bot + 24, 186, 86, -1),
    ]
    fg_sil, fg_rim = [], []
    for tx, ty, th, tw, rim_side in fg_trees:
        fg_sil.append(_conifer_path(tx, ty, th, tw, rng))
        fg_rim.append(_conifer_highlight_path(tx, ty, th, tw, rng, side=rim_side))
    c.path(''.join(fg_sil), ink)
    c.path(''.join(fg_rim), paper)

    if month in (1, 2, 12):
        snow = []
        for _ in range(46):
            sx = rng.uniform(px + 18, px + pw - 18)
            sy = rng.uniform(py + 18, p_bot - 18)
            sr = rng.uniform(1.6, 3.3)
            snow.append(
                f'M{_f(sx - sr)} {_f(sy)}a{_f(sr)} {_f(sr)} 0 1 0 {_f(sr * 2)} 0'
                f'a{_f(sr)} {_f(sr)} 0 1 0 {_f(-sr * 2)} 0Z'
            )
        c.path(''.join(snow), paper)
    elif month in (5, 6, 7, 8, 9):
        _draw_birds(c, [
            (px + 245 + (month - 5) * 40, py + 150, 26, -12, 1.0),
            (px + 295 + (month - 5) * 40, py + 182, 18, -8, 0.8),
        ], paper)

    # 9. Printmaker mat & heavy woodblock relief border around entire sheet
    _mask_rect_plate(c, px, py, pw, ph, paper)
    c.rect(fx, fy, fw, fh, None, ink, 5.0)
    c.rect(fx + 8, fy + 8, fw - 16, fh - 16, None, ink, 1.4)

    # 10. High-Contrast Woodcut Letterpress Calendar Chamber (y = 928..1364)
    hdr_y = p_bot + 10
    hdr_h = 68
    c.rect(px, hdr_y, pw, hdr_h, ink)
    c.text(px + 22, hdr_y + 49, MONTHS_UPPER[month - 1], 44, paper, font='slab', align='left', tracking=1.5)
    c.text(px + pw - 22, hdr_y + 47, str(YEAR), 38, paper, font='mono', align='right', tracking=2.0)

    wk_top = hdr_y + hdr_h + 6
    wk_h = 30
    col_w = pw / 7.0
    c.rect(px, wk_top, pw, wk_h, light_g)
    c.line(px, wk_top, px + pw, wk_top, ink, 1.8)
    c.line(px, wk_top + wk_h, px + pw, wk_top + wk_h, ink, 1.8)
    for col, label in enumerate(c.headings(DOW_SHORT)):
        cx_col = px + (col + 0.5) * col_w
        c.text(cx_col, wk_top + 20, label, 12.5, ink, font='mono', align='center', tracking=1.8)

    g_top = wk_top + wk_h
    g_bot = fy + fh - 12
    g_h = g_bot - g_top
    row_h = g_h / 6.0
    weeks = c.weeks(month)
    padded = list(weeks) + [[0] * 7 for _ in range(6 - len(weeks))]
    hatch_parts = []
    for r in range(6):
        for col in range(7):
            cell_x = px + col * col_w
            cell_y = g_top + r * row_h
            day_num = padded[r][col]
            if day_num:
                cx = cell_x + col_w * 0.5
                cy = cell_y + row_h * 0.5
                c.day(date(YEAR, month, day_num), cx, cy)
                if c.weekday(col) >= 5:
                    c.rect(cell_x + 1, cell_y + 1, col_w - 2, row_h - 2, c.mix(light_g, paper, 0.52))
                c.text(cell_x + 12, cell_y + 27, str(day_num), 22, ink, font='slab', align='left')
            else:
                step = 14
                for d_off in range(-int(row_h), int(col_w), step):
                    x1 = max(cell_x + 4, cell_x + d_off)
                    y1 = cell_y + 4 + max(0, -d_off)
                    x2 = min(cell_x + col_w - 4, cell_x + d_off + row_h - 8)
                    y2 = min(cell_y + row_h - 4, cell_y + 4 + (x2 - (cell_x + d_off)))
                    if x2 > x1 + 2 and y2 > y1 + 2:
                        hatch_parts.append(f'M{_f(x1)} {_f(y1)}L{_f(x2)} {_f(y2)}')
    if hatch_parts:
        c.path(''.join(hatch_parts), None, c.mix(mid_g, paper, 0.45), 1.0)

    for col in range(8):
        lx = px + col * col_w
        c.line(lx, g_top, lx, g_bot, ink, 1.5 if col in (0, 7) else 1.0)
    for r in range(7):
        ly = g_top + r * row_h
        c.line(px, ly, px + pw, ly, ink, 1.5 if r in (0, 6) else 1.0)


# ---------------------------------------------------------------------------
# DESIGN 2: PELAGIC NOCTURNE (Monthly, Landscape 1414 x 1000, DARK-GROUND)
# Sweeping ocean linocut: curling surf, kelp forests & migrating marine life
# ---------------------------------------------------------------------------

def _draw_whale(c, cx, cy, scale, body_col, belly_col, line_col, flip=1):
    """Graceful woodcut humpback whale with sculpted pectoral fin & carved throat pleats."""
    s = scale
    f = flip

    def pt(ux, uy):
        return cx + ux * s * f, cy + uy * s

    pts_top = [
        pt(-0.56, 0.04), pt(-0.36, -0.14), pt(-0.08, -0.18),
        pt(0.22, -0.12), pt(0.44, -0.02), pt(0.62, 0.14),
    ]
    p_fluke_top = pt(0.76, 0.01)
    p_fluke_mid = pt(0.67, 0.18)
    p_fluke_bot = pt(0.74, 0.35)
    p_peduncle = pt(0.54, 0.18)
    p_belly_mid = pt(0.14, 0.14)
    p_jaw = pt(-0.54, 0.09)

    d = _smooth_open_d(pts_top, 0.25)
    d += (
        f'Q{_f(pt(0.70, 0.08)[0])} {_f(pt(0.70, 0.08)[1])} {_f(p_fluke_top[0])} {_f(p_fluke_top[1])}'
        f'Q{_f(pt(0.73, 0.14)[0])} {_f(pt(0.73, 0.14)[1])} {_f(p_fluke_mid[0])} {_f(p_fluke_mid[1])}'
        f'Q{_f(pt(0.76, 0.26)[0])} {_f(pt(0.76, 0.26)[1])} {_f(p_fluke_bot[0])} {_f(p_fluke_bot[1])}'
        f'Q{_f(pt(0.62, 0.27)[0])} {_f(pt(0.62, 0.27)[1])} {_f(p_peduncle[0])} {_f(p_peduncle[1])}'
        f'C{_f(pt(0.38, 0.12)[0])} {_f(pt(0.38, 0.12)[1])} {_f(pt(0.26, 0.16)[0])} {_f(pt(0.26, 0.16)[1])} {_f(p_belly_mid[0])} {_f(p_belly_mid[1])}'
        f'C{_f(pt(-0.04, 0.19)[0])} {_f(pt(-0.04, 0.19)[1])} {_f(pt(-0.34, 0.17)[0])} {_f(pt(-0.34, 0.17)[1])} {_f(p_jaw[0])} {_f(p_jaw[1])}'
        f'Q{_f(pt(-0.58, 0.07)[0])} {_f(pt(-0.58, 0.07)[1])} {_f(pts_top[0][0])} {_f(pts_top[0][1])}Z'
    )
    c.path(d, body_col)

    belly_d = (
        f'M{_f(p_jaw[0])} {_f(p_jaw[1])}'
        f'C{_f(pt(-0.32, 0.07)[0])} {_f(pt(-0.32, 0.07)[1])} {_f(pt(-0.06, 0.05)[0])} {_f(pt(-0.06, 0.05)[1])} {_f(p_belly_mid[0])} {_f(p_belly_mid[1])}'
        f'C{_f(pt(-0.04, 0.19)[0])} {_f(pt(-0.04, 0.19)[1])} {_f(pt(-0.34, 0.17)[0])} {_f(pt(-0.34, 0.17)[1])} {_f(p_jaw[0])} {_f(p_jaw[1])}Z'
    )
    c.path(belly_d, belly_col)

    # Carved linocut ventral pleats & dorsal flow lines
    pleats = []
    for k in range(6):
        v = 0.05 + k * 0.019
        a0 = pt(-0.46 + k * 0.02, 0.07 + k * 0.012)
        a1 = pt(-0.18 + k * 0.02, 0.06 + v)
        a2 = pt(0.06 - k * 0.02, 0.07 + v * 0.7)
        pleats.append(f'M{_f(a0[0])} {_f(a0[1])}Q{_f(a1[0])} {_f(a1[1])} {_f(a2[0])} {_f(a2[1])}')
    for k in range(5):
        b0 = pt(-0.30 + k * 0.07, -0.10 + k * 0.02)
        b1 = pt(0.05 + k * 0.07, -0.13 + k * 0.024)
        b2 = pt(0.38 + k * 0.05, -0.01 + k * 0.03)
        pleats.append(f'M{_f(b0[0])} {_f(b0[1])}Q{_f(b1[0])} {_f(b1[1])} {_f(b2[0])} {_f(b2[1])}')
    c.path(''.join(pleats), None, line_col, 1.35)

    # Long scalloped humpback pectoral flipper sweeping gracefully downward
    f0, f1, f2 = pt(-0.14, 0.06), pt(0.02, 0.27), pt(0.24, 0.39)
    f3, f4 = pt(0.14, 0.22), pt(-0.01, 0.05)
    flip_d = (
        f'M{_f(f0[0])} {_f(f0[1])}'
        f'C{_f(pt(-0.08, 0.18)[0])} {_f(pt(-0.08, 0.18)[1])} {_f(f1[0])} {_f(f1[1])} {_f(f2[0])} {_f(f2[1])}'
        f'C{_f(pt(0.20, 0.28)[0])} {_f(pt(0.20, 0.28)[1])} {_f(f3[0])} {_f(f3[1])} {_f(f4[0])} {_f(f4[1])}Z'
    )
    c.path(flip_d, belly_col, line_col, 1.3)
    ex, ey = pt(-0.34, 0.02)
    c.circle(ex, ey, max(2.2, s * 0.011), line_col)


def _draw_manta(c, cx, cy, scale, body_col, line_col, accent_col, angle_deg=-18):
    """Soaring woodcut giant manta ray with radial carved wing contours."""
    rad = math.radians(angle_deg)
    ct, st = math.cos(rad), math.sin(rad)

    def pt(ux, uy):
        x, y = ux * scale, uy * scale
        return cx + x * ct - y * st, cy + x * st + y * ct

    d = (
        f'M{_f(pt(-0.42, -0.05)[0])} {_f(pt(-0.42, -0.05)[1])}'
        f'Q{_f(pt(-0.34, -0.02)[0])} {_f(pt(-0.34, -0.02)[1])} {_f(pt(-0.28, -0.09)[0])} {_f(pt(-0.28, -0.09)[1])}'
        f'C{_f(pt(-0.14, -0.24)[0])} {_f(pt(-0.14, -0.24)[1])} {_f(pt(0.02, -0.48)[0])} {_f(pt(0.02, -0.48)[1])} {_f(pt(0.10, -0.58)[0])} {_f(pt(0.10, -0.58)[1])}'
        f'C{_f(pt(0.16, -0.34)[0])} {_f(pt(0.16, -0.34)[1])} {_f(pt(0.22, -0.14)[0])} {_f(pt(0.22, -0.14)[1])} {_f(pt(0.32, -0.03)[0])} {_f(pt(0.32, -0.03)[1])}'
        f'Q{_f(pt(0.56, 0.06)[0])} {_f(pt(0.56, 0.06)[1])} {_f(pt(0.84, 0.02)[0])} {_f(pt(0.84, 0.02)[1])}'
        f'Q{_f(pt(0.56, 0.09)[0])} {_f(pt(0.56, 0.09)[1])} {_f(pt(0.32, 0.03)[0])} {_f(pt(0.32, 0.03)[1])}'
        f'C{_f(pt(0.22, 0.14)[0])} {_f(pt(0.22, 0.14)[1])} {_f(pt(0.16, 0.34)[0])} {_f(pt(0.16, 0.34)[1])} {_f(pt(0.10, 0.58)[0])} {_f(pt(0.10, 0.58)[1])}'
        f'C{_f(pt(0.02, 0.48)[0])} {_f(pt(0.02, 0.48)[1])} {_f(pt(-0.14, 0.24)[0])} {_f(pt(-0.14, 0.24)[1])} {_f(pt(-0.28, 0.09)[0])} {_f(pt(-0.28, 0.09)[1])}'
        f'Q{_f(pt(-0.34, 0.02)[0])} {_f(pt(-0.34, 0.02)[1])} {_f(pt(-0.42, 0.05)[0])} {_f(pt(-0.42, 0.05)[1])}'
        f'Q{_f(pt(-0.33, 0.0)[0])} {_f(pt(-0.33, 0.0)[1])} {_f(pt(-0.42, -0.05)[0])} {_f(pt(-0.42, -0.05)[1])}Z'
    )
    c.path(d, body_col, line_col, 1.5)
    ribs = []
    for side in (-1, 1):
        for k in range(5):
            t = (k + 1) / 6.0
            a = pt(-0.18 + t * 0.24, side * (0.06 + t * 0.10))
            b = pt(0.02 + t * 0.12, side * (0.16 + t * 0.30))
            m = pt(-0.04 + t * 0.18, side * (0.08 + t * 0.22))
            ribs.append(f'M{_f(a[0])} {_f(a[1])}Q{_f(m[0])} {_f(m[1])} {_f(b[0])} {_f(b[1])}')
    c.path(''.join(ribs), None, accent_col, 1.5)


def _draw_sea_turtle(c, cx, cy, scale, shell_col, rim_col, flipper_col, angle_deg=-26):
    """Woodcut pelagic sea turtle with faceted carved carapace & sweeping flippers."""
    rad = math.radians(angle_deg)
    ct, st = math.cos(rad), math.sin(rad)

    def pt(ux, uy):
        x, y = ux * scale, uy * scale
        return cx + x * ct - y * st, cy + x * st + y * ct

    for side in (-1, 1):
        fl = (
            f'M{_f(pt(0.06, side * 0.14)[0])} {_f(pt(0.06, side * 0.14)[1])}'
            f'C{_f(pt(0.24, side * 0.34)[0])} {_f(pt(0.24, side * 0.34)[1])} '
            f'{_f(pt(0.14, side * 0.62)[0])} {_f(pt(0.14, side * 0.62)[1])} '
            f'{_f(pt(-0.06, side * 0.66)[0])} {_f(pt(-0.06, side * 0.66)[1])}'
            f'C{_f(pt(0.04, side * 0.44)[0])} {_f(pt(0.04, side * 0.44)[1])} '
            f'{_f(pt(-0.02, side * 0.28)[0])} {_f(pt(-0.02, side * 0.28)[1])} '
            f'{_f(pt(-0.10, side * 0.18)[0])} {_f(pt(-0.10, side * 0.18)[1])}Z'
        )
        c.path(fl, flipper_col, rim_col, 1.2)
        hl = (
            f'M{_f(pt(-0.24, side * 0.12)[0])} {_f(pt(-0.24, side * 0.12)[1])}'
            f'Q{_f(pt(-0.42, side * 0.28)[0])} {_f(pt(-0.42, side * 0.28)[1])} {_f(pt(-0.46, side * 0.14)[0])} {_f(pt(-0.46, side * 0.14)[1])}'
            f'Q{_f(pt(-0.36, side * 0.06)[0])} {_f(pt(-0.36, side * 0.06)[1])} {_f(pt(-0.26, side * 0.06)[0])} {_f(pt(-0.26, side * 0.06)[1])}Z'
        )
        c.path(hl, flipper_col, rim_col, 1.1)

    head = (
        f'M{_f(pt(0.24, -0.07)[0])} {_f(pt(0.24, -0.07)[1])}'
        f'C{_f(pt(0.42, -0.10)[0])} {_f(pt(0.42, -0.10)[1])} {_f(pt(0.48, -0.04)[0])} {_f(pt(0.48, -0.04)[1])} {_f(pt(0.48, 0.0)[0])} {_f(pt(0.48, 0.0)[1])}'
        f'C{_f(pt(0.48, 0.04)[0])} {_f(pt(0.48, 0.04)[1])} {_f(pt(0.42, 0.10)[0])} {_f(pt(0.42, 0.10)[1])} {_f(pt(0.24, 0.07)[0])} {_f(pt(0.24, 0.07)[1])}Z'
    )
    c.path(head, flipper_col, rim_col, 1.2)

    shell_pts = [pt(math.cos(a) * 0.30, math.sin(a) * 0.22) for a in (i * math.pi * 2 / 24 for i in range(24))]
    c.poly(shell_pts, shell_col, rim_col, 2.0)

    plates = []
    for ox in (-0.13, 0.0, 0.13):
        hex_p = [pt(ox + math.cos(a) * 0.065, math.sin(a) * 0.065) for a in (k * math.pi / 3 for k in range(6))]
        plates.append(_poly_d(hex_p, True))
    for side in (-1, 1):
        for ox in (-0.09, 0.07):
            p1, p2 = pt(ox, side * 0.07), pt(ox + 0.04, side * 0.19)
            plates.append(f'M{_f(p1[0])} {_f(p1[1])}L{_f(p2[0])} {_f(p2[1])}')
    c.path(''.join(plates), None, rim_col, 1.5)


def _draw_jellyfish(c, cx, cy, scale, bell_col, rib_col, tent_col, rng):
    """Sculptural woodcut sea-nettle jellyfish with radial ribs & sinuous tentacles."""
    s = scale
    bell = (
        f'M{_f(cx - 0.42 * s)} {_f(cy)}'
        f'C{_f(cx - 0.44 * s)} {_f(cy - 0.56 * s)} {_f(cx + 0.44 * s)} {_f(cy - 0.56 * s)} {_f(cx + 0.42 * s)} {_f(cy)}'
        f'Q{_f(cx + 0.32 * s)} {_f(cy + 0.09 * s)} {_f(cx + 0.22 * s)} {_f(cy + 0.01 * s)}'
        f'Q{_f(cx + 0.11 * s)} {_f(cy + 0.10 * s)} {_f(cx)} {_f(cy + 0.02 * s)}'
        f'Q{_f(cx - 0.11 * s)} {_f(cy + 0.10 * s)} {_f(cx - 0.22 * s)} {_f(cy + 0.01 * s)}'
        f'Q{_f(cx - 0.32 * s)} {_f(cy + 0.09 * s)} {_f(cx - 0.42 * s)} {_f(cy)}Z'
    )
    c.path(bell, bell_col, rib_col, 1.6)
    ribs = []
    for k in (-3, -2, -1, 0, 1, 2, 3):
        u = k / 3.4
        ribs.append(
            f'M{_f(cx)} {_f(cy - 0.39 * s)}'
            f'Q{_f(cx + u * 0.28 * s)} {_f(cy - 0.26 * s)} {_f(cx + u * 0.36 * s)} {_f(cy + 0.01 * s)}'
        )
    c.path(''.join(ribs), None, rib_col, 1.3)

    arms = []
    for k in range(7):
        u = -0.30 + 0.60 * (k / 6.0)
        x0 = cx + u * s
        length = s * (0.95 + 0.55 * (1 - abs(u * 2.2))) * rng.uniform(0.85, 1.15)
        w1 = rng.uniform(-0.14, 0.14) * s
        w2 = -w1 * 1.15
        arms.append(
            f'M{_f(x0)} {_f(cy + 0.03 * s)}'
            f'C{_f(x0 + w1)} {_f(cy + length * 0.34)} {_f(x0 + w2)} {_f(cy + length * 0.68)} '
            f'{_f(x0 + w1 * 0.6)} {_f(cy + length)}'
        )
    c.path(''.join(arms), None, tent_col, 1.8)


def _draw_kelp_forest(c, x0, x1, bot_y, height_scale, col_dark, col_hi, rng, count=4):
    """Swaying ribbon-like giant kelp fronds rising from rocky seabed."""
    dark_parts, hi_parts = [], []
    for k in range(count):
        t = (k + 0.5) / count
        bx = x0 + (x1 - x0) * t + rng.uniform(-16, 16)
        kh = height_scale * rng.uniform(0.60, 1.12)
        sway = rng.uniform(-34, 34)
        spts = []
        steps = 8
        for j in range(steps + 1):
            u = j / steps
            sx = bx + math.sin(u * 4.5 + k * 1.1) * 18 + sway * u
            sy = bot_y - kh * u
            spts.append((sx, sy))
        dark_parts.append(_smooth_open_d(spts, 0.28))
        for j in range(1, steps):
            sx, sy = spts[j]
            side = 1 if (j + k) % 2 == 0 else -1
            bl = rng.uniform(24, 46) * (1.0 - 0.35 * (j / steps))
            bw = bl * 0.24
            hi_parts.append(_gouge_spindle(sx, sy, sx + side * bl, sy - bl * 0.42, bw, side * 5.0))
    c.path(''.join(dark_parts), None, col_dark, 2.8)
    c.path(''.join(hi_parts), col_hi)


def _draw_coral_fan(c, bx, by, scale, color, rng):
    """Organic branching sea-fan / staghorn coral silhouette with rounded tips."""
    stems = []
    tips = []

    def grow(x, y, ang, length, depth):
        x2 = x + math.cos(ang) * length
        y2 = y + math.sin(ang) * length
        mx = (x + x2) * 0.5 + math.sin(ang) * rng.uniform(-5, 5)
        my = (y + y2) * 0.5 - math.cos(ang) * rng.uniform(-5, 5)
        stems.append(f'M{_f(x)} {_f(y)}Q{_f(mx)} {_f(my)} {_f(x2)} {_f(y2)}')
        if depth <= 0:
            r = max(2.2, scale * 0.045)
            tips.append(f'M{_f(x2 - r)} {_f(y2)}a{_f(r)} {_f(r)} 0 1 0 {_f(r * 2)} 0a{_f(r)} {_f(r)} 0 1 0 {_f(-r * 2)} 0Z')
            return
        for sgn in (-1, 1):
            grow(x2, y2, ang + sgn * rng.uniform(0.32, 0.56), length * rng.uniform(0.64, 0.78), depth - 1)

    for b in (-0.34, 0.0, 0.34):
        grow(bx, by, -math.pi * 0.5 + b, scale * 0.42, 2)
    c.path(''.join(stems), None, color, 2.6)
    if tips:
        c.path(''.join(tips), color)


def _draw_fish_school(c, x0, y0, x1, y1, count, col, rng):
    """Sinuous flowing shoal of sleek fusiform fish."""
    parts = []
    for k in range(count):
        t = k / max(1, count - 1)
        fx = x0 + (x1 - x0) * t + rng.uniform(-22, 22)
        fy = y0 + (y1 - y0) * t + math.sin(t * 4.2) * 32 + rng.uniform(-24, 24)
        fl = rng.uniform(13, 24)
        fw = fl * 0.24
        parts.append(_gouge_spindle(fx - fl * 0.5, fy, fx + fl * 0.4, fy - 1.5, fw))
        parts.append(
            f'M{_f(fx - fl * 0.42)} {_f(fy)}'
            f'L{_f(fx - fl * 0.72)} {_f(fy - fw * 1.45)}'
            f'L{_f(fx - fl * 0.56)} {_f(fy)}'
            f'L{_f(fx - fl * 0.72)} {_f(fy + fw * 1.45)}Z'
        )
    if parts:
        c.path(''.join(parts), col)


def _draw_pelagic_nocturne(c, month):
    W, H = c.w, c.h  # 1414 x 1000
    paper, ink, coral, jade, gold = c.colors
    rng = random.Random(4200 + month * 41)

    px, py, pw, ph = 44, 42, 796, 916
    p_bot = py + ph
    surf_y = py + 244

    # 1. Nocturnal Marine Sky & Tidal Moon
    _bokashi_gradient(c, px, py, pw, surf_y - py + 12, [
        (0.0, c.mix(paper, '#000000', 0.25)),
        (0.55, paper),
        (1.0, c.mix(paper, jade, 0.26)),
    ], bands=18)

    moon_x = px + pw * (0.20 + 0.60 * ((month * 7) % 12) / 11.0)
    moon_y = py + 102 + 24 * math.cos(month * 0.55)
    moon_r = 40
    phases = (0.50, 0.32, 0.20, 0.38, 0.50, 0.68, 0.50, 0.80, 0.50, 0.26, 0.66, 0.18)
    _arc_gouge_strokes(
        moon_x, moon_y, [moon_r + 16 + k * 19 for k in range(11)],
        c.mix(jade, paper, 0.55), c, rng,
        start_deg=-185, end_deg=15, seg_len=36, gap_len=16, half_w=1.4,
    )
    _soft_sun_glow(c, moon_x, moon_y, moon_r, gold, paper, rings=3)
    _draw_moon_phase(c, moon_x, moon_y, moon_r, gold, c.mix(paper, jade, 0.22), phases[month - 1], -15)

    # 2. Silky Deep Abyssal Water Gradient below waves
    _bokashi_gradient(c, px, surf_y, pw, p_bot - surf_y, [
        (0.0, c.mix(paper, jade, 0.32)),
        (0.32, c.mix(paper, jade, 0.16)),
        (0.76, paper),
        (1.0, c.mix(paper, '#000000', 0.35)),
    ], bands=28)

    # Tapered organic moonlight rays piercing down into the abyss (zero hard flat cutoffs!)
    rays = []
    for k in range(5):
        sx = moon_x - 62 + k * 32
        dx = -95 if moon_x > px + pw * 0.5 else 95
        length = 340 + (k % 3) * 75
        rays.append(
            f'M{_f(sx)} {_f(surf_y)}L{_f(sx + 20)} {_f(surf_y)}'
            f'L{_f(sx + dx)} {_f(surf_y + length)}Z'
        )
    c.path(''.join(rays), c.mix(paper, jade, 0.21))

    # Sweeping underwater carved current streams
    curr_parts = []
    for k in range(11):
        cy_line = surf_y + 72 + k * 54
        cpts = [
            (px + pw * (j / 6.0), cy_line + math.sin(j * 1.2 + k * 0.7 + month * 0.4) * 26)
            for j in range(7)
        ]
        curr_parts.append(_smooth_open_d(cpts, 0.26))
    c.path(''.join(curr_parts), None, c.mix(paper, jade, 0.36), 1.3)

    # 3. Curling Hokusai / Woodblock Ocean Surface Waves
    wave_flip = 1 if month % 2 == 1 else -1
    _draw_hokusai_wave_band(
        c, px, px + pw, surf_y - 10, 106,
        c.mix(paper, jade, 0.44), ink, c.mix(ink, jade, 0.42), flip=-wave_flip,
    )
    _draw_hokusai_wave_band(
        c, px, px + pw, surf_y + 14, 84,
        c.mix(paper, jade, 0.24), ink, jade, flip=wave_flip,
    )

    # 4. Rocky Basalt Seabed, Giant Kelp Forests & Branching Sea-Fan Corals
    bed_pts = [
        (px - 10, p_bot - 95), (px + 135, p_bot - 114), (px + 290, p_bot - 66),
        (px + 480, p_bot - 82), (px + 655, p_bot - 118), (px + pw + 10, p_bot - 88),
    ]
    c.path(_smooth_area_d(bed_pts, p_bot + 10), c.mix(paper, '#000000', 0.48))

    for bx, by, sc, col in [
        (px + 184, p_bot - 86, 68, coral),
        (px + 540, p_bot - 80, 62, coral),
        (px + 648, p_bot - 104, 72, c.mix(coral, gold, 0.28)),
    ]:
        _draw_coral_fan(c, bx, by, sc, col, rng)

    _draw_kelp_forest(c, px + 18, px + 165, p_bot - 64, 315, c.mix(jade, paper, 0.45), jade, rng, count=4)
    _draw_kelp_forest(c, px + pw - 175, px + pw - 22, p_bot - 68, 300, c.mix(jade, paper, 0.45), c.mix(jade, gold, 0.25), rng, count=4)

    # 5. Hero Marine Life — Rotating Ecologically Across the 12 Months
    fauna_type = (month - 1) % 4
    if fauna_type == 0:
        flp = 1 if month in (1, 9) else -1
        _draw_whale(c, px + pw * 0.48, surf_y + 275, 420, c.mix(paper, jade, 0.55), ink, paper, flip=flp)
        _draw_whale(c, px + pw * (0.36 if flp > 0 else 0.64), surf_y + 425, 200, c.mix(jade, coral, 0.22), ink, paper, flip=flp)
        _draw_fish_school(c, px + 110, surf_y + 150, px + 660, surf_y + 195, 16, gold, rng)
    elif fauna_type == 1:
        _draw_manta(c, px + pw * 0.52, surf_y + 255, 345, c.mix(paper, jade, 0.52), ink, gold, angle_deg=-22 if month != 6 else 18)
        _draw_manta(c, px + pw * 0.30, surf_y + 420, 215, c.mix(coral, paper, 0.25), ink, ink, angle_deg=-15 if month != 6 else 24)
        _draw_fish_school(c, px + 160, surf_y + 520, px + 650, surf_y + 390, 18, ink, rng)
    elif fauna_type == 2:
        _draw_sea_turtle(c, px + pw * 0.46, surf_y + 250, 315, coral, ink, jade, angle_deg=-30)
        _draw_sea_turtle(c, px + pw * 0.68, surf_y + 430, 195, gold, ink, jade, angle_deg=-18)
        _draw_fish_school(c, px + 95, surf_y + 395, px + 590, surf_y + 165, 20, c.mix(ink, gold, 0.45), rng)
    else:
        _draw_jellyfish(c, px + pw * 0.48, surf_y + 225, 235, coral, ink, gold, rng)
        _draw_jellyfish(c, px + pw * 0.26, surf_y + 365, 155, jade, ink, ink, rng)
        _draw_jellyfish(c, px + pw * 0.72, surf_y + 335, 145, gold, ink, coral, rng)
        _draw_fish_school(c, px + 120, surf_y + 525, px + 670, surf_y + 470, 16, ink, rng)

    bubbles = []
    for k in range(18):
        bx = px + 120 + (k * 37 + month * 41) % (pw - 240)
        by = surf_y + 85 + (k * 53) % (ph - 390)
        br = rng.uniform(2.4, 7.0)
        bubbles.append(f'M{_f(bx - br)} {_f(by)}a{_f(br)} {_f(br)} 0 1 0 {_f(br * 2)} 0a{_f(br)} {_f(br)} 0 1 0 {_f(-br * 2)} 0Z')
    c.path(''.join(bubbles), None, c.mix(ink, jade, 0.35), 1.2)

    # 6. Mask left plate cleanly & draw fine printmaker double frame
    _mask_rect_plate(c, px, py, pw, ph, paper)
    c.rect(px, py, pw, ph, None, gold, 2.0)
    c.rect(px + 6, py + 6, pw - 12, ph - 12, None, c.mix(jade, paper, 0.40), 0.9)

    # 7. Right-Side Serene Dark-Ground Vertical Calendar Column (x = 878..1370)
    rx, rw = 878, 492
    c.text(rx, 114, MONTHS_TITLE[month - 1], 62, ink, font='serif', align='left', maxw=380)
    c.text(rx + rw, 108, str(YEAR), 30, gold, font='mono', align='right', tracking=2.0)
    c.line(rx, 142, rx + rw - 42, 142, gold, 1.4)
    _draw_moon_phase(c, rx + rw - 16, 142, 13, gold, c.mix(paper, jade, 0.32), phases[month - 1], -15)
    c.circle(rx + rw - 16, 142, 13, None, gold, 1.0)

    col_w = rw / 7.0
    dow_y = 192
    for col, label in enumerate(c.headings(DOW_SHORT)):
        cx_col = rx + (col + 0.5) * col_w
        c.text(cx_col, dow_y, label, 12, coral if c.weekday(col) >= 5 else jade, font='mono', align='center', tracking=1.0)
    c.line(rx, 208, rx + rw, 208, c.mix(ink, paper, 0.72), 1.0)

    g_top = 216
    g_h = 660
    row_h = g_h / 6.0
    weeks = c.weeks(month)

    rule_col = c.mix(ink, paper, 0.82)
    for r in range(1, 7):
        c.line(rx, g_top + r * row_h, rx + rw, g_top + r * row_h, rule_col, 0.85)
    for col in range(1, 7):
        c.line(rx + col * col_w, g_top, rx + col * col_w, g_top + g_h, c.mix(ink, paper, 0.89), 0.7)

    for r, wk in enumerate(weeks):
        for col, day_num in enumerate(wk):
            if not day_num:
                continue
            cell_x = rx + col * col_w
            cell_y = g_top + r * row_h
            cx = cell_x + col_w * 0.5
            cy = cell_y + row_h * 0.5
            c.day(date(YEAR, month, day_num), cx, cy)
            if c.weekday(col) == 6:
                c.rect(cell_x + 3, cell_y + 3, col_w - 6, row_h - 6, c.mix(jade, paper, 0.88), r=3)
            num_col = coral if c.weekday(col) >= 5 else ink
            c.text(cx, cell_y + 38, str(day_num), 23, num_col, font='bold', align='center')

    orn_y = 924
    orn_pts = [(rx + rw * (k / 24.0), orn_y + math.sin(k * 0.95) * 8) for k in range(25)]
    c.path(_smooth_open_d(orn_pts, 0.25), None, jade, 1.6)
    orn_pts2 = [(rx + rw * (k / 24.0), orn_y + 12 + math.sin(k * 0.95 + 1.2) * 6) for k in range(25)]
    c.path(_smooth_open_d(orn_pts2, 0.25), None, c.mix(gold, paper, 0.40), 1.1)


# ---------------------------------------------------------------------------
# DESIGN 3: DUSK ARCHWAY (Monthly, Portrait 1000 x 1414, AIRY GALLERY POSTER)
# Luminous sunset/moonrise vista inside a tall arch + airy boxless Bodoni grid
# ---------------------------------------------------------------------------

def _draw_dusk_archway(c, month):
    W, H = c.w, c.h
    paper, ink, persim, gold, mauve = c.colors
    rng = random.Random(5300 + month * 47)

    cx = W * 0.5
    arch_r = 324
    arch_cy = 422
    arch_bot = 858
    ax0, ax1 = cx - arch_r, cx + arch_r
    aw = arch_r * 2
    horizon_y = 636

    season = (month % 12) // 3
    if season == 0:
        stops = [(0.0, ink), (0.36, mauve), (0.72, c.mix(persim, paper, 0.30)), (1.0, c.mix(gold, paper, 0.16))]
        sun_col = persim
    elif season == 1:
        stops = [(0.0, c.mix(mauve, paper, 0.22)), (0.42, c.mix(persim, paper, 0.54)), (0.78, c.mix(gold, paper, 0.36)), (1.0, paper)]
        sun_col = c.mix(persim, gold, 0.42)
    elif season == 2:
        stops = [(0.0, mauve), (0.34, persim), (0.70, gold), (1.0, c.mix(gold, paper, 0.35))]
        sun_col = paper
    else:
        stops = [(0.0, ink), (0.32, c.mix(ink, persim, 0.48)), (0.68, persim), (1.0, gold)]
        sun_col = gold

    # 1. Silky bokashi sky inside arch bounds
    _bokashi_gradient(c, ax0 - 4, arch_cy - arch_r - 4, aw + 8, horizon_y - (arch_cy - arch_r) + 12, stops, bands=38)

    # 2. Giant Radiant Sun Disc resting near the horizon
    sun_x = cx + math.sin((month - 1) / 11.0 * math.pi * 2.0) * 115
    sun_y = horizon_y - 34 - 72 * math.sin((month - 1) / 11.0 * math.pi)
    sun_r = 102 if month in (6, 7, 12, 1) else 88

    _arc_gouge_strokes(
        sun_x, sun_y, [sun_r + 24 + k * 24 for k in range(12)],
        c.mix(gold, stops[1][1], 0.56), c, rng,
        start_deg=-180, end_deg=0, seg_len=40, gap_len=20, half_w=1.25,
    )
    _soft_sun_glow(c, sun_x, sun_y, sun_r, sun_col, stops[2][1], rings=4)
    c.circle(sun_x, sun_y, sun_r, sun_col)

    # Delicate slender twilight crescent moon hovering high in upper dome (fixed waning math!)
    if month in (1, 2, 9, 10, 11, 12):
        mx = cx + (-128 if sun_x >= cx else 128)
        my = arch_cy - 178
        _draw_moon_phase(c, mx, my, 24, paper, None, 0.16 if month % 2 == 0 else 0.84, -26)

    # 3. Elongated dusk cloud ribbons crossing softly in front of sun
    c_col = c.mix(gold, paper, 0.35)
    c_sh = c.mix(mauve, persim, 0.40)
    _draw_mist_band(c, ax0 + 25, sun_y - 26, 365, 20, c.mix(stops[1][1], gold, 0.38))
    _draw_mist_band(c, ax0 + 255, sun_y + 18, 390, 18, c_sh)
    _draw_woodblock_cloud(c, ax0 + 70 + (month * 21) % 90, arch_cy - 55, 230, 44, c_col, c_sh)

    # 4. Layered Atmospheric Coastal Headlands
    h1 = [
        (ax0 - 10, horizon_y - 10), (ax0 + 140, horizon_y - 78),
        (ax0 + 285, horizon_y - 54), (ax0 + 445, horizon_y - 96),
        (ax0 + 580, horizon_y - 48), (ax1 + 10, horizon_y - 12),
    ]
    c.path(_smooth_area_d(h1, horizon_y + 10), c.mix(mauve, stops[2][1], 0.32))

    h2 = [
        (ax0 - 10, horizon_y - 72), (ax0 + 115, horizon_y - 58),
        (ax0 + 245, horizon_y - 12), (ax0 + 385, horizon_y + 4),
        (ax0 + 505, horizon_y - 42), (ax1 + 10, horizon_y - 68),
    ]
    c.path(_smooth_area_d(h2, horizon_y + 12), c.mix(mauve, ink, 0.45))

    # 5. Deep Twilight Mirror Sea & Luminous Reflection Column
    sea_h = arch_bot - horizon_y
    _bokashi_gradient(c, ax0 - 4, horizon_y, aw + 8, sea_h + 6, [
        (0.0, c.mix(persim, gold, 0.45)),
        (0.24, c.mix(mauve, persim, 0.45)),
        (0.62, c.mix(ink, mauve, 0.42)),
        (1.0, ink),
    ], bands=28)

    _draw_water_shimmer(c, sun_x, horizon_y + 8, arch_bot - 14, 58, 225, gold, rng, count=24)
    _draw_water_shimmer(c, sun_x, horizon_y + 18, arch_bot - 36, 36, 130, paper, rng, count=14)

    sea_dashes = []
    for k in range(22):
        t = (k + 0.5) / 22.0
        wy = horizon_y + 18 + (sea_h - 24) * (t ** 1.2)
        side = -1 if k % 2 == 0 else 1
        wx = cx + side * rng.uniform(115, 250)
        wl = rng.uniform(42, 105) * (0.6 + 0.6 * t)
        sea_dashes.append(_gouge_spindle(wx - wl * 0.5, wy, wx + wl * 0.5, wy, 1.2 + 0.9 * t))
    c.path(''.join(sea_dashes), c.mix(mauve, paper, 0.35))

    # 6. Foreground Dark Coastal Bluff with Sculpted Coastal Pines
    bluff_left = (month % 2 == 1)
    if bluff_left:
        bluff = [(ax0 - 10, arch_bot - 145), (ax0 + 95, arch_bot - 118),
                 (ax0 + 195, arch_bot - 60), (ax0 + 275, arch_bot + 10)]
        tree_xs = [(ax0 + 48, arch_bot - 118, 138, 54), (ax0 + 104, arch_bot - 102, 108, 42),
                   (ax0 + 152, arch_bot - 76, 80, 34)]
        rim_side = 1
    else:
        bluff = [(ax1 - 275, arch_bot + 10), (ax1 - 195, arch_bot - 60),
                 (ax1 - 95, arch_bot - 118), (ax1 + 10, arch_bot - 145)]
        tree_xs = [(ax1 - 48, arch_bot - 118, 138, 54), (ax1 - 104, arch_bot - 102, 108, 42),
                   (ax1 - 152, arch_bot - 76, 80, 34)]
        rim_side = -1
    c.path(_smooth_area_d(bluff, arch_bot + 12), ink)
    t_paths = [_conifer_path(tx, ty + 16, th, tw, rng) for tx, ty, th, tw in tree_xs]
    t_rims = [_conifer_highlight_path(tx, ty + 16, th, tw, rng, side=rim_side) for tx, ty, th, tw in tree_xs]
    c.path(''.join(t_paths), ink)
    c.path(''.join(t_rims), c.mix(gold, ink, 0.52))

    # 7. Graceful Flock of Wheeling Migratory Birds
    flock_x = cx + (-70 if sun_x > cx else 70)
    flock_y = arch_cy - 86 + (month % 4) * 20
    birds = [
        (flock_x - 62, flock_y + 18, 22, -14, 1.0),
        (flock_x - 24, flock_y - 6, 18, -9, 0.8),
        (flock_x + 18, flock_y + 8, 15, -6, 1.15),
        (flock_x + 54, flock_y - 16, 12, -12, 0.9),
        (flock_x + 86, flock_y + 2, 10, -4, 0.75),
    ]
    _draw_birds(c, birds, ink)

    # 8. Nonzero-winding cream cotton-paper arch mat & refined gallery echo arch
    _mask_arch_portal(c, cx, arch_cy, arch_r, arch_bot, paper)
    k_in = 0.55228475 * arch_r
    arch_outline = (
        f'M{_f(ax0)} {_f(arch_bot)}L{_f(ax0)} {_f(arch_cy)}'
        f'C{_f(ax0)} {_f(arch_cy - k_in)} {_f(cx - k_in)} {_f(arch_cy - arch_r)} {_f(cx)} {_f(arch_cy - arch_r)}'
        f'C{_f(cx + k_in)} {_f(arch_cy - arch_r)} {_f(ax1)} {_f(arch_cy - k_in)} {_f(ax1)} {_f(arch_cy)}'
        f'L{_f(ax1)} {_f(arch_bot)}Z'
    )
    c.path(arch_outline, None, ink, 1.8)
    r_out = arch_r + 14
    k_out = 0.55228475 * r_out
    echo_outline = (
        f'M{_f(cx - r_out)} {_f(arch_bot + 14)}L{_f(cx - r_out)} {_f(arch_cy)}'
        f'C{_f(cx - r_out)} {_f(arch_cy - k_out)} {_f(cx - k_out)} {_f(arch_cy - r_out)} {_f(cx)} {_f(arch_cy - r_out)}'
        f'C{_f(cx + k_out)} {_f(arch_cy - r_out)} {_f(cx + r_out)} {_f(arch_cy - k_out)} {_f(cx + r_out)} {_f(arch_cy)}'
        f'L{_f(cx + r_out)} {_f(arch_bot + 14)}Z'
    )
    c.path(echo_outline, None, c.mix(mauve, paper, 0.45), 0.9)

    # 9. Airy Boxless Bodoni Editorial Calendar Below (y = 928..1356)
    cal_x = 122
    cal_w = W - 244
    c.text(cal_x, 964, MONTHS_TITLE[month - 1], 54, ink, font='italic', align='left')
    c.text(cal_x + cal_w, 960, str(YEAR), 32, persim, font='serif', align='right', tracking=3.0)
    c.line(cal_x, 984, cal_x + cal_w, 984, c.mix(mauve, paper, 0.55), 1.0)

    col_w = cal_w / 7.0
    dow_y = 1018
    for col, label in enumerate(c.headings(DOW_SHORT)):
        cx_col = cal_x + (col + 0.5) * col_w
        c.text(cx_col, dow_y, label, 11.5, persim if c.weekday(col) >= 5 else mauve, font='sans', align='center', tracking=2.2)

    g_top = 1038
    g_h = 314
    row_h = g_h / 6.0
    weeks = c.weeks(month)
    for r, wk in enumerate(weeks):
        for col, day_num in enumerate(wk):
            if not day_num:
                continue
            dcx = cal_x + (col + 0.5) * col_w
            dcy = g_top + (r + 0.5) * row_h
            c.day(date(YEAR, month, day_num), dcx, dcy)
            if c.weekday(col) == 6:
                c.circle(dcx, dcy + 19.5, 2.2, persim)
            num_col = persim if c.weekday(col) >= 5 else ink
            c.text(dcx, dcy + 8.5, str(day_num), 24, num_col, font='serif', align='center')


# ---------------------------------------------------------------------------
# DESIGN 4: RIDGE PANORAMA (Monthly, Landscape 1414 x 1000, 31-DAY LINEAR)
# Widescreen alpine-tarn alpenglow woodcut + horizontal 31-day linear strip
# ---------------------------------------------------------------------------

def _draw_ridge_panorama(c, month):
    W, H = c.w, c.h  # 1414 x 1000
    paper, ink, sienna, cedar, gold = c.colors
    rng = random.Random(6400 + month * 59)

    px, py, pw, ph = 46, 44, 1322, 588
    p_bot = py + ph
    tarn_y = py + ph * 0.61

    sun_t = (month - 1) / 11.0
    sun_x = px + pw * (0.16 + 0.68 * sun_t)
    sun_y = py + ph * (0.28 - 0.10 * math.sin(sun_t * math.pi))
    sun_left = sun_x < px + pw * 0.50

    season = (month % 12) // 3
    if season == 0:
        sky_stops = [(0.0, c.mix(ink, cedar, 0.35)), (0.45, c.mix(cedar, paper, 0.58)), (1.0, c.mix(gold, paper, 0.42))]
        lit_rock = c.mix(paper, sienna, 0.24)
        sh_rock = ink
        tarn_top = c.mix(cedar, paper, 0.45)
        tarn_bot = ink
        snow_f = 0.42 if month in (1, 2) else 0.34
    elif season == 1:
        sky_stops = [(0.0, c.mix(cedar, paper, 0.38)), (0.50, c.mix(gold, paper, 0.54)), (1.0, paper)]
        lit_rock = c.mix(gold, paper, 0.32)
        sh_rock = c.mix(ink, cedar, 0.36)
        tarn_top = c.mix(cedar, paper, 0.25)
        tarn_bot = c.mix(ink, cedar, 0.45)
        snow_f = 0.28 if month == 3 else (0.18 if month == 4 else 0.08)
    elif season == 2:
        sky_stops = [(0.0, cedar), (0.46, c.mix(cedar, paper, 0.42)), (1.0, c.mix(gold, paper, 0.26))]
        lit_rock = c.mix(sienna, gold, 0.48)
        sh_rock = ink
        tarn_top = c.mix(cedar, gold, 0.18)
        tarn_bot = ink
        snow_f = 0.0
    else:
        sky_stops = [(0.0, ink), (0.38, c.mix(sienna, ink, 0.36)), (0.76, sienna), (1.0, gold)]
        lit_rock = gold
        sh_rock = c.mix(ink, sienna, 0.20)
        tarn_top = c.mix(sienna, gold, 0.45)
        tarn_bot = c.mix(ink, sienna, 0.22)
        snow_f = 0.0 if month in (9, 10) else 0.24

    # 1. Silky bokashi sky & soft-aura radiant sun
    _bokashi_gradient(c, px, py, pw, tarn_y - py + 10, sky_stops, bands=34)

    _soft_sun_glow(c, sun_x, sun_y, 38, gold, sky_stops[1][1], rings=4)
    c.circle(sun_x, sun_y, 38, paper if season != 3 else gold)

    _draw_woodblock_cloud(c, px + 95 + (month * 29) % 180, py + 114, 290, 48, paper, c.mix(sky_stops[1][1], paper, 0.45))
    _draw_woodblock_cloud(c, px + 880 - (month * 23) % 160, py + 130, 310, 52, paper, c.mix(sky_stops[1][1], paper, 0.45))

    # 2. Dramatic Asymmetric Craggy Alpine Range (NOT uniform pyramid triangles!)
    # Distant misty ridge silhouette spanning full widescreen width
    far_pts = []
    for k in range(36):
        t = k / 35.0
        fx = px - 12 + (pw + 24) * t
        fh = (128 + 52 * math.sin(t * 7.8 + 0.5)
              + 34 * math.cos(t * 17.5 + month * 0.2)
              + 14 * math.sin(t * 33.0))
        far_pts.append((fx, tarn_y - fh))
    c.path(_smooth_area_d(far_pts, tarn_y + 10, 0.18), c.mix(cedar, paper, 0.46))

    # Sculptural asymmetric alpine massifs of dramatically varied heights & craggy ridges
    peaks_spec = [
        # (x_left, apex_x, apex_y, x_right, seed)
        (px - 45, px + 230, py + 178, px + 510, 401),          # West shoulder peak
        (px + 250, px + 545, py + 84, px + 885, 402),          # Monumental Grand Horn (dominant!)
        (px + 665, px + 860, py + 148, px + 1100, 403),        # Mid-east twin spire
        (px + 945, px + 1185, py + 126, px + pw + 50, 404),    # Far-east alpine sentinel
    ]
    for bl, ax, ay, br, sd in peaks_spec:
        _draw_sculpted_peak(
            c, bl, ax, ay, br, tarn_y + 8,
            lit_rock, sh_rock, c.mix(lit_rock, sh_rock, 0.48), c.mix(sh_rock, lit_rock, 0.55),
            sun_left=sun_left, snow_col=(paper if snow_f > 0 else None), snow_frac=snow_f, seed=sd + month,
        )

    # Low wooded foothill apron & valley mist band softening the mountain base
    _draw_mist_band(c, px + 140, tarn_y - 26, 460, 26, c.mix(paper, sky_stops[-1][1], 0.45))
    _draw_mist_band(c, px + 760, tarn_y - 22, 420, 24, c.mix(paper, sky_stops[-1][1], 0.45))
    apron = [
        (px - 10, tarn_y - 42), (px + 185, tarn_y - 26), (px + 390, tarn_y - 48),
        (px + 620, tarn_y - 18), (px + 865, tarn_y - 38), (px + 1120, tarn_y - 22),
        (px + pw + 10, tarn_y - 44),
    ]
    c.path(_smooth_area_d(apron, tarn_y + 8, 0.25), c.mix(cedar, ink, 0.48))

    # 3. Mirrored Alpine Tarn (silky bokashi + muted jagged reflections + ripples)
    tarn_h = p_bot - tarn_y
    _bokashi_gradient(c, px, tarn_y, pw, tarn_h, [
        (0.0, tarn_top),
        (0.45, c.mix(tarn_top, tarn_bot, 0.45)),
        (1.0, tarn_bot),
    ], bands=26)

    for bl, ax, ay, br, _ in peaks_spec:
        rh = (tarn_y - ay) * 0.64
        c.poly([(bl + 36, tarn_y), (ax, min(p_bot - 8, tarn_y + rh)), (br - 36, tarn_y)],
               c.mix(sh_rock, tarn_top, 0.58))

    ripples = []
    for k in range(36):
        t = (k + 0.5) / 36.0
        ry = tarn_y + 6 + (tarn_h - 14) * (t ** 1.16)
        rx1 = px + rng.uniform(14, pw - 260)
        rx2 = rx1 + rng.uniform(90, 260)
        ripples.append(_gouge_spindle(rx1, ry, min(px + pw - 16, rx2), ry, 0.9 + 1.0 * t))
    c.path(''.join(ripples), c.mix(paper, tarn_top, 0.58))
    _draw_water_shimmer(c, sun_x, tarn_y + 8, p_bot - 14, 48, 175, c.mix(gold, paper, 0.25), rng, count=18)

    # 4. Wooded Tarn Islet, Drifting Wooden Canoe & Lush Foregrounds
    ix = px + pw * (0.64 if sun_left else 0.36)
    iy = tarn_y + tarn_h * 0.28
    c.poly([(ix - 96, iy + 8), (ix - 60, iy - 12), (ix + 25, iy - 14), (ix + 98, iy + 8), (ix + 65, iy + 15), (ix - 75, iy + 15)], ink)
    islet_trees = [
        _conifer_path(ix - 54 + k * 24, iy + 4, rng.uniform(36, 66), rng.uniform(20, 30), rng)
        for k in range(6)
    ]
    c.path(''.join(islet_trees), ink)
    c.path(_gouge_spindle(ix - 82, iy + 22, ix + 84, iy + 22, 3.0), c.mix(ink, tarn_top, 0.45))

    cx_boat = px + pw * (0.34 if sun_left else 0.66)
    cy_boat = tarn_y + tarn_h * 0.62
    c.path(
        f'M{_f(cx_boat - 36)} {_f(cy_boat - 4)}'
        f'Q{_f(cx_boat)} {_f(cy_boat + 3)} {_f(cx_boat + 36)} {_f(cy_boat - 4)}'
        f'Q{_f(cx_boat + 22)} {_f(cy_boat + 10)} {_f(cx_boat)} {_f(cy_boat + 10)}'
        f'Q{_f(cx_boat - 22)} {_f(cy_boat + 10)} {_f(cx_boat - 36)} {_f(cy_boat - 4)}Z',
        sienna, ink, 1.2,
    )
    c.circle(cx_boat - 3, cy_boat - 15, 4.5, ink)
    c.poly([(cx_boat - 9, cy_boat - 2), (cx_boat - 6, cy_boat - 11), (cx_boat + 2, cy_boat - 11), (cx_boat + 5, cy_boat - 2)], ink)
    c.line(cx_boat - 12, cy_boat - 8, cx_boat + 14, cy_boat + 12, ink, 1.8)
    c.path(
        _gouge_spindle(cx_boat - 95, cy_boat + 14, cx_boat - 28, cy_boat + 8, 1.4)
        + _gouge_spindle(cx_boat - 110, cy_boat + 22, cx_boat - 42, cy_boat + 14, 1.1)
        + _gouge_spindle(cx_boat - 24, cy_boat + 13, cx_boat + 44, cy_boat + 13, 1.3),
        c.mix(paper, gold, 0.35),
    )

    left_bluff = [(px - 10, p_bot - 134), (px + 130, p_bot - 108), (px + 275, p_bot - 50), (px + 375, p_bot + 10)]
    right_bluff = [(px + pw - 355, p_bot + 10), (px + pw - 240, p_bot - 52), (px + pw - 110, p_bot - 114), (px + pw + 10, p_bot - 138)]
    c.path(_smooth_area_d(left_bluff, p_bot + 10), ink)
    c.path(_smooth_area_d(right_bluff, p_bot + 10), ink)

    fg_pines, fg_larch, fg_rims = [], [], []
    fg_specs = [
        (px + 34, p_bot + 8, 260, 118, 1), (px + 94, p_bot + 10, 218, 98, 1),
        (px + 154, p_bot + 12, 184, 84, 1), (px + 214, p_bot + 18, 140, 64, 1),
        (px + 266, p_bot + 26, 102, 48, 1),
        (px + pw - 36, p_bot + 8, 268, 120, -1), (px + pw - 104, p_bot + 10, 215, 96, -1),
        (px + pw - 166, p_bot + 14, 174, 78, -1), (px + pw - 224, p_bot + 22, 126, 58, -1),
    ]
    for idx, (tx, ty, th, tw, rside) in enumerate(fg_specs):
        p = _conifer_path(tx, ty, th, tw, rng)
        if season == 3 and idx in (1, 6):
            fg_larch.append(p)
        else:
            fg_pines.append(p)
            fg_rims.append(_conifer_highlight_path(tx, ty, th, tw, rng, side=rside))
    c.path(''.join(fg_pines), ink)
    c.path(''.join(fg_rims), c.mix(cedar, gold, 0.35))
    if fg_larch:
        c.path(''.join(fg_larch), gold, ink, 1.1)

    _draw_birds(c, [
        (px + 410 + (month * 37) % 340, py + 108, 20, -6, 1.0),
        (px + 452 + (month * 37) % 340, py + 130, 15, -10, 0.8),
        (px + 372 + (month * 37) % 340, py + 136, 13, -4, 1.1),
    ], ink)

    # 5. Clean widescreen print mat & border
    _mask_rect_plate(c, px, py, pw, ph, paper)
    c.rect(px, py, pw, ph, None, ink, 2.8)
    c.rect(px + 5, py + 5, pw - 10, ph - 10, None, c.mix(cedar, paper, 0.48), 0.9)

    # 6. Month Header & 31-Day Horizontal Linear Calendar Strip (y = 662..954)
    c.text(px, 712, MONTHS_UPPER[month - 1], 52, ink, font='narrow', align='left', tracking=3.0)
    c.text(px + pw, 710, str(YEAR), 42, sienna, font='narrow', align='right', tracking=2.0)
    c.line(px, 728, px + pw, 728, ink, 2.2)

    strip_top, strip_bot = 740, 954
    strip_h = strip_bot - strip_top
    col_w = pw / 31.0
    n_days = calendar.monthrange(YEAR, month)[1]
    dow_band_h, num_band_h = 30, 42
    c.rect(px, strip_top, col_w * n_days, dow_band_h, c.mix(cedar, paper, 0.86))

    for d_num in range(1, n_days + 1):
        dt_obj = date(YEAR, month, d_num)
        wd = dt_obj.weekday()
        x0 = px + (d_num - 1) * col_w
        cx_d = x0 + col_w * 0.5
        cy_d = strip_top + dow_band_h + num_band_h * 0.5
        c.day(dt_obj, cx_d, cy_d)

        if wd >= 5:
            c.rect(x0, strip_top, col_w, strip_h, c.mix(sienna, paper, 0.88))
            c.rect(x0, strip_top, col_w, 4.5, sienna)
        elif wd == getattr(c, 'first', 0):
            c.rect(x0, strip_top, col_w, 4.5, cedar)

        c.text(cx_d, strip_top + 21, DOW_ONE[wd], 12.5, sienna if wd >= 5 else cedar, font='bold', align='center')
        c.text(cx_d, strip_top + dow_band_h + 29, str(d_num), 21, sienna if wd >= 5 else ink, font='bold', align='center')

        for ty in (strip_top + dow_band_h + num_band_h + 36,
                   strip_top + dow_band_h + num_band_h + 72,
                   strip_top + dow_band_h + num_band_h + 108):
            c.line(x0 + 5, ty, x0 + col_w - 5, ty, c.mix(ink, paper, 0.88), 0.7)

        if d_num > 1:
            is_wk_start = (wd == getattr(c, 'first', 0))
            c.line(x0, strip_top, x0, strip_bot, ink if is_wk_start else c.mix(ink, paper, 0.78), 2.0 if is_wk_start else 0.8)

    used_w = col_w * n_days
    c.rect(px, strip_top, used_w, strip_h, None, ink, 1.6)
    c.line(px, strip_top + dow_band_h, px + used_w, strip_top + dow_band_h, ink, 1.0)
    c.line(px, strip_top + dow_band_h + num_band_h, px + used_w, strip_top + dow_band_h + num_band_h, c.mix(ink, paper, 0.65), 0.9)
    if n_days < 31:
        c.line(px + used_w, strip_bot, px + pw, strip_bot, c.mix(ink, paper, 0.76), 1.0)


# ---------------------------------------------------------------------------
# DESIGN 5: FOUR SEASONS FRIEZE (Annual 2027, Landscape 1414 x 1000)
# Continuous 4-season panoramic woodcut frieze over 4 seasonal columns x 3 months
# ---------------------------------------------------------------------------

def _draw_four_seasons_frieze(c):
    W, H = c.w, c.h  # 1414 x 1000
    paper, ink, rust, slate, ochre = c.colors
    rng = random.Random(2027)

    mx = 42
    mw = W - 84  # 1330
    fy, fh = 76, 312
    f_bot = fy + fh
    col_gap = 26
    pw = (mw - 3 * col_gap) / 4.0  # 313.0 — exact match with 4 seasonal columns below
    pxs = [mx + k * (pw + col_gap) for k in range(4)]
    horizon_y = fy + 224  # Shared continuous horizon across all 4 polyptych panels

    # --- PANEL 0: WINTER (Snowy Alpine Peaks, Crescent Moon & Frozen Tarn) ---
    q1 = pxs[0]
    _bokashi_gradient(c, q1, fy, pw, horizon_y - fy + 16, [
        (0.0, c.mix(ink, slate, 0.24)),
        (0.52, slate),
        (1.0, c.mix(slate, paper, 0.62)),
    ], bands=24)
    _arc_gouge_strokes(q1 + 92, fy + 74, [30, 44, 58, 72], c.mix(paper, slate, 0.50), c, rng, -180, 20, 24, 14, 1.2)
    _draw_moon_phase(c, q1 + 92, fy + 74, 20, paper, None, 0.80, -24)
    _draw_woodblock_cloud(c, q1 + 158, fy + 94, 142, 28, paper, c.mix(slate, paper, 0.52))
    _draw_sculpted_peak(
        c, q1 - 24, q1 + 66, fy + 130, q1 + 178, horizon_y + 18,
        paper, slate, paper, slate, sun_left=True, seed=501,
    )
    _draw_sculpted_peak(
        c, q1 + 84, q1 + 210, fy + 94, q1 + pw + 34, horizon_y + 18,
        paper, slate, paper, slate, sun_left=True, seed=502,
    )
    _bokashi_gradient(c, q1, horizon_y + 6, pw, f_bot - (horizon_y + 6), [
        (0.0, c.mix(slate, paper, 0.45)),
        (1.0, c.mix(slate, ink, 0.22)),
    ], bands=10)
    ice_l = [_gouge_spindle(q1 + 84 + k * 24, horizon_y + 22 + k * 11, q1 + 166 + k * 22, horizon_y + 22 + k * 11, 1.2) for k in range(5)]
    c.path(''.join(ice_l), paper)
    w_trees = [_conifer_path(q1 + 18 + k * 23, f_bot + 6, rng.uniform(58, 108), rng.uniform(28, 42), rng) for k in range(5)]
    w_trees += [_conifer_path(q1 + 236 + k * 22, f_bot + 8, rng.uniform(48, 86), rng.uniform(24, 36), rng) for k in range(4)]
    c.path(''.join(w_trees), ink)
    snow = []
    for _ in range(24):
        sx = rng.uniform(q1 + 10, q1 + pw - 10)
        sy = rng.uniform(fy + 14, f_bot - 18)
        sr = rng.uniform(1.3, 2.5)
        snow.append(f'M{_f(sx - sr)} {_f(sy)}a{_f(sr)} {_f(sr)} 0 1 0 {_f(sr * 2)} 0a{_f(sr)} {_f(sr)} 0 1 0 {_f(-sr * 2)} 0Z')
    c.path(''.join(snow), paper)

    # --- PANEL 1: SPRING (Misty Terraced Hills, Dawn Sun & Sculpted Sakura Branch) ---
    q2 = pxs[1]
    _bokashi_gradient(c, q2, fy, pw, horizon_y - fy + 24, [
        (0.0, c.mix(slate, paper, 0.36)),
        (0.45, c.mix(ochre, paper, 0.62)),
        (0.82, c.mix(rust, paper, 0.72)),
        (1.0, paper),
    ], bands=24)
    _soft_sun_glow(c, q2 + 158, fy + 104, 24, ochre, c.mix(ochre, paper, 0.56), rings=3)
    c.circle(q2 + 158, fy + 104, 24, paper)
    _draw_woodblock_cloud(c, q2 + 18, fy + 82, 134, 26, paper, c.mix(ochre, paper, 0.55))
    sp_back = [
        (q2 - 14, horizon_y - 4), (q2 + 72, fy + 162), (q2 + 178, fy + 184),
        (q2 + 278, fy + 152), (q2 + pw + 14, horizon_y - 12),
    ]
    c.path(_smooth_area_d(sp_back, f_bot + 6), c.mix(ochre, paper, 0.36))
    _draw_mist_band(c, q2 - 16, horizon_y - 10, pw + 32, 26, c.mix(paper, ochre, 0.24))
    sp_front = [
        (q2 - 14, horizon_y + 26), (q2 + 88, horizon_y - 4), (q2 + 204, horizon_y + 16),
        (q2 + pw + 14, horizon_y - 10),
    ]
    c.path(_smooth_area_d(sp_front, f_bot + 6), ochre)
    sp_h = [_gouge_spindle(q2 + 150 + k * 24, horizon_y + 24 + (k % 3) * 14, q2 + 186 + k * 24, horizon_y + 20 + (k % 3) * 14, 1.3) for k in range(6)]
    c.path(''.join(sp_h), c.mix(ochre, paper, 0.45))
    br_d = (
        f'M{_f(q2 + 6)} {_f(f_bot + 6)}'
        f'C{_f(q2 + 44)} {_f(f_bot - 48)} {_f(q2 + 110)} {_f(f_bot - 84)} {_f(q2 + 194)} {_f(f_bot - 88)}'
        f'L{_f(q2 + 194)} {_f(f_bot - 82)}'
        f'C{_f(q2 + 114)} {_f(f_bot - 74)} {_f(q2 + 52)} {_f(f_bot - 38)} {_f(q2 + 20)} {_f(f_bot + 6)}Z'
    )
    c.path(br_d, ink)
    c.path(f'M{_f(q2 + 82)} {_f(f_bot - 66)}Q{_f(q2 + 108)} {_f(f_bot - 96)} {_f(q2 + 142)} {_f(f_bot - 102)}', None, ink, 2.2)
    sakura_col = c.mix(rust, paper, 0.54)
    sakura_hi = c.mix(rust, paper, 0.78)
    for bx, by, br, col in [
        (q2 + 68, f_bot - 52, 15, sakura_col), (q2 + 98, f_bot - 76, 17, sakura_hi),
        (q2 + 132, f_bot - 98, 15, sakura_col), (q2 + 152, f_bot - 82, 18, sakura_hi),
        (q2 + 186, f_bot - 86, 14, sakura_col), (q2 + 118, f_bot - 64, 13, sakura_col),
    ]:
        _draw_sakura_cluster(c, bx, by, br, col, rust)
    _draw_birds(c, [(q2 + 220, fy + 128, 15, -8, 1.0), (q2 + 252, fy + 144, 11, -5, 0.8)], ink)

    # --- PANEL 2: SUMMER (Radiant Sun, Coastal Pine Cliffs & Curling Ocean Swells) ---
    q3 = pxs[2]
    _bokashi_gradient(c, q3, fy, pw, horizon_y - fy + 10, [
        (0.0, slate),
        (0.48, c.mix(slate, paper, 0.42)),
        (1.0, c.mix(ochre, paper, 0.36)),
    ], bands=24)
    _arc_gouge_strokes(q3 + 162, fy + 76, [34, 48, 62], c.mix(paper, ochre, 0.34), c, rng, -180, 15, 22, 15, 1.25)
    _soft_sun_glow(c, q3 + 162, fy + 76, 24, ochre, c.mix(slate, paper, 0.40), rings=3)
    c.circle(q3 + 162, fy + 76, 24, c.mix(ochre, paper, 0.16))
    _draw_woodblock_cloud(c, q3 + 168, fy + 126, 140, 28, paper, c.mix(slate, paper, 0.56))
    _bokashi_gradient(c, q3, horizon_y - 4, pw, f_bot - (horizon_y - 4), [
        (0.0, slate),
        (1.0, c.mix(slate, ink, 0.42)),
    ], bands=12)
    c_left = [(q3 - 14, horizon_y - 16), (q3 + 28, horizon_y - 38), (q3 + 72, horizon_y - 26), (q3 + 114, horizon_y + 2)]
    c.path(_smooth_area_d(c_left, horizon_y + 12, 0.22), c.mix(slate, ink, 0.36))
    c_right = [(q3 + pw - 96, horizon_y + 2), (q3 + pw - 48, horizon_y - 34), (q3 + pw + 14, horizon_y - 22)]
    c.path(_smooth_area_d(c_right, horizon_y + 12, 0.22), c.mix(slate, ink, 0.28))
    c.path(_conifer_path(q3 + 32, horizon_y - 30, 36, 18, rng) + _conifer_path(q3 + 52, horizon_y - 24, 28, 15, rng), ink)
    _draw_hokusai_wave_band(c, q3 - 8, q3 + pw + 8, fy + 268, 62, c.mix(slate, ink, 0.28), paper, c.mix(paper, slate, 0.46), flip=1)
    s_rip = [_gouge_spindle(q3 + 18 + k * 44, f_bot - 16 - (k % 2) * 9, q3 + 74 + k * 44, f_bot - 16 - (k % 2) * 9, 1.4) for k in range(6)]
    c.path(''.join(s_rip), paper)
    _draw_birds(c, [(q3 + 76, fy + 118, 14, -10, 1.0), (q3 + 108, fy + 134, 11, -6, 0.8), (q3 + 238, fy + 112, 12, 6, 0.9)], ink)

    # --- PANEL 3: AUTUMN (Harvest Moon, Crimson Ridges & Winding Dusk River) ---
    q4 = pxs[3]
    _bokashi_gradient(c, q4, fy, pw, horizon_y - fy + 20, [
        (0.0, c.mix(ink, rust, 0.22)),
        (0.45, c.mix(rust, ochre, 0.38)),
        (0.84, c.mix(ochre, paper, 0.20)),
        (1.0, ochre),
    ], bands=24)
    _soft_sun_glow(c, q4 + 216, fy + 90, 28, paper, rust, rings=3)
    c.circle(q4 + 216, fy + 90, 28, c.mix(paper, ochre, 0.18))
    _draw_woodblock_cloud(c, q4 + 14, fy + 102, 144, 28, c.mix(paper, ochre, 0.22), c.mix(rust, ochre, 0.48))
    au_back = [
        (q4 - 14, horizon_y - 4), (q4 + 74, fy + 142), (q4 + 168, fy + 174),
        (q4 + 258, fy + 128), (q4 + pw + 14, fy + 168),
    ]
    c.path(_smooth_area_d(au_back, f_bot + 6), c.mix(rust, ink, 0.24))
    au_mid = [
        (q4 - 14, horizon_y + 26), (q4 + 86, horizon_y - 16), (q4 + 194, horizon_y + 12),
        (q4 + 292, horizon_y - 22), (q4 + pw + 14, horizon_y + 4),
    ]
    c.path(_smooth_area_d(au_mid, f_bot + 6), rust)
    au_hatch = []
    for k in range(15):
        ax = q4 + 12 + k * 20
        ay = horizon_y - 4 + (k % 3) * 15
        au_hatch.append(_gouge_spindle(ax, ay, ax + 24, ay + 18, 1.5))
    c.path(''.join(au_hatch), ochre)
    au_rv = (
        f'M{_f(q4 + 148)} {_f(horizon_y)}'
        f'Q{_f(q4 + 190)} {_f(horizon_y + 38)} {_f(q4 + 126)} {_f(f_bot + 6)}'
        f'L{_f(q4 + 208)} {_f(f_bot + 6)}'
        f'Q{_f(q4 + 226)} {_f(horizon_y + 38)} {_f(q4 + 172)} {_f(horizon_y)}Z'
    )
    c.path(au_rv, ink)
    _draw_water_shimmer(c, q4 + 168, horizon_y + 12, f_bot - 8, 18, 52, ochre, rng, count=8)
    au_trees = [_conifer_path(q4 + 234 + k * 22, f_bot + 8, rng.uniform(54, 96), rng.uniform(26, 38), rng) for k in range(4)]
    c.path(''.join(au_trees), ink)

    # 4. Crisp Polyptych Printmaker Mat (outer margins + 3 clean vertical panel gutters)
    _mask_rect_plate(c, mx, fy, mw, fh, paper)
    for k in range(3):
        c.rect(pxs[k] + pw, fy - 2, col_gap, fh + 4, paper)
    for px_i in pxs:
        c.rect(px_i, fy, pw, fh, None, ink, 2.2)
        c.rect(px_i + 4.5, fy + 4.5, pw - 9, fh - 9, None, c.mix(ink, paper, 0.60), 0.8)

    # 5. Crisp Top Masthead (drawn AFTER mat mask so it stands razor-sharp)
    c.text(mx, 61, '2027', 34, ink, font='serif', align='left', tracking=4.0)
    c.line(mx + 124, 51, mx + mw, 51, c.mix(ink, paper, 0.72), 1.0)
    c.line(mx + 124, 55, mx + mw, 55, rust, 0.7)

    # 6. Four Seasonal Columns x 3 Months Annual 2027 Matrix (y = 412..960)
    seasons_meta = [
        ('WINTER', slate, (1, 2, 3)),
        ('SPRING', ochre, (4, 5, 6)),
        ('SUMMER', slate, (7, 8, 9)),
        ('AUTUMN', rust, (10, 11, 12)),
    ]
    col_w = pw
    sec_top = 412
    months_top = 442
    months_bot = 960
    row_gap = 16
    m_block_h = (months_bot - months_top - 2 * row_gap) / 3.0

    for s_idx, (s_name, s_col, m_list) in enumerate(seasons_meta):
        sx = pxs[s_idx]
        c.text(sx, sec_top + 16, s_name, 13.5, s_col, font='bold', align='left', tracking=3.0)
        c.line(sx, sec_top + 23, sx + col_w, sec_top + 23, s_col, 1.8)

        for m_pos, m in enumerate(m_list):
            my = months_top + m_pos * (m_block_h + row_gap)
            c.text(sx, my + 16, MONTHS_UPPER[m - 1], 14, ink, font='bold', align='left', tracking=1.6)
            c.text(sx + col_w, my + 16, f'{m:02d}', 12, s_col, font='mono', align='right')
            c.line(sx, my + 22, sx + col_w, my + 22, c.mix(ink, paper, 0.78), 0.9)

            dw = col_w / 7.0
            for wd_i, ch in enumerate(c.headings(DOW_ONE)):
                c.text(sx + (wd_i + 0.5) * dw, my + 37, ch, 9.5, rust if c.weekday(wd_i) >= 5 else c.mix(ink, paper, 0.42), font='mono', align='center')

            d_top = my + 43
            d_rh = (m_block_h - 43) / 6.0
            weeks = c.weeks(m)
            for r, wk in enumerate(weeks):
                for wd_i, day_num in enumerate(wk):
                    if not day_num:
                        continue
                    dcx = sx + (wd_i + 0.5) * dw
                    dcy = d_top + (r + 0.5) * d_rh
                    c.day(date(YEAR, m, day_num), dcx, dcy)
                    c.text(dcx, dcy + 4.8, str(day_num), 13.2, rust if c.weekday(wd_i) >= 5 else ink, font='bold' if c.weekday(wd_i) >= 5 else 'sans', align='center')


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def draw(c, i, month):
    if i == 0:
        _draw_shin_hanga_vista(c, month)
    elif i == 1:
        _draw_woodcut_timberline(c, month)
    elif i == 2:
        _draw_pelagic_nocturne(c, month)
    elif i == 3:
        _draw_dusk_archway(c, month)
    elif i == 4:
        _draw_ridge_panorama(c, month)
    elif i == 5:
        _draw_four_seasons_frieze(c)
    else:
        raise IndexError(f'Unknown landscape design index: {i}')
