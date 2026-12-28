"""Edition 27 sculptural 3D kinetic typography year posters (2027).

Three radical editorial prints combining generative 3D projection, optical
refraction, and fluid-field typographic extrusion built directly from Inter
font outlines with all 365 dates integrated into the sculptural geometry.
"""

import calendar
from datetime import date
import math
import re

from engine import outline, shape

YEAR = 2027
MONTH_SHORT = (
    'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
    'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC',
)
WD_ONE = ('M', 'T', 'W', 'T', 'F', 'S', 'S')

DESIGNS = [
    (
        'torsion-sheets',
        'Torsion Sheets',
        'year',
        'P',
        ('f5f4f0', '0a0a0a', 'ee2000', '5c5b58', 'dcdad3'),
        'Twelve torque-rotated 3D architectural folios slicing a monumental 2027 monolith, each bearing its tilted weekday-aligned month strip.',
    ),
    (
        'fluted-refraction',
        'Fluted Refraction',
        'year',
        'P',
        ('070707', 'f6f6f4', 'ff2400', '202024', '8c8c92'),
        'Darkroom fluted-glass refraction and burnt-red chromatic dispersion over colossal Inter numerals, intersected by twelve full-height weekday date channels.',
    ),
    (
        'molten-meridian',
        'Molten Meridian',
        'year',
        'L',
        ('f8f8f6', '090909', '090909', '686866', 'dfdfd9'),
        'Monochrome 3D kinetic ribbon extrusion of liquified 2027 letterforms surging diagonally between stepped Swiss monthly terraces.',
    ),
]


# ---------------------------------------------------------------------------
# Inter outline parser, adaptive tessellator, and exact convex polygon clipper
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')


def _parse_glyph_contours(d_str, curve_tol=14.0, line_step=None):
    """Parse SVG path commands (M/L/H/V/Q/C/Z) into closed point contours."""
    tokens = _TOKEN_RE.findall(d_str)
    contours = []
    cur = []
    cx = cy = 0.0
    sx = sy = 0.0
    i = 0
    cmd = ''
    n = len(tokens)

    def add_line(x0, y0, x1, y1):
        if line_step:
            dist = math.hypot(x1 - x0, y1 - y0)
            steps = max(1, int(math.ceil(dist / line_step)))
            for k in range(1, steps + 1):
                t = k / steps
                cur.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        else:
            cur.append((x1, y1))

    def add_quad(x0, y0, x1, y1, x2, y2):
        mx = 0.5 * (x0 + x2)
        my = 0.5 * (y0 + y2)
        dev = math.hypot(x1 - mx, y1 - my)
        chord = math.hypot(x2 - x0, y2 - y0)
        steps = max(4, int(math.ceil(math.sqrt(max(dev, 1.0) / max(curve_tol, 0.5)) * 3.2)))
        if line_step:
            steps = max(steps, int(math.ceil(chord / line_step)))
        steps = min(steps, 36)
        for k in range(1, steps + 1):
            t = k / steps
            mt = 1.0 - t
            px = mt * mt * x0 + 2.0 * mt * t * x1 + t * t * x2
            py = mt * mt * y0 + 2.0 * mt * t * y1 + t * t * y2
            cur.append((px, py))

    def add_cubic(x0, y0, x1, y1, x2, y2, x3, y3):
        chord = math.hypot(x3 - x0, y3 - y0)
        steps = max(6, int(math.ceil(chord / max(line_step or curve_tol * 4.0, 6.0))))
        steps = min(steps, 36)
        for k in range(1, steps + 1):
            t = k / steps
            mt = 1.0 - t
            px = (mt ** 3) * x0 + 3 * mt * mt * t * x1 + 3 * mt * t * t * x2 + (t ** 3) * x3
            py = (mt ** 3) * y0 + 3 * mt * mt * t * y1 + 3 * mt * t * t * y2 + (t ** 3) * y3
            cur.append((px, py))

    while i < n:
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
        if cmd in ('M', 'm'):
            nx = float(tokens[i])
            ny = float(tokens[i + 1])
            i += 2
            if cmd == 'm':
                nx += cx
                ny += cy
            if len(cur) >= 3:
                contours.append(cur)
            cur = [(nx, ny)]
            cx = sx = nx
            cy = sy = ny
            cmd = 'L' if cmd == 'M' else 'l'
        elif cmd in ('L', 'l'):
            nx = float(tokens[i])
            ny = float(tokens[i + 1])
            i += 2
            if cmd == 'l':
                nx += cx
                ny += cy
            add_line(cx, cy, nx, ny)
            cx, cy = nx, ny
        elif cmd in ('H', 'h'):
            nx = float(tokens[i])
            i += 1
            if cmd == 'h':
                nx += cx
            add_line(cx, cy, nx, cy)
            cx = nx
        elif cmd in ('V', 'v'):
            ny = float(tokens[i])
            i += 1
            if cmd == 'v':
                ny += cy
            add_line(cx, cy, cx, ny)
            cy = ny
        elif cmd in ('Q', 'q'):
            x1 = float(tokens[i])
            y1 = float(tokens[i + 1])
            x2 = float(tokens[i + 2])
            y2 = float(tokens[i + 3])
            i += 4
            if cmd == 'q':
                x1 += cx
                y1 += cy
                x2 += cx
                y2 += cy
            add_quad(cx, cy, x1, y1, x2, y2)
            cx, cy = x2, y2
        elif cmd in ('C', 'c'):
            x1 = float(tokens[i])
            y1 = float(tokens[i + 1])
            x2 = float(tokens[i + 2])
            y2 = float(tokens[i + 3])
            x3 = float(tokens[i + 4])
            y3 = float(tokens[i + 5])
            i += 6
            if cmd == 'c':
                x1 += cx
                y1 += cy
                x2 += cx
                y2 += cy
                x3 += cx
                y3 += cy
            add_cubic(cx, cy, x1, y1, x2, y2, x3, y3)
            cx, cy = x3, y3
        elif cmd in ('Z', 'z'):
            if cur and math.hypot(sx - cx, sy - cy) > 1e-4:
                add_line(cx, cy, sx, sy)
            if len(cur) >= 3:
                contours.append(cur)
            cur = []
            cx, cy = sx, sy
            cmd = ''
        else:
            i += 1

    if len(cur) >= 3:
        contours.append(cur)
    return contours


