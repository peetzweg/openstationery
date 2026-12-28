"""Edition 27 — Technical Drafting, Exploded Assemblies & Architectural Cutaways.

Five pure black-and-white CAD / Bauhaus / Vitra-inspired 2027 calendar posters
(3 evolving monthly series + 2 annual posters) built with fine technical linework,
DIN section hatching (Schraffur), dashed hidden lines, chain-dot axes, micro graphics,
and Inter / IBM Plex Mono typography:

  0. cantilever-study  — Cantilever Study     (month, P, 12 tubular-frame furniture plates)
  1. modular-rack      — Modular System       (month, L, 12 exploded modular shelving assemblies)
  2. optical-section   — Optical Cutaway      (month, P, 12 optical lens half-sections & iris blades)
  3. atelier-axon      — Domestic Axonometric (year,  P, exploded domestic studio cutaway & plan)
  4. turntable-draft   — Direct-Drive Deck    (year,  L, vertically exploded turntable & plan)
"""

from datetime import date
import calendar
import math

YEAR = 2027

MONTH_NAMES = [
    '', 'JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE',
    'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER',
]
MONTH_SHORT = [
    '', 'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
    'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC',
]
MONTH_INIT = ['', 'J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
WD_1 = ['M', 'T', 'W', 'T', 'F', 'S', 'S']
WD_2 = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU']
WD_3 = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']

DESIGNS = [
    (
        'cantilever-study',
        'Cantilever Study',
        'month',
        'P',
        ('ffffff', '111111', '111111', '666666', 'dedede'),
        'Twelve exploded tubular-steel furniture assemblies with section loupes, orthographic projections, and a ruled monthly grid.',
    ),
    (
        'modular-rack',
        'Modular System',
        'month',
        'L',
        ('fafaf8', '121212', '121212', '626260', 'dcdcd8'),
        'Twelve evolving exploded modular shelving configurations with ball-joint cutaways, micro-perforated panels, and Swiss typography.',
    ),
    (
        'optical-section',
        'Optical Cutaway',
        'month',
        'P',
        ('ffffff', '0f0f0f', '0f0f0f', '686868', 'e2e2e2'),
        'Twelve exploded precision lens half-sections with optical glass hatching, ray paths, evolving iris blades, and a crosshair grid.',
    ),
    (
        'atelier-axon',
        'Domestic Axonometric',
        'year',
        'P',
        ('fbfbf9', '111111', '111111', '60605e', 'd9d9d5'),
        'An exploded axonometric cutaway of a modernist studio residence and courtyard paired with a 2D floor plan and 4x3 annual matrix.',
    ),
    (
        'turntable-draft',
        'Direct-Drive Deck',
        'year',
        'L',
        ('f9f9f7', '101010', '101010', '646462', 'dadad6'),
        'A vertically exploded direct-drive turntable assembly with stator coils, tonearm gimbal, plan view, and a 3x4 annual calendar.',
    ),
]


# ===========================================================================
# 1. Calendar & numeric helpers
# ===========================================================================

def _f(v):
    return f'{v:.3f}'.rstrip('0').rstrip('.')


def _month_days(month):
    return calendar.monthrange(YEAR, month)[1]


def _iso_week(month, day):
    return date(YEAR, month, day).isocalendar()[1]


def _day_of_year(month, day):
    return (date(YEAR, month, day) - date(YEAR, 1, 1)).days + 1


# ===========================================================================
# 2. CAD / DIN Drafting Primitives (Paths, Dashes, Schraffur, Micro Patterns)
# ===========================================================================

def _polyline_d(pts, close=False):
    if len(pts) < 2:
        return ''
    parts = [f'M{_f(pts[0][0])} {_f(pts[0][1])}']
    for x, y in pts[1:]:
        parts.append(f'L{_f(x)} {_f(y)}')
    if close:
        parts.append('Z')
    return ''.join(parts)


def _stroke_polyline(c, pts, color, sw=1.0, close=False, fill=None):
    d = _polyline_d(pts, close=close)
    if d:
        c.path(d, fill, color, sw)


def _dashed_segments_d(segments, pattern):
    """Build one SVG path string applying a repeating [on, off, ...] dash pattern."""
    out = []
    plen = len(pattern)
    for x1, y1, x2, y2 in segments:
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist < 1e-4:
            continue
        ux, uy = dx / dist, dy / dist
        pos = 0.0
        idx = 0
        while pos < dist - 1e-4:
            seg = pattern[idx % plen]
            nxt = min(dist, pos + seg)
            if idx % 2 == 0 and nxt - pos > 1e-3:
                ax, ay = x1 + ux * pos, y1 + uy * pos
                bx, by = x1 + ux * nxt, y1 + uy * nxt
                out.append(f'M{_f(ax)} {_f(ay)}L{_f(bx)} {_f(by)}')
            pos = nxt
            idx += 1
    return ''.join(out)


def _dashed_line(c, x1, y1, x2, y2, color, sw=0.55, dash=5.0, gap=3.5):
    d = _dashed_segments_d([(x1, y1, x2, y2)], (dash, gap))
    if d:
        c.path(d, None, color, sw)


def _chain_line(c, x1, y1, x2, y2, color, sw=0.5, long_d=14.0, gap=3.2, dot=1.6):
    """DIN ISO 128 chain-dot centerline (long dash, gap, short dot, gap)."""
    d = _dashed_segments_d([(x1, y1, x2, y2)], (long_d, gap, dot, gap))
    if d:
        c.path(d, None, color, sw)


def _dotted_line(c, x1, y1, x2, y2, color, sw=0.5, dot=1.6, gap=2.8):
    d = _dashed_segments_d([(x1, y1, x2, y2)], (dot, gap))
    if d:
        c.path(d, None, color, sw)


def _dashed_polyline(c, pts, color, sw=0.55, dash=4.5, gap=3.0, close=False):
    segs = [(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1)]
    if close and len(pts) > 2:
        segs.append((pts[-1][0], pts[-1][1], pts[0][0], pts[0][1]))
    d = _dashed_segments_d(segs, (dash, gap))
    if d:
        c.path(d, None, color, sw)


def _hatch_poly(c, pts, angle_deg, spacing, color, sw=0.45, phase=0.0,
                double_offset=None, cross=False):
    """Exact scanline-clipped Schraffur hatching inside any 2D polygon."""
    if len(pts) < 3 or spacing <= 0.4:
        return
    angles = [angle_deg, angle_deg + 90.0] if cross else [angle_deg]
    all_cmds = []
    for ang in angles:
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        # Rotate polygon into hatch-aligned space (hatch lines become horizontal y = const)
        rpts = [(x * ca + y * sa, -x * sa + y * ca) for x, y in pts]
        ys = [p[1] for p in rpts]
        ymin, ymax = min(ys), max(ys)
        if ymax - ymin < 0.3:
            continue
        offsets = [0.0, double_offset] if double_offset else [0.0]
        n = len(rpts)
        y0 = math.floor((ymin - phase) / spacing) * spacing + phase
        y_cur = y0
        while y_cur <= ymax + spacing:
            for off in offsets:
                yy = y_cur + off
                if yy <= ymin + 1e-4 or yy >= ymax - 1e-4:
                    continue
                xs = []
                for k in range(n):
                    ax, ay = rpts[k]
                    bx, by = rpts[(k + 1) % n]
                    if (ay <= yy < by) or (by <= yy < ay):
                        t = (yy - ay) / (by - ay)
                        xs.append(ax + t * (bx - ax))
                if len(xs) < 2:
                    continue
                xs.sort()
                for k in range(0, len(xs) - 1, 2):
                    x_a, x_b = xs[k], xs[k + 1]
                    if x_b - x_a < 0.35:
                        continue
                    # Inverse rotate back to world space
                    wx1 = x_a * ca - yy * sa
                    wy1 = x_a * sa + yy * ca
                    wx2 = x_b * ca - yy * sa
                    wy2 = x_b * sa + yy * ca
                    all_cmds.append(f'M{_f(wx1)} {_f(wy1)}L{_f(wx2)} {_f(wy2)}')
            y_cur += spacing
    if all_cmds:
        c.path(''.join(all_cmds), None, color, sw)


def _hatch_rect(c, x, y, w, h, angle_deg, spacing, color, sw=0.45,
                double_offset=None, cross=False):
    if w <= 0 or h <= 0:
        return
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    _hatch_poly(c, pts, angle_deg, spacing, color, sw=sw,
                double_offset=double_offset, cross=cross)


def _circle_poly(cx, cy, r, steps=40):
    return [(cx + r * math.cos(2 * math.pi * k / steps),
             cy + r * math.sin(2 * math.pi * k / steps)) for k in range(steps)]


def _clip_poly_convex(subject, clip_poly):
    """Exact Sutherland-Hodgman clipping of a polygon against a CCW convex polygon."""
    if not subject or len(clip_poly) < 3:
        return []
    # Ensure clip_poly is CCW (positive signed area in standard math; in y-down screen space
    # cross > 0 means right-of-edge, so test area sign dynamically).
    area = sum(clip_poly[i][0] * clip_poly[(i + 1) % len(clip_poly)][1] -
               clip_poly[(i + 1) % len(clip_poly)][0] * clip_poly[i][1]
               for i in range(len(clip_poly)))
    sgn = 1.0 if area >= 0 else -1.0

    def inside(p, a, b):
        return sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= -1e-7

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-9:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    output = list(subject)
    n = len(clip_poly)
    for i in range(n):
        if not output:
            break
        a, b = clip_poly[i], clip_poly[(i + 1) % n]
        inp = output
        output = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def _draw_clipped_poly(c, pts, clip_poly, fill, stroke, sw, hatch=None):
    """Clip a polygon to a convex viewport (e.g. circular loupe), fill, hatch, and stroke."""
    cp = _clip_poly_convex(pts, clip_poly)
    if len(cp) < 3:
        return
    if fill is not None:
        c.poly(cp, fill, None, 0)
    if hatch:
        ang, sp, hcol, hsw, cross = hatch
        _hatch_poly(c, cp, ang, sp, hcol, sw=hsw, cross=cross)
    if stroke is not None and sw:
        c.poly(cp, None, stroke, sw)


def _point_in_poly(px, py, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        if ((ay > py) != (by > py)) and (px < (bx - ax) * (py - ay) / (by - ay + 1e-12) + ax):
            inside = not inside
    return inside


def _dot_pattern_quad(c, p0, p1, p2, p3, nu, nv, r, color, margin=0.10):
    """Draw a crisp micro-perforation dot matrix bilinearly mapped onto a quad."""
    cmds = []
    for iu in range(nu):
        u = margin + (1.0 - 2.0 * margin) * (iu + 0.5) / nu
        for iv in range(nv):
            v = margin + (1.0 - 2.0 * margin) * (iv + 0.5) / nv
            x = ((1 - u) * (1 - v) * p0[0] + u * (1 - v) * p1[0]
                 + u * v * p2[0] + (1 - u) * v * p3[0])
            y = ((1 - u) * (1 - v) * p0[1] + u * (1 - v) * p1[1]
                 + u * v * p2[1] + (1 - u) * v * p3[1])
            cmds.append(
                f'M{_f(x - r)} {_f(y)}A{_f(r)} {_f(r)} 0 1 0 {_f(x + r)} {_f(y)}'
                f'A{_f(r)} {_f(r)} 0 1 0 {_f(x - r)} {_f(y)}Z'
            )
    if cmds:
        c.path(''.join(cmds), color, None, 0)


def _weave_quad(c, p0, p1, p2, p3, nu, nv, color, sw=0.45, margin=0.06):
    """Crisp woven-cane / structural grid lines mapped bilinearly onto an isometric quad."""
    cmds = []
    for iu in range(nu + 1):
        u = margin + (1.0 - 2.0 * margin) * iu / max(1, nu)
        ax = (1 - u) * p0[0] + u * p1[0]
        ay = (1 - u) * p0[1] + u * p1[1]
        bx = (1 - u) * p3[0] + u * p2[0]
        by = (1 - u) * p3[1] + u * p2[1]
        # Inset along v
        sx = ax + margin * (bx - ax)
        sy = ay + margin * (by - ay)
        ex = ax + (1 - margin) * (bx - ax)
        ey = ay + (1 - margin) * (by - ay)
        cmds.append(f'M{_f(sx)} {_f(sy)}L{_f(ex)} {_f(ey)}')
    for iv in range(nv + 1):
        v = margin + (1.0 - 2.0 * margin) * iv / max(1, nv)
        ax = (1 - v) * p0[0] + v * p3[0]
        ay = (1 - v) * p0[1] + v * p3[1]
        bx = (1 - v) * p1[0] + v * p2[0]
        by = (1 - v) * p1[1] + v * p2[1]
        sx = ax + margin * (bx - ax)
        sy = ay + margin * (by - ay)
        ex = ax + (1 - margin) * (bx - ax)
        ey = ay + (1 - margin) * (by - ay)
        cmds.append(f'M{_f(sx)} {_f(sy)}L{_f(ex)} {_f(ey)}')
    if cmds:
        c.path(''.join(cmds), None, color, sw)


def _slats_quad(c, p0, p1, p2, p3, count, along_u, color, sw=0.55, margin=0.06):
    """Parallel slats/ribs mapped cleanly onto a quad."""
    cmds = []
    for i in range(1, count):
        t = margin + (1.0 - 2.0 * margin) * i / count
        if along_u:
            ax = (1 - t) * p0[0] + t * p1[0]
            ay = (1 - t) * p0[1] + t * p1[1]
            bx = (1 - t) * p3[0] + t * p2[0]
            by = (1 - t) * p3[1] + t * p2[1]
        else:
            ax = (1 - t) * p0[0] + t * p3[0]
            ay = (1 - t) * p0[1] + t * p3[1]
            bx = (1 - t) * p1[0] + t * p2[0]
            by = (1 - t) * p1[1] + t * p2[1]
        cmds.append(f'M{_f(ax)} {_f(ay)}L{_f(bx)} {_f(by)}')
    if cmds:
        c.path(''.join(cmds), None, color, sw)


def _glass_reflections_quad(c, p0, p1, p2, p3, color, sw=0.45):
    """Clean CAD diagonal glass reflection pair across a glazed panel."""
    def bilerp(u, v):
        return (
            (1 - u) * (1 - v) * p0[0] + u * (1 - v) * p1[0] + u * v * p2[0] + (1 - u) * v * p3[0],
            (1 - u) * (1 - v) * p0[1] + u * (1 - v) * p1[1] + u * v * p2[1] + (1 - u) * v * p3[1],
        )
    strokes = [
        (bilerp(0.18, 0.72), bilerp(0.56, 0.18)),
        (bilerp(0.26, 0.76), bilerp(0.64, 0.22)),
        (bilerp(0.58, 0.78), bilerp(0.82, 0.44)),
    ]
    cmds = [f'M{_f(a[0])} {_f(a[1])}L{_f(b[0])} {_f(b[1])}' for a, b in strokes]
    c.path(''.join(cmds), None, color, sw)


def _arrow_head(c, tip_x, tip_y, dx, dy, length=7.5, half_w=1.85, color='#111111'):
    """Sharp closed filled DIN 15-degree drafting arrowhead pointing along (dx, dy)."""
    mag = math.hypot(dx, dy)
    if mag < 1e-6:
        return
    ux, uy = dx / mag, dy / mag
    nx, ny = -uy, ux
    bx, by = tip_x - ux * length, tip_y - uy * length
    c.poly([
        (tip_x, tip_y),
        (bx + nx * half_w, by + ny * half_w),
        (bx - nx * half_w, by - ny * half_w),
    ], color, None, 0)


def _dim_line(c, x1, y1, x2, y2, offset, label, ink, paper, sw=0.55,
              font_size=7.5, gap=4.0, overshoot=5.0):
    """DIN dimension line with witness lines, closed arrows, and centered label."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 8.0:
        return
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux
    sign = 1.0 if offset >= 0 else -1.0
    ao = abs(offset)
    p1x, p1y = x1 + nx * offset, y1 + ny * offset
    p2x, p2y = x2 + nx * offset, y2 + ny * offset
    # Extension / witness lines
    e1sx, e1sy = x1 + nx * sign * gap, y1 + ny * sign * gap
    e1ex, e1ey = x1 + nx * sign * (ao + overshoot), y1 + ny * sign * (ao + overshoot)
    e2sx, e2sy = x2 + nx * sign * gap, y2 + ny * sign * gap
    e2ex, e2ey = x2 + nx * sign * (ao + overshoot), y2 + ny * sign * (ao + overshoot)
    c.path(
        f'M{_f(e1sx)} {_f(e1sy)}L{_f(e1ex)} {_f(e1ey)}'
        f'M{_f(e2sx)} {_f(e2sy)}L{_f(e2ex)} {_f(e2ey)}'
        f'M{_f(p1x)} {_f(p1y)}L{_f(p2x)} {_f(p2y)}',
        None, ink, sw
    )
    _arrow_head(c, p1x, p1y, -ux, -uy, length=7.0, half_w=1.65, color=ink)
    _arrow_head(c, p2x, p2y, ux, uy, length=7.0, half_w=1.65, color=ink)
    if label:
        mx, my = (p1x + p2x) * 0.5, (p1y + p2y) * 0.5
        ang = math.degrees(math.atan2(dy, dx))
        if ang > 90 or ang <= -90:
            ang += 180
        # Subtle white knockout behind label along the dimension line
        tw = c.width(label, font_size, 'mono', tracking=0.8) + 8.0
        th = font_size + 4.0
        # Draw knockout rectangle aligned to line
        ra = math.radians(ang)
        ca, sa = math.cos(ra), math.sin(ra)
        hw, hh = tw * 0.5, th * 0.5
        kpts = [
            (mx - hw * ca + hh * sa, my - hw * sa - hh * ca),
            (mx + hw * ca + hh * sa, my + hw * sa - hh * ca),
            (mx + hw * ca - hh * sa, my + hw * sa + hh * ca),
            (mx - hw * ca - hh * sa, my - hw * sa + hh * ca),
        ]
        c.poly(kpts, paper, None, 0)
        c.text(mx, my + font_size * 0.33, label, font_size, ink,
               font='mono', align='center', tracking=0.8, rotate=ang)


def _callout(c, tx, ty, ex, ey, lx, code, label, ink, paper, side='right',
             font_size=7.2, dot_r=1.8):
    """Technical assembly callout: target dot -> angled elbow -> landing shelf -> code + label."""
    c.path(f'M{_f(tx)} {_f(ty)}L{_f(ex)} {_f(ey)}L{_f(lx)} {_f(ey)}', None, ink, 0.55)
    c.circle(tx, ty, dot_r, ink, None, 0)
    if side == 'right':
        bx = lx + 3.5
        if code:
            cw = c.width(code, font_size, 'bold') + 6.0
            c.rect(bx, ey - 5.5, cw, 11.0, paper, ink, sw=0.55)
            c.text(bx + cw * 0.5, ey + 2.5, code, font_size, ink, font='bold', align='center')
            tx_lbl = bx + cw + 5.0
        else:
            tx_lbl = bx
        if label:
            c.text(tx_lbl, ey + 2.5, label, font_size, ink, font='mono', align='left', tracking=0.4)
    else:
        bx = lx - 3.5
        if code:
            cw = c.width(code, font_size, 'bold') + 6.0
            c.rect(bx - cw, ey - 5.5, cw, 11.0, paper, ink, sw=0.55)
            c.text(bx - cw * 0.5, ey + 2.5, code, font_size, ink, font='bold', align='center')
            tx_lbl = bx - cw - 5.0
        else:
            tx_lbl = bx
        if label:
            c.text(tx_lbl, ey + 2.5, label, font_size, ink, font='mono', align='right', tracking=0.4)


def _din_projection_symbol(c, cx, cy, s, ink):
    """Authentic ISO/DIN First-Angle Projection symbol (truncated cone + concentric circles)."""
    # Left: truncated cone
    x0, x1 = cx - s * 1.35, cx - s * 0.25
    h0, h1 = s * 0.28, s * 0.52
    c.poly([(x0, cy - h0), (x1, cy - h1), (x1, cy + h1), (x0, cy + h0)], None, ink, 0.7)
    # Right: concentric circles
    rcx = cx + s * 0.72
    c.circle(rcx, cy, h1, None, ink, 0.7)
    c.circle(rcx, cy, h0, None, ink, 0.7)
    # Chain-dot centerlines
    _chain_line(c, cx - s * 1.65, cy, cx + s * 1.48, cy, ink, sw=0.4, long_d=5.5, gap=1.8, dot=0.9)
    _chain_line(c, rcx, cy - s * 0.82, rcx, cy + s * 0.82, ink, sw=0.4, long_d=4.5, gap=1.8, dot=0.9)


def _elevation_marker(c, x, y, label, ink, paper, side='right'):
    """Architectural DIN level datum triangle (half filled black, half white) + label."""
    h = 6.2
    hw = 5.0
    # Left half filled, right half open
    c.poly([(x, y), (x - hw, y - h), (x, y - h)], ink, ink, 0.55)
    c.poly([(x, y), (x, y - h), (x + hw, y - h)], paper, ink, 0.55)
    if side == 'right':
        c.line(x - hw - 2, y, x + 58, y, ink, 0.55)
        c.text(x + 9, y - 3.5, label, 6.8, ink, font='mono', align='left', tracking=0.4)
    else:
        c.line(x - 58, y, x + hw + 2, y, ink, 0.55)
        c.text(x - 9, y - 3.5, label, 6.8, ink, font='mono', align='right', tracking=0.4)


def _din_sheet_frame(c, x0, y0, x1, y1, ink, mid, zones_x=4, zones_y=6):
    """Minimal Vitra/DIN architectural sheet border with fine zone tick indices."""
    c.rect(x0, y0, x1 - x0, y1 - y0, None, ink, sw=0.85)
    # Tiny exterior registration ticks & zone letters/numbers
    tlen = 5.0
    w, h = x1 - x0, y1 - y0
    cmds = []
    for k in range(1, zones_x):
        xx = x0 + w * k / zones_x
        cmds.append(f'M{_f(xx)} {_f(y0 - tlen)}L{_f(xx)} {_f(y0)}')
        cmds.append(f'M{_f(xx)} {_f(y1)}L{_f(xx)} {_f(y1 + tlen)}')
    for k in range(1, zones_y):
        yy = y0 + h * k / zones_y
        cmds.append(f'M{_f(x0 - tlen)} {_f(yy)}L{_f(x0)} {_f(yy)}')
        cmds.append(f'M{_f(x1)} {_f(yy)}L{_f(x1 + tlen)} {_f(yy)}')
    # Center alignment notches
    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    cmds.extend([
        f'M{_f(mx)} {_f(y0 - 7)}L{_f(mx)} {_f(y0 + 3)}',
        f'M{_f(mx)} {_f(y1 - 3)}L{_f(mx)} {_f(y1 + 7)}',
        f'M{_f(x0 - 7)} {_f(my)}L{_f(x0 + 3)} {_f(my)}',
        f'M{_f(x1 - 3)} {_f(my)}L{_f(x1 + 7)} {_f(my)}',
    ])
    c.path(''.join(cmds), None, mid, 0.5)
    for k in range(zones_x):
        xx = x0 + w * (k + 0.5) / zones_x
        lbl = str(k + 1)
        c.text(xx, y0 - 3.5, lbl, 6.2, mid, font='mono', align='center')
        c.text(xx, y1 + 8.5, lbl, 6.2, mid, font='mono', align='center')
    for k in range(zones_y):
        yy = y0 + h * (k + 0.5) / zones_y + 2.2
        lbl = chr(ord('A') + k)
        c.text(x0 - 6.5, yy, lbl, 6.2, mid, font='mono', align='center')
        c.text(x1 + 6.5, yy, lbl, 6.2, mid, font='mono', align='center')


# ===========================================================================
# 3. 3D Axonometric Camera & Technical Solid / Tube / Cylinder Geometry
# ===========================================================================

class IsoCam:
    """Orthographic 3D axonometric projector with depth sorting."""

    def __init__(self, ox, oy, scale=1.0, yaw_deg=42.0, elev_deg=32.0):
        self.ox = ox
        self.oy = oy
        self.scale = scale
        yr = math.radians(yaw_deg)
        er = math.radians(elev_deg)
        self.cy, self.sy = math.cos(yr), math.sin(yr)
        self.ce, self.se = math.cos(er), math.sin(er)

    def pt(self, x, y, z):
        xr = x * self.cy - y * self.sy
        yr = x * self.sy + y * self.cy
        sx = self.ox + self.scale * xr
        sy = self.oy - self.scale * (z * self.ce - yr * self.se)
        return (sx, sy)

    def depth(self, x, y, z):
        """Larger value = closer to viewer (draw back-to-front by ascending depth)."""
        yr = x * self.sy + y * self.cy
        return yr * self.ce + z * self.se

    def poly3(self, pts3):
        return [self.pt(x, y, z) for x, y, z in pts3]


def _fillet_3d(pts, radius, steps=8):
    """Round interior corners of a 3D polyline with exact circular-arc fillets."""
    if len(pts) < 3 or radius <= 0:
        return list(pts)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        v1 = (p0[0] - p1[0], p0[1] - p1[1], p0[2] - p1[2])
        v2 = (p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2])
        l1 = math.sqrt(v1[0] ** 2 + v1[1] ** 2 + v1[2] ** 2)
        l2 = math.sqrt(v2[0] ** 2 + v2[1] ** 2 + v2[2] ** 2)
        if l1 < 1e-5 or l2 < 1e-5:
            out.append(p1)
            continue
        u1 = (v1[0] / l1, v1[1] / l1, v1[2] / l1)
        u2 = (v2[0] / l2, v2[1] / l2, v2[2] / l2)
        dot = max(-0.999, min(0.999, u1[0] * u2[0] + u1[1] * u2[1] + u1[2] * u2[2]))
        ang = math.acos(dot)
        if ang > math.pi - 0.05 or ang < 0.05:
            out.append(p1)
            continue
        tan_len = min(radius / math.tan(ang * 0.5), l1 * 0.44, l2 * 0.44)
        eff_r = tan_len * math.tan(ang * 0.5)
        t1 = (p1[0] + u1[0] * tan_len, p1[1] + u1[1] * tan_len, p1[2] + u1[2] * tan_len)
        t2 = (p1[0] + u2[0] * tan_len, p1[1] + u2[1] * tan_len, p1[2] + u2[2] * tan_len)
        # Bisector toward arc center
        bis = (u1[0] + u2[0], u1[1] + u2[1], u1[2] + u2[2])
        bl = math.sqrt(bis[0] ** 2 + bis[1] ** 2 + bis[2] ** 2)
        if bl < 1e-5:
            out.append(p1)
            continue
        bu = (bis[0] / bl, bis[1] / bl, bis[2] / bl)
        cdist = eff_r / math.sin(ang * 0.5)
        ctr = (p1[0] + bu[0] * cdist, p1[1] + bu[1] * cdist, p1[2] + bu[2] * cdist)
        e1 = (t1[0] - ctr[0], t1[1] - ctr[1], t1[2] - ctr[2])
        e2 = (t2[0] - ctr[0], t2[1] - ctr[1], t2[2] - ctr[2])
        # Build orthonormal frame in arc plane
        el1 = math.sqrt(e1[0] ** 2 + e1[1] ** 2 + e1[2] ** 2)
        if el1 < 1e-5:
            out.append(p1)
            continue
        a_axis = (e1[0] / el1, e1[1] / el1, e1[2] / el1)
        proj = e2[0] * a_axis[0] + e2[1] * a_axis[1] + e2[2] * a_axis[2]
        perp = (e2[0] - proj * a_axis[0], e2[1] - proj * a_axis[1], e2[2] - proj * a_axis[2])
        pl = math.sqrt(perp[0] ** 2 + perp[1] ** 2 + perp[2] ** 2)
        if pl < 1e-5:
            out.append(p1)
            continue
        b_axis = (perp[0] / pl, perp[1] / pl, perp[2] / pl)
        sweep = math.pi - ang
        for s in range(steps + 1):
            th = sweep * s / steps
            ct, st = math.cos(th), math.sin(th)
            out.append((
                ctr[0] + eff_r * (ct * a_axis[0] + st * b_axis[0]),
                ctr[1] + eff_r * (ct * a_axis[1] + st * b_axis[1]),
                ctr[2] + eff_r * (ct * a_axis[2] + st * b_axis[2]),
            ))
    out.append(pts[-1])
    return out


def _draw_tube_3d(c, cam, pts3, r_px, ink, paper, mid, sw=1.25,
                  cap_start=False, cap_end=False, centerline=False, shade_line=True):
    """Draw a crisp 3D bent steel tube with paper knockout, outer contours, and specular line."""
    if len(pts3) < 2:
        return
    p2 = [cam.pt(*p) for p in pts3]
    # Remove near-duplicate consecutive projected points
    clean = [p2[0]]
    for pt in p2[1:]:
        if math.hypot(pt[0] - clean[-1][0], pt[1] - clean[-1][1]) > 0.35:
            clean.append(pt)
    if len(clean) < 2:
        return
    left_pts, right_pts, hi_pts = [], [], []
    n = len(clean)
    for k in range(n):
        if k == 0:
            dx, dy = clean[1][0] - clean[0][0], clean[1][1] - clean[0][1]
        elif k == n - 1:
            dx, dy = clean[-1][0] - clean[-2][0], clean[-1][1] - clean[-2][1]
        else:
            d1x, d1y = clean[k][0] - clean[k - 1][0], clean[k][1] - clean[k - 1][1]
            d2x, d2y = clean[k + 1][0] - clean[k][0], clean[k + 1][1] - clean[k][1]
            l1 = math.hypot(d1x, d1y) or 1.0
            l2 = math.hypot(d2x, d2y) or 1.0
            dx, dy = d1x / l1 + d2x / l2, d1y / l1 + d2y / l2
        mag = math.hypot(dx, dy)
        if mag < 1e-5:
            nx, ny = 0.0, 1.0
        else:
            nx, ny = -dy / mag, dx / mag
        x, y = clean[k]
        left_pts.append((x + nx * r_px, y + ny * r_px))
        right_pts.append((x - nx * r_px, y - ny * r_px))
        hi_pts.append((x + nx * r_px * 0.42, y + ny * r_px * 0.42))
    # White paper fill ribbon knocks out any geometry behind the tube
    ribbon = left_pts + list(reversed(right_pts))
    c.poly(ribbon, paper, None, 0)
    # Crisp outer tube silhouettes
    _stroke_polyline(c, left_pts, ink, sw=sw)
    _stroke_polyline(c, right_pts, ink, sw=sw)
    # Fine CAD cylindrical curvature line along tube highlight
    if shade_line and r_px >= 2.2:
        _stroke_polyline(c, hi_pts, mid, sw=0.45)
    # Optional fine dashed tube axis centerline
    if centerline:
        _dashed_polyline(c, clean, mid, sw=0.38, dash=5.0, gap=3.5)
    # Optional open tube end ellipses showing hollow steel wall
    if cap_start:
        c.circle(clean[0][0], clean[0][1], r_px, paper, ink, sw=sw * 0.85)
        if r_px >= 2.6:
            c.circle(clean[0][0], clean[0][1], r_px * 0.52, None, ink, sw=0.55)
    if cap_end:
        c.circle(clean[-1][0], clean[-1][1], r_px, paper, ink, sw=sw * 0.85)
        if r_px >= 2.6:
            c.circle(clean[-1][0], clean[-1][1], r_px * 0.52, None, ink, sw=0.55)


def _draw_box_3d(c, cam, x0, y0, z0, dx, dy, dz, ink, paper, mid,
                 sw=1.1, top_hatch=None, front_hatch=None, side_hatch=None,
                 hidden=False, top_pattern=None, front_pattern=None, side_pattern=None):
    """Draw a 3D axis-aligned box with automatic face visibility, knockout, and hatching."""
    x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
    p = {
        '000': cam.pt(x0, y0, z0), '100': cam.pt(x1, y0, z0),
        '110': cam.pt(x1, y1, z0), '010': cam.pt(x0, y1, z0),
        '001': cam.pt(x0, y0, z1), '101': cam.pt(x1, y0, z1),
        '111': cam.pt(x1, y1, z1), '011': cam.pt(x0, y1, z1),
    }
    # Determine which vertical faces point toward camera (yaw in (0, 90): +X and +Y are front)
    # Use camera viewing vector: vx = sy*ce, vy = cy*ce, vz = se
    vx = cam.sy * cam.ce
    vy = cam.cy * cam.ce
    # X-normal face visible: +X if vx > 0 else -X
    x_face = [p['100'], p['110'], p['111'], p['101']] if vx >= 0 else [p['000'], p['010'], p['011'], p['001']]
    y_face = [p['010'], p['110'], p['111'], p['011']] if vy >= 0 else [p['000'], p['100'], p['101'], p['001']]
    t_face = [p['001'], p['101'], p['111'], p['011']]

    # Fill faces white to hide back geometry, apply optional Schraffur/patterns, then stroke
    faces = [
        (y_face, front_hatch, front_pattern),
        (x_face, side_hatch, side_pattern),
        (t_face, top_hatch, top_pattern),
    ]
    for fpts, hspec, pspec in faces:
        c.poly(fpts, paper, None, 0)
        if hspec:
            ang, sp, hcol, hsw, cross = hspec
            _hatch_poly(c, fpts, ang, sp, hcol, sw=hsw, cross=cross)
        if pspec:
            kind = pspec[0]
            if kind == 'dots':
                _, nu, nv, dr, dcol = pspec
                _dot_pattern_quad(c, fpts[0], fpts[1], fpts[2], fpts[3], nu, nv, dr, dcol)
            elif kind == 'weave':
                _, nu, nv, wcol, wsw = pspec
                _weave_quad(c, fpts[0], fpts[1], fpts[2], fpts[3], nu, nv, wcol, sw=wsw)
            elif kind == 'slats':
                _, cnt, along_u, scol, ssw = pspec
                _slats_quad(c, fpts[0], fpts[1], fpts[2], fpts[3], cnt, along_u, scol, sw=ssw)
            elif kind == 'glass':
                _, gcol, gsw = pspec
                _glass_reflections_quad(c, fpts[0], fpts[1], fpts[2], fpts[3], gcol, sw=gsw)
        c.poly(fpts, None, ink, sw)

    if hidden:
        # Draw rear hidden corner edges dashed
        bk = '000' if (vx >= 0 and vy >= 0) else '110'
        nbrs = ('100', '010', '001') if bk == '000' else ('010', '100', '111')
        segs = [(p[bk][0], p[bk][1], p[nb][0], p[nb][1]) for nb in nbrs]
        d = _dashed_segments_d(segs, (3.8, 2.8))
        if d:
            c.path(d, None, mid, 0.45)


def _draw_cylinder_3d(c, cam, cx, cy, z0, z1, r, ink, paper, mid,
                      sw=1.1, steps=56, shade_lines=True, top_rings=(),
                      strobe_ticks=0, top_hatch=None, hidden_base=False):
    """Draw a vertical 3D cylinder (platter, foot, knob, bearing) in exact axonometric projection."""
    bot = [cam.pt(cx + r * math.cos(2 * math.pi * k / steps),
                  cy + r * math.sin(2 * math.pi * k / steps), z0) for k in range(steps)]
    top = [cam.pt(cx + r * math.cos(2 * math.pi * k / steps),
                  cy + r * math.sin(2 * math.pi * k / steps), z1) for k in range(steps)]
    # Find leftmost and rightmost projected indices on the ellipse
    i_min = min(range(steps), key=lambda k: bot[k][0])
    i_max = max(range(steps), key=lambda k: bot[k][0])

    # Extract front arc (larger screen y = lower/closer side of ellipse)
    def arc_between(pts, a, b):
        arc1, arc2 = [], []
        k = a
        while True:
            arc1.append(pts[k])
            if k == b:
                break
            k = (k + 1) % steps
        k = a
        while True:
            arc2.append(pts[k])
            if k == b:
                break
            k = (k - 1) % steps
        m1 = sum(p[1] for p in arc1) / len(arc1)
        m2 = sum(p[1] for p in arc2) / len(arc2)
        return (arc1, arc2) if m1 >= m2 else (arc2, arc1)

    bot_front, bot_back = arc_between(bot, i_min, i_max)
    top_front, _ = arc_between(top, i_min, i_max)

    # Silhouette body polygon (white knockout)
    body = bot_front + list(reversed(top_front))
    c.poly(body, paper, None, 0)

    # Optional cylindrical parallel CAD shading lines (cosine-clustered near edges)
    if shade_lines and abs(z1 - z0) > 1e-3:
        cmds = []
        n_arc = len(bot_front)
        for frac in (0.04, 0.08, 0.13, 0.19, 0.81, 0.87, 0.92, 0.96):
            idx = max(1, min(n_arc - 2, int(round(frac * (n_arc - 1)))))
            bx, by = bot_front[idx]
            tx, ty = top_front[idx]
            cmds.append(f'M{_f(bx)} {_f(by)}L{_f(tx)} {_f(ty)}')
        if cmds:
            c.path(''.join(cmds), None, mid, 0.42)

    # Optional strobe / knurl tick belt around front vertical wall
    if strobe_ticks > 0 and abs(z1 - z0) > 1e-3:
        cmds = []
        n_arc = len(bot_front)
        step_k = max(1, n_arc // strobe_ticks)
        for idx in range(1, n_arc - 1, step_k):
            bx, by = bot_front[idx]
            tx, ty = top_front[idx]
            p1x, p1y = bx + 0.25 * (tx - bx), by + 0.25 * (ty - by)
            p2x, p2y = bx + 0.75 * (tx - bx), by + 0.75 * (ty - by)
            cmds.append(f'M{_f(p1x)} {_f(p1y)}L{_f(p2x)} {_f(p2y)}')
        if cmds:
            c.path(''.join(cmds), None, ink, 0.65)

    # Optional hidden back-base dashed arc
    if hidden_base:
        _dashed_polyline(c, bot_back, mid, sw=0.45, dash=3.5, gap=2.6)

    # Stroke side walls & lower front rim
    _stroke_polyline(c, bot_front, ink, sw=sw)
    c.line(bot[i_min][0], bot[i_min][1], top[i_min][0], top[i_min][1], ink, sw)
    c.line(bot[i_max][0], bot[i_max][1], top[i_max][0], top[i_max][1], ink, sw)

    # Top circular face
    c.poly(top, paper, None, 0)
    if top_hatch:
        ang, sp, hcol, hsw, cross = top_hatch
        _hatch_poly(c, top, ang, sp, hcol, sw=hsw, cross=cross)
    c.poly(top, None, ink, sw)

    # Concentric top rings (e.g., LP grooves, recess steps, center hole)
    for rr, rcol, rsw in top_rings:
        if rr <= 0:
            continue
        rpts = [cam.pt(cx + rr * math.cos(2 * math.pi * k / steps),
                       cy + rr * math.sin(2 * math.pi * k / steps), z1) for k in range(steps)]
        c.poly(rpts, None, rcol, rsw)


def _draw_bolt_3d(c, cam, cx, cy, z, ink, paper, scale_r=1.0):
    """Tiny precision hex-socket fastener floating along an exploded axis."""
    _draw_cylinder_3d(c, cam, cx, cy, z - 2.2 * scale_r, z, 0.75 * scale_r,
                      ink, paper, ink, sw=0.65, steps=18, shade_lines=False)
    _draw_cylinder_3d(c, cam, cx, cy, z, z + 1.1 * scale_r, 1.55 * scale_r,
                      ink, paper, ink, sw=0.75, steps=20, shade_lines=False)


# ===========================================================================
# 4. Calendar Grid Renderers (Mon-First, 2027, Pure B&W Swiss-Bauhaus)
# ===========================================================================

def _draw_monthly_grid_ruled(c, month, x0, y0, w, h, ink, paper, mid, light,
                             show_iso=True, compact=False):
    """Spacious Swiss-Bauhaus 6-row ruled calendar table with hatched weekend header."""
    weeks = c.weeks(month)
    iso_w = 40.0 if show_iso else 0.0
    gx = x0 + iso_w
    gw = w - iso_w
    col_w = gw / 7.0
    hdr_h = 26.0 if not compact else 22.0
    row_h = (h - hdr_h) / 6.0  # Fixed 6-week pitch across all 12 months

    # Weekend column header subtle 45° Schraffur
    for day in (5,6):
        _hatch_rect(c, gx + c.column(day)*col_w, y0, col_w, hdr_h, 45.0, 4.2, light, sw=0.45)

    # Top heavy rule + header bottom rule
    c.line(x0, y0, x0 + w, y0, ink, 1.45)
    c.line(x0, y0 + hdr_h, x0 + w, y0 + hdr_h, ink, 0.85)

    if show_iso:
        c.text(x0 + iso_w * 0.5 - 3, y0 + hdr_h * 0.65, 'WK', 7.5, mid,
               font='mono', align='center', tracking=0.8)
    wd_labels = WD_3 if col_w >= 80 else WD_2
    for col in range(7):
        cx = gx + col * col_w
        is_wknd = c.weekday(col) >= 5
        c.text(cx + 8, y0 + hdr_h * 0.65, wd_labels[c.weekday(col)], 8.2 if not compact else 7.6,
               ink if is_wknd else mid, font='bold' if is_wknd else 'mono',
               align='left', tracking=1.0)
        if col > 0:
            c.line(cx, y0, cx, y0 + hdr_h, light, 0.55)

    # 6 uniform week rows
    for r in range(6):
        ry = y0 + hdr_h + r * row_h
        c.line(x0, ry + row_h, x0 + w, ry + row_h, light if r < 5 else ink,
               0.6 if r < 5 else 1.0)
        if r >= len(weeks):
            continue
        wk = weeks[r]
        first_d = next((d for d in wk if d > 0), None)
        if show_iso and first_d is not None:
            wn = c.row_week(month,wk)
            c.text(x0 + iso_w * 0.5 - 3, ry + 18.0, f'{wn:02d}', 8.0, mid,
                   font='mono', align='center')
        for col, d in enumerate(wk):
            cx = gx + col * col_w
            # Delicate vertical tick marks at top of each cell (airy, boxless feel)
            if col > 0:
                c.line(cx, ry, cx, ry + 7.5, light, 0.55)
            if d == 0:
                continue
            is_wknd = c.weekday(col) >= 5
            if is_wknd:
                # Minimal refined corner notch / subtle top micro-bar for Sat/Sun
                c.line(cx + 4, ry + 2.2, cx + 22, ry + 2.2, ink, 1.4)
            num_sz = 17.5 if not compact else 14.5
            c.text(cx + 8, ry + (21.5 if not compact else 18.5), f'{d:02d}',
                   num_sz, ink, font='bold' if is_wknd else 'sans', align='left')
            # Tiny functional day-of-year index on large cells
            if col_w >= 88 and row_h >= 54:
                doy = _day_of_year(month, d)
                c.text(cx + col_w - 7, ry + 15.5, f'{doy:03d}', 6.2, mid,
                       font='mono', align='right')
            c.day(date(YEAR, month, d), cx + col_w * 0.5, ry + row_h * 0.5)


def _draw_monthly_grid_crosshair(c, month, x0, y0, w, h, ink, paper, mid, light):
    """Ultra-clean Vitra/CAD crosshair-node calendar grid (used in Optical Cutaway)."""
    weeks = c.weeks(month)
    iso_w = 42.0
    gx = x0 + iso_w
    gw = w - iso_w
    col_w = gw / 7.0
    hdr_h = 28.0
    row_h = (h - hdr_h) / 6.0

    # Top framing rule and header ticks
    c.line(x0, y0, x0 + w, y0, ink, 1.5)
    c.line(x0, y0 + hdr_h, x0 + w, y0 + hdr_h, ink, 0.7)

    # Fine stipple/hatch marker along weekend header strip
    for day in (5,6):
        _hatch_rect(c, gx + c.column(day)*col_w + 1, y0 + 2, col_w - 2, hdr_h - 4,
                -45.0, 4.0, light, sw=0.45)

    c.text(x0 + 4, y0 + 18.5, 'WEEK', 7.2, mid, font='mono', align='left', tracking=0.8)
    for col in range(7):
        cx = gx + col * col_w
        c.text(cx + col_w * 0.5, y0 + 18.5, WD_3[c.weekday(col)], 8.2,
               ink if c.weekday(col) >= 5 else mid, font='bold' if c.weekday(col) >= 5 else 'mono',
               align='center', tracking=1.1)

    # Precision crosshair nodes '+' at every grid intersection
    cross_cmds = []
    arm = 3.8
    for r in range(1, 7):
        ry = y0 + hdr_h + r * row_h
        for col in range(8):
            cx = gx + col * col_w
            cross_cmds.append(f'M{_f(cx - arm)} {_f(ry)}L{_f(cx + arm)} {_f(ry)}')
            if r < 6:
                cross_cmds.append(f'M{_f(cx)} {_f(ry - arm)}L{_f(cx)} {_f(ry + arm)}')
    c.path(''.join(cross_cmds), None, mid, 0.55)

    # Hairline horizontal baseline guides for each week
    for r in range(6):
        ry = y0 + hdr_h + r * row_h
        if r > 0:
            _dotted_line(c, gx, ry, gx + gw, ry, light, sw=0.45, dot=1.2, gap=3.8)
        if r >= len(weeks):
            continue
        wk = weeks[r]
        first_d = next((d for d in wk if d > 0), None)
        if first_d is not None:
            wn = c.row_week(month,wk)
            c.text(x0 + 4, ry + 23.0, f'W{wn:02d}', 8.0, mid, font='mono', align='left')
        for col, d in enumerate(wk):
            if d == 0:
                continue
            cx = gx + col * col_w
            is_wknd = c.weekday(col) >= 5
            if is_wknd:
                # Subtle micro frame brackets around weekend date numeral
                bx, by = cx + 8, ry + 7
                c.path(
                    f'M{_f(bx)} {_f(by + 5)}L{_f(bx)} {_f(by)}L{_f(bx + 5)} {_f(by)}'
                    f'M{_f(bx + 32)} {_f(by)}L{_f(bx + 37)} {_f(by)}L{_f(bx + 37)} {_f(by + 5)}',
                    None, ink, 0.65
                )
            c.text(cx + 12, ry + 25.0, f'{d:02d}', 18.0, ink,
                   font='bold' if is_wknd else 'sans', align='left')
            # Small subtle weekday vernier tick underneath each date
            c.line(cx + 12, ry + 32.0, cx + 26, ry + 32.0, light if not is_wknd else ink, 0.55)
            c.day(date(YEAR, month, d), cx + col_w * 0.5, ry + row_h * 0.5)

    c.line(x0, y0 + h, x0 + w, y0 + h, ink, 1.1)


def _draw_annual_matrix(c, x0, y0, w, h, cols, rows, ink, paper, mid, light,
                        gap_x=18.0, gap_y=16.0):
    """Crisp Swiss-Bauhaus annual calendar matrix (4x3 or 3x4) with 6-row uniform pitch."""
    bw = (w - (cols - 1) * gap_x) / cols
    bh = (h - (rows - 1) * gap_y) / rows
    hdr_h = 20.0
    wd_h = 15.0
    row_h = (bh - hdr_h - wd_h - 4.0) / 6.0
    col_w = bw / 7.0
    num_sz = min(11.4, row_h * 0.58, col_w * 0.44)

    for m in range(1, 13):
        idx = m - 1
        mc = idx % cols
        mr = idx // cols
        bx = x0 + mc * (bw + gap_x)
        by = y0 + mr * (bh + gap_y)

        # Month top rule & micro header
        c.line(bx, by, bx + bw, by, ink, 1.15)
        c.text(bx, by + 13.5, f'{m:02d}', 9.5, ink, font='bold', align='left')
        c.text(bx + 19, by + 13.5, MONTH_NAMES[m], 9.2, ink, font='bold',
               align='left', tracking=0.7)
        c.text(bx + bw, by + 13.0, f'{_month_days(m)}D', 6.8, mid,
               font='mono', align='right')

        # Weekday strip with subtle weekend hatched header swatch
        wy = by + hdr_h
        for day in (5,6):
            _hatch_rect(c, bx + c.column(day)*col_w, wy, col_w, wd_h - 2, 45.0, 3.2, light, sw=0.4)
        c.line(bx, wy, bx + bw, wy, light, 0.5)
        c.line(bx, wy + wd_h - 1, bx + bw, wy + wd_h - 1, ink, 0.55)
        for col in range(7):
            cx = bx + (col + 0.5) * col_w
            c.text(cx, wy + 10.2, WD_1[c.weekday(col)], 6.8, ink if c.weekday(col) >= 5 else mid,
                   font='bold' if c.weekday(col) >= 5 else 'mono', align='center')

        # 6 uniform week rows
        weeks = c.weeks(m)
        gy = wy + wd_h + 2.0
        for r, wk in enumerate(weeks):
            ry = gy + r * row_h
            if r > 0:
                c.line(bx, ry, bx + bw, ry, light, 0.35)
            for col, d in enumerate(wk):
                if d == 0:
                    continue
                cx = bx + (col + 0.5) * col_w
                cy = ry + row_h * 0.5
                is_wknd = c.weekday(col) >= 5
                if is_wknd:
                    # Crisp hairline underline / micro-bar distinguishing Sat/Sun in B&W
                    c.line(cx - col_w * 0.28, cy + num_sz * 0.56,
                           cx + col_w * 0.28, cy + num_sz * 0.56, ink, 0.7)
                c.text(cx, cy + num_sz * 0.34, str(d), num_sz,
                       ink, font='bold' if is_wknd else 'sans', align='center')
                c.day(date(YEAR, m, d), cx, cy)


# ===========================================================================
# 5. DESIGN 0: CANTILEVER STUDY (Month, Portrait, 1000 x 1414)
#    12 Iconic Bauhaus / Vitra Tubular-Steel Furniture Exploded Assemblies
# ===========================================================================

CHAIR_PLATES = [
    # (title, seat_style, back_style, has_arms, frame_type, detail_title, explode_z, yaw)
    ('SLED CANTILEVER',       'cane',    'cane',   False, 'sled',     'TUBE BEND SECTION',    24, 38),
    ('ARMCHAIR CANTILEVER',   'slats',   'slats',  True,  'arm_sled', 'ARMPAD SCREW JOINT',   26, 42),
    ('HIGH-BACK LOUNGE',      'ribs',    'bolster',False, 'lounge',   'SPRING FRAME RADIUS',  24, 36),
    ('MOLDED SHELL CHAIR',    'shell',   'shell',  False, 'sled',     'SHOCK MOUNT RIVET',    28, 44),
    ('STRAP CLUB CHAIR',      'straps',  'straps', True,  'cube',     'TUBE CLAMP & STRAP',   22, 40),
    ('DRAFTING STOOL',        'disc',    'low',    False, 'stool',    'FOOTRING COLLAR WELD', 26, 38),
    ('WIRE-LATTICE CHAIR',    'lattice', 'lattice',False, 'eiffel',   'WIRE CROSSING WELD',   26, 44),
    ('NESTING SIDE TABLES',   'solid',   'none',   False, 'nest',     'CORNER MITER & CAP',   28, 40),
    ('CANTILEVER DAYBED',     'slats',   'bolster',False, 'daybed',   'MID-SPAN TUBE SADDLE', 24, 36),
    ('FOLDING X-FRAME CHAIR', 'weave',   'weave',  False, 'xframe',   'SCISSOR PIVOT PIN',    25, 42),
    ('PERFORATED STACKER',    'dots',    'curved', False, 'stack',    'STACKING BUMPER CLIP', 26, 39),
    ('MASTER CANTILEVER',     'cane',    'slats',  True,  'arm_sled', 'BOLT & THREAD INSERT', 30, 41),
]


def _draw_chair_detail_loupe(c, cx, cy, r, month, title, ink, paper, mid, light):
    """Magnified circular engineering Detail A cutaway clipped cleanly to the loupe ring."""
    c.circle(cx, cy, r, paper, ink, sw=1.15)
    c.circle(cx, cy, r - 3.2, None, mid, sw=0.45)
    clip = _circle_poly(cx, cy, r - 3.6, steps=44)

    variant = (month - 1) % 4
    if variant == 0:
        # Cross-section of tubular steel wall + seat frame rail + clamping machine bolt
        rail = [(cx - r, cy - 30), (cx + r, cy - 30), (cx + r, cy - 11), (cx - r, cy - 11)]
        _draw_clipped_poly(c, rail, clip, paper, ink, 1.0, hatch=(-45.0, 4.2, mid, 0.45, False))
        outer = _circle_poly(cx, cy + 16, 26, steps=48)
        inner = _circle_poly(cx, cy + 16, 18, steps=48)
        _draw_clipped_poly(c, outer, clip, paper, ink, 1.15, hatch=(45.0, 3.6, ink, 0.45, False))
        _draw_clipped_poly(c, inner, clip, paper, ink, 0.95)
        # Clamping bolt & washer descending into tube wall
        _draw_clipped_poly(c, [(cx - 11, cy - 36), (cx + 11, cy - 36), (cx + 11, cy - 30), (cx - 11, cy - 30)],
                           clip, paper, ink, 0.9)
        _draw_clipped_poly(c, [(cx - 4.2, cy - 30), (cx + 4.2, cy - 30), (cx + 4.2, cy + 6), (cx - 4.2, cy + 6)],
                           clip, paper, ink, 0.85)
        for ty in range(-25, 4, 4):
            c.line(cx - 4.2, cy + ty, cx + 4.2, cy + ty + 1.5, ink, 0.45)
    elif variant == 1:
        # Armpad miter & recessed countersunk screw boss inside horizontal steel tube
        pad = [(cx - r, cy - 26), (cx + r, cy - 26), (cx + r, cy - 4), (cx - r, cy - 4)]
        _draw_clipped_poly(c, pad, clip, paper, ink, 1.05, hatch=(30.0, 4.0, mid, 0.45, False))
        # Upper & lower horizontal steel tube walls
        _draw_clipped_poly(c, [(cx - r, cy - 4), (cx + r, cy - 4), (cx + r, cy + 2), (cx - r, cy + 2)],
                           clip, paper, ink, 0.95, hatch=(-45.0, 3.3, ink, 0.45, False))
        _draw_clipped_poly(c, [(cx - r, cy + 18), (cx + r, cy + 18), (cx + r, cy + 24), (cx - r, cy + 24)],
                           clip, paper, ink, 0.95, hatch=(-45.0, 3.3, ink, 0.45, False))
        _draw_clipped_poly(c, [(cx - 8, cy + 24), (cx + 8, cy + 24), (cx + 3.6, cy + 17), (cx - 3.6, cy + 17)],
                           clip, paper, ink, 0.85)
        _draw_clipped_poly(c, [(cx - 3.6, cy - 16), (cx + 3.6, cy - 16), (cx + 3.6, cy + 17), (cx - 3.6, cy + 17)],
                           clip, paper, ink, 0.85)
    elif variant == 2:
        # Elastomer shock mount & curved shell rivet cutaway
        pts_sh = [
            (cx - r, cy - 16), (cx - 16, cy - 22), (cx + 16, cy - 22), (cx + r, cy - 16),
            (cx + r, cy - 7), (cx + 16, cy - 13), (cx - 16, cy - 13), (cx - r, cy - 7),
        ]
        _draw_clipped_poly(c, pts_sh, clip, paper, ink, 1.05, hatch=(45.0, 3.6, ink, 0.45, False))
        pad = [(cx - 18, cy - 13), (cx + 18, cy - 13), (cx + 22, cy + 8), (cx - 22, cy + 8)]
        _draw_clipped_poly(c, pad, clip, paper, ink, 0.95, hatch=(45.0, 4.0, mid, 0.45, True))
        _draw_clipped_poly(c, [(cx - r, cy + 8), (cx + r, cy + 8), (cx + r, cy + 24), (cx - r, cy + 24)],
                           clip, paper, ink, 1.05, hatch=(-45.0, 3.8, ink, 0.42, False))
        _draw_clipped_poly(c, [(cx - 4.2, cy - 15), (cx + 4.2, cy - 15), (cx + 4.2, cy + 24), (cx - 4.2, cy + 24)],
                           clip, paper, ink, 0.85)
    else:
        # Precision tubular elbow weld + floor glide clip insert
        outer_p = [(cx - r, cy + 1), (cx + 14, cy + 1), (cx + 14, cy - r),
                   (cx + 34, cy - r), (cx + 34, cy + 21), (cx - r, cy + 21)]
        inner_p = [(cx - r, cy + 7), (cx + 20, cy + 7), (cx + 20, cy - r),
                   (cx + 28, cy - r), (cx + 28, cy + 15), (cx - r, cy + 15)]
        _draw_clipped_poly(c, outer_p, clip, paper, ink, 1.1, hatch=(45.0, 3.5, ink, 0.45, False))
        _draw_clipped_poly(c, inner_p, clip, paper, ink, 0.85)
        glide = [(cx - 32, cy + 21), (cx + 8, cy + 21), (cx + 4, cy + 32), (cx - 28, cy + 32)]
        _draw_clipped_poly(c, glide, clip, paper, ink, 0.95, hatch=(-45.0, 3.8, mid, 0.45, True))

    # Center crosshairs & crisp outer loupe rim
    _chain_line(c, cx - r + 5, cy, cx + r - 5, cy, mid, sw=0.4, long_d=8, gap=2.5, dot=1.2)
    _chain_line(c, cx, cy - r + 5, cx, cy + r - 5, mid, sw=0.4, long_d=8, gap=2.5, dot=1.2)
    c.circle(cx, cy, r - 3.2, None, mid, sw=0.45)
    c.circle(cx, cy, r, None, ink, sw=1.2)
    c.text(cx, cy - r - 8, 'DETAIL A  /  SECTION', 7.2, ink, font='bold',
           align='center', tracking=0.8)
    c.text(cx, cy + r + 13, title, 6.8, mid, font='mono', align='center', tracking=0.4)


def _draw_chair_orthographics(c, x0, y0, w, h, frame_type, has_arms, ink, paper, mid, light):
    """Crisp miniature Front & Side orthographic elevations aligned on a ground datum."""
    c.line(x0, y0, x0 + w, y0, ink, 0.7)
    c.text(x0, y0 - 6, 'ORTHOGRAPHIC VIEWS', 7.2, ink, font='bold', tracking=0.8)
    gnd = y0 + h - 18
    c.line(x0, gnd, x0 + w, gnd, ink, 0.85)
    # Hatch small ground ticks below datum
    tcmds = [f'M{_f(x0 + k)} {_f(gnd)}L{_f(x0 + k - 3.5)} {_f(gnd + 4.5)}'
             for k in range(6, int(w), 9)]
    c.path(''.join(tcmds), None, mid, 0.45)

    fw = w * 0.46
    # Front elevation (left half)
    fcx = x0 + fw * 0.5
    _chain_line(c, fcx, y0 + 10, fcx, gnd + 2, mid, sw=0.4, long_d=7, gap=2.5, dot=1.2)
    if frame_type == 'nest':
        # Nested tables front view
        c.rect(fcx - 32, gnd - 56, 64, 56, None, ink, 1.1)
        c.rect(fcx - 32, gnd - 56, 64, 6, paper, ink, 0.9)
        c.rect(fcx - 24, gnd - 44, 48, 44, None, mid, 0.8)
        c.rect(fcx - 24, gnd - 44, 48, 5, paper, mid, 0.8)
    elif frame_type == 'stool':
        c.rect(fcx - 20, gnd - 78, 40, 8, paper, ink, 1.0)
        c.line(fcx - 16, gnd - 70, fcx - 24, gnd, ink, 1.1)
        c.line(fcx + 16, gnd - 70, fcx + 24, gnd, ink, 1.1)
        c.line(fcx - 21, gnd - 24, fcx + 21, gnd - 24, ink, 1.0)
    elif frame_type == 'daybed':
        c.rect(fcx - 36, gnd - 34, 72, 10, paper, ink, 1.0)
        c.line(fcx - 30, gnd - 24, fcx - 30, gnd, ink, 1.1)
        c.line(fcx + 30, gnd - 24, fcx + 30, gnd, ink, 1.1)
        c.circle(fcx - 22, gnd - 41, 7, paper, ink, 0.95)
    else:
        # Classic chair front elevation
        sw_ch = 50
        sh_ch = 44 if frame_type != 'lounge' else 36
        bh_ch = 84 if frame_type != 'lounge' else 76
        # Vertical tubular legs & uprights
        c.line(fcx - sw_ch * 0.5, gnd, fcx - sw_ch * 0.5, gnd - bh_ch, ink, 1.2)
        c.line(fcx + sw_ch * 0.5, gnd, fcx + sw_ch * 0.5, gnd - bh_ch, ink, 1.2)
        # Bottom sled rail
        c.line(fcx - sw_ch * 0.5, gnd - 2.5, fcx + sw_ch * 0.5, gnd - 2.5, ink, 1.1)
        # Seat bar
        c.rect(fcx - sw_ch * 0.5 - 2, gnd - sh_ch - 5, sw_ch + 4, 6, paper, ink, 0.95)
        # Backrest panel
        c.rect(fcx - sw_ch * 0.46, gnd - bh_ch + 4, sw_ch * 0.92, 24, paper, ink, 0.95)
        _hatch_rect(c, fcx - sw_ch * 0.46, gnd - bh_ch + 4, sw_ch * 0.92, 24, 45.0, 4.5, mid, 0.4)
        if has_arms:
            c.rect(fcx - sw_ch * 0.5 - 5, gnd - sh_ch - 22, 6, 4, paper, ink, 0.85)
            c.rect(fcx + sw_ch * 0.5 - 1, gnd - sh_ch - 22, 6, 4, paper, ink, 0.85)

    c.text(fcx, gnd + 14, 'FRONT', 6.5, mid, font='mono', align='center', tracking=0.6)

    # Side elevation (right half)
    scx = x0 + fw + (w - fw) * 0.52
    if frame_type == 'nest':
        c.rect(scx - 24, gnd - 56, 48, 6, paper, ink, 0.95)
        c.line(scx - 22, gnd - 50, scx - 22, gnd, ink, 1.15)
        c.line(scx + 22, gnd - 50, scx + 22, gnd, ink, 1.15)
        c.line(scx - 22, gnd - 2, scx + 22, gnd - 2, ink, 1.15)
    elif frame_type == 'stool':
        c.rect(scx - 20, gnd - 78, 40, 8, paper, ink, 1.0)
        c.line(scx - 14, gnd - 70, scx - 22, gnd, ink, 1.1)
        c.line(scx + 14, gnd - 70, scx + 22, gnd, ink, 1.1)
        c.line(scx - 19, gnd - 24, scx + 19, gnd - 24, ink, 1.0)
        _dashed_line(c, scx - 10, gnd - 70, scx - 10, gnd - 24, mid, 0.45, 3.0, 2.5)
    elif frame_type == 'xframe':
        c.line(scx - 22, gnd, scx + 22, gnd - 52, ink, 1.2)
        c.line(scx + 22, gnd, scx - 22, gnd - 80, ink, 1.2)
        c.line(scx - 16, gnd - 44, scx + 22, gnd - 46, ink, 1.0)
        c.circle(scx, gnd - 26, 2.5, paper, ink, 0.85)
    else:
        # Unmistakable S-profile cantilever silhouette in side view!
        sh = 44 if frame_type != 'lounge' else 36
        bh = 84 if frame_type != 'lounge' else 76
        lean = 10 if frame_type == 'lounge' else 4
        # Continuous cantilever S-tube path
        pts_s = [
            (scx + 24, gnd - 2), (scx - 22, gnd - 2),
            (scx - 22, gnd - sh), (scx + 18, gnd - sh),
            (scx + 18 + lean, gnd - bh),
        ]
        _stroke_polyline(c, pts_s, ink, sw=1.35)
        # Seat slab & back pad
        c.rect(scx - 23, gnd - sh - 5, 42, 5, paper, ink, 0.9)
        c.line(scx + 16 + lean * 0.65, gnd - sh - 16, scx + 19 + lean, gnd - bh + 2, ink, 2.0)
        if has_arms:
            c.path(f'M{_f(scx - 22)} {_f(gnd - sh)}L{_f(scx - 22)} {_f(gnd - sh - 20)}'
                   f'L{_f(scx + 19)} {_f(gnd - sh - 20)}', None, ink, 1.05)
        # Hidden horizontal projection lines linking front and side views
        _dotted_line(c, fcx + 28, gnd - sh, scx - 25, gnd - sh, light, 0.45, 1.5, 3.0)
        _dotted_line(c, fcx + 26, gnd - bh + 4, scx + 14, gnd - bh + 4, light, 0.45, 1.5, 3.0)

    c.text(scx, gnd + 14, 'SIDE', 6.5, mid, font='mono', align='center', tracking=0.6)


def draw_cantilever(c, month):
    W, H = c.w, c.h
    paper, ink, _, mid, light = c.colors
    title, seat_style, back_style, has_arms, ftype, detail_t, exp_z, yaw = CHAIR_PLATES[month - 1]

    # 1. Outer DIN architectural frame
    _din_sheet_frame(c, 42, 42, W - 42, H - 42, ink, mid, zones_x=4, zones_y=6)

    # 2. Top Vitra-Bauhaus typographic masthead
    c.text(64, 102, MONTH_NAMES[month], 40.0, ink, font='bold', tracking=1.6)
    c.text(65, 122, f'PLATE {month:02d} / 12   ·   {title}   ·   EXPLODED ASSEMBLY',
           8.2, mid, font='mono', tracking=0.8)

    # Right header: clean plate number + 2027 + day count
    c.text(W - 64, 98, f'{month:02d}', 40.0, ink, font='bold', align='right')
    c.line(W - 134, 62, W - 134, 122, ink, 0.75)
    c.text(W - 146, 82, '2027', 16.0, ink, font='bold', align='right', tracking=1.2)
    c.text(W - 146, 102, f'{_month_days(month)} DAYS', 8.0, mid, font='mono', align='right', tracking=0.6)
    c.text(W - 146, 118, f'{len(c.weeks(month))} WEEKS', 8.0, mid, font='mono', align='right', tracking=0.6)

    c.line(42, 138, W - 42, 138, ink, 0.9)

    # 3. Main Drafting Stage (y=138..905)
    # Right technical column divider
    col_x = 738
    c.line(col_x, 138, col_x, 905, light, 0.7)

    # Right column contents: Detail A Loupe + Orthographic views + Parts Key
    _draw_chair_detail_loupe(c, (col_x + W - 42) * 0.5, 258, 66, month, detail_t,
                             ink, paper, mid, light)
    _draw_chair_orthographics(c, col_x + 22, 392, W - 42 - col_x - 44, 146,
                              ftype, has_arms, ink, paper, mid, light)

    # DIN Projection symbol & functional Parts Legend
    py = 576
    c.line(col_x + 22, py, W - 64, py, ink, 0.75)
    c.text(col_x + 22, py + 18, 'PARTS INDEX', 7.5, ink, font='bold', tracking=0.9)
    _din_projection_symbol(c, W - 92, py + 15, 11.5, ink)

    parts_list = [
        ('01', 'BACKREST PANEL' if back_style != 'none' else 'UPPER TABLE TOP'),
        ('02', 'SEAT FRAME' if ftype != 'nest' else 'LOWER TABLE TOP'),
        ('03', 'TUBULAR FRAME'),
        ('04', 'ARMPAD PAIR' if has_arms else 'CROSS STRETCHER'),
        ('05', 'CLAMP FASTENERS'),
        ('06', 'FLOOR GLIDES'),
    ]
    for idx, (code, pname) in enumerate(parts_list):
        ly = py + 40 + idx * 23.5
        c.rect(col_x + 22, ly - 8.5, 19, 12, paper, ink, sw=0.55)
        c.text(col_x + 31.5, ly + 0.5, code, 6.8, ink, font='bold', align='center')
        c.text(col_x + 49, ly + 0.5, pname, 7.2, ink, font='mono', align='left', tracking=0.4)
        c.line(col_x + 22, ly + 8.0, W - 64, ly + 8.0, light, 0.4)

    # Drawing Legend key (Solid / Hidden / Axis / Section)
    ky = 774
    c.text(col_x + 22, ky, 'LINE CONVENTIONS', 7.0, ink, font='bold', tracking=0.8)
    legend_rows = [
        ('VISIBLE EDGE', 'solid'),
        ('HIDDEN / AXIS', 'dash'),
        ('CENTERLINE', 'chain'),
        ('SECTION HATCH', 'hatch'),
    ]
    for idx, (lname, lkind) in enumerate(legend_rows):
        ly = ky + 20 + idx * 20
        sx0, sx1 = col_x + 22, col_x + 62
        if lkind == 'solid':
            c.line(sx0, ly - 2.5, sx1, ly - 2.5, ink, 1.35)
        elif lkind == 'dash':
            _dashed_line(c, sx0, ly - 2.5, sx1, ly - 2.5, mid, 0.55, 4.0, 2.8)
        elif lkind == 'chain':
            _chain_line(c, sx0, ly - 2.5, sx1, ly - 2.5, mid, 0.5, 9.0, 2.5, 1.4)
        else:
            c.rect(sx0, ly - 7.5, sx1 - sx0, 9.5, paper, ink, 0.55)
            _hatch_rect(c, sx0, ly - 7.5, sx1 - sx0, 9.5, 45.0, 3.2, ink, 0.42)
        c.text(sx1 + 10, ly, lname, 6.6, mid, font='mono', align='left', tracking=0.4)

    # 4. HERO EXPLODED 3D AXONOMETRIC FURNITURE ILLUSTRATION (x=54..726, y=150..895)
    cam = IsoCam(ox=336, oy=644, scale=3.82, yaw_deg=yaw, elev_deg=29.0)

    # Subtle isometric floor reference crosshairs & ground datum plane
    g0, g1, g2, g3 = cam.poly3([(-38, -38, 0), (38, -38, 0), (38, 38, 0), (-38, 38, 0)])
    _dashed_polyline(c, [g0, g1, g2, g3], light, sw=0.5, dash=4.0, gap=4.0, close=True)
    # Isometric center axes on floor
    ax0, ax1 = cam.pt(-44, 0, 0), cam.pt(44, 0, 0)
    ay0, ay1 = cam.pt(0, -44, 0), cam.pt(0, 44, 0)
    _chain_line(c, ax0[0], ax0[1], ax1[0], ax1[1], light, sw=0.45, long_d=12, gap=3.5, dot=1.5)
    _chain_line(c, ay0[0], ay0[1], ay1[0], ay1[1], light, sw=0.45, long_d=12, gap=3.5, dot=1.5)

    # Geometry dimensions (in world units, Z = 0 is floor)
    if ftype == 'daybed':
        hw, hd, sh, bh = 36.0, 24.0, 32.0, 52.0
    elif ftype == 'nest':
        hw, hd, sh, bh = 28.0, 22.0, 48.0, 48.0
    elif ftype == 'stool':
        hw, hd, sh, bh = 18.0, 18.0, 62.0, 74.0
    elif ftype == 'lounge':
        hw, hd, sh, bh = 26.0, 28.0, 34.0, 76.0
    else:
        hw, hd, sh, bh = 24.0, 23.0, 43.0, 82.0

    # --- A. Floor glides dropped downward along dashed explosion trails ---
    glide_z = -13.0
    if ftype == 'stool':
        g_pos = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    else:
        g_pos = [(-hw, -hd * 0.72), (hw, -hd * 0.72), (-hw, hd * 0.72), (hw, hd * 0.72)]
    for gx, gy in sorted(g_pos, key=lambda p: cam.depth(p[0], p[1], glide_z)):
        p_top = cam.pt(gx, gy, 0.5)
        p_bot = cam.pt(gx, gy, glide_z + 1.8)
        _dotted_line(c, p_top[0], p_top[1], p_bot[0], p_bot[1], mid, sw=0.5, dot=1.8, gap=2.6)
        _draw_cylinder_3d(c, cam, gx, gy, glide_z, glide_z + 2.2, 2.3,
                          ink, paper, mid, sw=0.8, steps=20, shade_lines=False)

    # --- B. Main Tubular Steel Frame (depth-sorted left/right rails & stretchers) ---
    tube_r = 4.6 if ftype != 'eiffel' else 2.2
    fillet_r = 7.0

    def _build_frame_tubes():
        segs = []
        if ftype in ('sled', 'arm_sled', 'lounge', 'daybed'):
            lean = 8.0 if ftype == 'lounge' else (0.0 if ftype == 'daybed' else 3.5)
            for side in (-1, 1):
                x = side * hw
                if ftype == 'daybed':
                    pts = _fillet_3d([
                        (x, -hd, 0), (x, hd, 0), (x, hd, sh), (x, -hd, sh), (x, -hd, 0)
                    ], 6.0, 8)
                elif ftype == 'arm_sled':
                    # Continuous Breuer B64 armchair sled with sweeping armrests!
                    arm_h = sh + 21.0
                    pts = _fillet_3d([
                        (x, -hd, bh), (x, -hd, sh), (x, hd, sh),
                        (x, hd, 0), (x, -hd, 0),
                    ], fillet_r, 8)
                    arm_pts = _fillet_3d([
                        (x, hd, sh), (x, hd, arm_h), (x, -hd, arm_h),
                    ], 5.5, 7)
                    segs.append((cam.depth(x, 0, arm_h), arm_pts, tube_r * 0.92, False, False))
                else:
                    # Classic Mart Stam / Breuer B32 continuous cantilever S-frame
                    pts = _fillet_3d([
                        (x, -hd - lean, bh), (x, -hd, sh), (x, hd, sh),
                        (x, hd, 0), (x, -hd, 0),
                    ], fillet_r, 8)
                segs.append((cam.depth(x, 0, sh * 0.5), pts, tube_r, False, False))
            # Transverse stretchers connecting left & right sides
            segs.append((cam.depth(0, -hd, 0), [(-hw, -hd, 0), (hw, -hd, 0)], tube_r, False, False))
            segs.append((cam.depth(0, hd, sh), [(-hw, hd, sh), (hw, hd, sh)], tube_r * 0.9, False, False))
            segs.append((cam.depth(0, -hd, sh), [(-hw, -hd, sh), (hw, -hd, sh)], tube_r * 0.9, False, False))
            if ftype != 'daybed':
                lean = 8.0 if ftype == 'lounge' else 3.5
                segs.append((cam.depth(0, -hd - lean, bh),
                             [(-hw, -hd - lean, bh), (hw, -hd - lean, bh)], tube_r * 0.9, False, False))

        elif ftype == 'cube':
            # Wassily-inspired architectural orthogonal tubular cube frame
            arm_h = sh + 20.0
            for side in (-1, 1):
                x = side * hw
                pts = _fillet_3d([
                    (x, -hd, 0), (x, hd, 0), (x, hd, arm_h), (x, -hd, arm_h), (x, -hd, 0)
                ], 5.5, 7)
                segs.append((cam.depth(x, 0, arm_h * 0.5), pts, tube_r, False, False))
                # Inner sloped seat/back sub-rail
                sub = _fillet_3d([
                    (x * 0.88, hd - 2, sh + 4), (x * 0.88, -hd + 4, sh - 5), (x * 0.88, -hd - 2, bh)
                ], 5.0, 6)
                segs.append((cam.depth(x * 0.88, 0, sh), sub, tube_r * 0.85, True, True))
            segs.append((cam.depth(0, hd, 0), [(-hw, hd, 0), (hw, hd, 0)], tube_r, False, False))
            segs.append((cam.depth(0, -hd, 0), [(-hw, -hd, 0), (hw, -hd, 0)], tube_r, False, False))
            segs.append((cam.depth(0, -hd - 2, bh), [(-hw * 0.88, -hd - 2, bh), (hw * 0.88, -hd - 2, bh)],
                         tube_r * 0.85, False, False))

        elif ftype == 'stool':
            # Tall drafting stool with 4 flared tubular legs + circular footring
            for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                pts = [(sx * hw, sy * hd, 0), (sx * hw * 0.68, sy * hd * 0.68, sh)]
                segs.append((cam.depth(sx * hw * 0.8, sy * hd * 0.8, sh * 0.5), pts, tube_r * 0.9, False, False))
            # Circular footring at z = 22
            ring_r = hw * 1.15
            ring_pts = [(ring_r * math.cos(2 * math.pi * k / 32),
                         ring_r * math.sin(2 * math.pi * k / 32), 22.0) for k in range(33)]
            segs.append((cam.depth(0, 0, 22.0), ring_pts, tube_r * 0.78, False, False))
            # Under-seat cross brace
            segs.append((cam.depth(0, 0, sh), [(-hw * 0.68, 0, sh), (hw * 0.68, 0, sh)], tube_r * 0.75, False, False))
            segs.append((cam.depth(0, 0, sh), [(0, -hd * 0.68, sh), (0, hd * 0.68, sh)], tube_r * 0.75, False, False))

        elif ftype == 'eiffel':
            # Crossed Eiffel wire-rod base (4 splayed legs + triangulated internal truss struts)
            for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                pts = [(sx * hw, sy * hd, 0), (sx * hw * 0.55, sy * hd * 0.55, sh)]
                segs.append((cam.depth(sx * hw * 0.75, sy * hd * 0.75, sh * 0.5), pts, 2.4, False, False))
                # Diagonal truss to center hub
                segs.append((cam.depth(sx * hw * 0.3, sy * hd * 0.3, sh * 0.4),
                             [(sx * hw * 0.85, sy * hd * 0.85, 10), (0, 0, sh * 0.62)], 1.6, False, False))
            # Perimeter wire tie ring
            tie = [(-hw * 0.85, -hd * 0.85, 10), (hw * 0.85, -hd * 0.85, 10),
                   (hw * 0.85, hd * 0.85, 10), (-hw * 0.85, hd * 0.85, 10), (-hw * 0.85, -hd * 0.85, 10)]
            segs.append((cam.depth(0, 0, 10), tie, 1.7, False, False))

        elif ftype == 'nest':
            # Bauhaus Breuer B9 nesting tubular side table (outer table + inner nested table)
            for side in (-1, 1):
                x = side * hw
                pts = _fillet_3d([(x, -hd, 0), (x, hd, 0), (x, hd, sh), (x, -hd, sh)], 5.0, 7)
                segs.append((cam.depth(x, 0, sh * 0.5), pts, tube_r * 0.92, False, False))
            segs.append((cam.depth(0, -hd, 0), [(-hw, -hd, 0), (hw, -hd, 0)], tube_r * 0.92, False, False))
            segs.append((cam.depth(0, -hd, sh), [(-hw, -hd, sh), (hw, -hd, sh)], tube_r * 0.92, False, False))
            # Smaller inner nested frame
            ihw, ihd, ish = hw * 0.74, hd * 0.82, sh * 0.76
            for side in (-1, 1):
                x = side * ihw
                pts = _fillet_3d([(x, -ihd, 0), (x, ihd, 0), (x, ihd, ish), (x, -ihd, ish)], 4.2, 6)
                segs.append((cam.depth(x, 0, ish * 0.5), pts, tube_r * 0.78, False, False))
            segs.append((cam.depth(0, -ihd, 0), [(-ihw, -ihd, 0), (ihw, -ihd, 0)], tube_r * 0.78, False, False))

        elif ftype == 'xframe':
            # Scissor X-frame tubular folding chair
            for side in (-1, 1):
                x = side * hw
                s1 = [(x, -hd, 0), (x, hd, sh + 4)]
                s2 = [(x, hd, 0), (x, -hd, bh)]
                segs.append((cam.depth(x, 0, sh * 0.5), s1, tube_r * 0.9, True, True))
                segs.append((cam.depth(x, 0, sh * 0.55), s2, tube_r * 0.9, True, True))
            segs.append((cam.depth(0, 0, sh * 0.5), [(-hw, 0, sh * 0.52), (hw, 0, sh * 0.52)],
                         tube_r * 0.7, False, False))
            segs.append((cam.depth(0, hd, sh + 4), [(-hw, hd, sh + 4), (hw, hd, sh + 4)],
                         tube_r * 0.85, False, False))

        else:  # 'stack'
            # Minimalist architectural tubular stacking chair (flared legs + sweeping upright)
            for side in (-1, 1):
                x = side * hw
                pts_f = _fillet_3d([
                    (x * 1.05, hd + 3, 0), (x, hd, sh), (x, -hd, sh), (x * 1.05, -hd - 4, 0)
                ], 5.5, 7)
                pts_b = _fillet_3d([(x, -hd, sh), (x, -hd - 4, bh)], 4.0, 5)
                segs.append((cam.depth(x, 0, sh * 0.5), pts_f, tube_r * 0.88, False, False))
                segs.append((cam.depth(x, -hd, (sh + bh) * 0.5), pts_b, tube_r * 0.88, False, True))
            segs.append((cam.depth(0, 0, sh - 2), [(-hw, 0, sh - 2), (hw, 0, sh - 2)],
                         tube_r * 0.78, False, False))
        return segs

    for _, pts, tr, c1, c2 in sorted(_build_frame_tubes(), key=lambda item: item[0]):
        _draw_tube_3d(c, cam, pts, tr, ink, paper, mid, sw=1.25,
                      cap_start=c1, cap_end=c2, centerline=(ftype in ('sled', 'arm_sled')))

    # --- C. Exploded Seat Assembly + Floating Fasteners along Z-projection trails ---
    seat_z = sh + exp_z
    bolt_z = sh + exp_z * 0.52
    seat_corners = [(-hw * 0.82, -hd * 0.76), (hw * 0.82, -hd * 0.76),
                    (hw * 0.82, hd * 0.76), (-hw * 0.82, hd * 0.76)]
    if ftype != 'stool':
        for bx, by in seat_corners:
            p_lo = cam.pt(bx, by, sh + 1.0)
            p_hi = cam.pt(bx, by, seat_z)
            _dotted_line(c, p_lo[0], p_lo[1], p_hi[0], p_hi[1], mid, sw=0.5, dot=2.0, gap=2.8)
            _draw_bolt_3d(c, cam, bx, by, bolt_z, ink, paper, scale_r=1.05)

    # Draw the exploded seat panel according to seat_style
    if ftype == 'stool':
        # Exploded circular drafting stool seat disc + threaded spindle
        p_lo, p_hi = cam.pt(0, 0, sh), cam.pt(0, 0, seat_z)
        _chain_line(c, p_lo[0], p_lo[1], p_hi[0], p_hi[1], mid, sw=0.5, long_d=8, gap=2.5, dot=1.2)
        _draw_cylinder_3d(c, cam, 0, 0, sh + 4, seat_z - 2, 2.2, ink, paper, mid,
                          sw=0.85, steps=24, shade_lines=False, strobe_ticks=0)
        _draw_cylinder_3d(c, cam, 0, 0, seat_z, seat_z + 5.5, 21.0, ink, paper, mid,
                          sw=1.2, steps=48, shade_lines=True,
                          top_rings=[(17.5, mid, 0.5), (5.0, light, 0.45)],
                          top_hatch=(45.0, 5.0, light, 0.4, False))
    elif ftype == 'nest':
        # Exploded upper & lower planar table tops
        _draw_box_3d(c, cam, -hw * 0.72, -hd * 0.80, sh * 0.76 + 10,
                     hw * 1.44, hd * 1.60, 2.6, ink, paper, mid, sw=1.0,
                     top_hatch=(45.0, 5.2, light, 0.42, False))
        _draw_box_3d(c, cam, -hw, -hd, seat_z, hw * 2.0, hd * 2.0, 3.2,
                     ink, paper, mid, sw=1.2,
                     top_pattern=('weave', 8, 6, light, 0.42), hidden=True)
    elif seat_style == 'straps':
        # Exploded taut parallel horizontal straps (Wassily style)
        for k in range(5):
            sy = -hd * 0.72 + k * (hd * 1.44 / 4.0)
            _draw_box_3d(c, cam, -hw * 0.88, sy - 2.4, seat_z, hw * 1.76, 4.8, 1.4,
                         ink, paper, mid, sw=0.95, top_hatch=(45.0, 3.8, mid, 0.4, False))
    elif seat_style == 'lattice':
        # Sculptural triangulated wire-grid seat shell
        _draw_box_3d(c, cam, -hw * 0.92, -hd * 0.88, seat_z, hw * 1.84, hd * 1.76, 2.2,
                     ink, paper, mid, sw=1.05, top_pattern=('weave', 11, 10, ink, 0.55))
        # Diagonal structural wire ribs across shell top
        q0, q1, q2, q3 = cam.poly3([(-hw * 0.92, -hd * 0.88, seat_z + 2.2),
                                    (hw * 0.92, -hd * 0.88, seat_z + 2.2),
                                    (hw * 0.92, hd * 0.88, seat_z + 2.2),
                                    (-hw * 0.92, hd * 0.88, seat_z + 2.2)])
        _hatch_poly(c, [q0, q1, q2, q3], 45.0, 9.0, mid, sw=0.45, cross=True)
    elif seat_style == 'dots':
        _draw_box_3d(c, cam, -hw * 0.95, -hd * 0.92, seat_z, hw * 1.90, hd * 1.84, 3.2,
                     ink, paper, mid, sw=1.15, top_pattern=('dots', 12, 10, 1.15, ink))
    elif seat_style == 'slats':
        _draw_box_3d(c, cam, -hw * 0.96, -hd * 0.92, seat_z, hw * 1.92, hd * 1.84, 3.4,
                     ink, paper, mid, sw=1.15, top_pattern=('slats', 9, False, ink, 0.65))
    elif seat_style in ('cane', 'weave'):
        # Outer solid frame + recessed woven cane inner panel (classic Breuer B32!)
        _draw_box_3d(c, cam, -hw * 0.96, -hd * 0.94, seat_z, hw * 1.92, hd * 1.88, 3.6,
                     ink, paper, mid, sw=1.2)
        inset = cam.poly3([
            (-hw * 0.76, -hd * 0.74, seat_z + 3.6), (hw * 0.76, -hd * 0.74, seat_z + 3.6),
            (hw * 0.76, hd * 0.74, seat_z + 3.6), (-hw * 0.76, hd * 0.74, seat_z + 3.6),
        ])
        c.poly(inset, paper, ink, sw=0.75)
        _weave_quad(c, inset[0], inset[1], inset[2], inset[3], 13, 12, ink, sw=0.42, margin=0.03)
    else:
        # Molded ergonomic shell / ribs
        _draw_box_3d(c, cam, -hw * 0.94, -hd * 0.90, seat_z, hw * 1.88, hd * 1.80, 3.0,
                     ink, paper, mid, sw=1.15,
                     top_hatch=(45.0, 4.8, mid, 0.42, False))

    # --- D. Exploded Armrest Pads (when has_arms) ---
    if has_arms:
        arm_z = sh + 21.0 + 18.0
        for side in (-1, 1):
            ax = side * hw
            for ay in (-hd * 0.55, hd * 0.55):
                p0, p1 = cam.pt(ax, ay, sh + 21.5), cam.pt(ax, ay, arm_z)
                _dotted_line(c, p0[0], p0[1], p1[0], p1[1], mid, 0.48, 1.8, 2.6)
            _draw_box_3d(c, cam, ax - 3.2, -hd * 0.85, arm_z, 6.4, hd * 1.70, 2.8,
                         ink, paper, mid, sw=1.0, top_hatch=(45.0, 4.5, light, 0.4, False))

    # --- E. Exploded Backrest Assembly lifted back-upward along dashed axes ---
    if back_style != 'none' and ftype != 'stool':
        lean = 8.0 if ftype == 'lounge' else 3.5
        by_base = -hd - lean * 0.65
        by_exp = by_base - 24.0
        bz_lo = sh + 16.0 if ftype != 'daybed' else sh + 6.0
        bz_hi = bh + 12.0 if ftype != 'daybed' else bh + 10.0
        # Explosion trails from upright frame to floated backrest
        for sx in (-hw * 0.78, hw * 0.78):
            for sz in (bz_lo + 4, bz_hi - 16):
                pa = cam.pt(sx, by_base, sz)
                pb = cam.pt(sx, by_exp + 2.5, sz + 10)
                _dotted_line(c, pa[0], pa[1], pb[0], pb[1], mid, 0.5, 2.0, 2.8)
        if back_style == 'bolster':
            # Cylindrical cylindrical headrest / daybed bolster exploded upward
            b_pts = [(-hw * 0.85, by_exp, bz_hi + 8), (hw * 0.85, by_exp, bz_hi + 8)]
            _draw_tube_3d(c, cam, b_pts, 13.0, ink, paper, mid, sw=1.15,
                          cap_start=True, cap_end=True, shade_line=True)
        elif back_style == 'straps':
            for k in range(3):
                sz = bz_lo + 8 + k * 9.5
                _draw_box_3d(c, cam, -hw * 0.84, by_exp, sz, hw * 1.68, 2.2, 5.2,
                             ink, paper, mid, sw=0.95, front_hatch=(45.0, 3.8, mid, 0.4, False))
        else:
            bpat = None
            bhatch = None
            if back_style == 'cane':
                bpat = ('weave', 12, 6, ink, 0.42)
            elif back_style == 'slats':
                bpat = ('slats', 11, True, ink, 0.58)
            elif back_style == 'lattice':
                bpat = ('weave', 10, 7, ink, 0.5)
            else:
                bhatch = (45.0, 4.6, mid, 0.42, False)
            _draw_box_3d(c, cam, -hw * 0.90, by_exp, bz_lo + 10,
                         hw * 1.80, 3.2, max(18.0, bz_hi - bz_lo - 4),
                         ink, paper, mid, sw=1.15,
                         front_pattern=bpat, front_hatch=bhatch)

    # --- F. Dimension Witness Lines & Numbered Callout Leaders ---
    # Overall width dimension below front-left base (strictly outside footprint)
    dw1, dw2 = cam.pt(-hw, hd, 0), cam.pt(hw, hd, 0)
    _dim_line(c, dw1[0], dw1[1], dw2[0], dw2[1], offset=38.0, label='W',
              ink=ink, paper=paper)
    # Depth dimension along OUTSIDE right-front base edge (clean symmetric isometric pair with W!)
    dd1, dd2 = cam.pt(hw, -hd, 0), cam.pt(hw, hd, 0)
    _dim_line(c, dd1[0], dd1[1], dd2[0], dd2[1], offset=-38.0, label='D',
              ink=ink, paper=paper)
    # Clean vertical height dimension anchored strictly in left white margin (x=94)
    y_floor = cam.pt(-hw, hd, 0)[1]
    y_crown = cam.pt(0, -hd - 18, bh + 16)[1]
    c.path(
        f'M{_f(88)} {_f(y_floor)}L{_f(152)} {_f(y_floor)}'
        f'M{_f(88)} {_f(y_crown)}L{_f(152)} {_f(y_crown)}'
        f'M{_f(96)} {_f(y_crown)}L{_f(96)} {_f(y_floor)}',
        None, ink, 0.55
    )
    _arrow_head(c, 96, y_crown, 0, -1, length=7.0, half_w=1.65, color=ink)
    _arrow_head(c, 96, y_floor, 0, 1, length=7.0, half_w=1.65, color=ink)
    hm_y = (y_floor + y_crown) * 0.5
    c.rect(86, hm_y - 9, 20, 18, paper, None, 0)
    c.text(96, hm_y + 2.8, 'H', 7.8, ink, font='mono', align='center')

    # Clean non-overlapping callouts anchored in right white margin (lx=588)
    if back_style != 'none' and ftype != 'stool':
        bt = cam.pt(hw * 0.72, -hd - 24, bh + 4)
        _callout(c, bt[0], bt[1], max(bt[0] + 38, 562), 214, 586, '01', 'BACKREST', ink, paper, side='right')
    st = cam.pt(hw * 0.78, hd * 0.45, seat_z + 2)
    _callout(c, st[0], st[1], max(st[0] + 42, 562), 344, 586, '02', 'SEAT PANEL', ink, paper, side='right')
    if ftype != 'stool':
        blt = cam.pt(hw * 0.82, hd * 0.76, bolt_z + 1)
        _callout(c, blt[0], blt[1], max(blt[0] + 42, 562), 454, 586, '05', 'FASTENER', ink, paper, side='right')
    ft = cam.pt(hw, hd * 0.85, sh * 0.48)
    _callout(c, ft[0], ft[1], max(ft[0] + 44, 562), 564, 586, '03', 'TUBE FRAME', ink, paper, side='right')
    gt = cam.pt(hw, hd * 0.72, glide_z + 1.2)
    _callout(c, gt[0], gt[1], max(gt[0] + 44, 562), 758, 586, '06', 'FLOOR GLIDE', ink, paper, side='right')

    # Subtle micro plate caption bottom-left of drafting stage
    c.text(64, 888, 'AXONOMETRIC EXPLODED PROJECTION   ·   ALL DIMENSIONS PROPORTIONAL',
           7.0, mid, font='mono', tracking=0.6)

    # 5. Lower Ruled Swiss-Bauhaus Monthly Calendar (y=905..1342)
    _draw_monthly_grid_ruled(c, month, 62, 916, W - 124, 422,
                             ink, paper, mid, light, show_iso=True, compact=False)

    # Bottom technical micro footer inside frame
    c.text(64, H - 52, f'{MONTH_NAMES[month]} 2027   ·   CANTILEVER STUDY', 7.2, mid,
           font='mono', tracking=0.7)
    c.text(W - 64, H - 52, f'SHEET {month:02d} OF 12   ·   ' + ('SUNDAY FIRST' if c.first else 'MONDAY FIRST'), 7.2, mid,
           font='mono', align='right', tracking=0.7)


# ===========================================================================
# 6. DESIGN 1: MODULAR SYSTEM (Month, Landscape, 1414 x 1000)
#    12 Evolving Exploded Bauhaus / Vitra / USM Modular Shelving Units
# ===========================================================================

MODULAR_PLATES = [
    # (title, bay_widths, tier_heights, cell_specs, explode_top, explode_side)
    # cell_specs: dict (b, t) -> kind ('open','drawer','flap','perf','glass','louver','brace','vinyl')
    ('LOW CREDENZA',       [32, 32, 32], [22, 22],
     {(0, 0): 'flap', (1, 0): 'drawer', (2, 0): 'flap', (0, 1): 'perf', (1, 1): 'open', (2, 1): 'perf'}, True, True),
    ('BOOK TOWER',         [30, 30],     [20, 20, 20, 20],
     {(0, 0): 'drawer', (1, 0): 'flap', (0, 1): 'brace', (1, 1): 'perf', (0, 2): 'open', (1, 2): 'brace', (0, 3): 'perf', (1, 3): 'open'}, True, False),
    ('STUDIO DESK BAY',    [34, 34, 28], [24, 20, 20],
     {(0, 0): 'open', (1, 0): 'open', (2, 0): 'drawer', (0, 1): 'brace', (1, 1): 'perf', (2, 1): 'drawer', (0, 2): 'open', (1, 2): 'glass', (2, 2): 'flap'}, True, True),
    ('RECORD CONSOLE',     [32, 32, 32], [24, 20],
     {(0, 0): 'vinyl', (1, 0): 'vinyl', (2, 0): 'drawer', (0, 1): 'perf', (1, 1): 'open', (2, 1): 'glass'}, True, True),
    ('GLASS VITRINE',      [34, 34],     [22, 24, 24],
     {(0, 0): 'drawer', (1, 0): 'drawer', (0, 1): 'glass', (1, 1): 'glass', (0, 2): 'glass', (1, 2): 'glass'}, True, True),
    ('STEPPED ARCHIVE',    [30, 30, 30], [20, 20, 20],
     {(0, 0): 'flap', (1, 0): 'drawer', (2, 0): 'perf', (0, 1): 'perf', (1, 1): 'open', (2, 1): None, (0, 2): 'glass', (1, 2): None, (2, 2): None}, True, True),
    ('FLAT-FILE CABINET',  [38, 38],     [16, 16, 16, 16],
     {(0, 0): 'drawer', (1, 0): 'drawer', (0, 1): 'drawer', (1, 1): 'drawer', (0, 2): 'drawer', (1, 2): 'perf', (0, 3): 'open', (1, 3): 'brace'}, True, True),
    ('LOUVERED WARDROBE',  [34, 28],     [22, 24, 24],
     {(0, 0): 'louver', (1, 0): 'drawer', (0, 1): 'louver', (1, 1): 'perf', (0, 2): 'louver', (1, 2): 'open'}, True, True),
    ('ACOUSTIC MEDIA BAY', [26, 30, 30, 26], [22, 20],
     {(0, 0): 'flap', (1, 0): 'perf', (2, 0): 'perf', (3, 0): 'flap', (0, 1): 'open', (1, 1): 'drawer', (2, 1): 'open', (3, 1): 'brace'}, True, False),
    ('ATELIER CHECKER',    [30, 30, 30], [21, 21, 21],
     {(0, 0): 'drawer', (1, 0): 'open', (2, 0): 'flap', (0, 1): 'open', (1, 1): 'perf', (2, 1): 'open', (0, 2): 'glass', (1, 2): 'open', (2, 2): 'louver'}, True, True),
    ('DISPLAY CONSOLE',    [38, 38],     [24, 22],
     {(0, 0): 'brace', (1, 0): 'drawer', (0, 1): 'glass', (1, 1): 'perf'}, True, True),
    ('THREE-BAY MASTER',   [30, 30, 30], [20, 20, 20],
     {(0, 0): 'drawer', (1, 0): 'vinyl', (2, 0): 'flap', (0, 1): 'perf', (1, 1): 'open', (2, 1): 'louver', (0, 2): 'glass', (1, 2): 'brace', (2, 2): 'perf'}, True, True),
]


def _draw_ball_joint_cutaway(c, x0, y0, w, h, ink, paper, mid, light):
    """Magnified cutaway of a machined spherical corner connector + tube sleeves + screw."""
    c.rect(x0, y0, w, h, paper, ink, sw=0.7)
    c.text(x0 + 8, y0 + 13, 'JOINT SECTION', 6.8, ink, font='bold', tracking=0.6)
    cx, cy = x0 + w * 0.44, y0 + h * 0.56
    _chain_line(c, x0 + 12, cy, x0 + w - 12, cy, mid, 0.4, 8, 2.5, 1.2)
    _chain_line(c, cx, y0 + 18, cx, y0 + h - 8, mid, 0.4, 8, 2.5, 1.2)

    # Horizontal tube entering from right (cutaway wall section)
    c.rect(cx + 12, cy - 11, 56, 22, paper, ink, sw=1.0)
    _hatch_rect(c, cx + 12, cy - 11, 56, 4.5, 45.0, 3.2, ink, 0.42)
    _hatch_rect(c, cx + 12, cy + 6.5, 56, 4.5, 45.0, 3.2, ink, 0.42)
    c.line(cx + 12, cy - 6.5, cx + 68, cy - 6.5, ink, 0.65)
    c.line(cx + 12, cy + 6.5, cx + 68, cy + 6.5, ink, 0.65)
    # Expanding sleeve wedge + socket screw inside horizontal tube
    c.rect(cx + 14, cy - 4.5, 22, 9, paper, ink, sw=0.75)
    _hatch_rect(c, cx + 14, cy - 4.5, 22, 9, -45.0, 3.4, mid, 0.4)
    c.rect(cx + 4, cy - 2.2, 38, 4.4, paper, ink, sw=0.7)

    # Vertical tube descending from bottom
    c.rect(cx - 11, cy + 12, 22, 34, paper, ink, sw=1.0)
    _hatch_rect(c, cx - 11, cy + 12, 4.5, 34, -45.0, 3.2, ink, 0.42)
    _hatch_rect(c, cx + 6.5, cy + 12, 4.5, 34, -45.0, 3.2, ink, 0.42)

    # Central spherical connector ball (half hatched cutaway!)
    ball = [(cx + 14 * math.cos(2 * math.pi * k / 36),
             cy + 14 * math.sin(2 * math.pi * k / 36)) for k in range(36)]
    c.poly(ball, paper, None, 0)
    half_ball = [(cx + 14 * math.cos(math.pi * k / 18),
                  cy - 14 * math.sin(math.pi * k / 18)) for k in range(19)]
    _hatch_poly(c, half_ball, 45.0, 3.0, ink, 0.45)
    c.circle(cx, cy, 14, None, ink, 1.15)
    c.circle(cx, cy, 5.2, paper, ink, 0.75)


def _draw_modular_elev_and_sec(c, x0, y0, w, h, bws, ths, specs, ink, paper, mid, light):
    """Exact orthogonal Front Elevation & Side Section matching the month's rack layout."""
    # Front elevation box (left 62%)
    ew = w * 0.60
    c.rect(x0, y0, ew, h, paper, ink, sw=0.7)
    c.text(x0 + 8, y0 + 13, 'FRONT ELEVATION', 6.8, ink, font='bold', tracking=0.6)
    tot_w = sum(bws)
    tot_h = sum(ths)
    sc = min((ew - 34) / tot_w, (h - 40) / tot_h)
    ox = x0 + (ew - tot_w * sc) * 0.5
    oy = y0 + h - 16
    c.line(x0 + 10, oy, x0 + ew - 10, oy, ink, 0.8)

    bx = ox
    for bi, bw in enumerate(bws):
        by = oy - 4
        for ti, th in enumerate(ths):
            kind = specs.get((bi, ti))
            if kind is None:
                by -= th * sc
                continue
            rx, ry, rw, rh = bx, by - th * sc, bw * sc, th * sc
            c.rect(rx, ry, rw, rh, paper, ink, sw=0.85)
            if kind == 'drawer':
                c.rect(rx + 2, ry + 2, rw - 4, rh - 4, None, ink, 0.55)
                c.line(rx + rw * 0.36, ry + rh * 0.45, rx + rw * 0.64, ry + rh * 0.45, ink, 1.1)
            elif kind == 'flap':
                c.rect(rx + 2, ry + 2, rw - 4, rh - 4, None, ink, 0.55)
                c.circle(rx + rw * 0.5, ry + 5.5, 1.4, ink, None, 0)
            elif kind == 'perf':
                _hatch_rect(c, rx + 2, ry + 2, rw - 4, rh - 4, 45.0, 3.6, light, 0.4, cross=True)
            elif kind == 'louver':
                for ly in range(int(ry + 4), int(ry + rh - 2), 4):
                    c.line(rx + 2, ly, rx + rw - 2, ly, mid, 0.45)
            elif kind == 'glass':
                c.line(rx + 4, ry + rh - 4, rx + rw * 0.6, ry + 4, mid, 0.45)
                c.line(rx + 8, ry + rh - 4, rx + rw * 0.6 + 4, ry + 4, mid, 0.45)
            elif kind == 'brace':
                c.line(rx, ry, rx + rw, ry + rh, mid, 0.45)
                c.line(rx + rw, ry, rx, ry + rh, mid, 0.45)
            elif kind == 'vinyl':
                for k in range(1, 5):
                    vx = rx + rw * k / 5.0
                    c.line(vx, ry + 2, vx, ry + rh - 2, mid, 0.45)
            by -= th * sc
        # Little leveling foot
        c.line(bx, oy - 4, bx, oy, ink, 1.0)
        bx += bw * sc
    c.line(bx, oy - 4, bx, oy, ink, 1.0)

    # Side Section A-A box (right 36%)
    sx0 = x0 + ew + w * 0.04
    sw_box = w - ew - w * 0.04
    c.rect(sx0, y0, sw_box, h, paper, ink, sw=0.7)
    c.text(sx0 + 8, y0 + 13, 'SECTION A–A', 6.8, ink, font='bold', tracking=0.6)
    depth_u = 28.0
    scx = sx0 + (sw_box - depth_u * sc) * 0.5
    c.line(sx0 + 10, oy, sx0 + sw_box - 10, oy, ink, 0.8)
    # Sectioned side upright frame & horizontal shelves
    sh_px = tot_h * sc
    c.rect(scx, oy - 4 - sh_px, depth_u * sc, sh_px, paper, ink, sw=0.9)
    _hatch_rect(c, scx, oy - 4 - sh_px, 3.0, sh_px, 45.0, 3.0, ink, 0.4)
    cy = oy - 4
    for ti, th in enumerate(ths):
        cy -= th * sc
        c.rect(scx, cy, depth_u * sc, 2.8, paper, ink, sw=0.75)
    c.line(scx, oy - 4, scx, oy, ink, 1.0)
    c.line(scx + depth_u * sc, oy - 4, scx + depth_u * sc, oy, ink, 1.0)


def draw_modular_rack(c, month):
    W, H = c.w, c.h
    paper, ink, _, mid, light = c.colors
    title, bws, ths, specs, exp_top, exp_side = MODULAR_PLATES[month - 1]

    # 1. Outer DIN frame (landscape)
    _din_sheet_frame(c, 42, 42, W - 42, H - 42, ink, mid, zones_x=6, zones_y=4)

    # Vertical architectural split: Left Drafting Plate (42..872), Right Calendar Column (872..1372)
    split_x = 872
    c.line(split_x, 42, split_x, H - 42, ink, 0.9)

    # 2. Left Header Strip (x=62..852, y=56..112)
    c.text(64, 78, f'SYSTEM MODULE {month:02d}  /  {title}', 13.5, ink, font='bold', tracking=1.0)
    c.text(64, 96, 'EXPLODED AXONOMETRIC ASSEMBLY   ·   MODULAR TUBE & PANEL SYSTEM',
           7.6, mid, font='mono', tracking=0.7)
    _din_projection_symbol(c, 816, 80, 12.5, ink)
    c.line(42, 112, split_x, 112, light, 0.75)

    # 3. HERO EXPLODED 3D MODULAR SHELVING UNIT (x=54..860, y=120..772)
    tot_w = sum(bws)
    tot_h = sum(ths)
    depth = 28.0
    # Compute scale automatically to fit both wide credenzas and 4-tier towers with airy headroom
    scale = min(4.55, 372.0 / max(tot_w, 72.0), 300.0 / max(tot_h, 54.0))
    cam = IsoCam(ox=458, oy=560 + max(0.0, tot_h - 48.0) * scale * 0.34,
                 scale=scale, yaw_deg=35.0 + (month % 3) * 3.0, elev_deg=28.0)

    x_edges = [-tot_w * 0.5]
    for bw in bws:
        x_edges.append(x_edges[-1] + bw)
    z_edges = [0.0]
    for th in ths:
        z_edges.append(z_edges[-1] + th)
    y0_d, y1_d = -depth * 0.5, depth * 0.5

    # Floor reference footprint (dashed)
    fp = cam.poly3([(x_edges[0] - 8, y0_d - 6, 0), (x_edges[-1] + 8, y0_d - 6, 0),
                    (x_edges[-1] + 8, y1_d + 6, 0), (x_edges[0] - 8, y1_d + 6, 0)])
    _dashed_polyline(c, fp, light, sw=0.48, dash=4.0, gap=4.0, close=True)

    # A. Exploded leveling feet dropped below bottom corners
    foot_z = -12.0
    for bx in x_edges:
        for by in (y0_d, y1_d):
            pa, pb = cam.pt(bx, by, 0), cam.pt(bx, by, foot_z + 2.2)
            _dotted_line(c, pa[0], pa[1], pb[0], pb[1], mid, 0.45, 1.6, 2.5)
            _draw_cylinder_3d(c, cam, bx, by, foot_z, foot_z + 2.4, 2.2,
                              ink, paper, mid, sw=0.75, steps=18, shade_lines=False)

    # B. Assemble depth-sorted 3D modular bays (back-to-front painter's order!)
    nb = len(bws)
    nt = len(ths)
    # Build draw items sorted by bay/tier depth
    cell_order = []
    for bi in range(nb):
        for ti in range(nt):
            if specs.get((bi, ti)) is None:
                continue
            cx = (x_edges[bi] + x_edges[bi + 1]) * 0.5
            cz = (z_edges[ti] + z_edges[ti + 1]) * 0.5
            cell_order.append((cam.depth(cx, 0, cz), bi, ti))
    cell_order.sort()

    pulled_drawers = []
    pulled_drawer_done = False
    for _, bi, ti in cell_order:
        kind = specs[(bi, ti)]
        bx0, bx1 = x_edges[bi], x_edges[bi + 1]
        bz0, bz1 = z_edges[ti], z_edges[ti + 1]
        bw, bh = bx1 - bx0, bz1 - bz0

        # 1. Rear panel (inside back face y = y0_d)
        back_quad = cam.poly3([(bx0 + 1, y0_d, bz0 + 1), (bx1 - 1, y0_d, bz0 + 1),
                               (bx1 - 1, y0_d, bz1 - 1), (bx0 + 1, y0_d, bz1 - 1)])
        if kind == 'perf':
            c.poly(back_quad, paper, ink, sw=0.75)
            _dot_pattern_quad(c, back_quad[0], back_quad[1], back_quad[2], back_quad[3],
                              9, 6, 1.05, ink, margin=0.11)
        elif kind == 'brace':
            # Rear X-tension cross-brace wires + center turnbuckle circle
            c.line(back_quad[0][0], back_quad[0][1], back_quad[2][0], back_quad[2][1], ink, 0.7)
            c.line(back_quad[1][0], back_quad[1][1], back_quad[3][0], back_quad[3][1], ink, 0.7)
            mx = (back_quad[0][0] + back_quad[2][0]) * 0.5
            my = (back_quad[0][1] + back_quad[2][1]) * 0.5
            c.circle(mx, my, 2.5, paper, ink, 0.7)
        elif kind in ('open', 'vinyl'):
            c.poly(back_quad, paper, mid, sw=0.55)
            if kind == 'vinyl':
                # Architectural vertical divider fins inside record bay
                for k in range(1, 5):
                    vx = bx0 + bw * k / 5.0
                    fin = cam.poly3([(vx, y0_d + 1, bz0 + 1), (vx, y1_d - 2, bz0 + 1),
                                     (vx, y1_d - 2, bz1 - 2), (vx, y0_d + 1, bz1 - 2)])
                    c.poly(fin, paper, ink, sw=0.6)

        # 2. Left side divider panel (at x = bx0)
        l_quad = cam.poly3([(bx0, y0_d + 0.8, bz0 + 0.8), (bx0, y1_d - 0.8, bz0 + 0.8),
                            (bx0, y1_d - 0.8, bz1 - 0.8), (bx0, y0_d + 0.8, bz1 - 0.8)])
        c.poly(l_quad, paper, ink, sw=0.7)
        if kind in ('flap', 'drawer', 'louver'):
            _hatch_poly(c, l_quad, 45.0, 5.5, light, 0.4)

        # 3. Bottom shelf deck (at z = bz0)
        _draw_box_3d(c, cam, bx0 + 0.6, y0_d + 0.6, bz0, bw - 1.2, depth - 1.2, 1.6,
                     ink, paper, mid, sw=0.85,
                     top_hatch=(45.0, 6.2, light, 0.35, False) if kind == 'open' else None)

        # 4. Front functional enclosure (drawer / flap / glass / louver)
        if kind == 'drawer':
            # Defer flagship pulled drawer to post-pass so it projects cleanly IN FRONT of the bay frame!
            if not pulled_drawer_done:
                pulled_drawer_done = True
                pulled_drawers.append((bx0, bx1, bz0, bz1, bw, bh, 17.0))
            else:
                # Flush closed drawer inside bay
                f_quad = cam.poly3([(bx0 + 1.2, y1_d, bz0 + 1.4), (bx1 - 1.2, y1_d, bz0 + 1.4),
                                    (bx1 - 1.2, y1_d, bz1 - 1.4), (bx0 + 1.2, y1_d, bz1 - 1.4)])
                c.poly(f_quad, paper, ink, sw=0.95)
                h1, h2 = cam.pt(bx0 + bw * 0.36, y1_d, bz0 + bh * 0.52), \
                         cam.pt(bx0 + bw * 0.64, y1_d, bz0 + bh * 0.52)
                c.line(h1[0], h1[1], h2[0], h2[1], ink, 1.6)
        elif kind == 'flap':
            f_quad = cam.poly3([(bx0 + 1.2, y1_d, bz0 + 1.4), (bx1 - 1.2, y1_d, bz0 + 1.4),
                                (bx1 - 1.2, y1_d, bz1 - 1.4), (bx0 + 1.2, y1_d, bz1 - 1.4)])
            c.poly(f_quad, paper, ink, sw=0.95)
            # Subtle inset trim & chrome knob dot
            kpt = cam.pt((bx0 + bx1) * 0.5, y1_d, bz1 - 4.2)
            c.circle(kpt[0], kpt[1], 2.2, paper, ink, 0.85)
        elif kind == 'louver':
            f_quad = cam.poly3([(bx0 + 1.2, y1_d, bz0 + 1.4), (bx1 - 1.2, y1_d, bz0 + 1.4),
                                (bx1 - 1.2, y1_d, bz1 - 1.4), (bx0 + 1.2, y1_d, bz1 - 1.4)])
            c.poly(f_quad, paper, ink, sw=0.95)
            _slats_quad(c, f_quad[0], f_quad[1], f_quad[2], f_quad[3], 9, False, ink, sw=0.55)
        elif kind == 'glass':
            f_quad = cam.poly3([(bx0 + 1.2, y1_d, bz0 + 1.4), (bx1 - 1.2, y1_d, bz0 + 1.4),
                                (bx1 - 1.2, y1_d, bz1 - 1.4), (bx0 + 1.2, y1_d, bz1 - 1.4)])
            _glass_reflections_quad(c, f_quad[0], f_quad[1], f_quad[2], f_quad[3], mid, sw=0.5)
            c.poly(f_quad, None, ink, sw=0.85)

        # 5. Right-most outer side panel on right bay
        if bi == nb - 1 or specs.get((bi + 1, ti)) is None:
            r_quad = cam.poly3([(bx1, y0_d + 0.8, bz0 + 0.8), (bx1, y1_d - 0.8, bz0 + 0.8),
                                (bx1, y1_d - 0.8, bz1 - 0.8), (bx1, y0_d + 0.8, bz1 - 0.8)])
            c.poly(r_quad, paper, ink, sw=0.95)
            if kind in ('perf', 'louver'):
                _dot_pattern_quad(c, r_quad[0], r_quad[1], r_quad[2], r_quad[3],
                                  6, 5, 0.95, ink, margin=0.14)
            else:
                _hatch_poly(c, r_quad, -45.0, 5.2, light, 0.4)

        # 6. Top shelf deck if top tier of this bay
        if ti == nt - 1 or specs.get((bi, ti + 1)) is None:
            is_exploded_top = exp_top and ti == nt - 1 and bi == 0
            if not is_exploded_top:
                _draw_box_3d(c, cam, bx0 + 0.6, y0_d + 0.6, bz1 - 1.4, bw - 1.2, depth - 1.2, 1.6,
                             ink, paper, mid, sw=0.95)

        # 7. Crisp Chrome Tubular Frame Edges & Spherical Ball-Joint Nodes
        corners_top = [(bx0, y1_d, bz1), (bx1, y1_d, bz1), (bx1, y0_d, bz1)]
        corners_bot = [(bx0, y1_d, bz0), (bx1, y1_d, bz0), (bx1, y0_d, bz0)]
        for a, b in [(corners_bot[0], corners_top[0]), (corners_bot[1], corners_top[1]),
                     (corners_bot[2], corners_top[2]), (corners_top[0], corners_top[1]),
                     (corners_top[1], corners_top[2]), (corners_bot[0], corners_bot[1]),
                     (corners_bot[1], corners_bot[2])]:
            pa, pb = cam.pt(*a), cam.pt(*b)
            c.line(pa[0], pa[1], pb[0], pb[1], ink, 1.35)
        for pt3 in (*corners_top, *corners_bot):
            px, py = cam.pt(*pt3)
            c.circle(px, py, 2.8, paper, ink, sw=0.9)

    # Post-pass: Draw flagship pulled-out drawer box IN FRONT of bay frame along dashed slide rails!
    drawer_callout_pt = None
    for bx0, bx1, bz0, bz1, bw, bh, pull in pulled_drawers:
        for sx in (bx0 + 2.0, bx1 - 2.0):
            pa, pb = cam.pt(sx, y1_d, bz0 + 3.5), cam.pt(sx, y1_d + pull, bz0 + 3.5)
            _dashed_line(c, pa[0], pa[1], pb[0], pb[1], mid, 0.55, 3.5, 2.5)
        _draw_box_3d(c, cam, bx0 + 1.6, y0_d + pull + 2.5, bz0 + 1.8,
                     bw - 3.2, depth - 3.5, bh - 3.6,
                     ink, paper, mid, sw=1.05,
                     top_hatch=(-45.0, 4.5, light, 0.4, False),
                     side_hatch=(45.0, 4.5, mid, 0.4, False))
        # Open top recessed interior cavity + central divider wall inside pulled drawer
        tray_in = cam.poly3([
            (bx0 + 3.0, y0_d + pull + 4.0, bz1 - 1.8),
            (bx1 - 3.0, y0_d + pull + 4.0, bz1 - 1.8),
            (bx1 - 3.0, y1_d + pull - 2.2, bz1 - 1.8),
            (bx0 + 3.0, y1_d + pull - 2.2, bz1 - 1.8),
        ])
        c.poly(tray_in, paper, ink, sw=0.65)
        d_line1 = cam.pt(bx0 + bw * 0.5, y0_d + pull + 4.0, bz1 - 1.8)
        d_line2 = cam.pt(bx0 + bw * 0.5, y1_d + pull - 2.2, bz1 - 1.8)
        c.line(d_line1[0], d_line1[1], d_line2[0], d_line2[1], ink, 0.65)
        h1, h2 = cam.pt(bx0 + bw * 0.36, y1_d + pull - 1.0, bz0 + bh * 0.52), \
                 cam.pt(bx0 + bw * 0.64, y1_d + pull - 1.0, bz0 + bh * 0.52)
        c.line(h1[0], h1[1], h2[0], h2[1], ink, 1.8)
        drawer_callout_pt = cam.pt(bx0 + bw * 0.25, y1_d + pull - 1.0, bz0 + bh * 0.35)

    # C. Exploded Floating Top Plate above Bay 0 (iconic explosion!)
    if exp_top:
        t_top = max(t for t in range(nt) if specs.get((0, t)) is not None)
        tz = z_edges[t_top + 1]
        ez = tz + 18.0
        for cx in (x_edges[0] + 1.5, x_edges[1] - 1.5):
            for cy in (y0_d + 1.5, y1_d - 1.5):
                pa, pb = cam.pt(cx, cy, tz), cam.pt(cx, cy, ez)
                _dotted_line(c, pa[0], pa[1], pb[0], pb[1], mid, 0.5, 1.8, 2.6)
        _draw_box_3d(c, cam, x_edges[0] + 0.6, y0_d + 0.6, ez,
                     bws[0] - 1.2, depth - 1.2, 1.8, ink, paper, mid, sw=1.15,
                     top_hatch=(45.0, 4.5, light, 0.42, False))

    # D. Exploded Side Panel pulled outward on the right along X-axis trails
    if exp_side:
        ex_x = x_edges[-1] + 18.0
        t_r = 0
        for sy in (y0_d + 2, y1_d - 2):
            for sz in (z_edges[t_r] + 2, z_edges[t_r + 1] - 2):
                pa, pb = cam.pt(x_edges[-1], sy, sz), cam.pt(ex_x, sy, sz)
                _dotted_line(c, pa[0], pa[1], pb[0], pb[1], mid, 0.5, 1.8, 2.6)
        _draw_box_3d(c, cam, ex_x, y0_d + 1.0, z_edges[t_r] + 1.0,
                     1.6, depth - 2.0, ths[t_r] - 2.0, ink, paper, mid, sw=1.1,
                     side_pattern=('dots', 7, 5, 1.0, ink))

    # E. Dimension Lines & Complete A-F Callout Leaders
    w1, w2 = cam.pt(x_edges[0], y1_d, 0), cam.pt(x_edges[-1], y1_d, 0)
    _dim_line(c, w1[0], w1[1], w2[0], w2[1], offset=50.0, label='W', ink=ink, paper=paper)
    h1, h2 = cam.pt(x_edges[0] - 12, y0_d, 0), cam.pt(x_edges[0] - 12, y0_d, tot_h)
    _dim_line(c, h1[0], h1[1], h2[0], h2[1], offset=-46.0, label='H', ink=ink, paper=paper)

    # Clean non-colliding callouts matching all 6 Assembly Key items (A..F)
    if exp_top:
        t_top = max(t for t in range(nt) if specs.get((0, t)) is not None)
        tp = cam.pt((x_edges[0] + x_edges[1]) * 0.5, y0_d, z_edges[t_top + 1] + 19.0)
        _callout(c, tp[0], tp[1], tp[0] - 28, 162, 198, 'A', 'TOP PANEL', ink, paper, side='left')
    rail_p = cam.pt(x_edges[0], y1_d, z_edges[1])
    _callout(c, rail_p[0], rail_p[1], rail_p[0] - 42, 336, 198, 'E', 'TUBE RAIL', ink, paper, side='left')
    if drawer_callout_pt is not None:
        _callout(c, drawer_callout_pt[0], drawer_callout_pt[1],
                 drawer_callout_pt[0] - 42, 680, 198, 'D', 'SLIDE DRAWER', ink, paper, side='left')
    node_p = cam.pt(x_edges[-1], y1_d, z_edges[1])
    _callout(c, node_p[0], node_p[1], node_p[0] + 46, 232, 725, 'B', 'BALL NODE', ink, paper, side='right')
    if exp_side:
        sp = cam.pt(x_edges[-1] + 19.0, 0, z_edges[1] * 0.5)
        _callout(c, sp[0], sp[1], sp[0] + 30, 404, 725, 'C', 'PERF PANEL', ink, paper, side='right')
    fp_pt = cam.pt(x_edges[-1], y1_d, foot_z + 1.2)
    _callout(c, fp_pt[0], fp_pt[1], fp_pt[0] + 38, 692, 725, 'F', 'LEVELING FOOT', ink, paper, side='right')

    # 4. Bottom-left 3-compartment Technical Micro-Views Strip (x=62..852, y=785..940)
    _draw_ball_joint_cutaway(c, 62, 786, 224, 152, ink, paper, mid, light)
    _draw_modular_elev_and_sec(c, 304, 786, 548, 152, bws, ths, specs, ink, paper, mid, light)

    # 5. Right Column: Swiss Masthead + Monthly Calendar + DIN Key Block (x=894..1352)
    rx0, rx1 = split_x + 24, W - 62
    rw = rx1 - rx0

    # Bold Inter masthead
    c.text(rx0, 148, f'{month:02d}', 82.0, ink, font='bold', align='left')
    c.line(rx0 + 116, 74, rx0 + 116, 154, ink, 1.0)
    c.text(rx0 + 132, 104, MONTH_NAMES[month], 26.0, ink, font='bold', align='left', tracking=1.1)
    c.text(rx0 + 132, 128, '2027', 16.0, ink, font='sans', align='left', tracking=1.6)
    c.text(rx0 + 132, 148, f'{_month_days(month)} DAYS   ·   {len(c.weeks(month))} WEEKS',
           8.0, mid, font='mono', align='left', tracking=0.7)

    # 12-month progress index bar
    py_bar = 180
    step_m = rw / 12.0
    for mm in range(1, 13):
        mx = rx0 + (mm - 1) * step_m
        active = (mm == month)
        c.rect(mx, py_bar, step_m - 2.5, 16, ink if active else paper, ink if active else light, sw=0.6)
        c.text(mx + (step_m - 2.5) * 0.5, py_bar + 11.2, MONTH_INIT[mm], 7.4,
               paper if active else mid, font='bold' if active else 'mono', align='center')

    # Crisp Monthly Calendar Grid (y=222..770)
    _draw_monthly_grid_ruled(c, month, rx0, 222, rw, 548,
                             ink, paper, mid, light, show_iso=True, compact=True)

    # Bottom-right DIN Functional Title & Parts Block (y=786..938)
    by0 = 786
    bh_blk = 152
    c.rect(rx0, by0, rw, bh_blk, paper, ink, sw=0.85)
    c.line(rx0, by0 + 26, rx1, by0 + 26, ink, 0.7)
    c.line(rx0, by0 + 96, rx1, by0 + 96, ink, 0.7)
    c.line(rx0 + rw * 0.54, by0 + 96, rx0 + rw * 0.54, by0 + bh_blk, ink, 0.7)

    c.text(rx0 + 10, by0 + 17, 'ASSEMBLY KEY  /  MODULAR SYSTEM', 7.4, ink,
           font='bold', tracking=0.8)
    c.text(rx1 - 10, by0 + 17, f'{month:02d} / 12', 7.4, mid, font='mono', align='right')

    keys = [
        ('A', 'TOP PANEL'), ('B', 'BALL NODE'), ('C', 'PERF PANEL'),
        ('D', 'SLIDE DRAWER'), ('E', 'TUBE RAIL'), ('F', 'LEVELING FOOT'),
    ]
    for idx, (kc, kl) in enumerate(keys):
        kx = rx0 + 10 + (idx % 2) * (rw * 0.49)
        ky = by0 + 44 + (idx // 2) * 19
        c.rect(kx, ky - 8, 13, 11, paper, ink, 0.55)
        c.text(kx + 6.5, ky + 0.2, kc, 6.5, ink, font='bold', align='center')
        c.text(kx + 20, ky + 0.2, kl, 7.0, ink, font='mono', tracking=0.4)

    c.text(rx0 + 10, by0 + 114, 'CALENDAR SCHEDULE', 6.5, mid, font='mono', tracking=0.6)
    c.text(rx0 + 10, by0 + 132, f'{MONTH_NAMES[month]} 2027', 10.5, ink, font='bold', tracking=0.6)
    c.text(rx0 + 10, by0 + 144, ('SUNDAY' if c.first else 'MONDAY')+' FIRST  ·  ISO WEEKS', 6.5, mid, font='mono')

    c.text(rx0 + rw * 0.54 + 10, by0 + 114, 'CONFIGURATION', 6.5, mid, font='mono', tracking=0.6)
    c.text(rx0 + rw * 0.54 + 10, by0 + 132, title, 9.2, ink, font='bold', maxw=rw * 0.42)
    c.text(rx0 + rw * 0.54 + 10, by0 + 144, f'{len(bws)} BAYS  ×  {len(ths)} TIERS', 6.8, mid, font='mono')


# ===========================================================================
# 7. DESIGN 2: OPTICAL CUTAWAY (Month, Portrait, 1000 x 1414)
#    12 Precision Exploded Optical Lens Half-Sections + Iris Diaphragm
# ===========================================================================

OPTICAL_PLATES = [
    # (title, iris_open_frac, n_blades, elements)
    # elements: list of (x_center, thickness, half_h, r_front_bulge, r_back_bulge, group_id)
    # bulge > 0 curves right (+x), bulge < 0 curves left (-x)
    ('DOUBLE-GAUSS PRIME',     0.58, 9, [
        (-138, 18, 66, -18, -6, 0), (-96, 22, 58, -14, -14, 1), (-74, 10, 52, -14, 14, 1),
        (24, 10, 52, -14, 14, 2),   (36, 22, 58, 14, 16, 2),    (86, 18, 64, 6, 18, 3),
    ]),
    ('FOUR-ELEMENT TESSAR',    0.46, 8, [
        (-130, 20, 62, -18, 5, 0), (-76, 12, 48, 12, -12, 1),
        (36, 10, 52, -10, 12, 2),  (48, 22, 56, 12, 18, 2),
    ]),
    ('RETROFOCUS WIDE',        0.66, 9, [
        (-154, 16, 76, -24, -18, 0), (-102, 20, 62, -16, 8, 1), (-48, 12, 46, 10, -10, 1),
        (28, 18, 50, -10, 12, 2),    (76, 22, 58, 6, 16, 3),
    ]),
    ('LONG TELEPHOTO',         0.38, 10, [
        (-152, 24, 72, -18, 10, 0), (-126, 12, 68, 10, -6, 0),
        (-28, 14, 48, -12, 10, 1),  (68, 10, 44, 14, -14, 2), (96, 18, 50, -8, 14, 3),
    ]),
    ('EXTENDED MACRO HELICOID', 0.52, 9, [
        (-142, 18, 60, -16, 6, 0), (-92, 12, 52, 12, -10, 1),
        (20, 12, 50, -12, 12, 2),  (62, 20, 58, -6, 16, 2), (108, 14, 52, 8, 12, 3),
    ]),
    ('SYMMETRIC WIDE',         0.72, 10, [
        (-150, 14, 72, -22, -16, 0), (-106, 24, 58, -16, 10, 1), (-68, 12, 48, 10, -12, 1),
        (24, 12, 48, -12, 10, 2),    (40, 24, 58, 10, 16, 2),    (96, 14, 70, 16, 22, 3),
    ]),
    ('COMPACT TRIPLET',        0.64, 8, [
        (-122, 22, 64, -18, 8, 0), (-36, 12, 46, 14, -14, 1), (62, 22, 62, -8, 18, 2),
    ]),
    ('CEMENTED SONNAR',        0.78, 11, [
        (-140, 22, 68, -20, -6, 0), (-88, 26, 60, -16, 6, 1), (-62, 12, 56, 6, -12, 1),
        (-50, 16, 52, -12, 10, 1),  (48, 14, 54, -8, 14, 2),  (64, 22, 60, 14, 18, 2),
    ]),
    ('DOMED MENISCUS',         0.42, 9, [
        (-156, 14, 78, -28, -22, 0), (-110, 16, 66, -20, -12, 0), (-58, 18, 52, -12, 10, 1),
        (30, 12, 48, 12, -12, 2),    (78, 20, 58, -10, 16, 3),
    ]),
    ('PORTRAIT DOUBLET',       0.68, 10, [
        (-136, 22, 66, -18, 10, 0), (-112, 12, 64, 10, -4, 0),
        (46, 12, 58, 12, -10, 2),   (76, 22, 62, -10, 16, 2),
    ]),
    ('INTERNAL FOCUS GROUP',   0.50, 9, [
        (-146, 20, 68, -18, 6, 0), (-92, 12, 56, 10, -12, 1),
        (-36, 18, 50, -14, 12, 1), (36, 16, 52, -10, 14, 2), (90, 20, 60, 4, 16, 3),
    ]),
    ('COMPOUND MASTER',        0.34, 11, [
        (-152, 18, 70, -20, -8, 0), (-106, 22, 62, -16, 8, 1), (-84, 10, 56, 8, -14, 1),
        (20, 10, 52, -14, 12, 2),   (32, 22, 58, 12, 14, 2),   (74, 14, 60, -8, 12, 3),
        (106, 18, 64, 6, 18, 3),
    ]),
]


def _lens_element_poly(cx, cy, thick, hh, bulge_l, bulge_r, steps=20):
    """Build exact 2D polygon for an optical glass cross-section centered on cy."""
    pts = []
    xl = cx - thick * 0.5
    xr = cx + thick * 0.5
    # Left curve (top to bottom)
    for k in range(steps + 1):
        t = -1.0 + 2.0 * k / steps
        y = cy + t * hh
        x = xl + bulge_l * (1.0 - t * t)
        pts.append((x, y))
    # Right curve (bottom to top)
    for k in range(steps, -1, -1):
        t = -1.0 + 2.0 * k / steps
        y = cy + t * hh
        x = xr + bulge_r * (1.0 - t * t)
        pts.append((x, y))
    return pts


def _draw_iris_diaphragm(c, cx, cy, r_outer, open_frac, n_blades, ink, paper, mid, light):
    """Accurate front mechanical drawing of overlapping curved iris aperture blades."""
    r_inner = max(r_outer * 0.16, r_outer * 0.72 * open_frac)
    c.circle(cx, cy, r_outer, paper, ink, sw=1.15)
    c.circle(cx, cy, r_outer * 0.88, None, mid, sw=0.55)

    # Outer graduated aperture tick ring
    tcmds = []
    for k in range(36):
        ang = 2 * math.pi * k / 36
        r1 = r_outer * (0.88 if k % 3 == 0 else 0.92)
        tcmds.append(
            f'M{_f(cx + r1 * math.cos(ang))} {_f(cy + r1 * math.sin(ang))}'
            f'L{_f(cx + r_outer * math.cos(ang))} {_f(cy + r_outer * math.sin(ang))}'
        )
    c.path(''.join(tcmds), None, ink, 0.5)

    # Overlapping iris blade chord lines tangent to inner aperture polygon
    inner_pts = []
    for k in range(n_blades):
        a = 2 * math.pi * k / n_blades - math.pi * 0.5
        inner_pts.append((cx + r_inner * math.cos(a), cy + r_inner * math.sin(a)))

    # Subtle radial shading inside blade annulus
    ann_pts = [(cx + r_outer * 0.86 * math.cos(2 * math.pi * k / 48),
                cy + r_outer * 0.86 * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    _hatch_poly(c, ann_pts, 45.0, 4.5, light, sw=0.4)

    # Draw each blade edge extending smoothly from aperture vertex to outer ring pivot
    for k in range(n_blades):
        p0 = inner_pts[k]
        p1 = inner_pts[(k + 1) % n_blades]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        dl = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dl, dy / dl
        # Extend chord line outward until it meets r_outer * 0.86
        # Solve |p0 + t*u - ctr|^2 = R^2
        R = r_outer * 0.86
        ox, oy = p0[0] - cx, p0[1] - cy
        b = 2 * (ox * ux + oy * uy)
        cc = ox * ox + oy * oy - R * R
        disc = max(0.0, b * b - 4 * cc)
        t_hit = (-b + math.sqrt(disc)) * 0.5
        hx, hy = p0[0] + ux * t_hit, p0[1] + uy * t_hit
        c.line(p0[0], p0[1], hx, hy, ink, 0.9)
        # Tiny blade pivot pin circle near outer track
        px = cx + (r_outer * 0.78) * math.cos(2 * math.pi * (k + 0.35) / n_blades)
        py = cy + (r_outer * 0.78) * math.sin(2 * math.pi * (k + 0.35) / n_blades)
        c.circle(px, py, 1.8, paper, ink, 0.65)

    # Clear bright polygonal opening in the center
    c.poly(inner_pts, paper, ink, sw=1.15)
    # Optical axis crosshairs
    _chain_line(c, cx - r_outer - 7, cy, cx + r_outer + 7, cy, mid, 0.4, 8, 2.5, 1.2)
    _chain_line(c, cx, cy - r_outer - 7, cx, cy + r_outer + 7, mid, 0.4, 8, 2.5, 1.2)


def _draw_knurl_thread_detail(c, cx, cy, r, ink, paper, mid, light):
    """Magnified Detail B showing helical focus thread teeth + diamond grip knurl clipped cleanly to loupe."""
    c.circle(cx, cy, r, paper, ink, sw=1.15)
    clip = _circle_poly(cx, cy, r - 3.6, steps=44)

    # Upper zone: crisp diamond-knurled outer grip ring pattern extending edge-to-edge
    grip = [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy - 10), (cx - r, cy - 10)]
    cp_grip = _clip_poly_convex(grip, clip)
    if len(cp_grip) >= 3:
        c.poly(cp_grip, paper, None, 0)
        _hatch_poly(c, cp_grip, 38.0, 4.4, ink, sw=0.45)
        _hatch_poly(c, cp_grip, -38.0, 4.4, ink, sw=0.45)
        c.poly(cp_grip, None, ink, sw=0.95)

    # Middle zone: mating multi-start sawtooth helicoid focusing thread spanning entire circle
    zig = []
    for k in range(17):
        tx = cx - r - 2 + k * 7.8
        zig.append((tx, cy + 4))
        zig.append((tx + 3.9, cy + 13))
    upper_body = [(cx - r, cy - 10), (cx + r, cy - 10), (cx + r, cy + 4)] + list(reversed(zig)) + [(cx - r, cy + 4)]
    _draw_clipped_poly(c, upper_body, clip, paper, ink, 0.9, hatch=(45.0, 3.6, mid, 0.42, False))

    lower_body = [(cx - r, cy + 13)] + zig + [(cx + r, cy + 13), (cx + r, cy + r), (cx - r, cy + r)]
    _draw_clipped_poly(c, lower_body, clip, paper, ink, 0.95, hatch=(-45.0, 3.6, ink, 0.42, False))

    # Crisp double circular loupe border
    c.circle(cx, cy, r - 3.2, None, mid, sw=0.45)
    c.circle(cx, cy, r, None, ink, sw=1.15)


def draw_optical_section(c, month):
    W, H = c.w, c.h
    paper, ink, _, mid, light = c.colors
    title, iris_open, n_blades, elements = OPTICAL_PLATES[month - 1]

    # 1. Outer DIN frame
    _din_sheet_frame(c, 42, 42, W - 42, H - 42, ink, mid, zones_x=4, zones_y=6)

    # 2. Top Swiss-Vitra Masthead (y=56..142)
    c.text(64, 102, MONTH_NAMES[month], 40.0, ink, font='bold', tracking=1.5)
    c.text(65, 122, f'OPTICAL ASSEMBLY  /  {title}  ·  AXIAL CUTAWAY EXPLOSION',
           8.0, mid, font='mono', tracking=0.7)

    # Right top corner: mini live aperture indicator + month numeral + 2027 (generous gap for wide months like 08/12)
    _draw_iris_diaphragm(c, W - 238, 92, 25, iris_open, n_blades, ink, paper, mid, light)
    c.line(W - 196, 62, W - 196, 124, ink, 0.75)
    c.text(W - 64, 98, f'{month:02d}', 40.0, ink, font='bold', align='right')
    c.text(W - 182, 84, '2027', 16.0, ink, font='bold', align='left', tracking=1.2)
    c.text(W - 182, 104, f'{_month_days(month)} DAYS', 8.0, mid, font='mono', align='left')
    c.text(W - 182, 119, f'{n_blades} BLADES', 7.5, mid, font='mono', align='left')
    c.line(42, 140, W - 42, 140, ink, 0.9)

    # 3. HERO EXPLODED OPTICAL LENS FULL AXIAL CUTAWAY (x=64..936, y=165..612)
    ax_y = 394.0  # Central optical axis
    ox = 488.0    # Center of optical system (shifted slightly right so left label breathes!)

    # Long horizontal DIN chain-dot optical axis
    _chain_line(c, 64, ax_y, W - 64, ax_y, ink, sw=0.55, long_d=18, gap=3.5, dot=1.8)
    c.text(64, ax_y - 10, 'OPTICAL', 6.2, mid, font='mono', tracking=0.5)
    c.text(64, ax_y + 13, 'AXIS', 6.2, mid, font='mono', tracking=0.5)

    # Focal / image plane on right (chain datum + sensor plane hatch)
    fp_x = 886.0
    _chain_line(c, fp_x, ax_y - 108, fp_x, ax_y + 108, ink, sw=0.6, long_d=10, gap=3, dot=1.5)
    c.line(fp_x + 4, ax_y - 78, fp_x + 4, ax_y + 78, ink, 1.8)
    _hatch_rect(c, fp_x + 4, ax_y - 78, 8, 156, 45.0, 4.0, mid, sw=0.45)

    # Exploded axial shifts per mechanical group
    g_shift = {0: -78.0, 1: -28.0, 2: 24.0, 3: 72.0}

    # Horizontal dashed axial explosion rails connecting separated barrel groups
    for ry_off in (-112, 112):
        _dotted_line(c, 134, ax_y + ry_off, 828, ax_y + ry_off, light, sw=0.5, dot=1.8, gap=3.2)

    # --- A. Exploded Slotted Lens Hood (far left, x=122..188) ---
    hx0, hx1 = 122, 188
    # Upper & lower sectioned tapered hood walls with anti-glare baffles (clean bright optical interior!)
    hood_top_w = [(hx0, ax_y - 108), (hx1, ax_y - 96), (hx1, ax_y - 84), (hx0, ax_y - 96)]
    hood_bot_w = [(hx0, ax_y + 108), (hx1, ax_y + 96), (hx1, ax_y + 84), (hx0, ax_y + 96)]
    for hw in (hood_top_w, hood_bot_w):
        c.poly(hw, paper, None, 0)
        _hatch_poly(c, hw, 45.0, 3.8, ink, sw=0.45)
        c.poly(hw, None, ink, sw=1.15)
    # Thin front & rear elliptical profile edges closing hood silhouette cleanly
    c.line(hx0, ax_y - 96, hx0, ax_y + 96, light, 0.5)
    c.line(hx1, ax_y - 84, hx1, ax_y + 84, light, 0.5)
    # Internal stepped anti-reflection light baffle ribs on both top & bottom walls
    for k in range(5):
        bx = hx0 + 11 + k * 10.5
        c.line(bx, ax_y - 94 + k * 2, bx, ax_y - 86 + k * 2, ink, 0.75)
        c.line(bx, ax_y + 94 - k * 2, bx, ax_y + 86 - k * 2, ink, 0.75)

    # Retaining ring floating between hood and front barrel (sectioned top & bottom)
    rrx = 212
    c.line(rrx + 4.5, ax_y - 74, rrx + 4.5, ax_y + 74, light, 0.45)
    for sy in (-88, 74):
        c.rect(rrx, ax_y + sy, 9, 14, paper, ink, sw=0.95)
        _hatch_rect(c, rrx, ax_y + sy, 9, 14, -45.0, 3.0, ink, 0.45)

    # --- B. Front Lens Barrel, Knurled Focus Sleeve & Helicoid Threads (x=236..458) ---
    fb_x0 = 236
    # Symmetrical top & bottom cutaway walls leaving the optical chamber completely clean!
    for sgn in (-1, 1):
        # Outer knurled focus ring collar (top shows exterior knurl hatch, bottom shows 45° metal section!)
        y_out = ax_y - 102 if sgn == -1 else ax_y + 84
        c.rect(fb_x0 + 54, y_out, 92, 18, paper, ink, sw=1.15)
        if sgn == -1:
            # Fine vertical grip-knurl ribs on exterior upper focus ring
            _hatch_rect(c, fb_x0 + 57, y_out + 2, 86, 14, 90.0, 3.8, ink, sw=0.52)
        else:
            _hatch_rect(c, fb_x0 + 54, y_out, 92, 18, 45.0, 3.6, ink, sw=0.45)
        # Inner lens cell housing wall (135° opposing metal hatch!)
        y_in = ax_y - 84 if sgn == -1 else ax_y + 68
        c.rect(fb_x0, y_in, 222, 16, paper, ink, sw=1.05)
        _hatch_rect(c, fb_x0, y_in, 222, 16, -45.0, 4.2, mid, sw=0.45)
        # Engraved focus scale collar shoulder on upper exterior
        if sgn == -1:
            c.rect(fb_x0 + 146, ax_y - 94, 76, 10, paper, ink, sw=0.9)
            for k in range(11):
                tx = fb_x0 + 152 + k * 6.4
                tlen = 7 if k % 2 == 0 else 4
                c.line(tx, ax_y - 94, tx, ax_y - 94 + tlen, ink, 0.55)
        else:
            # Sawtooth helical thread teeth along bottom focus ring engagement
            zpts = []
            for k in range(16):
                zx = fb_x0 + 58 + k * 5.2
                zpts.append((zx, ax_y + 84))
                zpts.append((zx + 2.6, ax_y + 80))
            _stroke_polyline(c, zpts, ink, sw=0.65)

    # --- C. Central Iris Aperture Diaphragm Slice (x=472..496) ---
    ix = ox - 4
    ap_h = max(14.0, 50.0 * iris_open)

    # --- D. Rear Barrel & Aperture Control Ring (x=512..700) ---
    rb_x0 = 512
    for sgn in (-1, 1):
        y_ap = ax_y - 94 if sgn == -1 else ax_y + 74
        c.rect(rb_x0, y_ap, 58, 20, paper, ink, sw=1.1)
        if sgn == -1:
            _hatch_rect(c, rb_x0 + 4, y_ap + 2, 24, 16, 90.0, 3.6, ink, sw=0.52)
            for k in range(5):
                tx = rb_x0 + 34 + k * 5.0
                c.line(tx, y_ap, tx, y_ap + 8, ink, 0.65)
        else:
            _hatch_rect(c, rb_x0, y_ap, 58, 20, 45.0, 3.6, ink, sw=0.45)
        y_rh = ax_y - 84 if sgn == -1 else ax_y + 64
        c.rect(rb_x0 + 58, y_rh, 130, 20, paper, ink, sw=1.05)
        _hatch_rect(c, rb_x0 + 58, y_rh, 130, 20, -45.0, 4.0, mid, sw=0.45)
    # Click-detent steel ball bearing in lower aperture collar
    c.circle(rb_x0 + 28, ax_y + 74, 3.2, paper, ink, 0.85)

    # --- E. Exploded Bayonet Mount Flange (x=738..808) ---
    mx0 = 740
    for sgn in (-1, 1):
        m_sec = [
            (mx0, ax_y + sgn * 52), (mx0 + 20, ax_y + sgn * 52), (mx0 + 20, ax_y + sgn * 62),
            (mx0 + 66, ax_y + sgn * 62), (mx0 + 66, ax_y + sgn * 74), (mx0 + 20, ax_y + sgn * 74),
            (mx0 + 20, ax_y + sgn * 88), (mx0, ax_y + sgn * 88),
        ]
        c.poly(m_sec, paper, None, 0)
        _hatch_poly(c, m_sec, 45.0, 3.2, ink, sw=0.45)
        c.poly(m_sec, None, ink, sw=1.15)
    # Bayonet center opening guide + flange fastener bolt
    c.line(mx0 + 20, ax_y - 52, mx0 + 20, ax_y + 52, light, 0.45)
    c.line(mx0 - 12, ax_y + 80, mx0 + 28, ax_y + 80, mid, 0.45)
    c.rect(mx0 + 2, ax_y + 77, 14, 6, paper, ink, sw=0.75)

    # --- F. Optical Glass Elements (cleanly floating inside the white cutaway chamber!) ---
    ray_pts_hi = [(112, ax_y - 44 * iris_open - 12)]
    ray_pts_lo = [(112, ax_y + 44 * iris_open + 12)]
    sorted_els = sorted(elements, key=lambda e: e[0])
    for idx_e, (ecx, thick, hh, bl, br, gid) in enumerate(sorted_els):
        gx = ox + ecx + g_shift[gid] * 0.48
        # Fit element height cleanly inside inner barrel walls
        eff_hh = min(hh, 66.0)
        poly = _lens_element_poly(gx, ax_y, thick, eff_hh, bl, br, steps=22)
        c.poly(poly, paper, None, 0)
        ang = 45.0 if idx_e % 2 == 0 else -45.0
        _hatch_poly(c, poly, ang, 8.8, ink, sw=0.42, double_offset=2.3)
        c.poly(poly, None, ink, sw=1.18)
        if gx < ix:
            t_prog = max(0.0, min(1.0, (gx - 235) / (ix - 235)))
            rh = (44 * iris_open + 12) * (1.0 - 0.35 * t_prog)
        else:
            t_prog = max(0.0, min(1.0, (gx - ix) / (fp_x - ix)))
            rh = (ap_h * 0.78) * (1.0 - 0.62 * t_prog)
        rh = min(rh, eff_hh * 0.82)
        ray_pts_hi.append((gx, ax_y - rh))
        ray_pts_lo.append((gx, ax_y + rh))

    # Central iris blade jaws closing toward optical axis
    c.rect(ix - 5, ax_y - 86, 10, 86 - ap_h, paper, ink, sw=1.15)
    _hatch_rect(c, ix - 5, ax_y - 86, 10, 86 - ap_h, 45.0, 3.2, ink, 0.45)
    c.rect(ix - 5, ax_y + ap_h, 10, 86 - ap_h, paper, ink, sw=1.15)
    _hatch_rect(c, ix - 5, ax_y + ap_h, 10, 86 - ap_h, 45.0, 3.2, ink, 0.45)
    c.poly([(ix - 5, ax_y - ap_h), (ix + 5, ax_y - ap_h), (ix, ax_y - ap_h + 4)], ink, None, 0)
    c.poly([(ix - 5, ax_y + ap_h), (ix + 5, ax_y + ap_h), (ix, ax_y + ap_h - 4)], ink, None, 0)

    # Marginal light rays converging smoothly to focal plane crosshairs
    ray_pts_hi.append((fp_x, ax_y))
    ray_pts_lo.append((fp_x, ax_y))
    _dashed_polyline(c, ray_pts_hi, ink, sw=0.58, dash=5.5, gap=3.0)
    _dashed_polyline(c, ray_pts_lo, ink, sw=0.58, dash=5.5, gap=3.0)
    c.circle(fp_x, ax_y, 3.0, paper, ink, 0.9)

    # --- G. Top & Bottom Clean Parallel Callout Rails + Dimension Chain ---
    top_y = 214
    bot_y = 576
    top_calls = [
        (155, ax_y - 102, 155, top_y, '01', 'LENS HOOD'),
        (336, ax_y - 102, 336, top_y, '02', 'FOCUS RING'),
        (ix,  ax_y - 86,  ix,  top_y, '03', 'IRIS BLADES'),
        (542, ax_y - 94,  604, top_y, '04', 'APERTURE RING'),
        (772, ax_y - 88,  772, top_y, '05', 'MOUNT FLANGE'),
    ]
    for tx, ty, ex, ey, code, lbl in top_calls:
        c.path(f'M{_f(tx)} {_f(ty)}L{_f(ex)} {_f(ey)}', None, ink, 0.55)
        c.circle(tx, ty, 1.8, ink, None, 0)
        c.rect(ex - 11, ey - 14, 22, 12, paper, ink, 0.6)
        c.text(ex, ey - 5.2, code, 6.8, ink, font='bold', align='center')
        c.text(ex, ey - 19, lbl, 6.5, mid, font='mono', align='center', tracking=0.4)

    bot_calls = [
        (216, ax_y + 88,  216, bot_y, '06', 'RETAINING RING'),
        (344, ax_y + 102, 344, bot_y, '07', 'HELICOID THREAD'),
        (612, ax_y + 84,  612, bot_y, '08', 'REAR HOUSING'),
        (fp_x, ax_y + 78, fp_x, bot_y, '09', 'FOCAL PLANE'),
    ]
    for tx, ty, ex, ey, code, lbl in bot_calls:
        c.path(f'M{_f(tx)} {_f(ty)}L{_f(ex)} {_f(ey)}', None, ink, 0.55)
        c.circle(tx, ty, 1.8, ink, None, 0)
        c.rect(ex - 11, ey + 2, 22, 12, paper, ink, 0.6)
        c.text(ex, ey + 10.8, code, 6.8, ink, font='bold', align='center')
        c.text(ex, ey + 24, lbl, 6.5, mid, font='mono', align='center', tracking=0.4)

    # Overall axial proportion dimension line cleanly centered between bottom callouts
    _dim_line(c, hx0, ax_y + 122, fp_x, ax_y + 122, offset=20.0, label='OPTICAL PATH',
              ink=ink, paper=paper, font_size=6.8)

    # 4. Middle Technical Micro-Graphics Band (y=624..818)
    c.line(42, 624, W - 42, 624, ink, 0.75)
    c.line(354, 624, 354, 818, light, 0.7)
    c.line(636, 624, 636, 818, light, 0.7)

    # Box 1: Large Iris Diaphragm Front Diagram (x=42..354)
    c.text(64, 646, 'DETAIL A  /  IRIS DIAPHRAGM', 7.5, ink, font='bold', tracking=0.8)
    _draw_iris_diaphragm(c, 198, 728, 62, iris_open, n_blades, ink, paper, mid, light)
    c.text(198, 807, f'{n_blades} OVERLAPPING CURVED BLADES', 6.6, mid, font='mono', align='center')

    # Box 2: Magnified Knurl & Helicoid Thread Detail (x=354..636)
    c.text(374, 646, 'DETAIL B  /  KNURL & HELICOID', 7.5, ink, font='bold', tracking=0.8)
    _draw_knurl_thread_detail(c, 495, 728, 60, ink, paper, mid, light)
    c.text(495, 807, 'GRIP KNURL & FOCUS THREAD', 6.6, mid, font='mono', align='center')

    # Box 3: Optical Element Summary & DIN Legend (x=636..958)
    c.text(656, 646, 'SECTION CONVENTIONS', 7.5, ink, font='bold', tracking=0.8)
    _din_projection_symbol(c, 916, 643, 11.0, ink)
    conv_items = [
        ('OPTICAL GLASS', 'glass'),
        ('OUTER HOUSING', 'metal1'),
        ('INNER BARREL', 'metal2'),
        ('LIGHT RAY PATH', 'dash'),
        ('OPTICAL AXIS', 'chain'),
    ]
    for idx_c, (clbl, ckind) in enumerate(conv_items):
        cy = 674 + idx_c * 24
        sx0, sx1 = 656, 712
        if ckind == 'glass':
            c.rect(sx0, cy - 8, sx1 - sx0, 11, paper, ink, 0.65)
            _hatch_rect(c, sx0, cy - 8, sx1 - sx0, 11, 45.0, 8.0, ink, 0.42, double_offset=2.0)
        elif ckind == 'metal1':
            c.rect(sx0, cy - 8, sx1 - sx0, 11, paper, ink, 0.65)
            _hatch_rect(c, sx0, cy - 8, sx1 - sx0, 11, 45.0, 3.6, ink, 0.42)
        elif ckind == 'metal2':
            c.rect(sx0, cy - 8, sx1 - sx0, 11, paper, ink, 0.65)
            _hatch_rect(c, sx0, cy - 8, sx1 - sx0, 11, -45.0, 3.6, mid, 0.42)
        elif ckind == 'dash':
            _dashed_line(c, sx0, cy - 2.5, sx1, cy - 2.5, ink, 0.6, 5.0, 3.0)
        else:
            _chain_line(c, sx0, cy - 2.5, sx1, cy - 2.5, ink, 0.55, 11.0, 2.8, 1.5)
        c.text(sx1 + 12, cy + 0.5, clbl, 7.0, ink, font='mono', tracking=0.4)
    c.text(656, 807, f'{len(elements)} GLASS ELEMENTS  ·  HALF-SECTION', 6.8, mid, font='mono')

    # 5. Bottom Precision Crosshair Calendar Grid (y=838..1344)
    _draw_monthly_grid_crosshair(c, month, 62, 836, W - 124, 508, ink, paper, mid, light)

    # Bottom technical micro footer
    c.text(64, H - 52, f'{MONTH_NAMES[month]} 2027   ·   OPTICAL CUTAWAY', 7.2, mid,
           font='mono', tracking=0.7)
    c.text(W - 64, H - 52, f'PLATE {month:02d} OF 12   ·   ' + ('SUNDAY FIRST' if c.first else 'MONDAY FIRST'), 7.2, mid,
           font='mono', align='right', tracking=0.7)


# ===========================================================================
# 8. DESIGN 3: DOMESTIC AXONOMETRIC (Year, Portrait, 1000 x 1414)
#    Exploded Architectural Cutaway of a Modernist Bauhaus Studio & Courtyard
# ===========================================================================

def _draw_architectural_plan(c, x0, y0, w, h, ink, paper, mid, light):
    """Crisp 2D orthographic architectural floor plan matching the axonometric house."""
    c.rect(x0, y0, w, h, paper, light, sw=0.55)
    # Outer walls with crisp black architectural poché hatch
    pad = 10
    px, py, pw, ph = x0 + pad, y0 + pad + 10, w - 2 * pad, h - 2 * pad - 18
    wt = 4.2
    # Main studio footprint (left 62%) + courtyard (right 38%)
    hw = pw * 0.62
    c.rect(px, py, hw, ph, paper, ink, 0.9)
    # Wall poché left, top, bottom-left
    _hatch_rect(c, px, py, hw, wt, 45.0, 2.6, ink, 0.45)
    _hatch_rect(c, px, py, wt, ph, 45.0, 2.6, ink, 0.45)
    _hatch_rect(c, px, py + ph - wt, hw * 0.65, wt, 45.0, 2.6, ink, 0.45)
    # Mullioned glazing line facing courtyard
    c.line(px + hw, py + wt, px + hw, py + ph - wt, ink, 0.8)
    c.line(px + hw - 2, py + wt, px + hw - 2, py + ph - wt, mid, 0.45)
    # Staircase treads in plan (upper-left zone)
    sx, sy, sw_s, sh_s = px + wt + 3, py + wt + 3, hw * 0.44, 15
    c.rect(sx, sy, sw_s, sh_s, paper, ink, 0.65)
    for k in range(1, 7):
        tx = sx + sw_s * k / 7.0
        c.line(tx, sy, tx, sy + sh_s, ink, 0.45)
    # Mezzanine edge dashed overhead line
    _dashed_line(c, px + hw * 0.48, py + wt, px + hw * 0.48, py + ph - wt, mid, 0.45, 3.0, 2.2)
    # Furniture outlines in plan (rug + daybed + coffee table)
    c.rect(px + wt + 6, py + ph - 28, 30, 18, paper, mid, 0.5)
    c.rect(px + wt + 10, py + ph - 25, 16, 7, paper, ink, 0.6)
    # Door swing arc at entrance
    dx, dy = px + hw * 0.65, py + ph - wt
    c.line(dx, dy, dx, dy - 12, ink, 0.65)
    c.path(f'M{_f(dx)} {_f(dy - 12)}A12 12 0 0 1 {_f(dx + 12)} {_f(dy)}', None, mid, 0.45)
    # Courtyard paving grid & reflecting basin (right 38%)
    cx0 = px + hw
    cw = pw - hw
    c.rect(cx0, py, cw, ph, None, ink, 0.65)
    for k in range(1, 4):
        c.line(cx0 + cw * k / 4.0, py, cx0 + cw * k / 4.0, py + ph, light, 0.4)
    for k in range(1, 5):
        c.line(cx0, py + ph * k / 5.0, cx0 + cw, py + ph * k / 5.0, light, 0.4)
    # Reflecting water basin
    c.rect(cx0 + 6, py + 8, cw - 12, ph * 0.42, paper, ink, 0.65)
    _hatch_rect(c, cx0 + 7, py + 9, cw - 14, ph * 0.42 - 2, 0.0, 3.2, mid, 0.35)
    # Minimalist geometric plan tree circle
    c.circle(cx0 + cw * 0.52, py + ph * 0.74, 9.5, paper, ink, 0.6)
    c.circle(cx0 + cw * 0.52, py + ph * 0.74, 1.5, ink, None, 0)
    # Section cut line A-A across plan
    _chain_line(c, px - 5, py + ph * 0.52, px + pw + 5, py + ph * 0.52, ink, 0.55, 8, 2.5, 1.2)
    c.text(x0 + 6, y0 + 12, 'PLAN  /  SECTION A–A', 6.4, ink, font='bold', tracking=0.5)
    # Crisp miniature architectural North compass arrow
    nx, ny = x0 + w - 13, y0 + 10
    c.circle(nx, ny, 4.5, paper, ink, 0.55)
    c.poly([(nx, ny - 4.2), (nx - 2.2, ny + 2.2), (nx + 2.2, ny + 2.2)], ink, None, 0)
    c.text(nx - 8, ny + 2.2, 'N', 6.0, mid, font='mono', align='right')


def draw_atelier_axon(c):
    W, H = c.w, c.h
    paper, ink, _, mid, light = c.colors

    # 1. Outer DIN frame
    _din_sheet_frame(c, 42, 42, W - 42, H - 42, ink, mid, zones_x=4, zones_y=6)

    # 2. Top Architectural Masthead + 2D Floor Plan Micro-Graphic (y=52..148)
    c.text(64, 112, '2027', 58.0, ink, font='bold', tracking=1.8)
    c.line(238, 60, 238, 128, ink, 0.9)
    c.text(254, 84, 'DOMESTIC AXONOMETRIC', 17.0, ink, font='bold', tracking=1.1)
    c.text(254, 105, 'MODERNIST STUDIO RESIDENCE  ·  EXPLODED ROOF & INTERIOR CUTAWAY',
           7.8, mid, font='mono', tracking=0.6)
    c.text(254, 122, 'ANNUAL CALENDAR   ·   365 DAYS   ·   52 WEEKS   ·   ' + ('SUNDAY FIRST' if c.first else 'MONDAY FIRST'),
           7.5, mid, font='mono', tracking=0.6)

    # Miniature 2D Plan on top-right
    _draw_architectural_plan(c, W - 216, 52, 152, 86, ink, paper, mid, light)
    c.line(42, 148, W - 42, 148, ink, 0.9)

    # 3. HERO AXONOMETRIC DOMESTIC ARCHITECTURE CUTAWAY (x=54..946, y=156..748)
    cam = IsoCam(ox=492, oy=556, scale=3.48, yaw_deg=42.0, elev_deg=30.0)

    # --- A. Foundation Plinth & Sunken Courtyard Slab ---
    # Dashed underground footing datum
    foot_pts = cam.poly3([(-68, -48, -9), (72, -48, -9), (72, 40, -9), (-68, 40, -9)])
    _dashed_polyline(c, foot_pts, light, sw=0.5, dash=4.5, gap=3.5, close=True)

    # Main concrete base plinth slab (X=-66..70, Y=-46..38, Z=-5..0)
    _draw_box_3d(c, cam, -66, -46, -5, 136, 84, 5, ink, paper, mid, sw=1.15,
                 front_hatch=(45.0, 4.0, mid, 0.42, False),
                 side_hatch=(-45.0, 4.0, mid, 0.42, False))

    # Interior Living Floor Grid & Courtyard Paving Slabs on Z = 0
    # Gridded paving in courtyard (X=16..68, Y=-44..36)
    court_q = cam.poly3([(16, -44, 0.1), (68, -44, 0.1), (68, 36, 0.1), (16, 36, 0.1)])
    _weave_quad(c, court_q[0], court_q[1], court_q[2], court_q[3], 6, 9, light, sw=0.45, margin=0.0)
    # Stepped courtyard terrace border & shallow reflecting basin (X=26..58, Y=-34..2)
    _draw_box_3d(c, cam, 24, -34, 0.0, 36, 34, 1.4, ink, paper, mid, sw=0.85)
    basin_q = cam.poly3([(26, -32, 1.45), (58, -32, 1.45), (58, -2, 1.45), (26, -2, 1.45)])
    c.poly(basin_q, paper, ink, sw=0.65)
    _hatch_poly(c, basin_q, 0.0, 3.6, mid, sw=0.38)  # Crisp horizontal architectural water ripples

    # Courtyard architectural wireframe tree & planter box (X=40..56, Y=12..28)
    _draw_box_3d(c, cam, 40, 12, 0, 16, 16, 5.5, ink, paper, mid, sw=0.9,
                 top_hatch=(45.0, 3.5, light, 0.4, True))
    tr_base, tr_top = cam.pt(48, 20, 5.5), cam.pt(48, 20, 26.0)
    c.line(tr_base[0], tr_base[1], tr_top[0], tr_top[1], ink, 1.25)
    # Crisp geometric CAD architectural canopy (concentric wireframe rings + radial ribs, zero cartoon!)
    for cz, cr in ((26, 9.5), (32, 13.0), (37, 8.5)):
        ring = [cam.pt(48 + cr * math.cos(2 * math.pi * k / 28),
                       20 + cr * math.sin(2 * math.pi * k / 28), cz) for k in range(28)]
        c.poly(ring, paper if cz == 32 else None, ink if cz == 32 else mid, sw=0.75 if cz == 32 else 0.45)
    for k in range(6):
        ang = math.pi * k / 6
        pa = cam.pt(48 + 13 * math.cos(ang), 20 + 13 * math.sin(ang), 32)
        pb = cam.pt(48 - 13 * math.cos(ang), 20 - 13 * math.sin(ang), 32)
        c.line(pa[0], pa[1], pb[0], pb[1], light, 0.4)

    # --- B. Load-Bearing Architectural Rear & Left Cutaway Walls (Z=0..56) ---
    # Rear North wall (Y=-44..-40, X=-64..16, Z=0..56) with crisp top 45° section poché!
    _draw_box_3d(c, cam, -64, -44, 0, 80, 4, 56, ink, paper, mid, sw=1.2,
                 top_hatch=(45.0, 3.2, ink, 0.55, False))
    # Left West wall (X=-64..-60, Y=-44..36, Z=0..56) with top 45° section poché!
    _draw_box_3d(c, cam, -64, -44, 0, 4, 80, 56, ink, paper, mid, sw=1.2,
                 top_hatch=(45.0, 3.2, ink, 0.55, False))
    # Rear low courtyard perimeter garden wall (Y=-44..-41, X=16..68, Z=0..18)
    _draw_box_3d(c, cam, 16, -44, 0, 52, 3, 18, ink, paper, mid, sw=1.0,
                 top_hatch=(45.0, 3.2, ink, 0.5, False))

    # Built-in full-height Bauhaus architectural bookshelf grid along Rear Wall (X=-12..14, Y=-40..-35, Z=0..46)
    _draw_box_3d(c, cam, -12, -40, 0, 26, 5, 44, ink, paper, mid, sw=0.85)
    # Shelf grid lines on front of bookshelf
    sh_q = cam.poly3([(-12, -35, 0), (14, -35, 0), (14, -35, 44), (-12, -35, 44)])
    _weave_quad(c, sh_q[0], sh_q[1], sh_q[2], sh_q[3], 4, 6, ink, sw=0.5, margin=0.02)
    # Miniature book blocks inside selected shelf compartments
    for bx, bz, bw in ((-10, 8, 5), (-3, 15, 6), (4, 22, 7), (-9, 29, 8), (2, 36, 6)):
        _draw_box_3d(c, cam, bx, -39, bz, bw, 3.6, 5.2, ink, paper, mid, sw=0.55)

    # --- C. Ground-Floor Modernist Living Interior Furniture ---
    # Woven geometric Bauhaus area rug on living floor (X=-44..6, Y=-18..24)
    rug_q = cam.poly3([(-44, -18, 0.3), (6, -18, 0.3), (6, 24, 0.3), (-44, 24, 0.3)])
    c.poly(rug_q, paper, ink, sw=0.75)
    _weave_quad(c, rug_q[0], rug_q[1], rug_q[2], rug_q[3], 14, 10, light, sw=0.38, margin=0.04)

    # Low modular Bauhaus daybed / sofa (X=-42..-10, Y=6..20, Z=0..10)
    _draw_box_3d(c, cam, -42, 6, 2.5, 32, 14, 5.0, ink, paper, mid, sw=0.95,
                 top_pattern=('slats', 3, True, mid, 0.5))
    _draw_box_3d(c, cam, -42, 16.5, 7.5, 32, 3.5, 6.0, ink, paper, mid, sw=0.9)
    # Thin steel sofa legs
    for lx in (-40, -12):
        for ly in (8, 18):
            pa, pb = cam.pt(lx, ly, 0), cam.pt(lx, ly, 2.5)
            c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.9)

    # Low glass & tubular steel coffee table (X=-34..-14, Y=-10..1, Z=0..6.5)
    for lx in (-33, -15):
        for ly in (-9, 0):
            pa, pb = cam.pt(lx, ly, 0), cam.pt(lx, ly, 6.2)
            c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.8)
    _draw_box_3d(c, cam, -34, -10, 6.0, 20, 11, 1.0, ink, paper, mid, sw=0.8,
                 top_pattern=('glass', mid, 0.4))

    # Minimalist cantilever lounge chair facing table (X=-6..4, Y=-6..4)
    _draw_box_3d(c, cam, -6, -6, 5.5, 10, 10, 1.4, ink, paper, mid, sw=0.8)
    _draw_box_3d(c, cam, 2.5, -6, 6.9, 1.5, 10, 8.5, ink, paper, mid, sw=0.8)
    for ly in (-5, 3):
        p1, p2, p3 = cam.pt(3, ly, 0), cam.pt(-5.5, ly, 0), cam.pt(-5.5, ly, 5.5)
        _stroke_polyline(c, [p1, p2, p3], ink, sw=0.85)

    # --- D. Open Architectural Floating Staircase (ascending from X=-16 to X=-44 along rear wall) ---
    n_treads = 10
    for k in range(n_treads):
        tx = -16.0 - k * 3.1
        tz = 2.6 + k * 2.55
        _draw_box_3d(c, cam, tx - 2.6, -39.5, tz, 2.8, 13.0, 1.1, ink, paper, mid, sw=0.75)
    # Crisp diagonal steel stringer & tubular stair handrail
    sr1, sr2 = cam.pt(-14, -26.5, 0), cam.pt(-45, -26.5, 27.5)
    hr1, hr2 = cam.pt(-14, -26.5, 11), cam.pt(-45, -26.5, 39.5)
    c.line(sr1[0], sr1[1], sr2[0], sr2[1], ink, 1.15)
    c.line(hr1[0], hr1[1], hr2[0], hr2[1], ink, 1.05)
    for k in (0, 3, 6, 9):
        t = k / 9.0
        bx = -14 + t * (-31)
        bz = t * 27.5
        pa, pb = cam.pt(bx, -26.5, bz), cam.pt(bx, -26.5, bz + 11.5)
        c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.7)

    # --- E. Cantilevered Upper Mezzanine Studio Floor (X=-60..-14, Y=-40..6, Z=26..29) ---
    _draw_box_3d(c, cam, -60, -40, 26, 46, 46, 2.8, ink, paper, mid, sw=1.15,
                 front_hatch=(45.0, 3.6, ink, 0.45, False),
                 side_hatch=(-45.0, 3.6, ink, 0.45, False))
    # Mezzanine tubular steel balustrade along front & right overhang edges
    bal_pts = [(-60, 5.5, 41), (-14.5, 5.5, 41), (-14.5, -26.5, 41)]
    bal_mid = [(-60, 5.5, 35), (-14.5, 5.5, 35), (-14.5, -26.5, 35)]
    _stroke_polyline(c, cam.poly3(bal_pts), ink, sw=1.0)
    _stroke_polyline(c, cam.poly3(bal_mid), mid, sw=0.6)
    for bx, by in ((-59, 5.5), (-44, 5.5), (-29, 5.5), (-14.5, 5.5), (-14.5, -10), (-14.5, -26)):
        pa, pb = cam.pt(bx, by, 28.8), cam.pt(bx, by, 41.0)
        c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.75)

    # Architect's Drafting Desk & Stool up on the Mezzanine!
    _draw_box_3d(c, cam, -52, -20, 38.5, 22, 13, 1.3, ink, paper, mid, sw=0.9,
                 top_hatch=(45.0, 4.5, light, 0.38, False))
    for lx in (-51, -31):
        for ly in (-19, -8):
            pa, pb = cam.pt(lx, ly, 28.8), cam.pt(lx, ly, 38.5)
            c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.75)
    # T-square & drafting sheet on desk
    sh_d = cam.poly3([(-49, -18, 39.9), (-34, -18, 39.9), (-34, -9, 39.9), (-49, -9, 39.9)])
    c.poly(sh_d, paper, ink, 0.55)
    _draw_cylinder_3d(c, cam, -41, -2, 35.5, 37.0, 3.6, ink, paper, mid, sw=0.75, steps=20, shade_lines=False)
    pa, pb = cam.pt(-41, -2, 28.8), cam.pt(-41, -2, 35.5)
    c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.85)

    # --- F. Mullioned Industrial Glazing Facade between Living Hall & Courtyard (X=16, Y=-40..36, Z=0..56) ---
    glz = cam.poly3([(16, -40, 0), (16, 36, 0), (16, 36, 56), (16, -40, 56)])
    _glass_reflections_quad(c, glz[0], glz[1], glz[2], glz[3], light, sw=0.45)
    # Crisp slender steel window mullions (4 bays × 4 horizontal transoms)
    for k in range(5):
        gy = -40 + k * 19.0
        pa, pb = cam.pt(16, gy, 0), cam.pt(16, gy, 56)
        c.line(pa[0], pa[1], pb[0], pb[1], ink, 1.05 if k in (0, 4) else 0.72)
    for k in range(5):
        gz = k * 14.0
        pa, pb = cam.pt(16, -40, gz), cam.pt(16, 36, gz)
        c.line(pa[0], pa[1], pb[0], pb[1], ink, 1.05 if k in (0, 4) else 0.62)

    # --- G. Exploded Floating Roof Slab & Sawtooth Clerestory Skylight (Z=77..81) ---
    rz = 77.0
    for rx, ry in ((-64, -44), (16, -44), (16, 36), (-64, 36)):
        pa, pb = cam.pt(rx, ry, 56.5), cam.pt(rx, ry, rz)
        _dotted_line(c, pa[0], pa[1], pb[0], pb[1], mid, sw=0.55, dot=2.2, gap=3.0)
    # Pendant lamp rod suspended on centerline into double-height living room!
    p_r1, p_r2 = cam.pt(-14, 12, rz), cam.pt(-14, 12, 42)
    _chain_line(c, p_r1[0], p_r1[1], p_r2[0], p_r2[1], mid, sw=0.45, long_d=7, gap=2.5, dot=1.2)
    _draw_cylinder_3d(c, cam, -14, 12, 39.5, 42.5, 4.8, ink, paper, mid, sw=0.85, steps=24, shade_lines=False)

    # Floating roof slab with recessed gravel/gridded membrane pattern
    _draw_box_3d(c, cam, -65, -45, rz, 82, 82, 3.6, ink, paper, mid, sw=1.2,
                 top_pattern=('weave', 10, 10, light, 0.35),
                 front_hatch=(45.0, 3.4, ink, 0.42, False),
                 side_hatch=(-45.0, 3.4, ink, 0.42, False))
    # Architectural Clerestory Monitor Skylight crowning the exploded roof!
    _draw_box_3d(c, cam, -46, -26, rz + 3.6, 44, 24, 11.5, ink, paper, mid, sw=1.1,
                 front_pattern=('glass', mid, 0.45),
                 top_hatch=(45.0, 4.5, light, 0.4, False))
    # Skylight mullions
    for k in range(1, 4):
        sx = -46 + k * 11.0
        pa, pb = cam.pt(sx, -2, rz + 3.6), cam.pt(sx, -2, rz + 15.1)
        c.line(pa[0], pa[1], pb[0], pb[1], ink, 0.65)

    # --- H. Architectural Datum Markers, Dimensions & Clean Margin Callouts ---
    # Elevation datum triangles cleanly in right white margin
    e_gnd = cam.pt(70, -44, 0)
    e_mez = cam.pt(16, -44, 28)
    e_rf = cam.pt(16, -44, rz)
    _elevation_marker(c, max(e_gnd[0] + 18, 796), e_gnd[1], 'GROUND LEVEL', ink, paper, side='right')
    _elevation_marker(c, max(e_mez[0] + 24, 796), e_mez[1], 'MEZZANINE', ink, paper, side='right')
    _elevation_marker(c, max(e_rf[0] + 24, 796), e_rf[1], 'ROOF DATUM', ink, paper, side='right')

    # Clean isometric dimensions strictly OUTSIDE the architectural footprint (bottom-left & bottom-right)
    d1, d2 = cam.pt(-66, 38, -5), cam.pt(70, 38, -5)
    _dim_line(c, d1[0], d1[1], d2[0], d2[1], offset=30.0, label='OVERALL LENGTH',
              ink=ink, paper=paper, font_size=6.8)
    d3, d4 = cam.pt(70, -46, -5), cam.pt(70, 38, -5)
    _dim_line(c, d3[0], d3[1], d4[0], d4[1], offset=-30.0, label='DEPTH',
              ink=ink, paper=paper, font_size=6.8)

    # Clean functional architectural callouts strictly inside left quiet margin (x <= 186)
    l_calls = [
        (cam.pt(-46, -2, rz + 12), 218, '01', 'SKYLIGHT MONITOR'),
        (cam.pt(-65, 10, rz + 2),  276, '02', 'EXPLODED ROOF'),
        (cam.pt(-56, -10, 39),     372, '03', 'MEZZANINE STUDIO'),
        (cam.pt(-42, -26, 20),     442, '04', 'OPEN STAIRWAY'),
        (cam.pt(-34, 14, 8),       586, '05', 'LIVING HALL'),
    ]
    for pt, ey, code, lbl in l_calls:
        _callout(c, pt[0], pt[1], min(pt[0] - 28, 204), ey, 186, code, lbl, ink, paper, side='left')

    # Two right-side callouts strictly inside right quiet margin (x >= 792)
    gl_p = cam.pt(16, 24, 34)
    _callout(c, gl_p[0], gl_p[1], max(gl_p[0] + 44, 770), 474, 790, '06', 'GLAZED FACADE', ink, paper, side='right')
    ct_p = cam.pt(52, 8, 1.5)
    _callout(c, ct_p[0], ct_p[1], max(ct_p[0] + 38, 770), 618, 790, '07', 'COURTYARD BASIN', ink, paper, side='right')

    # 4. Lower 4 x 3 Annual Calendar Matrix (y=758..1346)
    c.line(42, 748, W - 42, 748, ink, 0.9)
    _draw_annual_matrix(c, 64, 764, W - 128, 578, cols=4, rows=3,
                        ink=ink, paper=paper, mid=mid, light=light, gap_x=20.0, gap_y=16.0)

    # Bottom technical strip
    c.text(64, H - 52, '2027 ANNUAL CALENDAR   ·   DOMESTIC AXONOMETRIC CUTAWAY',
           7.2, mid, font='mono', tracking=0.7)
    c.text(W - 64, H - 52, 'SECTION A–A   ·   365 DAYS   ·   ' + ('SUNDAY FIRST' if c.first else 'MONDAY FIRST'),
           7.2, mid, font='mono', align='right', tracking=0.7)


