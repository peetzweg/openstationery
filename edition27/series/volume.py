"""Volume: three sculptural, stark monochrome-silver calendar posters in Inter."""
import calendar
import math
from datetime import date, timedelta

YEAR = 2027
DAY_ABBR = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
DAY_SHORT = ('MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU')

DESIGNS = [
    (
        'helical-torsion',
        'Helical Torsion',
        'year',
        'P',
        ('09090b', 'f4f4f5', 'ffffff', '9fa3aa', '26282d'),
        'All 365 days mapped along a 3D torqued double-helix ribbon with chrome line-screen shading.',
    ),
    (
        'radial-shutter',
        'Radial Shutter',
        'month',
        'P',
        ('f6f6f4', '09090b', '09090b', '8c9096', 'dbdde0'),
        'Overlapping 3D radial fan blades with modulated halftone dot-screen shadows around a Fresnel core.',
    ),
    (
        'lenticular-fold',
        'Lenticular Fold',
        'month',
        'L',
        ('e3e5e8', '0b0c0e', '000000', '7a7e86', 'fdfdfe'),
        'Six week bands folded into a curved-crease 3D accordion with vibrating lenticular optical slicing.',
    ),
]


def _f(v):
    return f'{v:.1f}'


def _poly_d(pts):
    return 'M' + 'L'.join(f'{_f(x)},{_f(y)}' for x, y in pts) + 'Z'


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def _vnorm(v):
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if ln < 1e-9:
        return (0.0, 0.0, -1.0)
    return (v[0] / ln, v[1] / ln, v[2] / ln)


def _vcross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _sliced_text(c, x, y, text, size, color, shadow_color, bg_color,
                 align='left', maxw=None, tracking=0, slice_count=13,
                 amp=3.4, phase=0.0):
    """Monumental Inter Bold display type with subtle lenticular louvre slicing."""
    if amp > 0:
        c.text(x + amp * 0.65, y + 0.5, text, size, shadow_color,
               font='bold', align=align, maxw=maxw, tracking=tracking)
    c.text(x, y, text, size, color, font='bold', align=align,
           maxw=maxw, tracking=tracking)
    w = c.width(text, size, 'bold', tracking=tracking)
    if maxw:
        w = min(w, maxw)
    if align == 'center':
        x0 = x - w * 0.5 - 6
    elif align == 'right':
        x0 = x - w - 6
    else:
        x0 = x - 6
    x1 = x0 + w + 12 + abs(amp)
    cap = size * 0.73
    top = y - cap
    parts = []
    for k in range(slice_count):
        t = (k + 0.5) / slice_count
        sy = top + t * cap
        # Thin near the middle for razor clarity, wider near top/bottom edges.
        edge = abs(2.0 * t - 1.0)
        wave = 0.5 + 0.5 * math.sin(t * math.pi * 2.4 + phase)
        lh = 0.75 + 2.05 * (edge ** 1.45) * (0.65 + 0.35 * wave)
        parts.append(
            f'M{_f(x0)},{_f(sy - lh * 0.5)}H{_f(x1)}V{_f(sy + lh * 0.5)}H{_f(x0)}Z'
        )
    c.path(''.join(parts), bg_color)


# ---------------------------------------------------------------------------
# 1. HELICAL TORSION — Annual Portrait (1000 x 1414)
# ---------------------------------------------------------------------------

def _helix_frame(t, side=1.0):
    """Return 3D spine point, horizontal tangent vector, and yaw angle."""
    ang = t * 2.0 * math.pi * 1.16 - 0.52
    if side > 0:
        x = 64.0 * math.sin(ang)
        z = 92.0 * math.cos(ang)
        yaw = 0.42 * math.sin(ang + 0.85)
    else:
        # Wider counter-helix sweeps behind and billows past both edges of the calendar.
        x = -142.0 * math.sin(ang + 0.18)
        z = -126.0 * math.cos(ang + 0.18)
        yaw = -0.66 * math.cos(ang + 0.32)
    y = -492.0 + t * 984.0
    tx, tz = math.cos(yaw), math.sin(yaw)
    return (x, y, z), (tx, 0.0, tz), yaw


def _proj_helix(pt, cx=500.0, cy=776.0, focal=1140.0):
    x, y, z = pt
    s = focal / (focal - z)
    return cx + x * s, cy + y * s, s