def _text_contours(text, size, font='bold', tracking=0.0, curve_tol=12.0, line_step=None):
    """Return contours in screen-oriented coordinates (Y down, baseline at y=0)
    plus the exact tight bounding box (xmin, ymin, xmax, ymax)."""
    glyphs, _, upem = shape(font, text)
    s = size / upem
    all_contours = []
    xmin = ymin = 1e9
    xmax = ymax = -1e9
    for idx, (gid, gx, gy) in enumerate(glyphs):
        d = outline(font, gid)
        if not d:
            continue
        ox = gx * s + idx * tracking
        oy = -gy * s
        raw = _parse_glyph_contours(d, curve_tol=curve_tol, line_step=line_step)
        for poly in raw:
            pts = []
            for px, py in poly:
                sx = ox + px * s
                sy = oy - py * s
                if sx < xmin:
                    xmin = sx
                if sx > xmax:
                    xmax = sx
                if sy < ymin:
                    ymin = sy
                if sy > ymax:
                    ymax = sy
                pts.append((sx, sy))
            all_contours.append(pts)
    return all_contours, (xmin, ymin, xmax, ymax)


def _clip_halfplane(poly, a, b, d):
    """Sutherland-Hodgman clip keeping points with a*x + b*y <= d."""
    if not poly:
        return []
    out = []
    prev = poly[-1]
    prev_val = a * prev[0] + b * prev[1] - d
    prev_in = prev_val <= 1e-9
    for curr in poly:
        curr_val = a * curr[0] + b * curr[1] - d
        curr_in = curr_val <= 1e-9
        if curr_in != prev_in:
            denom = prev_val - curr_val
            if abs(denom) > 1e-12:
                t = prev_val / denom
                ix = prev[0] + t * (curr[0] - prev[0])
                iy = prev[1] + t * (curr[1] - prev[1])
                out.append((ix, iy))
        if curr_in:
            out.append(curr)
        prev = curr
        prev_val = curr_val
        prev_in = curr_in
    return out


def _clip_rect(contours, x0, y0, x1, y1):
    """Clip a multi-contour shape to axis-aligned rectangle [x0, x1] x [y0, y1]."""
    result = []
    for poly in contours:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        if max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1:
            continue
        p = _clip_halfplane(poly, -1.0, 0.0, -x0)
        if len(p) < 3:
            continue
        p = _clip_halfplane(p, 1.0, 0.0, x1)
        if len(p) < 3:
            continue
        p = _clip_halfplane(p, 0.0, -1.0, -y0)
        if len(p) < 3:
            continue
        p = _clip_halfplane(p, 0.0, 1.0, y1)
        if len(p) >= 3:
            result.append(p)
    return result


def _clip_xband(contours, x0, x1):
    """Clip a multi-contour shape to vertical strip x0 <= x <= x1."""
    result = []
    for poly in contours:
        xs = [p[0] for p in poly]
        if max(xs) < x0 or min(xs) > x1:
            continue
        p = _clip_halfplane(poly, -1.0, 0.0, -x0)
        if len(p) < 3:
            continue
        p = _clip_halfplane(p, 1.0, 0.0, x1)
        if len(p) >= 3:
            result.append(p)
    return result


def _contours_to_path(contours, prec=2):
    """Serialize closed contours into a compact SVG path string."""
    fmt = f'{{:.{prec}f}}'
    parts = []
    for poly in contours:
        if len(poly) < 3:
            continue
        pts = [f'{fmt.format(x)},{fmt.format(y)}' for x, y in poly]
        parts.append('M' + 'L'.join(pts) + 'Z')
    return ''.join(parts)


# ---------------------------------------------------------------------------
# 3D rotation & perspective projection utilities
# ---------------------------------------------------------------------------