# ===========================================================================
# 9. DESIGN 4: DIRECT-DRIVE DECK (Year, Landscape, 1414 x 1000)
#    Vertically Exploded Braun / Hi-Fi Direct-Drive Turntable + 3x4 Calendar
# ===========================================================================

def _draw_turntable_plan(c, x0, y0, w, h, ink, paper, mid, light):
    """Crisp miniature top-down orthographic Plan View of the turntable deck."""
    c.rect(x0, y0, w, h, paper, ink, sw=0.8)
    # Plinth outline
    px, py, pw, ph = x0 + 8, y0 + 8, w - 16, h - 16
    c.rect(px, py, pw, ph, paper, ink, sw=0.9)
    # Platter circle (left-center of plinth)
    pcx, pcy = px + pw * 0.42, py + ph * 0.50
    pr = min(pw * 0.34, ph * 0.43)
    c.circle(pcx, pcy, pr, paper, ink, sw=0.95)
    c.circle(pcx, pcy, pr * 0.88, None, mid, sw=0.45)
    c.circle(pcx, pcy, pr * 0.32, None, mid, sw=0.45)
    c.circle(pcx, pcy, 2.0, ink, None, 0)
    _chain_line(c, pcx - pr - 5, pcy, pcx + pr + 5, pcy, light, 0.4, 6, 2, 1)
    _chain_line(c, pcx, pcy - pr - 5, pcx, pcy + pr + 5, light, 0.4, 6, 2, 1)
    # Tonearm gimbal pivot + arm wand + headshell (right side)
    gx, gy = px + pw * 0.84, py + ph * 0.28
    c.circle(gx, gy, 7.0, paper, ink, 0.85)
    c.circle(gx, gy, 2.6, paper, ink, 0.65)
    c.line(gx, gy - 11, gx, gy + 36, ink, 1.1)
    c.rect(gx - 3.5, gy + 34, 7, 10, paper, ink, 0.75)
    # Pitch slider track bottom-right
    sx = px + pw * 0.89
    c.line(sx, py + ph * 0.56, sx, py + ph * 0.88, ink, 0.75)
    c.rect(sx - 3, py + ph * 0.70, 6, 4, ink, None, 0)
    # Start/stop button bottom-left
    c.rect(px + 6, py + ph - 14, 12, 8, paper, ink, 0.7)