def _draw_helical_torsion(c):
    paper, ink, accent, silver, slate = c.colors
    W, H = c.w, c.h
    light = _vnorm((-0.44, -0.32, -0.84))
    half_vec = _vnorm((light[0], light[1], light[2] - 1.0))

    # Sparse concentric orbital arcs anchoring the deep void behind the double helix.
    bg_rings = []
    for k in range(16):
        r = 140 + k * 36
        step_a = 0.085
        for m in range(74):
            if (m + k) % 4 != 0:
                continue
            a0 = m * step_a
            a1 = a0 + step_a * 0.44
            x0 = 500 + r * math.cos(a0)
            y0 = 776 + r * 1.18 * math.sin(a0)
            x1 = 500 + r * math.cos(a1)
            y1 = 776 + r * 1.18 * math.sin(a1)
            if 32 <= x0 <= W - 32 and 196 <= y0 <= H - 56:
                bg_rings.append(f'M{_f(x0)},{_f(y0)}L{_f(x1)},{_f(y1)}')
    if bg_rings:
        c.path(''.join(bg_rings), None, c.mix(paper, silver, 0.12), 0.65)

    # Monolithic top title: 2027 with razor lenticular slicing.
    _sliced_text(
        c, 500, 164, str(YEAR), 164,
        ink, c.mix(paper, silver, 0.42), paper,
        align='center', tracking=-4.0, slice_count=15, amp=3.8, phase=0.4,
    )
    c.line(54, 184, 304, 184, c.mix(paper, silver, 0.40), 0.85)
    c.line(696, 184, 946, 184, c.mix(paper, silver, 0.40), 0.85)

    # Build 53-week calendar span honoring c.first (0=Monday, 6=Sunday).
    jan1 = date(YEAR, 1, 1)
    start = jan1 - timedelta(days=(jan1.weekday() - c.first) % 7)
    n_rows = 53
    half_w_front = 256.0
    half_w_back = 304.0
    row_h_3d = 14.0
    thick = 5.2

    # 1. Rear brushed-chrome counter-helix always rendered behind the date slats.
    front_l, front_r, back_l, back_r = [], [], [], []
    for k in range(106):
        t = k / 105
        pf, tgf, _ = _helix_frame(t, side=1.0)
        pb, tgb, _ = _helix_frame(t, side=-1.0)
        hwb = half_w_back + 58.0 * math.sin(t * math.pi)
        front_l.append(_proj_helix((pf[0] - tgf[0] * half_w_front, pf[1], pf[2] - tgf[2] * half_w_front))[:2])
        front_r.append(_proj_helix((pf[0] + tgf[0] * half_w_front, pf[1], pf[2] + tgf[2] * half_w_front))[:2])
        back_l.append(_proj_helix((pb[0] - tgb[0] * hwb, pb[1], pb[2] - tgb[2] * hwb))[:2])
        back_r.append(_proj_helix((pb[0] + tgb[0] * hwb, pb[1], pb[2] + tgb[2] * hwb))[:2])

    # Cross-tie helical lattice connecting back sculpture to front spine rhythm.
    ties = []
    for k in range(0, 106, 3):
        ties.append(f'M{_f(front_l[k][0])},{_f(front_l[k][1])}L{_f(back_l[k][0])},{_f(back_l[k][1])}')
        ties.append(f'M{_f(front_r[k][0])},{_f(front_r[k][1])}L{_f(back_r[k][0])},{_f(back_r[k][1])}')
    c.path(''.join(ties), None, c.mix(paper, silver, 0.24), 0.5)

    n_back = 132
    back_items = []
    for j in range(n_back):
        t0 = j / n_back
        t1 = (j + 1) / n_back
        tm = 0.5 * (t0 + t1)
        p0, tg0, _ = _helix_frame(t0, side=-1.0)
        p1, tg1, _ = _helix_frame(t1, side=-1.0)
        hw0 = half_w_back + 58.0 * math.sin(t0 * math.pi)
        hw1 = half_w_back + 58.0 * math.sin(t1 * math.pi)
        l0 = (p0[0] - tg0[0] * hw0, p0[1], p0[2] - tg0[2] * hw0)
        r0 = (p0[0] + tg0[0] * hw0, p0[1], p0[2] + tg0[2] * hw0)
        l1 = (p1[0] - tg1[0] * hw1, p1[1], p1[2] - tg1[2] * hw1)
        r1 = (p1[0] + tg1[0] * hw1, p1[1], p1[2] + tg1[2] * hw1)
        u_vec = _vnorm((r0[0] - l0[0], r0[1] - l0[1], r0[2] - l0[2]))
        v_vec = _vnorm((p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]))
        n_vec = _vcross(u_vec, v_vec)
        if n_vec[2] > 0:
            n_vec = (-n_vec[0], -n_vec[1], -n_vec[2])
        n_vec = _vnorm(n_vec)
        diff = max(0.0, _vdot(n_vec, light))
        spec = max(0.0, _vdot(n_vec, half_vec)) ** 8
        z_avg = 0.25 * (l0[2] + r0[2] + l1[2] + r1[2])
        back_items.append((z_avg, j, l0, r0, r1, l1, diff, spec, tm))
    back_items.sort(key=lambda it: it[0])

    for _, j, l0, r0, r1, l1, diff, spec, tm in back_items:
        p2 = [_proj_helix(p)[:2] for p in (l0, r0, r1, l1)]
        shade_t = _clamp(0.06 + 0.26 * diff + 0.34 * spec, 0.05, 0.62)
        c.poly(p2, c.mix(paper, silver, shade_t * 0.48))
        stripe_d = []
        for s_idx in range(3):
            v = (s_idx + 0.5) / 3.0
            sx0 = p2[0][0] + (p2[3][0] - p2[0][0]) * v
            sy0 = p2[0][1] + (p2[3][1] - p2[0][1]) * v
            sx1 = p2[1][0] + (p2[2][0] - p2[1][0]) * v
            sy1 = p2[1][1] + (p2[2][1] - p2[1][1]) * v
            stripe_d.append(f'M{_f(sx0)},{_f(sy0)}L{_f(sx1)},{_f(sy1)}')
        sw = 0.55 + 1.55 * (0.5 + 0.5 * math.sin(tm * 26.0 + j * 0.16)) * (0.35 + 0.65 * diff)
        line_col = c.mix(paper, accent, _clamp(0.20 + 0.58 * diff + 0.34 * spec, 0.15, 0.90))
        c.path(''.join(stripe_d), None, line_col, sw)

    rail_d = (
        'M' + 'L'.join(f'{_f(x)},{_f(y)}' for x, y in back_l)
        + 'M' + 'L'.join(f'{_f(x)},{_f(y)}' for x, y in back_r)
    )
    c.path(rail_d, None, c.mix(paper, silver, 0.46), 0.8)

    # 2. Front 53-week date slats — all strictly in front of the chrome sculpture, zero occlusion.
    month_anchors = {}
    for r in range(n_rows):
        t = r / (n_rows - 1)
        t_prev = max(0.0, (r - 0.5) / (n_rows - 1))
        t_next = min(1.0, (r + 0.5) / (n_rows - 1))
        pc, tg, yaw = _helix_frame(t, side=1.0)
        pp, _, _ = _helix_frame(t_prev, side=1.0)
        pn, _, _ = _helix_frame(t_next, side=1.0)
        dy_top = -row_h_3d * 0.5
        dy_bot = row_h_3d * 0.5

        u_vec = tg
        v_vec = _vnorm((pn[0] - pp[0], pn[1] - pp[1], pn[2] - pp[2]))
        n_vec = _vnorm(_vcross(u_vec, v_vec))
        if n_vec[2] > 0:
            n_vec = (-n_vec[0], -n_vec[1], -n_vec[2])
        diff = max(0.0, _vdot(n_vec, light))
        spec = max(0.0, _vdot(n_vec, half_vec)) ** 10
        twist_sheen = 0.5 + 0.5 * math.cos(t * 2.0 * math.pi * 1.16 - 0.52)
        lum = _clamp(0.18 + 0.48 * diff + 0.24 * twist_sheen + 0.44 * spec, 0.10, 1.0)

        p_tl = (pc[0] - tg[0] * half_w_front, pc[1] + dy_top, pc[2] - tg[2] * half_w_front)
        p_tr = (pc[0] + tg[0] * half_w_front, pc[1] + dy_top, pc[2] + tg[2] * half_w_front)
        p_br = (pc[0] + tg[0] * half_w_front, pc[1] + dy_bot, pc[2] + tg[2] * half_w_front)
        p_bl = (pc[0] - tg[0] * half_w_front, pc[1] + dy_bot, pc[2] - tg[2] * half_w_front)

        # Crisp dark halo backplate under slab separates it razor-cleanly from chrome rails.
        b_tl = (p_tl[0], p_tl[1] + 2.0, p_tl[2] - thick)
        b_tr = (p_tr[0], p_tr[1] + 2.0, p_tr[2] - thick)
        b_br = (p_br[0], p_br[1] + 2.0, p_br[2] - thick)
        b_bl = (p_bl[0], p_bl[1] + 2.0, p_bl[2] - thick)

        if tg[2] > 0.02:
            wall = [_proj_helix(p)[:2] for p in (p_bl, b_bl, b_tl, p_tl)]
            c.poly(wall, c.mix(paper, silver, 0.36))
        elif tg[2] < -0.02:
            wall = [_proj_helix(p)[:2] for p in (p_tr, b_tr, b_br, p_br)]
            c.poly(wall, c.mix(paper, silver, 0.36))
        lip = [_proj_helix(p)[:2] for p in (p_bl, p_br, b_br, b_bl)]
        c.poly(lip, c.mix(paper, slate, 0.85))

        row_has_m1 = None
        row_edge_l = _proj_helix(p_tl)[:2]
        row_edge_r = _proj_helix(p_tr)[:2]
        row_bot_l = _proj_helix(p_bl)[:2]
        row_bot_r = _proj_helix(p_br)[:2]
        for col in range(7):
            d = start + timedelta(days=r * 7 + col)
            u0 = -half_w_front + (col / 7.0) * (2.0 * half_w_front)
            u1 = -half_w_front + ((col + 1) / 7.0) * (2.0 * half_w_front)
            um = 0.5 * (u0 + u1)

            q0 = _proj_helix((pc[0] + tg[0] * u0, pc[1] + dy_top, pc[2] + tg[2] * u0))
            q1 = _proj_helix((pc[0] + tg[0] * u1, pc[1] + dy_top, pc[2] + tg[2] * u1))
            q2 = _proj_helix((pc[0] + tg[0] * u1, pc[1] + dy_bot, pc[2] + tg[2] * u1))
            q3 = _proj_helix((pc[0] + tg[0] * u0, pc[1] + dy_bot, pc[2] + tg[2] * u0))
            quad = [(q0[0], q0[1]), (q1[0], q1[1]), (q2[0], q2[1]), (q3[0], q3[1])]

            if d.year != YEAR:
                c.poly(quad, c.mix(paper, slate, 0.45), c.mix(paper, silver, 0.16), 0.35)
                continue

            is_wknd = d.weekday() >= 5
            is_m1 = (d.day == 1)
            col_grad = 0.5 + 0.5 * math.cos(((col + 0.5) / 7.0 - 0.35) * math.pi)
            cell_lum = _clamp(lum * (0.86 + 0.22 * col_grad), 0.10, 1.0)

            if is_m1:
                fill_col = accent
                txt_col = paper
                edge_col = accent
                row_has_m1 = (d.month, col)
            elif is_wknd:
                fill_col = c.mix(silver, accent, _clamp(0.22 + 0.68 * cell_lum, 0.18, 0.90))
                txt_col = paper
                edge_col = c.mix(silver, paper, 0.42)
            else:
                fill_col = c.mix(paper, slate, _clamp(0.58 + 0.48 * cell_lum, 0.48, 0.98))
                txt_col = accent if cell_lum > 0.30 else ink
                edge_col = c.mix(paper, silver, _clamp(0.26 + 0.46 * cell_lum, 0.20, 0.72))

            c.poly(quad, fill_col, edge_col, 0.45)

            if is_wknd and not is_m1:
                hatches = []
                for h_i in (0.14, 0.86):
                    hx0 = q0[0] + (q1[0] - q0[0]) * h_i
                    hy0 = q0[1] + (q1[1] - q0[1]) * h_i
                    hx1 = q3[0] + (q2[0] - q3[0]) * h_i
                    hy1 = q3[1] + (q2[1] - q3[1]) * h_i
                    hatches.append(f'M{_f(hx0)},{_f(hy0)}L{_f(hx1)},{_f(hy1)}')
                c.path(''.join(hatches), None, c.mix(silver, paper, 0.28), 0.45)

            if spec > 0.08 or is_m1:
                c.line(q0[0], q0[1], q1[0], q1[1],
                       accent if is_m1 else c.mix(silver, accent, _clamp(spec * 1.4, 0.22, 0.96)),
                       1.05 if is_m1 else 0.7)

            pm = _proj_helix((pc[0] + tg[0] * um, pc[1], pc[2] + tg[2] * um))
            cx, cy, s_cam = pm
            cell_w = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
            rot_deg = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0]))
            fsize = _clamp(10.0 * s_cam, 8.6, 11.4)
            label = str(d.day)
            nat_w = c.width(label, fsize, 'bold')
            foreshorten = max(0.45, abs(math.cos(yaw)))
            max_w = max(4.0, min(cell_w * 0.72, nat_w * foreshorten))
            c.text(cx, cy + fsize * 0.35, label, fsize, txt_col,
                   font='bold', align='center', maxw=max_w, rotate=rot_deg)
            c.day(d, cx, cy)

        # Anchor month label cleanly well outside the projected ribbon edge.
        if row_has_m1 is not None:
            m_num, _ = row_has_m1
            m_name = calendar.month_abbr[m_num].upper()
            mid_ly = 0.5 * (row_edge_l[1] + row_bot_l[1])
            mid_ry = 0.5 * (row_edge_r[1] + row_bot_r[1])
            # Pick whichever margin gives more unobstructed space.
            if row_edge_l[0] >= (W - row_edge_r[0]):
                ex, ey = row_edge_l[0], mid_ly
                tx = max(84.0, min(ex - 42.0, 148.0))
                month_anchors[m_num] = (tx, ey, ex, ey, 'right', m_name)
            else:
                ex, ey = row_edge_r[0], mid_ry
                tx = min(W - 84.0, max(ex + 42.0, W - 148.0))
                month_anchors[m_num] = (tx, ey, ex, ey, 'left', m_name)

        # Top weekday headers lifted cleanly above row 0.
        if r == 0:
            for col in range(7):
                wk_idx = (c.first + col) % 7
                u0 = -half_w_front + (col / 7.0) * (2.0 * half_w_front)
                u1 = -half_w_front + ((col + 1) / 7.0) * (2.0 * half_w_front)
                um = 0.5 * (u0 + u1)
                q0 = _proj_helix((pc[0] + tg[0] * u0, pc[1] + dy_top - 14.0, pc[2] + tg[2] * u0))
                q1 = _proj_helix((pc[0] + tg[0] * u1, pc[1] + dy_top - 14.0, pc[2] + tg[2] * u1))
                hx, hy, hs = _proj_helix((pc[0] + tg[0] * um, pc[1] + dy_top - 16.0, pc[2] + tg[2] * um))
                rot_deg = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0]))
                h_col = accent if wk_idx >= 5 else c.mix(paper, silver, 0.88)
                hsize = _clamp(8.8 * hs, 7.8, 10.2)
                nat_w = c.width(DAY_ABBR[wk_idx], hsize, 'bold', tracking=1.0)
                c.text(hx, hy, DAY_ABBR[wk_idx], hsize, h_col, font='bold',
                       align='center', maxw=max(8.0, nat_w * max(0.5, abs(math.cos(yaw)))),
                       tracking=1.0, rotate=rot_deg)

    # Render bold floating month callouts with clean subtle dark backing pill so they never fight chrome wings.
    for m_num in sorted(month_anchors):
        tx, ty, ex, ey, align, m_name = month_anchors[m_num]
        gap = 8.0 if align == 'right' else -8.0
        c.line(ex, ey, tx + gap, ey, c.mix(paper, silver, 0.82), 0.75)
        c.circle(ex, ey, 2.2, accent)
        pw = 50.0
        px = (tx - pw - 4.0) if align == 'right' else (tx - 4.0)
        c.rect(px, ty - 11.5, pw + 8.0, 26.5, paper)
        c.text(tx, ty + 3.0, m_name, 14.5, accent, font='bold', align=align, tracking=1.8)
        c.text(tx, ty + 12.5, f'{m_num:02d}', 8.2, c.mix(paper, silver, 0.78),
               font='sans', align=align, tracking=1.0)

    # Subtle bottom horizon anchor line closing the silhouette.
    c.line(54, H - 36, W - 54, H - 36, c.mix(paper, silver, 0.28), 0.75)
    c.text(54, H - 44, 'MON-SUN' if c.first == 0 else 'SUN-SAT', 8.5,
           c.mix(paper, silver, 0.68), font='bold', tracking=1.8)
    c.text(W - 54, H - 44, '365', 8.5,
           c.mix(paper, silver, 0.68), font='bold', align='right', tracking=1.8)