def _rot_matrix(rx_deg, ry_deg, rz_deg):
    """3x3 Euler rotation matrix Rz * Ry * Rx."""
    rx, ry, rz = map(math.radians, (rx_deg, ry_deg, rz_deg))
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    return (
        (cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx),
        (sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx),
        (-sy, cy * sx, cy * cx),
    )


def _project_3d(u, v, w, mat, cx, cy, cz, vp_x, vp_y, focal=2400.0):
    """Transform local (u, v, w) by rotation matrix + world origin, then project."""
    r0, r1, r2 = mat
    wx = cx + r0[0] * u + r0[1] * v + r0[2] * w
    wy = cy + r1[0] * u + r1[1] * v + r1[2] * w
    wz = cz + r2[0] * u + r2[1] * v + r2[2] * w
    scale = focal / (focal + wz)
    return vp_x + (wx - vp_x) * scale, vp_y + (wy - vp_y) * scale, scale


def _solve_u_for_screen_x(target_x, v, mat, cx, cy, cz, vp_x, vp_y, focal):
    """Binary-search sheet-local u whose 3D projection lands exactly at screen x = target_x."""
    lo, hi = -700.0, 700.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        px, _, _ = _project_3d(mid, v, 0.0, mat, cx, cy, cz, vp_x, vp_y, focal)
        if px < target_x:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
# DESIGN 1: Torsion Sheets (Portrait 1000 x 1414)
# Volumetric 3D stack of 12 torque-rotated architectural folios with visible
# extruded bevel thickness, cast shadows, and a sliced monumental 2027 monolith.
# ---------------------------------------------------------------------------