def draw_turntable_draft(c):
    W, H = c.w, c.h
    paper, ink, _, mid, light = c.colors

    # 1. Outer DIN frame (landscape)
    _din_sheet_frame(c, 42, 42, W - 42, H - 42, ink, mid, zones_x=6, zones_y=4)

    # Vertical divider separating Left Exploded Mechanical Plate (42..682) & Right Annual Calendar (682..1372)
    split_x = 684
    c.line(split_x, 42, split_x, H - 94, ink, 0.9)
    # Full-width unified DIN bottom title strip (y=H-94..H-42)
    c.line(42, H - 94, W - 42, H - 94, ink, 0.9)

    # 2. Left Drafting Plate Header (x=62..664, y=56..102)
    c.text(64, 78, 'DIRECT-DRIVE TURNTABLE  /  EXPLODED STACK', 12.8, ink,
           font='bold', tracking=0.9)
    c.text(64, 95, 'VERTICAL AXIAL PROJECTION   ·   PARTS 01–08   ·   CUTAWAY PLINTH',
           7.3, mid, font='mono', tracking=0.6)
    _din_projection_symbol(c, 636, 79, 11.5, ink)
    c.line(42, 108, split_x, 108, light, 0.7)

    # 3. HERO VERTICALLY EXPLODED TURNTABLE STACK (x=54..672, y=116..896)
    # World coordinates:
    # Plinth: X = -44..44 (width 88), Y = -34..34 (depth 68)
    # Platter center: (cx=-7, cy=0), radius = 29
    # Tonearm gimbal center: (gx=31, gy=-18)
    # Exploded vertical Z tiers:
    #   z = -24..-18 : 4 Isolation Damping Feet
    #   z =   0..14  : Minimalist Plinth Chassis (with front-left ribbed cutaway!)
    #   z =  34..42  : Direct-Drive 12-Pole Motor Stator & Bearing Hub
    #   z =  66..74  : Tonearm Gimbal, Arm Wand, Counterweight & Headshell
    #   z =  88..97  : Machined Strobe Platter & Grooved Vinyl Mat
    #   z = 128..146 : Clear Hinged Acrylic Dust Cover
    cam = IsoCam(ox=368, oy=688, scale=3.20, yaw_deg=37.0, elev_deg=26.5)
    pcx, pcy = -8.0, 1.0
    gx, gy = 30.0, -17.0

    # Central vertical DIN chain-dot spindle axis piercing the entire assembly!
    ax_bot = cam.pt(pcx, pcy, -32)
    ax_top = cam.pt(pcx, pcy, 158)
    _chain_line(c, ax_bot[0], ax_bot[1], ax_top[0], ax_top[1], mid,
                sw=0.55, long_d=14, gap=3.2, dot=1.6)

    # Corner vertical dashed explosion rails linking dust cover -> plinth -> feet
    for fx, fy in ((-38, -28), (38, -28), (38, 28), (-38, 28)):
        pa, pb = cam.pt(fx, fy, -18), cam.pt(fx, fy, 128)
        _dotted_line(c, pa[0], pa[1], pb[0], pb[1], light, sw=0.45, dot=1.6, gap=3.2)

    # --- LAYER 1: Four Stepped Cylindrical Isolation Feet (z = -24..-17) ---
    foot_coords = [(-36, -26), (36, -26), (36, 26), (-36, 26)]
    for fx, fy in sorted(foot_coords, key=lambda p: cam.depth(p[0], p[1], -20)):
        pa, pb = cam.pt(fx, fy, -16), cam.pt(fx, fy, 0)
        _dotted_line(c, pa[0], pa[1], pb[0], pb[1], mid, 0.5, 1.8, 2.5)
        # Base rubber ring + stepped upper collar
        _draw_cylinder_3d(c, cam, fx, fy, -24, -20.5, 5.8, ink, paper, mid, sw=0.85, steps=24, shade_lines=True)
        _draw_cylinder_3d(c, cam, fx, fy, -20.5, -17.5, 3.6, ink, paper, mid, sw=0.8, steps=20, shade_lines=False)

    # --- LAYER 2: Minimalist Braun/Bauhaus Plinth Chassis (z = 0..14) ---
    _draw_box_3d(c, cam, -44, -34, 0, 88, 68, 14, ink, paper, mid, sw=1.2,
                 front_hatch=(45.0, 5.5, light, 0.35, False),
                 side_hatch=(-45.0, 4.8, light, 0.4, False), hidden=True)

    # Cutaway corner on front-left of plinth exposing internal structural aluminum ribs (Schraffur!)
    cut_top = cam.poly3([(-44, 12, 14), (-22, 12, 14), (-22, 34, 14), (-44, 34, 14)])
    c.poly(cut_top, paper, ink, sw=0.9)
    # Recessed cutaway cavity walls & hatched internal ribs
    for rx in (-39, -33, -27):
        rib = cam.poly3([(rx, 14, 14), (rx, 33, 14), (rx, 33, 6), (rx, 14, 6)])
        c.poly(rib, paper, ink, sw=0.65)
        _hatch_poly(c, rib, 45.0, 3.2, ink, 0.4)
    cut_front = cam.poly3([(-44, 34, 5), (-22, 34, 5), (-22, 34, 14), (-44, 34, 14)])
    _hatch_poly(c, cut_front, -45.0, 3.2, ink, 0.45)
    c.poly(cut_front, None, ink, sw=0.9)

    # Circular recessed motor well on plinth top deck
    well_r = 25.0
    well_pts = [cam.pt(pcx + well_r * math.cos(2 * math.pi * k / 48),
                       pcy + well_r * math.sin(2 * math.pi * k / 48), 14.1) for k in range(48)]
    c.poly(well_pts, paper, ink, sw=0.85)
    _hatch_poly(c, well_pts, 45.0, 5.8, light, 0.35)
    # Central spindle bearing socket in plinth
    _draw_cylinder_3d(c, cam, pcx, pcy, 14.0, 17.5, 4.2, ink, paper, mid, sw=0.85, steps=24, shade_lines=False)

    # Tactile Control Deck on Plinth Top (Right & Front-Right: Pitch Fader + Speed Pushbuttons)
    # Linear pitch slider slot & calibrated tick ladder (X=34..40, Y=2..28)
    sl_q = cam.poly3([(34, 2, 14.1), (40, 2, 14.1), (40, 28, 14.1), (34, 28, 14.1)])
    c.poly(sl_q, paper, ink, sw=0.75)
    s1, s2 = cam.pt(37, 5, 14.2), cam.pt(37, 25, 14.2)
    c.line(s1[0], s1[1], s2[0], s2[1], ink, 1.3)
    for k in range(9):
        ty = 5 + k * 2.5
        t1, t2 = cam.pt(32.5, ty, 14.2), cam.pt(34, ty, 14.2)
        c.line(t1[0], t1[1], t2[0], t2[1], ink, 0.55)
    _draw_box_3d(c, cam, 35.2, 13.5, 14.2, 3.6, 3.2, 2.2, ink, paper, mid, sw=0.8)

    # Tactile Start/Stop & 33/45 selector buttons front-right (X=16..28, Y=20..30)
    _draw_box_3d(c, cam, 18, 22, 14.1, 10, 7, 1.6, ink, paper, mid, sw=0.85)
    _draw_box_3d(c, cam, 18, 13, 14.1, 4.2, 4.2, 1.4, ink, paper, mid, sw=0.75)
    _draw_box_3d(c, cam, 24, 13, 14.1, 4.2, 4.2, 1.4, ink, paper, mid, sw=0.75)
    # Circular recessed tonearm base mount on plinth (X=30, Y=-17)
    tb_pts = [cam.pt(gx + 10.5 * math.cos(2 * math.pi * k / 36),
                     gy + 10.5 * math.sin(2 * math.pi * k / 36), 14.1) for k in range(36)]
    c.poly(tb_pts, paper, ink, sw=0.85)
    c.circle(*cam.pt(gx, gy, 14.1), 3.0, paper, ink, 0.7)

    # --- LAYER 3: Direct-Drive 12-Pole Motor Stator & Rotor Disc (z = 34..42) ---
    # Base stator PCB plate
    _draw_cylinder_3d(c, cam, pcx, pcy, 34.0, 36.5, 22.5, ink, paper, mid,
                      sw=1.0, steps=48, shade_lines=True,
                      top_rings=[(18.5, mid, 0.45), (8.5, ink, 0.6)])
    # 12 radially arranged electromagnetic copper-winding stator coils with fine hatch!
    coils = []
    for k in range(12):
        ang = 2 * math.pi * k / 12
        ccx = pcx + 14.2 * math.cos(ang)
        ccy = pcy + 14.2 * math.sin(ang)
        coils.append((cam.depth(ccx, ccy, 38.5), ccx, ccy))
    for _, ccx, ccy in sorted(coils):
        _draw_cylinder_3d(c, cam, ccx, ccy, 36.5, 40.5, 3.1, ink, paper, mid,
                          sw=0.75, steps=18, shade_lines=False,
                          top_hatch=(45.0, 2.2, ink, 0.4, False))
    # Central machined stainless drive spindle rising through stator
    _draw_cylinder_3d(c, cam, pcx, pcy, 36.5, 51.0, 2.2, ink, paper, mid,
                      sw=0.95, steps=24, shade_lines=True)

    # --- LAYER 4: Exploded Tonearm, Dual-Axis Gimbal, Counterweight & Headshell (z = 56..70) ---
    # Vertical axis linking plinth tonearm base up to gimbal pivot
    ta1, ta2 = cam.pt(gx, gy, 14.2), cam.pt(gx, gy, 62.0)
    _chain_line(c, ta1[0], ta1[1], ta2[0], ta2[1], mid, 0.5, 8, 2.5, 1.2)

    # Tonearm mounting collar & height-adjust micrometer ring
    _draw_cylinder_3d(c, cam, gx, gy, 54.0, 58.0, 9.5, ink, paper, mid,
                      sw=0.95, steps=32, shade_lines=True, strobe_ticks=14)
    # Gimbal yoke block & anti-skate dial
    _draw_box_3d(c, cam, gx - 4.8, gy - 4.8, 58.0, 9.6, 9.6, 9.0, ink, paper, mid, sw=0.95)
    _draw_cylinder_3d(c, cam, gx + 7.5, gy + 1.0, 58.0, 61.5, 3.0, ink, paper, mid,
                      sw=0.75, steps=18, shade_lines=False)
    # Rear Counterweight cylinder with calibrated weight scale ring
    cw_pts = [(gx, gy - 16, 63.0), (gx, gy - 6, 63.0)]
    _draw_tube_3d(c, cam, cw_pts, 8.2, ink, paper, mid, sw=1.05, cap_start=True, cap_end=False)
    # Precision S-curved tubular aluminum tonearm wand!
    arm_pts = _fillet_3d([
        (gx, gy - 6, 63.0), (gx, gy + 14, 63.0), (gx - 3.5, gy + 26, 63.0), (gx - 9.5, gy + 36, 63.0)
    ], 10.0, 7)
    _draw_tube_3d(c, cam, arm_pts, 2.3, ink, paper, mid, sw=1.0, shade_line=False)
    # Angled slotted headshell, cartridge block & stylus tip
    _draw_box_3d(c, cam, gx - 13.5, gy + 35.0, 61.2, 6.2, 9.5, 2.2, ink, paper, mid, sw=0.85,
                 top_pattern=('slats', 4, False, ink, 0.5))
    _draw_box_3d(c, cam, gx - 12.2, gy + 37.5, 58.0, 3.8, 5.5, 3.2, ink, paper, mid, sw=0.8)
    # Tiny diamond stylus cantilever line
    st1, st2 = cam.pt(gx - 10.3, gy + 41.5, 58.0), cam.pt(gx - 10.3, gy + 43.2, 55.2)
    c.line(st1[0], st1[1], st2[0], st2[1], ink, 0.9)

    # --- LAYER 5: Heavy Machined Strobe Platter & Grooved Vinyl Mat (z = 82..91) ---
    # Lower beveled platter rim with crisp radial stroboscope tick ring!
    _draw_cylinder_3d(c, cam, pcx, pcy, 82.0, 88.5, 30.0, ink, paper, mid,
                      sw=1.2, steps=64, shade_lines=False, strobe_ticks=28,
                      top_rings=[(28.5, ink, 0.7)], hidden_base=True)
    # Top rubber mat & grooved LP record surface with concentric micro-grooves!
    groove_rings = [(26.5, ink, 0.8)] + [(r_g, mid, 0.36) for r_g in (24.5, 22.8, 21.1, 19.4, 17.7, 16.0, 14.3, 12.6)]
    groove_rings += [(10.2, ink, 0.85), (3.5, ink, 0.65), (1.4, ink, 0.85)]
    _draw_cylinder_3d(c, cam, pcx, pcy, 88.5, 91.2, 28.2, ink, paper, mid,
                      sw=1.1, steps=64, shade_lines=True, top_rings=groove_rings)
    # Fine radial specular highlight sheen on vinyl surface
    for ang_d in (-25, -18, 155, 162):
        ar = math.radians(ang_d)
        p1 = cam.pt(pcx + 10.6 * math.cos(ar), pcy + 10.6 * math.sin(ar), 91.2)
        p2 = cam.pt(pcx + 26.0 * math.cos(ar), pcy + 26.0 * math.sin(ar), 91.2)
        c.line(p1[0], p1[1], p2[0], p2[1], light, 0.45)

    # --- LAYER 6: Clear Hinged Acrylic Dust Cover (z = 122..140) ---
    # Drawn as transparent CAD fine-line acrylic prism (dashed rear hidden lines + crisp glass reflections!)
    dc_x0, dc_y0, dc_z0 = -44, -34, 122
    dc_w, dc_d, dc_h = 88, 68, 18
    p = {
        '000': cam.pt(dc_x0, dc_y0, dc_z0), '100': cam.pt(dc_x0 + dc_w, dc_y0, dc_z0),
        '110': cam.pt(dc_x0 + dc_w, dc_y0 + dc_d, dc_z0), '010': cam.pt(dc_x0, dc_y0 + dc_d, dc_z0),
        '001': cam.pt(dc_x0, dc_y0, dc_z0 + dc_h), '101': cam.pt(dc_x0 + dc_w, dc_y0, dc_z0 + dc_h),
        '111': cam.pt(dc_x0 + dc_w, dc_y0 + dc_d, dc_z0 + dc_h), '011': cam.pt(dc_x0, dc_y0 + dc_d, dc_z0 + dc_h),
    }
    # Rear dashed hidden edges visible through acrylic
    rear_segs = [
        (p['000'][0], p['000'][1], p['100'][0], p['100'][1]),
        (p['000'][0], p['000'][1], p['010'][0], p['010'][1]),
        (p['000'][0], p['000'][1], p['001'][0], p['001'][1]),
    ]
    c.path(_dashed_segments_d(rear_segs, (4.0, 3.0)), None, mid, 0.5)
    # Crisp glass reflection diagonals on top & front faces
    _glass_reflections_quad(c, p['001'], p['101'], p['111'], p['011'], mid, sw=0.45)
    _glass_reflections_quad(c, p['010'], p['110'], p['111'], p['011'], light, sw=0.4)
    # Visible acrylic perimeter edges
    for a, b in [('001', '101'), ('101', '111'), ('111', '011'), ('011', '001'),
                 ('010', '110'), ('110', '100'), ('010', '011'), ('110', '111'), ('100', '101')]:
        c.line(p[a][0], p[a][1], p[b][0], p[b][1], ink, 0.95)
    # Twin rear spring hinge tabs on back edge of dust cover
    for hx in (-28, 22):
        _draw_box_3d(c, cam, hx, -35.8, 121.5, 6.5, 2.0, 5.5, ink, paper, mid, sw=0.75)

    # --- Numbered Callout Leaders strictly inside Clean Left & Right Quiet Margins ---
    left_calls = [
        (cam.pt(-44, -10, 134), 192, '01', 'DUST COVER'),
        (cam.pt(pcx - 28, pcy + 6, 89), 348, '02', 'STROBE PLATTER'),
        (cam.pt(pcx - 20, pcy + 6, 39), 506, '05', 'DRIVE STATOR'),
        (cam.pt(-40, 22, 11),           636, '06', 'CUTAWAY PLINTH'),
        (cam.pt(-36, 26, -21),          764, '08', 'ISOLATION FOOT'),
    ]
    for pt, ey, code, lbl in left_calls:
        _callout(c, pt[0], pt[1], min(pt[0] - 24, 178), ey, 162, code, lbl, ink, paper, side='left')

    right_calls = [
        (cam.pt(gx, gy - 12, 64),      426, '03', 'TONEARM GIMBAL'),
        (cam.pt(gx - 11, gy + 40, 62), 556, '04', 'HEADSHELL'),
        (cam.pt(38, 15, 16),           694, '07', 'PITCH CONTROL'),
    ]
    for pt, ey, code, lbl in right_calls:
        _callout(c, pt[0], pt[1], max(pt[0] + 24, 536), ey, 550, code, lbl, ink, paper, side='right')

    # Clean isometric overall width dimension strictly below isolation feet
    dw1, dw2 = cam.pt(-44, 34, -24), cam.pt(44, 34, -24)
    _dim_line(c, dw1[0], dw1[1], dw2[0], dw2[1], offset=30.0, label='DECK WIDTH',
              ink=ink, paper=paper, font_size=6.8)

    # 4. RIGHT COLUMN: 2027 Annual Masthead + Plan View + 3x4 Calendar Matrix (x=706..1352)
    rx0, rx1 = split_x + 24, W - 62
    rw = rx1 - rx0

    # Top masthead (y=54..152)
    c.text(rx0, 114, '2027', 60.0, ink, font='bold', tracking=1.6)
    c.line(rx0 + 174, 62, rx0 + 174, 134, ink, 0.9)
    c.text(rx0 + 190, 84, 'DIRECT-DRIVE DECK', 16.5, ink, font='bold', tracking=1.0)
    c.text(rx0 + 190, 105, 'ANNUAL CALENDAR   ·   365 DAYS', 8.0, mid, font='mono', tracking=0.6)
    c.text(rx0 + 190, 122, '2027   ·   '+('SUNDAY' if c.first else 'MONDAY')+' FIRST', 7.8, mid, font='mono', tracking=0.6)

    # Miniature Plan View schematic in upper-right corner
    _draw_turntable_plan(c, rx1 - 144, 54, 144, 88, ink, paper, mid, light)
    c.text(rx1 - 72, 152, 'PLAN VIEW', 6.4, mid, font='mono', align='center', tracking=0.7)

    c.line(rx0, 162, rx1, 162, ink, 0.85)

    # Spacious 3 columns x 4 rows Annual Calendar (y=176..892)
    _draw_annual_matrix(c, rx0, 176, rw, 714, cols=3, rows=4,
                        ink=ink, paper=paper, mid=mid, light=light, gap_x=22.0, gap_y=16.0)

    # 5. Full-width Unified DIN Title Block Footer (y=906..958)
    fy = H - 94
    c.line(392, fy, 392, H - 42, ink, 0.7)
    c.line(split_x, fy, split_x, H - 42, ink, 0.9)
    c.line(1062, fy, 1062, H - 42, ink, 0.7)

    c.text(64, fy + 21, 'ASSEMBLY', 6.4, mid, font='mono', tracking=0.7)
    c.text(64, fy + 38, 'DIRECT-DRIVE AUDIO TURNTABLE  ·  EXPLODED AXIAL STACK',
           8.2, ink, font='bold', tracking=0.5)

    c.text(412, fy + 21, 'DRAWING CONVENTIONS', 6.4, mid, font='mono', tracking=0.7)
    c.text(412, fy + 38, 'SOLID VISIBLE  ·  DASHED HIDDEN  ·  45° SECTION HATCH',
           7.4, ink, font='mono', tracking=0.3)

    c.text(rx0, fy + 21, 'SCHEDULE', 6.4, mid, font='mono', tracking=0.7)
    c.text(rx0, fy + 38, 'YEAR 2027   ·   12 MONTHS   ·   365 DAYS   ·   COMMON YEAR',
           8.0, ink, font='bold', tracking=0.5)

    c.text(1082, fy + 21, 'SERIES', 6.4, mid, font='mono', tracking=0.7)
    c.text(1082, fy + 38, 'EDITION 27  /  TECHNICAL DRAFTING', 8.0, ink, font='mono', tracking=0.5)


# ===========================================================================
# 10. Module Dispatch Entry Point
# ===========================================================================

def draw(c, i, month):
    if i == 0:
        draw_cantilever(c, month)
    elif i == 1:
        draw_modular_rack(c, month)
    elif i == 2:
        draw_optical_section(c, month)
    elif i == 3:
        draw_atelier_axon(c)
    elif i == 4:
        draw_turntable_draft(c)
    else:
        raise IndexError(f'Unknown design index: {i}')