# ---------------------------------------------------------------------------
# 2. RADIAL SHUTTER — Monthly Portrait (1000 x 1414)
# ---------------------------------------------------------------------------

def _arc_blade(cx, cy, r_in, r_out, a0, a1, steps=8):
    outer = []
    inner = []
    for k in range(steps + 1):
        a = a0 + (a1 - a0) * (k / steps)
        ca, sa = math.cos(a), math.sin(a)
        outer.append((cx + r_out * ca, cy + r_out * sa))
        inner.append((cx + r_in * ca, cy + r_in * sa))
    inner.reverse()
    return outer + inner


def _draw_radial_shutter(c, month):
    paper, ink, accent, silver, pale = c.colors
    W, H = c.w, c.h
    n_days = calendar.monthrange(YEAR, month)[1]
    m_name = calendar.month_name[month].upper()

    # Monumental Swiss header with razor lenticular slicing.
    _sliced_text(
        c, 48, 168, m_name, 134,
        ink, c.mix(paper, silver, 0.44), paper,
        align='left', maxw=726, tracking=-3.2, slice_count=13, amp=3.0, phase=month * 0.4,
    )
    _sliced_text(
        c, W - 48, 168, f'{month:02d}', 134,
        c.mix(paper, ink, 0.46), c.mix(paper, pale, 0.78), paper,
        align='right', tracking=-4.0, slice_count=13, amp=2.4, phase=month * 0.4 + 1.2,
    )
    c.line(48, 198, W - 48, 198, ink, 1.4)
    c.text(48, 224, str(YEAR), 13.0, c.mix(paper, silver, 0.90), font='bold', tracking=2.4)
    c.text(W - 48, 224, f'{n_days} DAYS', 11.5, c.mix(paper, silver, 0.82),
           font='bold', align='right', tracking=1.8)

    # Turbine geometry — fixed 31-slot pitch across all 12 months.
    cx, cy = 500.0, 780.0
    total_slots = 31
    span_deg = 324.0
    step_deg = span_deg / total_slots
    start_deg = -90.0

    # Faint concentric construction arcs under empty tail slots (29..31 & 36-deg canyon).
    under_arcs = []
    for r_ring in (176, 232, 288, 344, 400, 444):
        pts = []
        a_start = math.radians(start_deg - 36.0)
        a_end = math.radians(start_deg + span_deg)
        for k in range(84):
            a = a_start + (a_end - a_start) * (k / 83.0)
            pts.append(f'{_f(cx + r_ring * math.cos(a))},{_f(cy + r_ring * math.sin(a))}')
        under_arcs.append('M' + 'L'.join(pts))
    c.path(''.join(under_arcs), None, c.mix(paper, pale, 0.85), 0.7)

    # Subtle radial ghost blades for unused tail slots (Feb/Apr/Jun/Sep/Nov) so set stays uniform.
    ghost_d = []
    for j in range(n_days, total_slots):
        a = math.radians(start_deg + j * step_deg + step_deg * 0.5)
        ghost_d.append(
            f'M{_f(cx + 178 * math.cos(a))},{_f(cy + 178 * math.sin(a))}'
            f'L{_f(cx + 422 * math.cos(a))},{_f(cy + 422 * math.sin(a))}'
        )
    if ghost_d:
        c.path(''.join(ghost_d), None, c.mix(paper, silver, 0.45), 0.85)

    # Subtle degree ticks in the open top-left 36-degree canyon for optical precision.
    canyon_ticks = []
    for k in range(13):
        a = math.radians(start_deg - 36.0 + k * 3.0)
        r0 = 408 if k % 3 == 0 else 420
        r1 = 446
        canyon_ticks.append(
            f'M{_f(cx + r0 * math.cos(a))},{_f(cy + r0 * math.sin(a))}'
            f'L{_f(cx + r1 * math.cos(a))},{_f(cy + r1 * math.sin(a))}'
        )
    c.path(''.join(canyon_ticks), None, c.mix(paper, silver, 0.58), 0.75)

    # Render overlapping 3D fan blades sequentially clockwise so each shingles the prior blade.
    light_ang = math.radians(-125.0)
    dark_dots_all = []
    mid_dots_all = []
    light_dots_all = []

    def add_dot(bucket, dx, dy, rad):
        # Fast crisp 8-segment circle approximation kept in one compound path per shade.
        r = round(rad, 2)
        if r < 0.35:
            return
        k = r * 0.5523
        bucket.append(
            f'M{_f(dx + r)},{_f(dy)}'
            f'C{_f(dx + r)},{_f(dy + k)},{_f(dx + k)},{_f(dy + r)},{_f(dx)},{_f(dy + r)}'
            f'C{_f(dx - k)},{_f(dy + r)},{_f(dx - r)},{_f(dy + k)},{_f(dx - r)},{_f(dy)}'
            f'C{_f(dx - r)},{_f(dy - k)},{_f(dx - k)},{_f(dy - r)},{_f(dx)},{_f(dy - r)}'
            f'C{_f(dx + k)},{_f(dy - r)},{_f(dx + r)},{_f(dy - k)},{_f(dx + r)},{_f(dy)}Z'
        )

    for j in range(n_days):
        day_num = j + 1
        d = date(YEAR, month, day_num)
        is_wknd = d.weekday() >= 5
        is_week_start = (d.weekday() == c.first)

        # Gentle spiral expansion from Day 1 (r=422) to Day 31 (r=448).
        r_in = 166.0 + 10.0 * math.sin(j * 0.42 + month * 0.3)
        r_out = 422.0 + 26.0 * (j / 30.0)
        a0 = math.radians(start_deg + j * step_deg - 1.1)
        a1 = math.radians(start_deg + (j + 1) * step_deg + 1.0)
        a_mid = 0.5 * (a0 + a1)

        # Volumetric blade shadow cast clockwise onto previous blade.
        shad_poly = _arc_blade(cx, cy, r_in + 4.0, r_out - 2.0,
                               a0 - math.radians(1.9), a0 + math.radians(1.2), steps=6)
        c.poly(shad_poly, c.mix(paper, ink, 0.24 if not is_wknd else 0.36))

        # Main blade face.
        face_lit = 0.5 + 0.5 * math.cos(a_mid - light_ang)
        if is_wknd:
            blade_fill = c.mix(ink, silver, 0.08 * face_lit)
            edge_stroke = c.mix(paper, ink, 0.85)
            num_col = paper
            wk_col = c.mix(paper, silver, 0.62)
        else:
            blade_fill = c.mix(paper, pale, 0.52 * (1.0 - face_lit))
            edge_stroke = c.mix(paper, ink, 0.68)
            num_col = ink
            wk_col = c.mix(paper, ink, 0.58)

        blade_poly = _arc_blade(cx, cy, r_in, r_out, a0, a1, steps=6)
        c.poly(blade_poly, blade_fill, edge_stroke, 0.7)

        # Razor specular bevel along leading radial edge.
        lead_a = a0 + math.radians(0.6)
        c.line(
            cx + r_in * math.cos(lead_a), cy + r_in * math.sin(lead_a),
            cx + r_out * math.cos(lead_a), cy + r_out * math.sin(lead_a),
            c.mix(paper, silver, 0.35) if is_wknd else paper,
            1.15,
        )

        # Modulated halftone dot-screen across blade face (r_in+12 .. r_out-98).
        r_d0 = r_in + 12.0
        r_d1 = r_out - 96.0
        n_rings = 15
        n_tan = 4
        for ri in range(n_rings):
            tr = ri / (n_rings - 1)
            rr = r_d0 + tr * (r_d1 - r_d0)
            for ti in range(n_tan):
                tu = (ti + 0.5) / n_tan
                # Concentrate dot density near overlapping shadow lip (tu->0) & hub (tr->0).
                ang_d = a0 + (a1 - a0) * (0.13 + 0.70 * tu)
                shadow_fall = (1.0 - tu) ** 1.18 * 0.68 + (1.0 - tr) * 0.52
                wave = 0.5 + 0.5 * math.sin(tr * 6.4 + j * 0.55)
                dot_strength = _clamp(shadow_fall * (0.64 + 0.36 * wave) * (1.12 - 0.28 * face_lit), 0.12, 1.0)
                rad = 0.45 + 2.55 * dot_strength * (0.74 + 0.26 * tr)
                dx = cx + rr * math.cos(ang_d)
                dy = cy + rr * math.sin(ang_d)
                if is_wknd:
                    add_dot(light_dots_all, dx, dy, rad * 0.86)
                elif dot_strength > 0.54:
                    add_dot(dark_dots_all, dx, dy, rad * 0.90)
                else:
                    add_dot(mid_dots_all, dx, dy, rad * 0.85)

        # Week-start structural cleavage spine honoring c.first (0=Mon, 6=Sun).
        if is_week_start:
            c.line(
                cx + (r_in - 13.0) * math.cos(a0), cy + (r_in - 13.0) * math.sin(a0),
                cx + (r_out + 18.0) * math.cos(a0), cy + (r_out + 18.0) * math.sin(a0),
                ink, 1.65,
            )
            c.circle(
                cx + (r_out + 22.0) * math.cos(a0),
                cy + (r_out + 22.0) * math.sin(a0),
                2.8, ink,
            )

        # Typography centered precisely on the exposed visible face of each blade.
        r_num = r_out - 30.0
        r_wk = r_out - 70.0
        a_txt = math.radians(start_deg + (j + 0.43) * step_deg)
        nx = cx + r_num * math.cos(a_txt)
        ny = cy + r_num * math.sin(a_txt)
        wx = cx + r_wk * math.cos(a_txt)
        wy = cy + r_wk * math.sin(a_txt)

        deg_norm = math.degrees(a_txt) % 360.0
        # Keep text effortlessly readable on left hemisphere by flipping 180 deg.
        rot_deg = deg_norm + 180.0 if 90.0 < deg_norm < 270.0 else deg_norm
        rad_perp = math.radians(rot_deg + 90.0)
        c.text(nx + math.cos(rad_perp) * 7.8, ny + math.sin(rad_perp) * 7.8,
               f'{day_num:02d}', 22.5, num_col, font='bold', align='center',
               tracking=-0.4, rotate=rot_deg)
        c.text(wx + math.cos(rad_perp) * 3.6, wy + math.sin(rad_perp) * 3.6,
               DAY_SHORT[d.weekday()], 10.5, wk_col, font='bold', align='center',
               tracking=0.9, rotate=rot_deg)
        c.day(d, nx, ny)

    # Flush batched halftone dot paths in 3 tonal passes for clean tiny SVGs.
    if mid_dots_all:
        c.path(''.join(mid_dots_all), c.mix(paper, silver, 0.72))
    if dark_dots_all:
        c.path(''.join(dark_dots_all), c.mix(paper, ink, 0.78))
    if light_dots_all:
        c.path(''.join(light_dots_all), c.mix(paper, silver, 0.42))

    # Central Fresnel optical dot-field hub.
    c.circle(cx, cy, 160.0, paper, ink, 1.3)
    hub_dark = []
    hub_silver = []
    for ri in range(11):
        rr = 76.0 + ri * 7.4
        n_pts = int(28 + ri * 4)
        for pi in range(n_pts):
            a = (pi / n_pts) * 2.0 * math.pi + ri * 0.09
            moire = 0.5 + 0.5 * (
                math.sin(rr * 0.14) * math.cos(a * 4.0)
                + 0.4 * math.sin(a * 7.0 - ri * 0.5)
            )
            moire = _clamp(moire, 0.05, 1.0)
            dx = cx + rr * math.cos(a)
            dy = cy + rr * math.sin(a)
            rad = 0.75 + 2.15 * moire
            if moire > 0.62:
                add_dot(hub_dark, dx, dy, rad)
            else:
                add_dot(hub_silver, dx, dy, rad * 0.88)
    if hub_silver:
        c.path(''.join(hub_silver), c.mix(paper, silver, 0.68))
    if hub_dark:
        c.path(''.join(hub_dark), ink)

    # Pure quiet center eye anchoring the entire turbine.
    c.circle(cx, cy, 62.0, paper, ink, 1.4)
    c.circle(cx, cy, 55.0, None, c.mix(paper, silver, 0.65), 0.7)
    c.text(cx, cy + 12.0, f'{month:02d}', 38.0, ink, font='bold', align='center', tracking=-1.2)
    c.text(cx, cy + 31.0, calendar.month_abbr[month].upper(), 10.5,
           c.mix(paper, ink, 0.65), font='bold', align='center', tracking=2.2)

    # Minimal 12-month bar at bottom edge (silent, functional series locator).
    bx0, bx1 = 48.0, W - 48.0
    by = 1352.0
    seg_w = (bx1 - bx0) / 12.0
    for m_i in range(1, 13):
        sx = bx0 + (m_i - 1) * seg_w
        active = (m_i == month)
        c.rect(sx + 2.0, by - (8.0 if active else 2.5), seg_w - 4.0,
               8.0 if active else 2.5, ink if active else c.mix(paper, silver, 0.36))
        if active:
            c.text(sx + seg_w * 0.5, by + 18.0, calendar.month_abbr[m_i].upper(),
                   9.0, ink, font='bold', align='center', tracking=1.0)