def _draw_torsion_sheets(c):
    paper, ink, accent, mid, stone = c.colors
    W, H = c.w, c.h
    vp_x, vp_y, focal = W * 0.5, H * 0.5, 2250.0

    # Deep architectural obsidian void behind the cantilevered 3D sheet stack.
    c.rect(0, 0, W, H, c.mix(ink, paper, 0.05))
    void_rule = c.mix(ink, paper, 0.13)
    for gx in range(70, W, 140):
        c.line(gx, 0, gx, H, void_rule, 0.55)

    # Colossal full-bleed stacked "20" / "27" in canonical poster space.
    c20, b20 = _text_contours('20', 875.0, font='bold', tracking=-58.0, curve_tol=8.0)
    c27, b27 = _text_contours('27', 875.0, font='bold', tracking=-64.0, curve_tol=8.0)

    def place_contours(contours, bbox, target_cx, target_cy, sx=1.0, sy=1.0):
        mx = 0.5 * (bbox[0] + bbox[2])
        my = 0.5 * (bbox[1] + bbox[3])
        return [[(target_cx + (x - mx) * sx, target_cy + (y - my) * sy) for x, y in p] for p in contours]

    master_type = (
        place_contours(c20, b20, W * 0.52, H * 0.255, sx=1.10, sy=1.07)
        + place_contours(c27, b27, W * 0.48, H * 0.745, sx=1.10, sy=1.07)
    )

    sheet_w = 1140.0
    sheet_h = 204.0
    thickness = 22.0
    fascia_h = 33.0
    half_w = sheet_w * 0.5
    half_h = sheet_h * 0.5

    y_start = 126.0
    y_pitch = 109.5

    # Compute 12 helical torque transforms (positive rx exposes the thick 3D top bevel!).
    sheets = []
    for m in range(12):
        t = m / 11.0
        rz = -5.6 * math.cos(math.pi * t) + 1.9 * math.sin(2.0 * math.pi * t)
        ry = 16.5 * math.sin(1.65 * math.pi * t - 0.55)
        rx = 26.0 - 4.5 * math.cos(math.pi * t)
        cx = W * 0.5 + 48.0 * math.sin(1.55 * math.pi * t + 0.35)
        cy = y_start + m * y_pitch
        cz = 210.0 - m * 25.0
        mat = _rot_matrix(rx, ry, rz)
        type_dx = 46.0 * math.sin(1.65 * math.pi * t - 0.55)
        sheets.append((m, mat, cx, cy, cz, type_dx))

    wd_letters = c.headings(WD_ONE)
    sun_col = c.column(6)
    sat_col = c.column(5)

    for m, mat, cx, cy, cz, type_dx in sheets:
        month = m + 1
        is_quarter = (month in (1, 4, 7, 10))

        def proj(u, v, w=0.0):
            px, py, _ = _project_3d(u, v, w, mat, cx, cy, cz, vp_x, vp_y, focal)
            return (px, py)

        f_tl, f_tr = proj(-half_w, -half_h, 0.0), proj(half_w, -half_h, 0.0)
        f_br, f_bl = proj(half_w, half_h, 0.0), proj(-half_w, half_h, 0.0)
        b_tl, b_tr = proj(-half_w, -half_h, thickness), proj(half_w, -half_h, thickness)
        b_br, b_bl = proj(half_w, half_h, thickness), proj(-half_w, half_h, thickness)

        # 1. Deep architectural cast shadow projected behind the cantilevered slab onto the stack.
        sh_dx, sh_dy = 7.0, -17.0
        shadow_quad = [
            (b_tl[0] + sh_dx, b_tl[1] + sh_dy),
            (b_tr[0] + sh_dx, b_tr[1] + sh_dy),
            (b_br[0] + sh_dx, b_br[1] + sh_dy),
            (b_bl[0] + sh_dx, b_bl[1] + sh_dy),
        ]
        c.poly(shadow_quad, c.mix(ink, paper, 0.08))

        # 2. Visible 3D extruded slab edges (top bevel + left/right walls).
        #    Quarterly folios blaze with electric burnt acid red edge-painting!
        bevel_col = accent if is_quarter else c.mix(ink, paper, 0.16)
        side_col = c.mix(accent, ink, 0.35) if is_quarter else c.mix(ink, paper, 0.28)
        c.poly([f_tl, b_tl, b_bl, f_bl], side_col)
        c.poly([f_tr, f_br, b_br, b_tr], side_col)
        c.poly([f_tl, f_tr, b_tr, b_tl], bevel_col)

        # Crisp specular rim along the back ridge of the 3D top bevel.
        ridge_col = c.mix(accent, paper, 0.32) if is_quarter else c.mix(ink, paper, 0.42)
        c.line(b_tl[0], b_tl[1], b_tr[0], b_tr[1], ridge_col, 0.8)

        # 3. Front architectural paper face with alternating subtle tactile warmth.
        face_col = paper if (m % 2 == 0) else c.mix(paper, stone, 0.46)
        c.poly([f_tl, f_tr, f_br, f_bl], face_col)

        # Razor-sharp chamfer crease between 3D bevel and paper face.
        c.line(f_tl[0], f_tl[1], f_tr[0], f_tr[1], ink, 0.9)

        # 4. Monumental fractured 2027 typography clipped cleanly to this sheet's
        #    sculpture zone and projected into its exact 3D perspective plane!
        shifted = [[(x - cx - type_dx, y - cy) for x, y in poly] for poly in master_type]
        clipped = _clip_rect(shifted, -half_w + 1.0, -half_h + fascia_h + 0.8, half_w - 1.0, half_h - 0.5)
        if clipped:
            if is_quarter:
                # Surgical electric burnt acid red kinetic offset shadow on quarterly folios.
                echo_proj = [
                    [proj(u + 6.0, min(half_h - 0.5, v + 3.5), 0.0) for u, v in poly]
                    for poly in clipped
                ]
                c.path(_contours_to_path(echo_proj, 2), accent)

            main_proj = [[proj(u, v, 0.0) for u, v in poly] for poly in clipped]
            c.path(_contours_to_path(main_proj, 2), ink)

        # Structural black datum rule dividing the date fascia from the fractured sculpture.
        div_l = proj(-half_w, -half_h + fascia_h, 0.0)
        div_r = proj(half_w, -half_h + fascia_h, 0.0)
        c.line(div_l[0], div_l[1], div_r[0], div_r[1], ink, 0.9)

        # 5. Live-margin-guaranteed 37-column weekday-aligned date fascia ON the 3D sheet.
        #    Solve exact sheet-local u bounds corresponding to screen x in [38, W - 38]!
        v_base = -half_h + 23.8
        u_safe_l = max(-half_w + 26.0, _solve_u_for_screen_x(38.0, v_base, mat, cx, cy, cz, vp_x, vp_y, focal))
        u_safe_r = min(half_w - 26.0, _solve_u_for_screen_x(W - 40.0, v_base, mat, cx, cy, cz, vp_x, vp_y, focal))

        u_month = u_safe_l
        u_grid0 = u_safe_l + 96.0
        u_grid1 = u_safe_r
        col_step = (u_grid1 - u_grid0) / 36.0
        v_tick_top = -half_h + fascia_h - 5.2
        v_tick_bot = -half_h + fascia_h

        p_a, p_b = proj(u_month, v_base, 0.0), proj(u_grid1, v_base, 0.0)
        tilt_deg = math.degrees(math.atan2(p_b[1] - p_a[1], p_b[0] - p_a[0]))

        # Month index (01..12) + crisp 3-letter name anchored safely inside left live margin.
        mx, my, msc = _project_3d(u_month, v_base, 0.0, mat, cx, cy, cz, vp_x, vp_y, focal)
        c.text(mx, my, f'{month:02d}', 16.2 * msc, accent if is_quarter else ink, 'bold', 'left', tracking=-0.5, rotate=tilt_deg)
        nx, ny, nsc = _project_3d(u_month + 30.0, v_base - 0.5, 0.0, mat, cx, cy, cz, vp_x, vp_y, focal)
        c.text(nx, ny, MONTH_SHORT[m], 10.2 * nsc, ink, 'bold', 'left', tracking=1.0, rotate=tilt_deg)

        # Single-letter weekday alignment header along upper rim of Sheet 01 only.
        if m == 0:
            for col in range(37):
                u_c = u_grid0 + col * col_step
                wx, wy, wsc = _project_3d(u_c, -half_h + 9.2, 0.0, mat, cx, cy, cz, vp_x, vp_y, focal)
                wd_idx = col % 7
                is_we = wd_idx in (sat_col, sun_col)
                c.text(wx, wy, wd_letters[wd_idx], 6.4 * wsc, accent if is_we else mid, 'bold', 'center', rotate=tilt_deg)

        first_wd = date(YEAR, month, 1).weekday()
        offset = (first_wd - c.first) % 7
        ndays = calendar.monthrange(YEAR, month)[1]

        for d in range(1, ndays + 1):
            col = offset + d - 1
            u_c = u_grid0 + col * col_step
            dt_obj = date(YEAR, month, d)
            is_we = dt_obj.weekday() in (5, 6)
            dx, dy, dsc = _project_3d(u_c, v_base, 0.0, mat, cx, cy, cz, vp_x, vp_y, focal)
            cx_day, cy_day, _ = _project_3d(u_c, v_base - 4.0, 0.0, mat, cx, cy, cz, vp_x, vp_y, focal)

            if is_we:
                # Crisp acid-red datum tick ONLY beneath actual weekend dates.
                t0 = proj(u_c, v_tick_top, 0.0)
                t1 = proj(u_c, v_tick_bot, 0.0)
                c.line(t0[0], t0[1], t1[0], t1[1], accent, 1.1)

            c.text(
                dx,
                dy,
                str(d),
                (11.3 if is_we else 10.5) * dsc,
                accent if is_we else ink,
                'bold' if (is_we or d == 1) else 'sans',
                'center',
                rotate=tilt_deg,
            )
            c.day(dt_obj, cx_day, cy_day)


# ---------------------------------------------------------------------------
# DESIGN 2: Fluted Refraction (Portrait 1000 x 1414)
# Darkroom obsidian poster: colossal Inter Bold "20" / "27" optically refracted
# through cylindrical vertical glass flutes with burnt-acid-red chromatic
# dispersion, sliced by 12 symmetric full-height vertical weekday date channels.
# ---------------------------------------------------------------------------

def _refract_flute(contours, fx0, fx1, zoom, dx_shift, dy_shift, lens_pow, wave_amp, wave_phase):
    """Clip contours to magnified source window, then apply cylindrical lens refraction."""
    fc = 0.5 * (fx0 + fx1)
    fh = 0.5 * (fx1 - fx0)
    src_half = fh * zoom
    src_c = fc + dx_shift
    clipped = _clip_xband(contours, src_c - src_half, src_c + src_half)
    if not clipped:
        return []
    out = []
    inv_half = 1.0 / max(src_half, 1e-6)
    for poly in clipped:
        npoly = []
        for x, y in poly:
            u = (x - src_c) * inv_half
            u = max(-1.0, min(1.0, u))
            # Snell-inspired cylindrical rod refraction: magnifies center, pinches edges.
            u_lens = math.copysign(abs(u) ** lens_pow, u)
            nx = fc + fh * u_lens
            ny = y + dy_shift + wave_amp * (1.0 - u * u) * math.sin(y * 0.008 + wave_phase)
            npoly.append((nx, ny))
        out.append(npoly)
    return out