# ---------------------------------------------------------------------------
# 3. LENTICULAR FOLD — Monthly Landscape (1414 x 1000)
# ---------------------------------------------------------------------------

def _fold_point(u, k):
    """3D perspective point on curved-crease mountain/valley accordion mesh."""
    # Even creases k=0,2,4,6 are mountain ridges (+Z); odd k=1,3,5 are valleys (-Z).
    z_sign = 1.0 if (k % 2 == 0) else -1.0
    wave = 0.64 + 0.36 * math.cos(2.0 * math.pi * (u * 0.88 - 0.13 * k) - 0.35)
    z = z_sign * 108.0 * wave
    xw = (u - 0.5) * 1164.0
    yw = -300.0 + k * 100.0
    focal = 1080.0
    eye_y = -110.0
    s = focal / (focal - z)
    sx = 707.0 + xw * s
    # Mild vertical elevation offset accentuates physical mountain/valley depth.
    sy = 588.0 + (yw - eye_y) * s + eye_y - 0.15 * z
    return sx, sy, z, s


def _draw_lenticular_fold(c, month):
    paper, ink, accent, silver, white = c.colors
    W, H = c.w, c.h
    n_days = calendar.monthrange(YEAR, month)[1]
    m_name = calendar.month_name[month].upper()
    weeks = c.weeks(month, YEAR)
    # Pad to fixed 6 pleated week rows so every month shares identical sculptural silhouette.
    while len(weeks) < 6:
        weeks.append([0] * 7)

    # Top monumental sliced month header.
    _sliced_text(
        c, 48, 134, m_name, 118,
        ink, c.mix(paper, silver, 0.56), paper,
        align='left', maxw=940, tracking=-2.8, slice_count=13, amp=3.2, phase=month * 0.5,
    )
    _sliced_text(
        c, W - 48, 134, f'{month:02d}', 118,
        c.mix(paper, ink, 0.58), c.mix(paper, white, 0.72), paper,
        align='right', tracking=-3.5, slice_count=13, amp=2.6, phase=month * 0.5 + 1.1,
    )
    c.line(48, 152, W - 48, 152, ink, 1.1)
    c.text(48, 173, str(YEAR), 11.5, c.mix(paper, ink, 0.76), font='bold', tracking=2.4)
    c.text(W - 48, 173, 'MON-SUN' if c.first == 0 else 'SUN-SAT',
           10.5, c.mix(paper, ink, 0.68), font='bold', align='right', tracking=1.6)

    # Architectural cast drop-shadow following the true curved zigzag contour.
    shadow_top = [_fold_point(i / 28.0, 0)[:2] for i in range(29)]
    shadow_right = [_fold_point(1.0, k)[:2] for k in range(1, 7)]
    shadow_bot = [_fold_point(i / 28.0, 6)[:2] for i in range(27, -1, -1)]
    shadow_left = [_fold_point(0.0, k)[:2] for k in range(5, 0, -1)]
    shadow_pts = [(x + 17.0, y + 20.0) for x, y in shadow_top + shadow_right + shadow_bot + shadow_left]
    c.poly(shadow_pts, c.mix(paper, ink, 0.14))

    # Weekday headers riding smoothly along the contour of top mountain crease k=0.
    for col in range(7):
        wk_idx = (c.first + col) % 7
        u0 = col / 7.0
        u1 = (col + 1) / 7.0
        um = 0.5 * (u0 + u1)
        p0 = _fold_point(u0, 0)
        p1 = _fold_point(u1, 0)
        pm = _fold_point(um, 0)
        rot_deg = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        is_wknd = wk_idx >= 5
        c.text(pm[0], pm[1] - 11.0, DAY_ABBR[wk_idx], 11.5,
               accent if is_wknd else c.mix(paper, ink, 0.85),
               font='bold', align='center', tracking=1.8, rotate=rot_deg)

    # Build 6 curved-crease pleated week folds.
    n_slats = 154
    for r in range(6):
        is_light_fold = (r % 2 == 0)
        week = weeks[r]
        top_edge = [_fold_point(i / 28.0, r) for i in range(29)]
        bot_edge = [_fold_point(i / 28.0, r + 1) for i in range(29)]
        fold_poly = [(p[0], p[1]) for p in top_edge] + [(p[0], p[1]) for p in reversed(bot_edge)]

        base_col = white if is_light_fold else ink
        c.poly(fold_poly, base_col)

        # Curved optical crease-shadow gradient band near valley edge.
        valley_is_bot = is_light_fold
        for s_band, t_frac, alpha in ((0, 0.28, 0.12), (1, 0.13, 0.21)):
            if valley_is_bot:
                va, vb = 1.0 - t_frac, 1.0
            else:
                va, vb = 0.0, t_frac
            pts_a = []
            pts_b = []
            for i in range(29):
                tp = top_edge[i]
                bp = bot_edge[i]
                pts_a.append((tp[0] + (bp[0] - tp[0]) * va, tp[1] + (bp[1] - tp[1]) * va))
                pts_b.append((tp[0] + (bp[0] - tp[0]) * vb, tp[1] + (bp[1] - tp[1]) * vb))
            if is_light_fold:
                shade = c.mix(white, silver, alpha + 0.10)
            else:
                shade = c.mix(ink, paper, 0.06 * (2 - s_band))
            c.poly(pts_a + list(reversed(pts_b)), shade)

        # Vibrating lenticular optical slicing quads that part smoothly around every numeral.
        slats_primary = []
        slats_weekend = []
        for si in range(n_slats):
            uc = (si + 0.5) / n_slats
            col = min(6, int(uc * 7))
            wk_idx = (c.first + col) % 7
            is_wknd = wk_idx >= 5
            day_num = week[col]
            col_local = uc * 7.0 - col

            # Smooth Gaussian attenuation parts the optical slats organically around day numerals.
            if day_num > 0:
                dist = abs(col_local - 0.5)
                quiet = 1.0 - 0.94 * math.exp(-((dist / 0.24) ** 2.6))
            else:
                quiet = 1.0

            freq = 44.0 if is_wknd else 25.0
            wave_l = 0.5 + 0.5 * math.sin(uc * freq + r * 1.15 + month * 0.45)
            wave_r = 0.5 + 0.5 * math.cos(uc * 12.0 - r * 0.85)
            base_duty = 0.14 + 0.52 * (0.68 * wave_l + 0.32 * wave_r)
            if day_num == 0:
                base_duty = 0.16 + 0.56 * wave_l
            duty = _clamp(base_duty * quiet, 0.0, 0.72)
            if duty < 0.03:
                continue

            u_pitch = 1.0 / n_slats
            ua = uc - 0.5 * u_pitch * duty
            ub = uc + 0.5 * u_pitch * duty
            t0 = _fold_point(ua, r)
            t1 = _fold_point(ub, r)
            b1 = _fold_point(ub, r + 1)
            b0 = _fold_point(ua, r + 1)
            qd = _poly_d([(t0[0], t0[1]), (t1[0], t1[1]), (b1[0], b1[1]), (b0[0], b0[1])])
            if is_wknd:
                slats_weekend.append(qd)
            else:
                slats_primary.append(qd)

        if is_light_fold:
            if slats_primary:
                c.path(''.join(slats_primary), c.mix(white, silver, 0.44))
            if slats_weekend:
                c.path(''.join(slats_weekend), c.mix(white, ink, 0.28))
        else:
            if slats_primary:
                c.path(''.join(slats_primary), c.mix(ink, silver, 0.26))
            if slats_weekend:
                c.path(''.join(slats_weekend), c.mix(ink, white, 0.32))

        # Subtle curved column division hairlines aligned to 3D surface normals.
        div_d = []
        for col in range(1, 7):
            u_div = col / 7.0
            pt0 = _fold_point(u_div, r)
            pt1 = _fold_point(u_div, r + 1)
            div_d.append(f'M{_f(pt0[0])},{_f(pt0[1])}L{_f(pt1[0])},{_f(pt1[1])}')
        c.path(''.join(div_d), None,
               c.mix(white, ink, 0.28) if is_light_fold else c.mix(ink, white, 0.22),
               0.65)

        def _lerp2(p1, p2, t):
            return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)

        # Render crisp sculptural Inter Bold numerals floating seamlessly inside parted lenticular field.
        for col in range(7):
            day_num = week[col]
            if not day_num:
                continue
            d = date(YEAR, month, day_num)
            is_wknd = d.weekday() >= 5
            u0 = col / 7.0
            u1 = (col + 1) / 7.0
            um = 0.5 * (u0 + u1)
            pt = _fold_point(um, r)
            pb = _fold_point(um, r + 1)
            cx = 0.5 * (pt[0] + pb[0])
            cy = 0.5 * (pt[1] + pb[1])
            scale_mid = 0.5 * (pt[3] + pb[3])
            pt_l = _fold_point(u0, r)
            pt_r = _fold_point(u1, r)
            pb_l = _fold_point(u0, r + 1)
            pb_r = _fold_point(u1, r + 1)
            mid_dx = 0.5 * ((pt_r[0] - pt_l[0]) + (pb_r[0] - pb_l[0]))
            mid_dy = 0.5 * ((pt_r[1] - pt_l[1]) + (pb_r[1] - pb_l[1]))
            rot_deg = math.degrees(math.atan2(mid_dy, mid_dx)) * 0.55

            fsize = _clamp(42.0 * scale_mid, 36.0, 48.0)
            num_col = accent if is_light_fold else white

            # Weekend architectural skewed keyline frame (wide pad + transparent interior preserves valley gradient).
            if is_wknd:
                pad_u = 0.044
                qa = _fold_point(um - pad_u, r)
                qb = _fold_point(um + pad_u, r)
                qc = _fold_point(um + pad_u, r + 1)
                qd = _fold_point(um - pad_u, r + 1)
                plate = [
                    _lerp2(qa, qd, 0.14),
                    _lerp2(qb, qc, 0.14),
                    _lerp2(qb, qc, 0.86),
                    _lerp2(qa, qd, 0.86),
                ]
                c.poly(plate, None, num_col, 1.0)
                bar_l = _lerp2(qa, qd, 0.80)
                bar_r = _lerp2(qb, qc, 0.80)
                c.line(bar_l[0] + 7, bar_l[1], bar_r[0] - 7, bar_r[1], num_col, 2.0)

            c.text(cx, cy + fsize * 0.34, str(day_num), fsize, num_col,
                   font='bold', align='center', tracking=-1.4, rotate=rot_deg)
            c.day(d, cx, cy)

        # ISO week number nestled cleanly along the left flared edge of the fold (only if row has real days).
        if any(week):
            iso_wk = c.row_week(month, week)
            lp0 = top_edge[0]
            lp1 = bot_edge[0]
            lx = 0.5 * (lp0[0] + lp1[0]) - 16.0
            ly = 0.5 * (lp0[1] + lp1[1]) + 4.0
            c.text(lx, ly, f'{iso_wk:02d}', 11.0, c.mix(paper, ink, 0.62),
                   font='bold', align='right', tracking=0.8)

    # Razor specular highlights on mountain ridges (k=0,2,4,6) & deep shadow ink in valleys (k=1,3,5).
    for k in range(7):
        pts = [_fold_point(i / 28.0, k)[:2] for i in range(29)]
        d_str = 'M' + 'L'.join(f'{_f(x)},{_f(y)}' for x, y in pts)
        if k % 2 == 0:
            c.path(d_str, None, white, 1.5)
            c.path(d_str, None, c.mix(paper, ink, 0.45), 0.55)
        else:
            c.path(d_str, None, accent, 1.15)

    # Outer side edge silhouette rules anchoring left & right folds cleanly.
    l_pts = [_fold_point(0.0, k)[:2] for k in range(7)]
    r_pts = [_fold_point(1.0, k)[:2] for k in range(7)]
    c.path('M' + 'L'.join(f'{_f(x)},{_f(y)}' for x, y in l_pts), None, ink, 1.0)
    c.path('M' + 'L'.join(f'{_f(x)},{_f(y)}' for x, y in r_pts), None, ink, 1.0)

    # Silent 12-segment year bar tucked cleanly along the bottom edge.
    bx0, bx1 = 48.0, W - 48.0
    by = 964.0
    seg_w = (bx1 - bx0) / 12.0
    for m_i in range(1, 13):
        sx = bx0 + (m_i - 1) * seg_w
        active = (m_i == month)
        c.rect(sx + 2.0, by - (6.0 if active else 2.0), seg_w - 4.0,
               6.0 if active else 2.0, ink if active else c.mix(paper, silver, 0.45))


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def draw(c, i, month):
    if i == 0:
        _draw_helical_torsion(c)
    elif i == 1:
        _draw_radial_shutter(c, month)
    elif i == 2:
        _draw_lenticular_fold(c, month)
    else:
        raise ValueError(f'Unknown design index: {i}')