def _draw_fluted_refraction(c):
    paper, ink, accent, mullion, silver = c.colors
    W, H = c.w, c.h

    # Pure pitch-obsidian darkroom ground.
    c.rect(0, 0, W, H, paper)

    # Colossal slightly tilted "20" (upper) and "27" (lower) with clean mid-poster
    # breathing slit so both pairs read instantaneously from across a gallery room
    # while bleeding dramatically off all four edges.
    c20, b20 = _text_contours('20', 815.0, font='bold', tracking=-46.0, curve_tol=6.0, line_step=16.0)
    c27, b27 = _text_contours('27', 815.0, font='bold', tracking=-52.0, curve_tol=6.0, line_step=16.0)

    def place_rot(contours, bbox, tcx, tcy, sx, sy, angle_deg):
        mx = 0.5 * (bbox[0] + bbox[2])
        my = 0.5 * (bbox[1] + bbox[3])
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        res = []
        for poly in contours:
            pts = []
            for x, y in poly:
                dx = (x - mx) * sx
                dy = (y - my) * sy
                pts.append((tcx + dx * ca - dy * sa, tcy + dx * sa + dy * ca))
            res.append(pts)
        return res

    master_glyphs = (
        place_rot(c20, b20, W * 0.52, H * 0.232, 1.12, 1.04, -5.5)
        + place_rot(c27, b27, W * 0.48, H * 0.768, 1.12, 1.04, -5.5)
    )

    # Symmetric optical facade geometry around W/2 = 500:
    # - 12 obsidian calendar slits of width 28, pitch 80:
    #   Slit 0: [46, 74] (center 60) ... Slit 11: [926, 954] (center 940)
    # - Between adjacent slits: two 26-unit cylindrical glass flutes (22 interior flutes)
    # - Left bleed glass flute [0, 22] + dark weekday rail [22, 46] (ticks at x=34)
    # - Right bleed glass flutes [954, 977] and [977, 1000]
    slit_x0 = 46.0
    bay_w = 80.0
    slit_w = 28.0
    flute_w = (bay_w - slit_w) * 0.5  # 26.0

    flutes = [(0.0, 22.0)]
    for m in range(11):
        fx = slit_x0 + m * bay_w + slit_w
        flutes.append((fx, fx + flute_w))
        flutes.append((fx + flute_w, fx + 2.0 * flute_w))
    flutes.append((954.0, 977.0))
    flutes.append((977.0, 1000.0))

    glass_bg = c.mix(paper, ink, 0.038)
    glass_edge_dark = c.mix(paper, ink, 0.012)
    glass_hi = c.mix(paper, ink, 0.16)
    glass_rim = c.mix(paper, ink, 0.095)

    for idx, (fx0, fx1) in enumerate(flutes):
        fw = fx1 - fx0
        # Cylindrical rod subtle optical dark/light vertical body shading.
        c.rect(fx0, 0, fw, H, glass_bg)
        c.rect(fx0, 0, 2.4, H, glass_edge_dark)
        c.rect(fx1 - 2.4, 0, 2.4, H, glass_edge_dark)

        # Sweeping prismatic optical wave across all 25 flutes.
        phase = idx * 0.40
        dx_base = 18.0 * math.sin(0.54 * idx + 0.35)
        dy_base = 30.0 * math.sin(0.38 * idx - 0.35) + 12.0 * math.cos(0.86 * idx)

        # 1. Electric burnt acid red chromatic dispersion pass (shifted refractive index).
        red_polys = _refract_flute(
            master_glyphs,
            fx0 + 0.8,
            fx1 - 0.8,
            zoom=1.66,
            dx_shift=dx_base - 6.8,
            dy_shift=dy_base + 10.5,
            lens_pow=0.72,
            wave_amp=18.0,
            wave_phase=phase + 0.35,
        )
        if red_polys:
            c.path(_contours_to_path(red_polys, 2), accent)

        # 2. Subtle cool metallic silver opposing dispersion edge.
        cool_polys = _refract_flute(
            master_glyphs,
            fx0 + 0.8,
            fx1 - 0.8,
            zoom=1.50,
            dx_shift=dx_base + 3.4,
            dy_shift=dy_base - 4.2,
            lens_pow=0.48,
            wave_amp=14.0,
            wave_phase=phase - 0.15,
        )
        if cool_polys:
            c.path(_contours_to_path(cool_polys, 2), c.mix(ink, paper, 0.36))

        # 3. Hero blazing titanium-white refracted typography pass.
        white_polys = _refract_flute(
            master_glyphs,
            fx0 + 0.8,
            fx1 - 0.8,
            zoom=1.58,
            dx_shift=dx_base,
            dy_shift=dy_base,
            lens_pow=0.52,
            wave_amp=16.5,
            wave_phase=phase,
        )
        if white_polys:
            c.path(_contours_to_path(white_polys, 2), ink)

        # Crisp glass rod specular catchlight & seam hairline.
        c.line(fx0 + 0.5, 0, fx0 + 0.5, H, glass_rim, 0.55)
        c.line(fx0 + 2.8, 0, fx0 + 2.8, H, glass_hi, 0.55)

    # 2. Left dark weekday index rail [22, 46] + 12 full-height obsidian calendar channels.
    row_y0 = 104.0
    row_h = 34.8
    wd_letters = c.headings(WD_ONE)
    sat_r = c.column(5)
    sun_r = c.column(6)

    c.rect(22.0, 0, 24.0, H, paper)
    c.line(22.0, 0, 22.0, H, mullion, 0.65)
    for r in range(37):
        ry = row_y0 + r * row_h
        wd_idx = r % 7
        is_we = wd_idx in (sat_r, sun_r)
        c.text(
            34.0,
            ry,
            wd_letters[wd_idx],
            8.0,
            accent if is_we else c.mix(ink, paper, 0.64),
            'bold',
            'center',
        )

    we_tile_bg = c.mix(accent, paper, 0.78)
    for m in range(12):
        month = m + 1
        bx = slit_x0 + m * bay_w
        cx = bx + slit_w * 0.5
        is_q = month in (1, 4, 7, 10)

        # Pure obsidian vertical aperture with machined mullion seams.
        c.rect(bx, 0, slit_w, H, paper)
        c.line(bx, 0, bx, H, mullion, 0.75)
        c.line(bx + slit_w, 0, bx + slit_w, H, mullion, 0.75)

        # Crisp month index at top (live margin >= 28).
        c.text(cx, 54.0, f'{month:02d}', 14.0, ink, 'bold', 'center', tracking=-0.4)
        c.text(cx, 70.5, MONTH_SHORT[m], 7.4, accent if is_q else silver, 'bold', 'center', tracking=0.8)
        c.line(bx + 4.0, 81.5, bx + slit_w - 4.0, 81.5, accent if is_q else mullion, 1.0)

        first_wd = date(YEAR, month, 1).weekday()
        offset = (first_wd - c.first) % 7
        ndays = calendar.monthrange(YEAR, month)[1]

        for d in range(1, ndays + 1):
            r = offset + d - 1
            ry = row_y0 + r * row_h
            dt_obj = date(YEAR, month, d)
            is_we = dt_obj.weekday() in (5, 6)

            if is_we:
                # Deep obsidian-red luminous tile + razor-thin left electric red laser bar!
                c.rect(bx + 1.5, ry - 11.8, slit_w - 3.0, 15.6, we_tile_bg)
                c.rect(bx + 1.5, ry - 11.8, 2.0, 15.6, accent)
                c.text(cx + 0.6, ry, str(d), 12.2, accent, 'bold', 'center')
            else:
                c.text(cx, ry, str(d), 11.6, ink, 'bold' if d == 1 else 'sans', 'center')

            c.day(dt_obj, cx, ry - 4.0)


# ---------------------------------------------------------------------------
# DESIGN 3: Molten Meridian (Landscape 1414 x 1000)
# Pure stark black & white brutalist sculpture: 30-layer 3D liquified/warped
# kinetic ribbon extrusion of monumental "2027" surging diagonally across the
# full bleed between asymmetric stepped 3-2-1 / 1-2-3 Swiss calendar terraces.
# ---------------------------------------------------------------------------

def _draw_molten_meridian(c):
    paper, ink, _, mid, pale = c.colors
    W, H = c.w, c.h

    # Pure archival gallery white ground.
    c.rect(0, 0, W, H, paper)

    # Diagonal canyon geometry running from bottom-left to top-right:
    # Angle -35.5 deg opens generous diagonal headroom so the top bar of "7"
    # and the sweeping crest of "2" stay unmistakably iconic while bleeding off all 4 edges.
    ang = math.radians(-35.5)
    cos_a, sin_a = math.cos(ang), math.sin(ang)
    tx, ty = cos_a, sin_a
    nx, ny = -sin_a, cos_a
    org_x, org_y = W * 0.5, H * 0.5

    def to_screen(s, n):
        return org_x + s * tx + n * nx, org_y + s * ty + n * ny

    # 1. Subtle fluid-field streamline topography flowing across the full canvas,
    #    deflecting smoothly around the molten 2027 corridor.
    topo_col = c.mix(pale, paper, 0.32)
    for k in range(-15, 16):
        base_n = k * 34.0
        pts = []
        for step in range(-38, 39):
            s = step * 28.0
            swell = 22.0 * math.sin(s * 0.0064 + k * 0.22) + 10.0 * math.cos(s * 0.0115 - k * 0.16)
            pts.append(to_screen(s, base_n + swell))
        d_str = 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        c.path(d_str, None, topo_col, 0.5)

    # 2. High-precision densely subdivided monumental Inter Bold "2027" in canyon coords.
    glyph_specs = [
        ('2', -575.0, 18.0, 535.0),
        ('0', -195.0, -6.0, 560.0),
        ('2', 195.0, 10.0, 560.0),
        ('7', 558.0, -14.0, 535.0),
    ]
    base_contours = []
    for ch, s_pos, n_pos, sz in glyph_specs:
        cs, bb = _text_contours(ch, sz, font='bold', curve_tol=4.5, line_step=10.0)
        mx = 0.5 * (bb[0] + bb[2])
        my = 0.5 * (bb[1] + bb[3])
        for poly in cs:
            base_contours.append([
                (s_pos + (x - mx) * 1.04, n_pos + (y - my) * 1.02)
                for x, y in poly
            ])

    # 3. Pure Stark Black & White 30-Layer Accelerated 3D Liquified Extrusion:
    #    Exponential depth easing (u = t**1.35) compresses receding ribbons into
    #    hypnotic op-art pinstripes while opening wide sculptural grooves behind the
    #    pitch-black hero face!
    n_layers = 30
    n_limit = 250.0  # Soft hyperbolic envelope hugs the stepped terraces with razor clearance.

    def soft_clamp(val, limit):
        return limit * math.tanh(val / limit)

    for k in range(n_layers):
        t = k / (n_layers - 1)       # 0.0 (backmost) -> 1.0 (frontmost hero)
        u = t ** 1.32                # Accelerating perspective depth rhythm!

        z_scale = 0.78 + 0.23 * u
        s_shift = -84.0 * (1.0 - u) + 16.0 * math.sin(math.pi * u)
        n_shift = 66.0 * (1.0 - u) - 22.0 * math.sin(math.pi * u)
        twist = 0.095 * (1.0 - u)
        ct, st = math.cos(twist), math.sin(twist)
        phase = 1.55 * u

        warped = []
        for poly in base_contours:
            pts = []
            for s0, n0 in poly:
                sr = (s0 * ct - n0 * st) * z_scale
                nr = (s0 * st + n0 * ct) * z_scale

                # Smooth C-infinity fluid-field stretch & diagonal compression waves.
                s_liq = (
                    sr
                    + s_shift
                    + 46.0 * math.sin(nr * 0.0132 + phase)
                    + 24.0 * math.cos(sr * 0.0052 - 0.85 * phase)
                )
                r_center = math.hypot(sr * 0.52, nr)
                lens_pull = 1.0 + 0.14 * math.exp(-(r_center * r_center) / 105000.0) * math.sin(sr * 0.0075 + phase)
                n_raw = (
                    nr * lens_pull
                    + n_shift
                    + 30.0 * math.sin(sr * 0.0066 + 0.85 * phase)
                    + 14.0 * math.cos(nr * 0.0135 - 1.05 * phase)
                )
                n_liq = soft_clamp(n_raw, n_limit)
                pts.append(to_screen(s_liq, n_liq))
            warped.append(pts)

        # Pure stark monochrome zebra rhythm: strictly alternating ink & paper,
        # ending with paper at k = n_layers - 2 and solid pitch-black hero at k = n_layers - 1!
        col = paper if ((n_layers - 1 - k) % 2 == 1) else ink
        c.path(_contours_to_path(warped, 2), col)

    # 4. Asymmetric Stepped 3-2-1 (JAN-JUN) & 1-2-3 (JUL-DEC) Swiss Calendar Terraces.
    #    Zero boxes, zero fluff — razor-sharp monochrome Inter typography with solid
    #    obsidian weekend squares echoing the sculptural black mass.
    block_w = 180.0
    col_pitch = 200.0
    row_pitch = 166.0
    cell_w = block_w / 7.0
    cell_h = 19.8

    ul_x0, ul_y0 = 42.0, 38.0
    lr_x2 = W - 42.0 - block_w  # 1192.0
    lr_y2 = H - 38.0 - 146.0    # 816.0

    placements = [
        (1, ul_x0 + 0 * col_pitch, ul_y0 + 0 * row_pitch),
        (2, ul_x0 + 1 * col_pitch, ul_y0 + 0 * row_pitch),
        (3, ul_x0 + 2 * col_pitch, ul_y0 + 0 * row_pitch),
        (4, ul_x0 + 0 * col_pitch, ul_y0 + 1 * row_pitch),
        (5, ul_x0 + 1 * col_pitch, ul_y0 + 1 * row_pitch),
        (6, ul_x0 + 0 * col_pitch, ul_y0 + 2 * row_pitch),
        (7, lr_x2 - 0 * col_pitch, lr_y2 - 2 * row_pitch),
        (8, lr_x2 - 1 * col_pitch, lr_y2 - 1 * row_pitch),
        (9, lr_x2 - 0 * col_pitch, lr_y2 - 1 * row_pitch),
        (10, lr_x2 - 2 * col_pitch, lr_y2 - 0 * row_pitch),
        (11, lr_x2 - 1 * col_pitch, lr_y2 - 0 * row_pitch),
        (12, lr_x2 - 0 * col_pitch, lr_y2 - 0 * row_pitch),
    ]

    wd_letters = c.headings(WD_ONE)
    sat_col = c.column(5)
    sun_col = c.column(6)

    for month, bx, by in placements:
        # High-contrast editorial header: bold numeral + crisp tracked month code + black rule.
        c.text(bx, by + 15.5, f'{month:02d}', 17.0, ink, 'bold', 'left', tracking=-0.6)
        c.text(bx + block_w, by + 15.0, MONTH_SHORT[month - 1], 10.8, ink, 'bold', 'right', tracking=1.5)
        c.line(bx, by + 21.5, bx + block_w, by + 21.5, ink, 1.35)

        wd_y = by + 35.0
        for col in range(7):
            cx_cell = bx + (col + 0.5) * cell_w
            is_we = col in (sat_col, sun_col)
            c.text(cx_cell, wd_y, wd_letters[col], 7.2, ink if is_we else mid, 'bold', 'center')

        weeks = c.weeks(month, YEAR)
        grid_y0 = by + 53.0
        for r_idx, week in enumerate(weeks):
            ry = grid_y0 + r_idx * cell_h
            for col, d in enumerate(week):
                if not d:
                    continue
                cx_cell = bx + (col + 0.5) * cell_w
                dt_obj = date(YEAR, month, d)
                is_we = dt_obj.weekday() in (5, 6)
                if is_we:
                    c.rect(cx_cell - 10.2, ry - 11.4, 20.4, 15.2, ink)
                    c.text(cx_cell, ry, str(d), 10.3, paper, 'bold', 'center')
                else:
                    c.text(cx_cell, ry, str(d), 10.5, ink, 'bold' if d == 1 else 'sans', 'center')
                c.day(dt_obj, cx_cell, ry - 3.8)


def draw(c, i, month):
    if i == 0:
        _draw_torsion_sheets(c)
    elif i == 1:
        _draw_fluted_refraction(c)
    elif i == 2:
        _draw_molten_meridian(c)
    else:
        raise ValueError(f'Unknown sculpt design index: {i}')
