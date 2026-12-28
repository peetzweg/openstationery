"""Signal series: neo-Tokyo CAD drafting meets Swiss typographic calendars for 2027."""
from datetime import date, timedelta
import calendar
import math

DESIGNS = [
    (
        'signal-wiretower',
        'Tower Cadence',
        'month',
        'P',
        ('ffffff', '111113', 'e82210', '696d75', 'd4d7dc'),
        'CAD wireframe tower elevation whose floor decks, terraces, and setbacks encode the month.',
    ),
    (
        'signal-transit',
        'Metro Line 2027',
        'month',
        'L',
        ('fafaf8', '0e0f12', '0046f0', '6e737c', 'd8dbe0'),
        'Octilinear transit schematic where every station stop is a real date with express weekend loops.',
    ),
    (
        'signal-scanline',
        'Scanline Field',
        'month',
        'P',
        ('0c0d0f', 'f4f4f1', 'd8ff00', '8c9098', '272a30'),
        '3D perspective scanline terrain of real days paired with a pixel-grid signal calendar.',
    ),
    (
        'signal-wavefield',
        'Solar Wavefield',
        'year',
        'P',
        ('f7f7f4', '0f1012', 'e83010', '6a6e74', 'd3d6db'),
        'All 53 weeks flowing along the modelled daylight envelope at 47.37° N with hatched night contours.',
    ),
    (
        'signal-circuit',
        'Logic Board 2027',
        'year',
        'L',
        ('f3f4f1', '101214', '00965d', '676d72', 'cfd4d2'),
        'Twelve monolithic IC modules wired by chronological clock traces across a 365-tick system bus.',
    ),
]

WEEKDAYS = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
WD_SHORT = ('M', 'T', 'W', 'T', 'F', 'S', 'S')
MONTH_DAYS = [calendar.monthrange(2027, m)[1] for m in range(1, 13)]
MONTH_ROWS = [len(calendar.Calendar(0).monthdayscalendar(2027, m)) for m in range(1, 13)]
MONTH_START_DOY = [date(2027, m, 1).timetuple().tm_yday for m in range(1, 13)]
ASTRONOMICAL = {
    date(2027, 3, 20): 'VERNAL EQX',
    date(2027, 6, 21): 'SUMMER SOL',
    date(2027, 9, 23): 'AUTUMNAL EQX',
    date(2027, 12, 22): 'WINTER SOL',
}


def _fmt(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def _seg_path(segs):
    return ''.join(
        f'M{_fmt(x1)} {_fmt(y1)}L{_fmt(x2)} {_fmt(y2)}'
        for x1, y1, x2, y2 in segs
    )


def _poly_d(pts):
    return 'M' + ' '.join(f'{_fmt(x)},{_fmt(y)}' for x, y in pts) + 'Z'


def _open_d(pts):
    return 'M' + ' '.join(f'{_fmt(x)},{_fmt(y)}' for x, y in pts)


def _hatch_poly_segs(pts, angle_deg, step, phase=0.0):
    """Exact analytical hatch segments clipped inside an arbitrary simple polygon."""
    if len(pts) < 3 or step <= 0:
        return []
    th = math.radians(angle_deg)
    ca, sa = math.cos(th), math.sin(th)
    nx, ny = -sa, ca
    # Project polygon onto normal to find scanline range
    projs = [x * nx + y * ny for x, y in pts]
    pmin, pmax = min(projs), max(projs)
    start = math.floor((pmin - phase) / step) * step + phase + step * 0.5
    segs = []
    n = len(pts)
    p = start
    while p < pmax:
        hits = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            d1 = x1 * nx + y1 * ny - p
            d2 = x2 * nx + y2 * ny - p
            if (d1 < 0 <= d2) or (d2 < 0 <= d1):
                denom = d2 - d1
                if abs(denom) > 1e-9:
                    t = -d1 / denom
                    ix = x1 + (x2 - x1) * t
                    iy = y1 + (y2 - y1) * t
                    hits.append((ix * ca + iy * sa, ix, iy))
        if len(hits) >= 2:
            hits.sort(key=lambda h: h[0])
            for k in range(0, len(hits) - 1, 2):
                _, ax, ay = hits[k]
                _, bx, by = hits[k + 1]
                if (bx - ax) ** 2 + (by - ay) ** 2 > 0.25:
                    segs.append((ax, ay, bx, by))
        p += step
    return segs


def _hatch_poly(c, pts, angle_deg, step, color, sw=0.55, phase=0.0):
    segs = _hatch_poly_segs(pts, angle_deg, step, phase)
    if segs:
        c.path(_seg_path(segs), None, color, sw)


def _hatch_rect(c, x, y, w, h, angle_deg, step, color, sw=0.55, phase=0.0):
    if w <= 0 or h <= 0:
        return
    _hatch_poly(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], angle_deg, step, color, sw, phase)


def _crosshatch_rect(c, x, y, w, h, step, color, sw=0.45):
    segs = _hatch_poly_segs([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], 45, step)
    segs += _hatch_poly_segs([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], -45, step)
    if segs:
        c.path(_seg_path(segs), None, color, sw)


def _dashed_line(c, x1, y1, x2, y2, dash, gap, color, sw=0.7):
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        return
    ux, uy = dx / dist, dy / dist
    segs = []
    pos = 0.0
    while pos < dist:
        end = min(dist, pos + dash)
        segs.append((x1 + ux * pos, y1 + uy * pos, x1 + ux * end, y1 + uy * end))
        pos += dash + gap
    c.path(_seg_path(segs), None, color, sw)


def _reg_mark(c, x, y, r, color, sw=0.7, circle=False):
    c.path(f'M{_fmt(x - r)} {_fmt(y)}L{_fmt(x + r)} {_fmt(y)}M{_fmt(x)} {_fmt(y - r)}L{_fmt(x)} {_fmt(y + r)}', None, color, sw)
    if circle:
        c.circle(x, y, r * 0.52, None, color, sw)


def _corner_ticks(c, x, y, w, h, t, color, sw=0.8):
    segs = [
        (x, y, x + t, y), (x, y, x, y + t),
        (x + w - t, y, x + w, y), (x + w, y, x + w, y + t),
        (x, y + h, x + t, y + h), (x, y + h - t, x, y + h),
        (x + w - t, y + h, x + w, y + h), (x + w, y + h - t, x + w, y + h),
    ]
    c.path(_seg_path(segs), None, color, sw)


def _month_stats(month):
    cal = calendar.Calendar(0).monthdayscalendar(2027, month)
    n_days = MONTH_DAYS[month - 1]
    d1 = date(2027, month, 1)
    de = date(2027, month, n_days)
    doy1 = d1.timetuple().tm_yday
    doye = de.timetuple().tm_yday
    wk_counts = [0] * 7
    for day in range(1, n_days + 1):
        wk_counts[date(2027, month, day).weekday()] += 1
    workdays = sum(wk_counts[:5])
    weekends = sum(wk_counts[5:])
    iso_a = d1.isocalendar()[1]
    iso_b = de.isocalendar()[1]
    row_isos = []
    for row in cal:
        anchor = next(d for d in row if d)
        row_isos.append(date(2027, month, anchor).isocalendar()[1])
    return cal, n_days, doy1, doye, wk_counts, workdays, weekends, iso_a, iso_b, row_isos


def _chamfer_open(pts, r):
    """Round 90-degree bends along a polyline using clean octilinear chamfers."""
    if len(pts) < 3 or r <= 0:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        v1x, v1y = bx - ax, by - ay
        v2x, v2y = cx - bx, cy - by
        l1 = math.hypot(v1x, v1y)
        l2 = math.hypot(v2x, v2y)
        if l1 < 1e-3 or l2 < 1e-3:
            continue
        cr = min(r, l1 * 0.44, l2 * 0.44)
        out.append((bx - v1x / l1 * cr, by - v1y / l1 * cr))
        out.append((bx + v2x / l2 * cr, by + v2y / l2 * cr))
    out.append(pts[-1])
    return out


def _daylight_hours(doy, lat_deg=47.37):
    """Eccentricity-corrected sunrise-to-sunset duration (hours) at latitude lat_deg."""
    phi = math.radians(lat_deg)
    # Standard solar declination including Earth's orbital eccentricity term
    mean_anom = 2.0 * math.pi * (doy - 3.0) / 365.2422
    ecl_lon = 2.0 * math.pi * (doy + 10.0) / 365.2422 + 0.0334 * math.sin(mean_anom)
    decl = -math.asin(math.sin(math.radians(23.439)) * math.cos(ecl_lon))
    zenith = math.radians(-0.833)
    cos_ha = (math.sin(zenith) - math.sin(phi) * math.sin(decl)) / (math.cos(phi) * math.cos(decl))
    cos_ha = max(-1.0, min(1.0, cos_ha))
    return (24.0 / math.pi) * math.acos(cos_ha)


def _fmt_hm(hours):
    total_m = round(hours * 60)
    return f'{total_m // 60:02d}H{total_m % 60:02d}'


# =============================================================================
# 1. SIGNAL-WIRETOWER  (Monthly, Portrait 1000 x 1414)
# =============================================================================

def draw_wiretower(c, month):
    W, H = c.w, c.h
    paper, ink, spot, mid, hair = c.colors
    faint = c.mix(hair, paper, 0.42)
    ghost = c.mix(mid, paper, 0.72)
    pale_hatch = c.mix(ink, paper, 0.88)
    cal, n_days, doy1, doye, wk_counts, workdays, weekends, iso_a, iso_b, row_isos = _month_stats(month)
    n_rows = len(cal)
    mname = calendar.month_name[month].upper()
    year_frac = doye / 365.0

    # Faint architectural drafting grid
    grid_segs = []
    for gx in range(44, W - 43, 38):
        grid_segs.append((gx, 166, gx, 1300))
    for gy in range(166, 1301, 38):
        grid_segs.append((44, gy, W - 44, gy))
    c.path(_seg_path(grid_segs), None, c.mix(hair, paper, 0.65), 0.45)

    # Outer Swiss corner registration ticks
    _corner_ticks(c, 34, 34, W - 68, H - 68, 14, ink, 0.9)
    _reg_mark(c, W - 54, 152, 6, mid, 0.65)
    _reg_mark(c, 54, 152, 6, mid, 0.65)

    # Masthead
    c.text(46, 118, f'{month:02d}', 82, ink, 'bold', tracking=-2.5)
    c.line(156, 54, 156, 126, ink, 1.0)
    c.text(174, 88, mname, 33, ink, 'bold', tracking=1.8)
    c.text(174, 117, f'2027  /  TOWER CADENCE  /  PLATE {month:02d} OF 12', 10.2, mid, 'mono', tracking=0.9)

    # Right masthead telemetry (strictly real 2027 calendar figures)
    rx = W - 48
    c.text(rx, 64, f'DAYS {n_days:02d}  /  DOY {doy1:03d}–{doye:03d}', 10.2, ink, 'mono', 'right', tracking=0.6)
    c.text(rx, 82, f'ISO W{iso_a:02d}–W{iso_b:02d}  /  {n_rows} DECKS', 9.6, mid, 'mono', 'right', tracking=0.6)
    c.text(rx, 100, f'{workdays} WORK  /  {weekends} WEEKEND', 9.6, mid, 'mono', 'right', tracking=0.6)
    c.text(rx, 118, f'ELAPSED {doye:03d}/365  ({year_frac * 100:.1f}%)', 9.6, spot, 'mono', 'right', tracking=0.6)
    c.line(44, 138, W - 44, 138, ink, 1.2)

    # Year elapsed micro bar directly beneath header rule
    bar_w = W - 88
    c.rect(44, 141, bar_w, 3.2, hair)
    c.rect(44, 141, bar_w * (doy1 - 1) / 365.0, 3.2, mid)
    c.rect(44 + bar_w * (doy1 - 1) / 365.0, 141, bar_w * n_days / 365.0, 3.2, spot)

    # Geometry of the main CAD brutalist tower
    col_w = 104.0
    row_h = 114.0
    dx, dy = 38.0, -24.0  # 3/4 oblique extrusion vector (up-right)
    tx = 116.0
    ground_y = 1170.0
    tw = col_w * 7.0
    th = row_h * n_rows
    ty = ground_y - th

    # Ghosted Neo-Tokyo background skyline built from the REAL 12 months
    bg_segs = []
    bg_hatches = []
    bg_specs = [
        (46, 56, 0), (108, 48, 1), (162, 62, 2), (232, 44, 3),
        (742, 44, 8), (792, 58, 9), (856, 46, 10), (908, 48, 11),
    ]
    for bx, bw, mi in bg_specs:
        # Real height derived from month days & row count
        bh = 250 + MONTH_ROWS[mi] * 78 + (MONTH_DAYS[mi] - 28) * 34
        by = ground_y - bh
        is_neighbor = (mi + 1 == month) or (abs(mi + 1 - month) == 1)
        col = c.mix(mid, paper, 0.58 if is_neighbor else 0.74)
        c.rect(bx, by, bw, bh, c.mix(hair, paper, 0.80), col, 0.65)
        # Oblique ghost roof
        c.poly([(bx, by), (bx + 14, by - 9), (bx + bw + 14, by - 9), (bx + bw, by)], None, col, 0.55)
        c.line(bx + bw, by + bh, bx + bw + 14, by + bh - 9, col, 0.45)
        c.line(bx + bw + 14, by - 9, bx + bw + 14, by + bh - 9, col, 0.45)
        # Window/floor datum lines (real day count divisions)
        step_y = bh / max(1, MONTH_DAYS[mi])
        for k in range(1, MONTH_DAYS[mi]):
            ly = by + k * step_y
            bg_segs.append((bx + 4, ly, bx + bw - 4, ly))
        # Spire
        if MONTH_ROWS[mi] >= 5:
            sx = bx + bw * 0.5
            bg_segs.append((sx, by - 9, sx, by - 9 - (24 + (mi % 4) * 14)))
        c.text(bx + bw * 0.5, by - 14, f'{mi + 1:02d}', 7.0, ghost, 'mono', 'center')
        if mi % 2 == 1:
            bg_hatches += _hatch_poly_segs(
                [(bx + bw, by), (bx + bw + 14, by - 9), (bx + bw + 14, by + bh - 9), (bx + bw, by + bh)],
                -45, 5.0
            )
    c.path(_seg_path(bg_segs), None, c.mix(hair, paper, 0.25), 0.45)
    if bg_hatches:
        c.path(_seg_path(bg_hatches), None, c.mix(mid, paper, 0.72), 0.42)

    # Flanking datum elevation rule on the left margin (real week elevations)
    el_x = 80.0
    c.line(el_x, ty - 28, el_x, ground_y, mid, 0.75)
    c.text(el_x - 6, ty - 38, 'LEVELS', 7.2, mid, 'mono', 'center')
    for r in range(n_rows + 1):
        ry = ty + r * row_h
        c.line(el_x - 7, ry, el_x + 7, ry, ink if r in (0, n_rows) else mid, 0.8)
        if r < n_rows:
            mid_y = ry + row_h * 0.5
            c.text(el_x - 10, mid_y + 2, f'W{row_isos[r]:02d}', 8.2, ink, 'mono', 'right')
            c.text(el_x - 10, mid_y + 13, f'L{n_rows - r:02d}', 6.6, mid, 'mono', 'right')
            _dashed_line(c, el_x + 10, ry, tx - 4, ry, 3, 4, faint, 0.55)
    c.text(el_x - 10, ground_y - 4, '00', 7.5, ink, 'mono', 'right')

    # Cast isometric shadow slab flush beneath plinth corner
    shadow_pts = [
        (tx + tw, ground_y + 18), (tx + tw + dx, ground_y + 18),
        (tx + tw + dx + 30, ground_y + 44), (tx + tw, ground_y + 44),
    ]
    _hatch_poly(c, shadow_pts, 45, 4.2, c.mix(ink, paper, 0.80), 0.6)

    # Fixed airy weekday header rail below masthead bar (never occluded by penthouse!)
    hdr_y = 168.0
    for col in range(7):
        cx = tx + col * col_w + col_w * 0.5
        is_wk = col >= 5
        c.text(cx, hdr_y, WEEKDAYS[col], 9.4, spot if is_wk else ink, 'bold', 'center', tracking=1.4)
        c.text(cx, hdr_y + 12, f'{wk_counts[col]}D', 7.2, mid, 'mono', 'center')
        c.line(cx - col_w * 0.36, hdr_y + 18, cx + col_w * 0.36, hdr_y + 18, spot if is_wk else hair, 1.0 if is_wk else 0.7)
        _dashed_line(c, cx, hdr_y + 22, cx, ty + dy - 4, 2.5, 4.5, c.mix(hair, paper, 0.32), 0.48)

    # Draw tower rows back-to-front / top-to-bottom for clean architectural occlusion
    # Extruded rear-right structural shell spanning full tower
    right_x = tx + tw
    side_poly = [
        (right_x, ty), (right_x + dx, ty + dy),
        (right_x + dx, ground_y + dy), (right_x, ground_y),
    ]
    c.poly(side_poly, c.mix(hair, paper, 0.65), ink, 1.1)

    # Floor-by-floor CAD Schraffur side elevation
    for r in range(n_rows):
        ry = ty + r * row_h
        panel = [
            (right_x, ry), (right_x + dx, ry + dy),
            (right_x + dx, ry + row_h + dy), (right_x, ry + row_h),
        ]
        # Alternate dense 45 / horizontal louvre Schraffur per floor
        if r % 2 == 0:
            _hatch_poly(c, panel, -45, 4.0, ink, 0.5)
        else:
            _hatch_poly(c, panel, 45, 4.8, mid, 0.48)
        # Oblique slab separator
        c.line(right_x, ry, right_x + dx, ry + dy, ink, 1.2)
        # Small structural louver edge on extruded deck
        slab_edge = [
            (right_x, ry), (right_x + dx, ry + dy),
            (right_x + dx, ry + dy + 9), (right_x, ry + 9),
        ]
        c.poly(slab_edge, paper, ink, 0.8)

    # External vertical glass elevator core mounted on the extruded right facade
    core_x1 = right_x + dx + 8
    core_w = 24
    c.rect(core_x1, ty + dy - 16, core_w, th + 16, paper, ink, 1.0)
    _hatch_rect(c, core_x1 + 3, ty + dy - 13, core_w - 6, th + 10, 0, 7.5, c.mix(mid, paper, 0.55), 0.45)
    c.line(core_x1 + core_w * 0.5, ty + dy - 16, core_x1 + core_w * 0.5, ground_y + dy, ink, 0.6)
    # Elevator cab position encodes real year progression (month / 12)
    cab_h = 34
    cab_travel = th - cab_h
    cab_y = ground_y + dy - cab_h - cab_travel * ((month - 1) / 11.0)
    c.rect(core_x1 + 3, cab_y, core_w - 6, cab_h, spot, ink, 0.9)
    c.line(core_x1 + 3, cab_y + cab_h * 0.5, core_x1 + core_w - 3, cab_y + cab_h * 0.5, paper, 0.8)
    c.text(core_x1 + core_w * 0.5, ty + dy - 23, f'M{month:02d}', 7.0, spot, 'mono', 'center')
    # Brackets tying core to tower every floor
    for r in range(n_rows + 1):
        by = ty + dy + r * row_h
        c.line(right_x + dx, by, core_x1, by, ink, 1.1)

    # Full-width top roof slab (extruded up-right)
    roof_top = [
        (tx, ty), (tx + dx, ty + dy),
        (right_x + dx, ty + dy), (right_x, ty),
    ]
    c.poly(roof_top, paper, ink, 1.2)
    _hatch_poly(c, roof_top, 0, 5.2, pale_hatch, 0.5)
    # Roof parapet lines aligned with weekday bays
    for col in range(1, 7):
        px = tx + col * col_w
        c.line(px, ty, px + dx, ty + dy, mid, 0.65)

    # Rooftop mechanical crown & stepped space-frame antenna driven by real calendar data
    # Penthouse shifts horizontally onto the week-1 occupied span!
    w1_cols = [col for col, d in enumerate(cal[0]) if d]
    ph_x = tx + w1_cols[0] * col_w + 10
    ph_w = max(col_w * 1.4, len(w1_cols) * col_w - 20)
    ph_h = 54 if n_rows < 6 else 44
    ph_y = ty + dy - ph_h
    c.rect(ph_x + dx * 0.45, ph_y, ph_w, ph_h, paper, ink, 1.25)
    # Extruded side of penthouse
    ph_rx = ph_x + dx * 0.45 + ph_w
    ph_side = [(ph_rx, ph_y), (ph_rx + 18, ph_y - 11), (ph_rx + 18, ph_y + ph_h - 11), (ph_rx, ph_y + ph_h)]
    c.poly(ph_side, paper, ink, 0.9)
    _hatch_poly(c, ph_side, -45, 3.6, ink, 0.5)
    # Cooling louver hatch on penthouse front
    _hatch_rect(c, ph_x + dx * 0.45 + 10, ph_y + 12, ph_w - 20, ph_h - 22, 0, 4.0, mid, 0.55)
    # Diagonal rooftop truss bracing inside penthouse frame
    c.line(ph_x + dx * 0.45, ph_y, ph_x + dx * 0.45 + ph_w, ph_y + ph_h, faint, 0.55)
    c.text(ph_x + dx * 0.45 + 8, ph_y + 9.5, f'ROOF // W{row_isos[0]:02d} // {n_days}D', 6.8, ink, 'mono')

    # Twin beacon spires whose heights encode exact year fraction (doye / 365)
    spire_x = ph_x + dx * 0.45 + ph_w * 0.5
    spire_max = 225 if n_rows == 4 else (175 if n_rows == 5 else 118)
    spire_h = 46 + spire_max * year_frac
    spire_top = max(172.0, ph_y - spire_h)
    # Space-frame lattice mast
    m_base_w = 12
    c.line(spire_x - m_base_w, ph_y, spire_x - 2, spire_top, ink, 0.95)
    c.line(spire_x + m_base_w, ph_y, spire_x + 2, spire_top, ink, 0.95)
    mast_segs = []
    n_tiers = max(4, int((ph_y - spire_top) / 14))
    for k in range(n_tiers):
        t0, t1 = k / n_tiers, (k + 1) / n_tiers
        y0 = ph_y - (ph_y - spire_top) * t0
        y1 = ph_y - (ph_y - spire_top) * t1
        hw0 = m_base_w + (2 - m_base_w) * t0
        hw1 = m_base_w + (2 - m_base_w) * t1
        mast_segs.append((spire_x - hw0, y0, spire_x + hw1, y1))
        mast_segs.append((spire_x + hw0, y0, spire_x - hw1, y1))
        mast_segs.append((spire_x - hw1, y1, spire_x + hw1, y1))
    c.path(_seg_path(mast_segs), None, ink, 0.55)
    # Vermilion beacon needle & tip + horizontal year-height datum line
    tip_y = max(194.0, spire_top - 18)
    c.line(spire_x, spire_top, spire_x, tip_y, spot, 1.8)
    c.circle(spire_x, tip_y, 3.6, spot)
    _dashed_line(c, spire_x + 8, tip_y, W - 46, tip_y, 2.5, 4.0, c.mix(spot, paper, 0.58), 0.6)
    c.rect(spire_x + 9, tip_y - 6.5, 52, 13, paper)
    c.text(spire_x + 12, tip_y + 3.0, f'{year_frac * 100:.1f}% YR', 7.4, spot, 'mono')

    # Front Structural Floor Bays (Calendar Matrix)
    slab_h = 9.0
    for r, week in enumerate(cal):
        ry = ty + r * row_h
        for col, dnum in enumerate(week):
            bx = tx + col * col_w
            is_wk = col >= 5
            if dnum == 0:
                # Open steel scaffolding / setback terrace bay
                c.rect(bx, ry, col_w, row_h, c.mix(hair, paper, 0.72), mid, 0.7)
                # Structural cross-bracing X-truss
                c.line(bx + 7, ry + 7, bx + col_w - 7, ry + row_h - 7, mid, 0.55)
                c.line(bx + col_w - 7, ry + 7, bx + 7, ry + row_h - 7, mid, 0.55)
                _hatch_rect(c, bx + 2, ry + 2, col_w - 4, 8, 45, 4.0, faint, 0.45)
                c.rect(bx, ry, col_w, row_h, None, ink, 0.75)
                c.rect(bx + col_w * 0.5 - 16, ry + row_h * 0.5 - 6.5, 32, 13, c.mix(hair, paper, 0.72))
                c.text(bx + col_w * 0.5, ry + row_h * 0.5 + 2.8, 'VOID', 6.8, ghost, 'mono', 'center', tracking=1.0)
                continue

            cur = date(2027, month, dnum)
            doy = cur.timetuple().tm_yday
            is_first = dnum == 1
            is_last = dnum == n_days
            is_astro = cur in ASTRONOMICAL

            # Bay background: pure white for writing, subtle recessed Schraffur skirt for weekends
            c.rect(bx, ry, col_w, row_h, paper, ink, 1.05)

            # Floor deck slab lip at top of every bay
            c.rect(bx, ry, col_w, slab_h, spot if is_first else (ink if is_wk else c.mix(hair, paper, 0.3)), ink, 0.75)

            # Subtle recessed architectural mullions & writing datum lines inside lower half
            if is_wk:
                _hatch_rect(c, bx + 1, ry + row_h - 24, col_w - 2, 23, -45, 4.4, c.mix(ink, paper, 0.80), 0.5)
                # Thin right-side vertical louvre ticks
                c.line(bx + col_w - 5, ry + slab_h, bx + col_w - 5, ry + row_h - 24, spot, 1.0)
            else:
                # Two crisp architectural pen-writing lines inside weekday bays
                c.line(bx + 10, ry + 66, bx + col_w - 10, ry + 66, faint, 0.55)
                c.line(bx + 10, ry + 86, bx + col_w - 10, ry + 86, faint, 0.55)
                c.line(bx + 10, ry + 102, bx + col_w - 10, ry + 102, c.mix(hair, paper, 0.55), 0.45)

            # Structural corner gussets
            c.line(bx, ry + slab_h + 6, bx + 6, ry + slab_h, mid, 0.55)
            c.line(bx + col_w - 6, ry + slab_h, bx + col_w, ry + slab_h + 6, mid, 0.55)

            # Day 01 core highlight strip
            if is_first:
                c.rect(bx + 1, ry + slab_h, 5.5, row_h - slab_h - 1, spot)
            elif is_last:
                c.rect(bx + col_w - 5.5, ry + slab_h, 4.5, row_h - slab_h - 1, ink)

            # Large crisp Inter Bold date number
            num_color = spot if (is_first or is_wk) else ink
            c.text(bx + 11, ry + 41, str(dnum), 28.5, num_color, 'bold', tracking=-0.8)

            # Micro mono real day-of-year and weekday tag
            c.text(bx + col_w - 9, ry + 23, f'{doy:03d}', 7.2, mid, 'mono', 'right')
            c.text(bx + col_w - 9, ry + 34, WEEKDAYS[col], 6.4, spot if is_wk else mid, 'mono', 'right')

            if is_astro:
                c.rect(bx + 10, ry + 48, col_w - 20, 11, spot)
                c.text(bx + col_w * 0.5, ry + 56, ASTRONOMICAL[cur], 6.1, paper, 'mono', 'center')
            elif is_first:
                c.text(bx + 11, ry + 53, 'OPEN', 6.4, spot, 'mono', tracking=0.8)
            elif is_last:
                c.text(bx + 11, ry + 53, 'CLOSE', 6.4, ink, 'mono', tracking=0.8)

            # Tiny 7-day progress tick bar along bay ceiling/floor
            for k in range(7):
                txk = bx + 11 + k * 7.5
                filled = k <= col
                c.rect(txk, ry + row_h - 10, 5.2, 4.2, (spot if is_wk else ink) if filled else None, mid, 0.45)

            # Invisible metadata anchor at center of date cell
            c.day(cur, bx + col_w * 0.5, ry + row_h * 0.5)

        # Heavy structural horizontal beam under every deck
        c.line(tx - 6, ry + row_h, right_x + 6, ry + row_h, ink, 1.8)

    # Outer crisp structural perimeter of the active front tower
    c.rect(tx, ty, tw, th, None, ink, 1.6)

    # Ground datum & hatched foundation plinth
    c.line(44, ground_y, W - 44, ground_y, ink, 1.8)
    plinth_y = ground_y + 18
    plinth_h = 26
    c.rect(tx, plinth_y, tw, plinth_h, paper, ink, 1.1)
    _hatch_rect(c, tx, plinth_y, tw, plinth_h, 45, 4.2, ink, 0.55)
    # Pile foundation vertical columns aligned to weekday grid
    for col in range(8):
        px = tx + col * col_w
        c.line(px, ground_y, px, plinth_y + plinth_h, ink, 1.1)

    # Bottom 31-day real telemetry waveform section (inside plinth box)
    sec_y = 1236.0
    sec_h = 56.0
    c.text(46, sec_y + 9, 'DAILY CADENCE / 01–' + f'{n_days:02d}', 7.4, ink, 'mono', tracking=0.8)
    c.text(46, sec_y + 21, 'HEIGHT = WEEKDAY INDEX', 6.4, mid, 'mono')
    bar_x0 = 212.0
    bar_span = 478.0
    pitch = bar_span / 31.0
    c.line(bar_x0, sec_y + sec_h, bar_x0 + bar_span, sec_y + sec_h, ink, 0.9)
    for d in range(1, 32):
        bx = bar_x0 + (d - 1) * pitch
        if d <= n_days:
            cur = date(2027, month, d)
            wd = cur.weekday()
            bh = 10 + (wd + 1) * 5.2
            col = spot if (d == 1 or wd >= 5) else ink
            c.rect(bx + 1.5, sec_y + sec_h - bh, pitch - 4.2, bh, col)
            if d in (1, 10, 15, 20, n_days):
                c.text(bx + pitch * 0.5 - 0.6, sec_y + sec_h + 10, f'{d:02d}', 6.2, col, 'mono', 'center')
        else:
            # Inactive day slot (e.g. Feb 29–31)
            c.rect(bx + 1.5, sec_y + sec_h - 6, pitch - 4.2, 6, None, hair, 0.55)

    # Mini 12-month skyline index (real heights across all 12 months)
    idx_x0 = 724.0
    idx_w = 228.0
    idx_step = idx_w / 12.0
    c.text(idx_x0, sec_y + 4, '2027 SKYLINE / 01–12', 7.4, ink, 'mono', tracking=0.8)
    c.line(idx_x0, sec_y + sec_h, idx_x0 + idx_w, sec_y + sec_h, ink, 0.9)
    for mi in range(12):
        mx = idx_x0 + mi * idx_step
        mh = 12 + (MONTH_ROWS[mi] - 3) * 8.5 + (MONTH_DAYS[mi] - 28) * 1.1
        active = (mi + 1) == month
        c.rect(mx + 2, sec_y + sec_h - mh, idx_step - 4.5, mh, spot if active else None, ink if active else mid, 0.85)
        c.text(mx + idx_step * 0.5, sec_y + sec_h + 10, calendar.month_abbr[mi + 1][0], 6.4, spot if active else mid, 'mono', 'center')

    # Bottom footer strip
    c.line(44, 1326, W - 44, 1326, ink, 0.85)
    c.text(46, 1344, f'SIGNAL-WIRETOWER  //  2027-{month:02d}  //  {n_days} DAYS  //  {365 - doye:03d} DAYS REMAINING', 8.0, mid, 'mono', tracking=0.7)
    c.text(W - 46, 1344, 'PROJECTION: 3/4 OBLIQUE CAD  //  MONDAY FIRST', 8.0, mid, 'mono', 'right', tracking=0.7)


# =============================================================================
# 2. SIGNAL-TRANSIT  (Monthly, Landscape 1414 x 1000)
# =============================================================================

def draw_transit(c, month):
    W, H = c.w, c.h
    paper, ink, spot, mid, hair = c.colors
    cal, n_days, doy1, doye, wk_counts, workdays, weekends, iso_a, iso_b, row_isos = _month_stats(month)
    n_rows = len(cal)
    mname = calendar.month_name[month].upper()

    # Subtle Swiss/Tokyo CAD Schraffur city-ward backdrop shifted deterministically by month
    ward_pale = c.mix(hair, paper, 0.58)
    ward_line = c.mix(mid, paper, 0.72)
    shift = (month - 1) * 19
    parcels = [
        (42, 138, 128, 170 + (month % 3) * 28, 45),
        (56, 390 + (month % 4) * 14, 92, 195, -45),
        (1248, 146, 124, 190, -45),
        (1262, 430 - (month % 3) * 16, 110, 210, 45),
        (48, 690, 118, 148, 0),
        (1254, 696, 112, 142, 0),
    ]
    for px, py, pw, ph, ang in parcels:
        c.rect(px, py, pw, ph, c.mix(hair, paper, 0.78), ward_line, 0.55)
        _hatch_rect(c, px, py, pw, ph, ang, 6.2, ward_pale, 0.5)
    # Subtle diagonal urban river canal running lightly across background
    ry_off = 175 + ((month * 53) % 340)
    canal = [
        (42, ry_off + shift % 60), (420, ry_off - 40), (760, ry_off + 120), (1372, ry_off + 70),
        (1372, ry_off + 106), (760, ry_off + 156), (420, ry_off - 4), (42, ry_off + 36 + shift % 60),
    ]
    c.poly(canal, c.mix(spot, paper, 0.94), c.mix(spot, paper, 0.80), 0.5)

    # Outer registration frame
    _corner_ticks(c, 32, 32, W - 64, H - 64, 12, ink, 0.85)

    # Masthead
    c.text(46, 94, f'{month:02d}', 58, ink, 'bold', tracking=-2.0)
    c.rect(126, 48, 6, 48, spot)
    c.text(146, 75, mname, 29, ink, 'bold', tracking=1.6)
    c.text(146, 96, f'2027  /  METRO LINE DIAGRAM  /  {n_days} STATIONS  /  DOY {doy1:03d}–{doye:03d}', 9.4, mid, 'mono', tracking=0.8)

    # Compact legend in top right-center
    lx = 830
    c.line(lx, 64, lx + 34, 64, ink, 5.2)
    c.line(lx, 64, lx + 34, 64, paper, 1.8)
    c.text(lx + 42, 67, 'LOCAL LINE (CHRONOLOGICAL)', 7.6, ink, 'mono')
    c.line(lx, 84, lx + 34, 84, spot, 3.6)
    c.text(lx + 42, 87, 'EXPRESS (MON / WKND / 1ST / 15TH)', 7.6, spot, 'mono')

    c.text(W - 48, 66, f'ISO W{iso_a:02d}–W{iso_b:02d}', 9.2, ink, 'mono', 'right', tracking=0.6)
    c.text(W - 48, 86, f'{workdays} WORK  /  {weekends} END', 8.8, mid, 'mono', 'right', tracking=0.6)
    c.line(44, 114, W - 44, 114, ink, 1.2)

    # Grid coordinates (fixed pitch across all 12 months, centered vertically!)
    col_pitch = 166.0
    x0 = 209.0  # cols span 209 .. 1205
    row_pitch = 108.0
    total_h = (n_rows - 1) * row_pitch
    y0 = 478.0 - total_h * 0.5  # Centered cleanly with generous clearance on 6-row months

    # 7 Vertical Weekday Transfer Avenues
    for col in range(7):
        ax = x0 + col * col_pitch
        is_wk = col >= 5
        # Soft vertical avenue tint behind weekend columns
        if is_wk:
            c.rect(ax - 38, 148, 76, 668, c.mix(spot, paper, 0.96))
        _dashed_line(c, ax, 166, ax, 814, 3, 5, c.mix(mid, paper, 0.55), 0.6)
        # Top and bottom corridor badges
        c.rect(ax - 34, 128, 68, 22, spot if is_wk else ink)
        c.text(ax, 143, WEEKDAYS[col], 9.2, paper, 'bold', 'center', tracking=1.4)
        c.text(ax, 834, f'{WEEKDAYS[col]} · {wk_counts[col]}D', 7.4, spot if is_wk else mid, 'mono', 'center', tracking=0.8)

    # Map every real date to its station coordinate
    coords = {}
    for r, week in enumerate(cal):
        ry = y0 + r * row_pitch
        for col, dnum in enumerate(week):
            if dnum:
                coords[dnum] = (x0 + col * col_pitch, ry, r, col)

    # Subtle horizontal week zone labels & rail beds
    for r, week in enumerate(cal):
        ry = y0 + r * row_pitch
        # Zone badge on far left margin
        c.rect(50, ry - 14, 62, 28, paper, ink, 1.0)
        c.rect(50, ry - 14, 8, 28, spot if r == 0 else ink)
        c.text(85, ry + 1, f'W{row_isos[r]:02d}', 9.0, ink, 'mono', 'center')
        c.text(85, ry + 10, f'L{r + 1}', 6.2, mid, 'mono', 'center')
        c.line(112, ry, x0 - 26, ry, c.mix(mid, paper, 0.55), 0.6)
        # Right terminus stub (stops cleanly before ZONE text)
        c.line(x0 + 6 * col_pitch + 26, ry, W - 98, ry, c.mix(mid, paper, 0.55), 0.6)
        c.text(W - 48, ry + 3, f'ZONE {r + 1:02d}', 6.6, mid, 'mono', 'right')

    # Under-construction dashed sidings for empty leading/trailing slots
    for r, week in enumerate(cal):
        ry = y0 + r * row_pitch
        for col, dnum in enumerate(week):
            if dnum == 0:
                sx = x0 + col * col_pitch
                _dashed_line(c, sx - 28, ry, sx + 28, ry, 4, 4, mid, 1.1)
                c.line(sx - 28, ry - 5, sx - 28, ry + 5, mid, 1.0)
                c.line(sx + 28, ry - 5, sx + 28, ry + 5, mid, 1.0)
                c.circle(sx, ry, 5.5, paper, mid, 0.85)

    # Track 1: Chronological Local Line (double-rail + chamfered inter-week return viaducts!)
    sleeper_segs = []
    for r in range(n_rows):
        active_cols = [col for col, d in enumerate(cal[r]) if d]
        ry = y0 + r * row_pitch
        xa = x0 + active_cols[0] * col_pitch
        xb = x0 + active_cols[-1] * col_pitch
        # Horizontal week span (double rail)
        c.line(xa, ry, xb, ry, ink, 6.2)
        c.line(xa, ry, xb, ry, paper, 2.2)

        # Sleeper ties along active local track
        for tx in range(int(xa) + 28, int(xb) - 24, 18):
            sleeper_segs.append((tx, ry - 5.2, tx, ry + 5.2))

        # Return viaduct loop to next Monday
        if r < n_rows - 1:
            mid_y = ry + 64.0
            rx_end = x0 + 6 * col_pitch
            lx_start = x0 + 0 * col_pitch
            pts = [
                (rx_end, ry),
                (rx_end + 56, ry),
                (rx_end + 56, mid_y),
                (lx_start - 56, mid_y),
                (lx_start - 56, ry + row_pitch),
                (lx_start, ry + row_pitch),
            ]
            cpts = _chamfer_open(pts, 18.0)
            pd = _open_d(cpts)
            c.path(pd, None, ink, 4.8)
            c.path(pd, None, paper, 1.5)
            # Cross-ties along horizontal underground return tunnel
            for tx in range(int(lx_start - 30), int(rx_end + 32), 20):
                sleeper_segs.append((tx, mid_y - 4.4, tx, mid_y + 4.4))
            # Directional chevron arrows pointing West (Sunday -> next Monday)
            for ax in (x0 + 1.5 * col_pitch, x0 + 3.0 * col_pitch, x0 + 4.5 * col_pitch):
                c.poly([(ax - 7, mid_y), (ax + 4, mid_y - 5.5), (ax + 4, mid_y + 5.5)], ink)
                lbl = f'NEXT W{row_isos[r + 1]:02d}'
                c.rect(ax + 10, mid_y - 16, 40, 10, paper)
                c.text(ax + 12, mid_y - 8, lbl, 5.8, mid, 'mono')

    c.path(_seg_path(sleeper_segs), None, ink, 0.65)

    # Track 2: Electric Cobalt Express Line (1st -> Mondays -> 15th -> End + Weekend Loop)
    express_offset_y = -11.0
    express_nodes = [1]
    for d in range(2, n_days):
        cur = date(2027, month, d)
        if cur.weekday() == 0 or d == 15:
            express_nodes.append(d)
    express_nodes.append(n_days)
    # Route clean parallel cobalt express trunk connecting Mondays outside the black return loop
    mon_days = [d for d in range(1, n_days + 1) if date(2027, month, d).weekday() == 0]
    if len(mon_days) >= 2:
        trunk_x = x0 - 74.0  # Cleanly outside black return bend at x0 - 56
        y_first_m = coords[mon_days[0]][1] + express_offset_y
        y_last_m = coords[mon_days[-1]][1] + express_offset_y
        c.line(trunk_x, y_first_m, trunk_x, y_last_m, spot, 4.0)
        for d in mon_days:
            sx, sy, _, _ = coords[d]
            p_ex = _open_d([(trunk_x, sy + express_offset_y), (sx - 18, sy + express_offset_y), (sx, sy)])
            c.path(p_ex, None, paper, 5.6)
            c.path(p_ex, None, spot, 2.8)
            c.circle(trunk_x, sy + express_offset_y, 3.2, paper, spot, 1.6)
    # Cobalt Weekend Express Loop running parallel along SAT -> SUN outer edge
    wk_pairs = []
    for r, week in enumerate(cal):
        if week[5] and week[6]:
            wk_pairs.append((week[5], week[6]))
    if len(wk_pairs) >= 1:
        rx_loop = x0 + 6 * col_pitch + 72.0  # Cleanly outside black return bend at +56
        wy1 = coords[wk_pairs[0][1]][1]
        wy2 = coords[wk_pairs[-1][1]][1]
        c.line(rx_loop, wy1, rx_loop, wy2, spot, 3.6)
        for _, sun in wk_pairs:
            sx, sy, _, _ = coords[sun]
            c.line(sx, sy, rx_loop, sy, paper, 4.8)
            c.line(sx, sy, rx_loop, sy, spot, 2.2)
            c.circle(rx_loop, sy, 3.6, paper, spot, 1.8)
    # Cobalt terminal markers: START above Day 01, END cleanly below Day N (never colliding with tracks!)
    x1, y1, _, _ = coords[1]
    xe, ye, _, _ = coords[n_days]
    c.line(x1, y1 - 36, x1, y1, spot, 3.0)
    c.rect(x1 - 44, y1 - 51, 88, 13, paper)
    c.text(x1, y1 - 41.5, 'TERMINAL A · 01', 6.6, spot, 'mono', 'center')
    c.line(xe, ye + 46, xe, ye + 58, spot, 2.4)
    c.rect(xe - 44, ye + 57, 88, 13, paper)
    c.text(xe, ye + 66.5, f'TERMINAL B · {n_days:02d}', 6.6, ink, 'mono', 'center')

    # Draw milestone 45-degree spur lines behind station circles
    for d in range(1, n_days + 1):
        cur = date(2027, month, d)
        if cur in ASTRONOMICAL:
            sx, sy, _, col = coords[d]
            dirx = 1 if col < 4 else -1
            c.path(_open_d([(sx, sy), (sx + dirx * 30, sy - 30), (sx + dirx * 74, sy - 30)]), None, spot, 1.8)
            c.circle(sx + dirx * 74, sy - 30, 3.0, spot)
            c.text(sx + dirx * 34, sy - 35, ASTRONOMICAL[cur], 6.4, spot, 'mono', 'left' if dirx > 0 else 'right')

    # Draw Station Stops (= real dates!)
    for d in range(1, n_days + 1):
        sx, sy, r, col = coords[d]
        cur = date(2027, month, d)
        doy = cur.timetuple().tm_yday
        is_wk = col >= 5
        is_mon = col == 0
        is_key = d in (1, 15, n_days) or (cur in ASTRONOMICAL)

        # Station nameplate + clean writable horizontal timetable rule below each stop
        card_w = 120.0
        card_x = sx - card_w * 0.5
        c.rect(card_x, sy + 24, card_w, 22, c.mix(paper, paper, 0.0))
        c.text(card_x + 4, sy + 33, f'{doy:03d}', 6.2, mid, 'mono')
        c.text(card_x + card_w - 4, sy + 33, WEEKDAYS[col], 6.2, spot if is_wk else mid, 'mono', 'right')
        c.line(card_x + 4, sy + 46, card_x + card_w - 4, sy + 46, ink if is_key else hair, 0.85 if is_key else 0.7)

        # Station interchange circle
        rad = 22.0 if is_key else (20.5 if is_mon else 18.5)
        if d == 1:
            c.circle(sx, sy, rad + 4, paper, spot, 1.8)
            c.circle(sx, sy, rad, spot)
            num_col = paper
        elif d == n_days:
            c.circle(sx, sy, rad + 4, paper, ink, 1.8)
            c.circle(sx, sy, rad, ink)
            num_col = paper
        elif d == 15:
            c.circle(sx, sy, rad + 3.5, paper, spot, 2.0)
            c.circle(sx, sy, rad - 1, paper, ink, 2.0)
            num_col = ink
        elif is_mon:
            c.circle(sx, sy, rad + 3.0, paper, spot, 1.8)
            c.circle(sx, sy, rad - 1.5, paper, ink, 1.6)
            num_col = ink
        elif is_wk:
            c.circle(sx, sy, rad, paper, spot, 2.6)
            num_col = spot
        else:
            c.circle(sx, sy, rad, paper, ink, 2.4)
            num_col = ink

        c.text(sx, sy + 5.8, str(d), 16.5 if is_key else 15.2, num_col, 'bold', 'center', tracking=-0.4)
        c.day(cur, sx, sy)

    # Bottom Annual 12-Station Express Transfer Strip (generous clearance above footer!)
    by = 876.0
    bx0, bx1 = 92.0, W - 92.0
    c.line(44, 852, W - 44, 852, ink, 1.0)
    c.text(46, 869, '2027 ANNUAL NETWORK  /  365 STATIONS', 7.4, mid, 'mono', tracking=0.8)
    c.text(W - 46, 869, f'{doye:03d} ELAPSED  /  {365 - doye:03d} REMAINING', 7.4, spot, 'mono', 'right', tracking=0.8)

    c.line(bx0, by + 16, bx1, by + 16, ink, 2.2)
    # Active span highlighted in cobalt
    step = (bx1 - bx0) / 11.0
    if month > 1:
        c.line(bx0, by + 16, bx0 + (month - 1) * step, by + 16, spot, 3.6)
    for mi in range(12):
        mx = bx0 + mi * step
        active = (mi + 1) == month
        past = (mi + 1) < month
        r_dot = 10.5 if active else 6.0
        if active:
            c.circle(mx, by + 16, r_dot + 3.5, paper, spot, 1.6)
            c.circle(mx, by + 16, r_dot, spot)
        else:
            c.circle(mx, by + 16, r_dot, spot if past else paper, ink, 1.6)
        c.text(mx, by + 39, calendar.month_abbr[mi + 1].upper(), 8.0, spot if active else ink, 'bold' if active else 'mono', 'center')
        c.text(mx, by + 51, f'{MONTH_DAYS[mi]}D', 6.4, mid, 'mono', 'center')

    c.line(44, 940, W - 44, 940, hair, 0.7)
    c.text(46, 957, f'SIGNAL-TRANSIT  //  PLATE {month:02d}/12', 7.2, mid, 'mono', tracking=0.7)
    c.text(W - 46, 957, 'OCTILINEAR 45° SCHEMATIC  //  MONDAY FIRST', 7.2, mid, 'mono', 'right', tracking=0.7)


# =============================================================================
# 3. SIGNAL-SCANLINE  (Monthly, Portrait 1000 x 1414 — Obsidian + Volt)
# =============================================================================

def draw_scanline(c, month):
    W, H = c.w, c.h
    bg, ink, spot, mid, grid = c.colors
    dim_line = c.mix(ink, bg, 0.62)
    cal, n_days, doy1, doye, wk_counts, workdays, weekends, iso_a, iso_b, row_isos = _month_stats(month)
    n_rows = len(cal)
    mname = calendar.month_name[month].upper()

    # Subtle matte frame ticks
    _corner_ticks(c, 34, 34, W - 68, H - 68, 12, ink, 0.8)

    # Top Swiss Header
    c.text(44, 134, f'{month:02d}', 92, ink, 'bold', tracking=-3.0)
    c.line(168, 56, 168, 138, grid, 1.2)
    c.rect(168, 56, 4, 24, spot)
    c.text(186, 86, mname, 34, ink, 'bold', tracking=1.8)
    c.text(186, 108, f'2027  /  SCANLINE FIELD  /  DOY {doy1:03d}–{doye:03d}', 9.6, mid, 'mono', tracking=0.8)
    c.text(186, 126, f'{n_days} DAYS  /  {n_rows} WEEKS  /  ISO W{iso_a:02d}–W{iso_b:02d}  /  {workdays}W+{weekends}E', 9.0, spot, 'mono', tracking=0.6)

    # Real month bitmap icon in upper-right corner (7 x 6 real pixels!)
    px0, py0, ps, pg = W - 156, 56, 11.5, 4.2
    c.text(px0 + (7 * ps + 6 * pg) * 0.5, py0 - 6, 'MATRIX', 6.4, mid, 'mono', 'center', tracking=1.0)
    for r in range(6):
        for col in range(7):
            bx = px0 + col * (ps + pg)
            by = py0 + r * (ps + pg)
            val = cal[r][col] if r < n_rows else 0
            if val == 0:
                c.rect(bx, by, ps, ps, None, grid, 0.65)
            elif val == 1:
                c.rect(bx, by, ps, ps, spot)
            elif col >= 5:
                c.rect(bx, by, ps, ps, spot)
                c.rect(bx + 2.5, by + 2.5, ps - 5, ps - 5, bg)
            else:
                c.rect(bx, by, ps, ps, ink)
    c.line(44, 162, W - 44, 162, grid, 1.0)

    # 3D Perspective Demoscene Scanline Terrain (1 ribbon per REAL day of month!)
    # True perspective projection mapping u in [0,1] (MON..SUN) & depth d = N (back) -> 1 (front)
    cal_x0, cal_x1 = 44.0, W - 44.0
    cal_w = cal_x1 - cal_x0
    col_w = cal_w / 7.0
    front_y = 636.0
    back_y = 290.0
    front_half = cal_w * 0.44
    back_half = cal_w * 0.27
    cx_field = W * 0.5

    def proj(u, z, elev):
        # z=0 back horizon, z=1 foreground
        pz = z ** 1.18
        half_w = back_half + (front_half - back_half) * pz
        x = cx_field + (u * 2.0 - 1.0) * half_w
        y = back_y + (front_y - back_y) * pz - elev * (0.58 + 0.42 * pz)
        return x, y

    # Faint perspective floor grid aligned precisely to centers of the 7 weekday columns
    mer_segs = []
    for col in range(7):
        u = (col + 0.5) / 7.0
        bx, by = proj(u, 0.0, 0)
        fx, fy = proj(u, 1.0, 0)
        mer_segs.append((bx, by, fx, fy))
    c.path(_seg_path(mer_segs), None, grid, 0.7)

    # Side day-index scale ticks
    c.text(46, 184, f'TERRAIN: {n_days} DAY SCANLINES  /  PHASE {(doy1 / 365.0) * 360:05.1f}°', 7.2, mid, 'mono', tracking=0.7)
    c.text(W - 46, 184, 'RIDGE PEAK = ACTIVE WEEKDAY', 7.2, spot, 'mono', 'right', tracking=0.7)

    # Draw back-to-front hidden-line occluded day scanlines
    n_samples = 70
    annual_phase = 2.0 * math.pi * (month - 1) / 12.0
    callouts = []
    for d in range(n_days, 0, -1):
        cur = date(2027, month, d)
        doy = cur.timetuple().tm_yday
        wd = cur.weekday()
        is_wk = wd >= 5
        is_key = d in (1, 15, n_days)
        z_front = 1.0 - (d - 1) / max(1, n_days - 1)
        u_peak = (wd + 0.5) / 7.0  # Exact center of weekday column (never edge-damped!)
        # Real annual cosine amplitude (calm winter, high sharp summer solstice!)
        sol_amp = 0.74 + 0.34 * math.cos(2.0 * math.pi * (doy - 172.0) / 365.2422)

        def _ridge_elev(u):
            dist = abs(u - u_peak)
            ridge = math.exp(-((dist / 0.075) ** 2)) * (72.0 * sol_amp)
            ripple = (
                10.0 * math.sin(u * math.pi * 4.0 + annual_phase + d * 0.24)
                + 5.5 * math.cos(u * math.pi * 8.0 - doy * 0.08)
            ) * math.sin(u * math.pi)
            env = 0.72 + 0.28 * math.sin(u * math.pi)
            return max(0.0, (ridge + max(0.0, ripple + 6.5)) * env)

        pts = []
        for s in range(n_samples + 1):
            u = s / n_samples
            pts.append(proj(u, z_front, _ridge_elev(u)))
        peak_pt = proj(u_peak, z_front, _ridge_elev(u_peak))

        # Hidden-line occlusion skirt filled with matte background
        bl_x, bl_y = proj(0.0, z_front, -4)
        br_x, br_y = proj(1.0, z_front, -4)
        skirt = [(bl_x, bl_y + 12)] + pts + [(br_x, br_y + 12)]
        c.poly(skirt, bg, None)

        # Subtle vertical drop-curtain ticks inside ridge skirt on weekends & every 5th day
        if is_wk or d == 1:
            t_segs = []
            for s in range(2, n_samples, 3):
                px, py = pts[s]
                _, base_y = proj(s / n_samples, z_front, 0)
                if base_y - py > 8:
                    t_segs.append((px, py + 1.5, px, base_y))
            if t_segs:
                c.path(_seg_path(t_segs), None, c.mix(spot, bg, 0.72) if is_wk else grid, 0.55)

        # Top crisp scanline crest
        if is_wk or d == 1:
            col = spot
            sw = 1.75 if d == 1 else 1.15
        elif d == 15 or d == n_days:
            col = ink
            sw = 1.45
        else:
            col = c.mix(ink, bg, 0.08 + 0.52 * (1.0 - z_front))
            sw = 0.85
        c.path(_open_d(pts), None, col, sw)

        if is_key:
            callouts.append((d, WEEKDAYS[wd], peak_pt[0], peak_pt[1], is_wk))

        # Left/right horizon scanline ticks (avoid crowding 30 next to 31)
        if d == 1 or d == n_days or (d % 5 == 0 and n_days - d >= 3):
            lx, ly = proj(0.0, z_front, 0)
            rx, ry = proj(1.0, z_front, 0)
            c.line(lx - 10, ly, lx - 2, ly, spot if is_key else mid, 0.8)
            c.text(lx - 14, ly + 2.5, f'{d:02d}', 6.2, spot if is_key else mid, 'mono', 'right')
            c.line(rx + 2, ry, rx + 10, ry, spot if is_key else mid, 0.8)

    # Crisp vertical callout pins rising cleanly from Day 01, 15, Last with matte bg halos
    for d, wd, px, py, _ in callouts:
        top_y = py - (52 if d == 1 else (38 if d == 15 else 28))
        top_y = max(204.0, top_y)
        col = spot if d == 1 else ink
        c.line(px, py - 2, px, top_y, col, 0.85)
        c.circle(px, py, 3.0, col)
        lbl = f'D{d:02d} · {wd}'
        lw = c.width(lbl, 6.8, 'mono') + 6.0
        tx_lbl = px - lw + 3.0 if px > W * 0.78 else px + 4.0
        c.rect(tx_lbl - 2, top_y - 2.5, lw, 11.5, bg, grid, 0.5)
        c.text(tx_lbl + 1, top_y + 5.8, lbl, 6.8, col, 'mono')

    # Foreground meridian connectors dropping STRAIGHT into the 7 weekday columns!
    for col in range(7):
        u = (col + 0.5) / 7.0
        fx, fy = proj(u, 1.0, 0)
        cx_col = cal_x0 + col * col_w + col_w * 0.5
        c.path(_open_d([(fx, fy + 8), (fx, 666), (cx_col, 694), (cx_col, 706)]), None, spot if col >= 5 else grid, 0.75)

    # Pixel-Grid Signal Calendar (Fixed 6-row height for perfect series lock)
    head_y = 720.0
    gap = 6.0
    cell_w = (cal_w - 6 * gap) / 7.0
    row_h = 84.0
    gy0 = 736.0
    c.line(cal_x0, 706, cal_x1, 706, ink, 0.9)
    for col in range(7):
        cx = cal_x0 + col * (cell_w + gap)
        is_wk = col >= 5
        c.text(cx + 4, head_y, WEEKDAYS[col], 9.0, spot if is_wk else ink, 'bold', tracking=1.3)
        c.text(cx + cell_w - 4, head_y, f'0{col + 1}', 7.2, mid, 'mono', 'right')

    for r in range(6):
        ry = gy0 + r * (row_h + gap)
        for col in range(7):
            cx = cal_x0 + col * (cell_w + gap)
            dnum = cal[r][col] if r < n_rows else 0
            is_wk = col >= 5
            if dnum == 0:
                # Hatched void slot for unallocated day
                c.rect(cx, ry, cell_w, row_h, None, grid, 0.65)
                if r < n_rows:
                    _hatch_rect(c, cx + 2, ry + 2, cell_w - 4, row_h - 4, 45, 7.5, grid, 0.55)
                    c.text(cx + cell_w * 0.5, ry + row_h * 0.5 + 2.5, '--', 7.2, grid, 'mono', 'center')
                else:
                    # Subtle sparse pixel-dot matrix on spare rows (e.g. Feb!)
                    dot_segs = []
                    for dx_i in range(12, int(cell_w) - 6, 16):
                        for dy_i in range(14, int(row_h) - 6, 16):
                            dot_segs.append((cx + dx_i, ry + dy_i, cx + dx_i + 1.2, ry + dy_i))
                    c.path(_seg_path(dot_segs), None, grid, 1.0)
                continue

            cur = date(2027, month, dnum)
            doy = cur.timetuple().tm_yday
            is_first = dnum == 1
            is_last = dnum == n_days
            is_astro = cur in ASTRONOMICAL

            # Cell frame
            c.rect(cx, ry, cell_w, row_h, c.mix(grid, bg, 0.35) if is_wk else bg, grid, 0.65)
            if is_wk:
                _hatch_rect(c, cx + 1, ry + 1, cell_w - 2, row_h - 2, -45, 7.0, c.mix(grid, bg, 0.15), 0.5)
            _corner_ticks(c, cx, ry, cell_w, row_h, 7.0, spot if (is_first or is_wk) else ink, 1.1 if is_first else 0.85)

            if is_first:
                c.rect(cx, ry, 46, 36, spot)
                c.text(cx + 9, ry + 27, '1', 26, bg, 'bold')
            else:
                c.text(cx + 10, ry + 32, str(dnum), 26.5, spot if is_wk else ink, 'bold', tracking=-0.7)

            c.text(cx + cell_w - 8, ry + 17, f'{doy:03d}', 7.2, spot if is_first else mid, 'mono', 'right')
            c.text(cx + cell_w - 8, ry + 28, f'W{row_isos[r]:02d}', 6.2, mid, 'mono', 'right')

            # Subtle dot writing guideline inside cell
            _dashed_line(c, cx + 10, ry + 56, cx + cell_w - 10, ry + 56, 2, 4, grid, 0.65)

            if is_astro:
                c.text(cx + 10, ry + 48, ASTRONOMICAL[cur], 5.8, spot, 'mono')
            elif is_last:
                c.text(cx + 10, ry + 48, 'END', 6.0, mid, 'mono', tracking=0.8)

            # Bottom 7-pixel weekday signal strip
            pw = 7.2
            pgap = 3.2
            py_bar = ry + row_h - 12
            for k in range(7):
                on = k <= col
                c.rect(cx + 10 + k * (pw + pgap), py_bar, pw, 5.2, (spot if is_wk else ink) if on else None, grid, 0.6)

            c.day(cur, cx + cell_w * 0.5, ry + row_h * 0.5)

    if n_rows < 6:
        # Honest calendar metric label inside spare row band (e.g. Feb = 4 full weeks = 672 hours)
        sy = gy0 + n_rows * (row_h + gap) + (6 - n_rows) * row_h * 0.5
        c.rect(W * 0.5 - 165, sy - 12, 330, 24, bg, grid, 0.8)
        c.text(W * 0.5, sy + 3.5, f'{n_rows} ACTIVE WEEKS  /  {n_days * 24} HOURS  /  END OF MONTH', 7.2, mid, 'mono', 'center', tracking=0.8)

    # Bottom 365-day annual waveform strip highlighting active month
    wy_base = 1326.0
    c.line(cal_x0, 1288, cal_x1, 1288, grid, 0.8)
    c.text(cal_x0, 1304, 'ANNUAL SIGNAL / 365 DAYS', 7.0, mid, 'mono', tracking=0.8)
    c.text(cal_x1, 1304, f'ACTIVE: {doy1:03d}–{doye:03d}', 7.0, spot, 'mono', 'right', tracking=0.8)
    w_segs_dim = []
    w_segs_hi = []
    for doy in range(1, 366):
        cur = date(2027, 1, 1) + timedelta(days=doy - 1)
        wx = cal_x0 + (doy - 1) / 364.0 * cal_w
        sol = 0.5 + 0.5 * math.cos(2.0 * math.pi * (doy - 172.0) / 365.2422)
        bh = 8.0 + sol * 18.0 + (7.0 if cur.weekday() >= 5 else 0.0)
        if doy1 <= doy <= doye:
            w_segs_hi.append((wx, wy_base - bh, wx, wy_base + 4))
        else:
            w_segs_dim.append((wx, wy_base - bh * 0.72, wx, wy_base))
    c.path(_seg_path(w_segs_dim), None, dim_line, 1.0)
    c.path(_seg_path(w_segs_hi), None, spot, 1.35)
    c.line(cal_x0, wy_base + 6, cal_x1, wy_base + 6, grid, 0.7)
    for mi in range(12):
        mx = cal_x0 + (MONTH_START_DOY[mi] - 1) / 364.0 * cal_w
        active = (mi + 1) == month
        c.line(mx, wy_base + 4, mx, wy_base + 11, spot if active else mid, 0.9 if active else 0.6)
        c.text(mx + 2, wy_base + 22, calendar.month_abbr[mi + 1].upper(), 6.8, spot if active else mid, 'mono')

    c.text(44, 1372, f'SIGNAL-SCANLINE  //  2027-{month:02d}', 7.2, mid, 'mono', tracking=0.7)
    c.text(W - 44, 1372, 'PERSPECTIVE WIREFRAME  //  MONDAY FIRST', 7.2, mid, 'mono', 'right', tracking=0.7)


# =============================================================================
# 4. SIGNAL-WAVEFIELD  (Annual, Portrait 1000 x 1414)
# =============================================================================

def draw_wavefield(c):
    W, H = c.w, c.h
    paper, ink, spot, mid, hair = c.colors
    contour_col = c.mix(ink, paper, 0.76)
    contour_bold = c.mix(ink, paper, 0.50)

    # Outer registration frame
    _corner_ticks(c, 34, 34, W - 68, H - 68, 12, ink, 0.9)

    # Compute exact annual daylight extremes directly from our astronomical model
    all_hrs = [_daylight_hours(doy, 47.37) for doy in range(1, 366)]
    min_hrs, max_hrs = min(all_hrs), max(all_hrs)
    min_hm, max_hm = _fmt_hm(min_hrs), _fmt_hm(max_hrs)

    # Masthead
    c.text(44, 108, '2027', 74, ink, 'bold', tracking=-2.5)
    c.line(240, 48, 240, 114, ink, 1.0)
    c.text(258, 76, 'SOLAR WAVEFIELD', 24, ink, 'bold', tracking=1.6)
    c.text(258, 97, '53 WEEKS  /  365 DAYS  /  DAYLIGHT ENVELOPE', 9.2, mid, 'mono', tracking=0.8)
    c.text(258, 113, f'REF 47.37°N  8.54°E  /  {min_hm}–{max_hm}', 8.6, spot, 'mono', tracking=0.7)

    c.text(W - 46, 68, 'WIDTH = EST. DAYLIGHT', 8.0, ink, 'mono', 'right', tracking=0.6)
    c.text(W - 46, 84, 'WAVE = SEASONAL PHASE', 7.6, mid, 'mono', 'right', tracking=0.6)
    c.text(W - 46, 100, 'ORANGE = 1ST / BOUNDARY', 7.6, spot, 'mono', 'right', tracking=0.6)
    c.line(44, 130, W - 44, 130, ink, 1.2)

    # Build 53 Monday-first week rows covering every real day of 2027
    start = date(2026, 12, 28)  # Monday of ISO week 2026-W53
    weeks = [[start + timedelta(days=w * 7 + k) for k in range(7)] for w in range(53)]
    y_top = 186.0
    row_h = 21.0  # 53 * 21 = 1113pt -> ends at y=1299
    field_l, field_r = 122.0, 878.0

    # Parametric daylight geometry for every week row
    row_geo = []
    for w, wk in enumerate(weeks):
        mid_d = wk[3]
        doy = mid_d.timetuple().tm_yday if mid_d.year == 2027 else 1
        hrs = _daylight_hours(doy, 47.37)
        frac = max(0.0, min(1.0, (hrs - 8.4) / (16.0 - 8.4)))
        # River center sways gracefully with annual sine phase
        cx = 500.0 + 36.0 * math.sin(2.0 * math.pi * (w / 52.0 - 0.14))
        # Ribbon width expands directly with real solar daylight hours!
        rib_w = 326.0 + frac * 144.0  # 326pt winter -> 470pt summer
        lx = cx - rib_w * 0.5
        rx = cx + rib_w * 0.5
        cy = y_top + (w + 0.5) * row_h
        row_geo.append((cx, lx, rx, rib_w, cy, hrs, frac))

    # Flanking dense CAD/plotter night-field contour waves (left & right!)
    n_contours = 16
    left_paths = []
    right_paths = []
    for ci in range(n_contours):
        t = (ci + 1) / n_contours
        lpts = []
        rpts = []
        for w, (cx, lx, rx, rib_w, cy, hrs, frac) in enumerate(row_geo):
            # Undulating harmonic interference echo radiating out to the margin
            ripple = 4.5 * math.sin(w * 0.42 + ci * 0.55) * (1.0 - t * 0.4)
            px_l = lx - (lx - field_l) * t + ripple * (1.0 - t)
            px_r = rx + (field_r - rx) * t - ripple * (1.0 - t)
            lpts.append((max(field_l, px_l), cy))
            rpts.append((min(field_r, px_r), cy))
        # Add top and bottom edge anchor points
        lpts = [(lpts[0][0], y_top - 4)] + lpts + [(lpts[-1][0], y_top + 53 * row_h + 4)]
        rpts = [(rpts[0][0], y_top - 4)] + rpts + [(rpts[-1][0], y_top + 53 * row_h + 4)]
        col = contour_bold if (ci in (0, 7, 15)) else contour_col
        sw = 0.85 if ci == 0 else (0.65 if ci % 4 == 0 else 0.45)
        left_paths.append((_open_d(lpts), col, sw))
        right_paths.append((_open_d(rpts), col, sw))
    for d_str, col, sw in left_paths + right_paths:
        c.path(d_str, None, col, sw)

    # Weekend ribbons (SAT & SUN continuous curved hatched lanes!)
    sat_poly_l = []
    sat_poly_r = []
    for w, (cx, lx, rx, rib_w, cy, hrs, frac) in enumerate(row_geo):
        slot = rib_w / 7.0
        sat_poly_l.append((lx + 5 * slot, cy))
        sat_poly_r.append((rx, cy))
    wk_poly = (
        [(sat_poly_l[0][0], y_top)] + sat_poly_l + [(sat_poly_l[-1][0], y_top + 53 * row_h)]
        + [(sat_poly_r[-1][0], y_top + 53 * row_h)] + list(reversed(sat_poly_r)) + [(sat_poly_r[0][0], y_top)]
    )
    c.poly(wk_poly, c.mix(ink, paper, 0.94))
    _hatch_poly(c, wk_poly, 45, 5.2, c.mix(ink, paper, 0.80), 0.5)

    # 7 flowing column lane splines
    for col in range(8):
        pts = [(lx + col * (rib_w / 7.0), cy) for cx, lx, rx, rib_w, cy, hrs, frac in row_geo]
        pts = [(pts[0][0], y_top - 4)] + pts + [(pts[-1][0], y_top + 53 * row_h + 4)]
        c.path(_open_d(pts), None, ink if col in (0, 5, 7) else hair, 0.9 if col in (0, 7) else (0.75 if col == 5 else 0.55))

    # Top weekday column labels aligned to Week 0
    _, lx0, rx0, rw0, _, _, _ = row_geo[0]
    for col in range(7):
        sx = lx0 + (col + 0.5) * (rw0 / 7.0)
        c.text(sx, y_top - 10, WEEKDAYS[col], 7.8, spot if col >= 5 else ink, 'bold', 'center', tracking=0.9)
    c.text(46, y_top - 10, 'MONTH', 7.4, mid, 'mono', tracking=0.8)
    c.text(W - 46, y_top - 10, 'ISO / SUN', 7.4, mid, 'mono', 'right', tracking=0.8)

    # Crisp horizontal faint week dividers
    row_lines = []
    for w in range(54):
        ry = y_top + w * row_h
        row_lines.append((field_l, ry, field_r, ry))
    c.path(_seg_path(row_lines), None, c.mix(hair, paper, 0.45), 0.42)

    # Border frames of flanking plotter fields
    c.line(field_l, y_top - 4, field_l, y_top + 53 * row_h + 4, ink, 0.8)
    c.line(field_r, y_top - 4, field_r, y_top + 53 * row_h + 4, ink, 0.8)

    # Exact stepped month-boundary contour lines in Safety Orange
    bound_segs = []
    month_label_y = {}
    for w, wk in enumerate(weeks):
        cx, lx, rx, rib_w, cy, hrs, frac = row_geo[w]
        slot = rib_w / 7.0
        ry_t = cy - row_h * 0.5
        ry_b = cy + row_h * 0.5
        for col, d in enumerate(wk):
            if d.year != 2027:
                continue
            sx_l = lx + col * slot
            sx_r = sx_l + slot
            if d.day == 1:
                month_label_y[d.month] = (cy, lx, w)
                # Horizontal top edge above day 1..end-of-row
                bound_segs.append((sx_l, ry_t, rx, ry_t))
                # Vertical divider before day 1 if mid-week
                if col > 0:
                    bound_segs.append((sx_l, ry_t, sx_l, ry_b))
                    # Previous week's bottom edge to left of col
                    bound_segs.append((lx, ry_b, sx_l, ry_b))
    c.path(_seg_path(bound_segs), None, spot, 1.45)

    # Astronomical equinox/solstice full-width reference datum lines (haloed & cleanly spaced)
    astro_weeks = {}
    for w, wk in enumerate(weeks):
        for d in wk:
            if d in ASTRONOMICAL:
                _, lx, rx, _, cy, hrs, _ = row_geo[w]
                astro_weeks[w] = d
                _dashed_line(c, 44, cy, field_l - 2, cy, 3, 3, spot, 0.7)
                _dashed_line(c, field_r + 2, cy, W - 44, cy, 3, 3, spot, 0.7)
                c.poly([(field_l - 4, cy), (field_l, cy - 3.5), (field_l + 4, cy), (field_l, cy + 3.5)], spot)
                c.poly([(field_r - 4, cy), (field_r, cy - 3.5), (field_r + 4, cy), (field_r, cy + 3.5)], spot)
                # Place compact label cleanly above line on Sep (avoids OCT 10 below)
                ly_astro = cy - 4.0 if d.month == 9 else cy + 9.5
                c.rect(44, ly_astro - 6.0, 56, 8.0, paper)
                c.text(46, ly_astro, ASTRONOMICAL[d], 5.6, spot, 'mono')

    # Draw all 365 dates inside the flowing wavefield
    for w, wk in enumerate(weeks):
        cx, lx, rx, rib_w, cy, hrs, frac = row_geo[w]
        slot = rib_w / 7.0
        iso_wk = wk[3].isocalendar()[1]
        # Right margin: ISO week + real daylight duration (clean paper halo on equinox/solstice rows)
        if w % 2 == 0 or w == 52 or w in astro_weeks:
            if w in astro_weeks:
                c.rect(field_r + 8, cy - 5.5, W - 44 - (field_r + 8), 11, paper)
            is_ext = w in astro_weeks
            c.text(field_r + 10, cy + 2.6, f'W{iso_wk:02d}', 7.0, spot if is_ext else ink, 'mono')
            c.text(W - 46, cy + 2.6, _fmt_hm(hrs), 6.8, spot if is_ext else mid, 'mono', 'right')
        else:
            c.line(field_r + 10, cy, field_r + 18, cy, hair, 0.6)

        for col, d in enumerate(wk):
            if d.year != 2027:
                continue
            sx = lx + (col + 0.5) * slot
            is_wk = col >= 5
            is_first = d.day == 1
            is_astro = d in ASTRONOMICAL
            if is_first:
                c.circle(sx, cy, 7.6, spot)
                c.text(sx, cy + 3.1, '1', 8.6, paper, 'bold', 'center')
            elif is_astro:
                c.circle(sx, cy, 7.6, ink)
                c.text(sx, cy + 3.0, str(d.day), 8.2, paper, 'bold', 'center')
            else:
                if is_wk:
                    c.text(sx, cy + 3.0, str(d.day), 8.4, ink, 'bold', 'center')
                else:
                    c.text(sx, cy + 3.0, str(d.day), 8.3, ink, 'sans', 'center')
            c.day(d, sx, cy)

    # Left margin giant tracked Swiss month index anchored to each month's real starting week
    for m in range(1, 13):
        cy, lx, w = month_label_y[m]
        c.text(46, cy + 5.5, calendar.month_abbr[m].upper(), 15.5, ink, 'bold', tracking=1.0)
        c.text(92, cy + 4.5, f'{m:02d}', 8.2, spot, 'mono')
        c.line(108, cy + 1, field_l - 2, cy + 1, spot, 0.85)
        c.text(46, cy + 15, f'{MONTH_DAYS[m - 1]}D', 6.4, mid, 'mono')

    # Bottom annual solar daylight curve plot (exact real hours across 53 weeks!)
    c.line(44, 1314, W - 44, 1314, ink, 0.9)
    py_bot = 1362.0
    py_top = 1326.0
    px0, px1 = 230.0, 770.0
    c.text(46, 1336, 'MODELLED DAYLIGHT', 7.4, ink, 'mono', tracking=0.8)
    c.text(46, 1349, f'LAT 47.37°N  /  {min_hm} TO {max_hm}', 6.6, mid, 'mono')
    # Curve polyline
    curve_pts = []
    for w, (_, _, _, _, _, hrs, frac) in enumerate(row_geo):
        gx = px0 + (w / 52.0) * (px1 - px0)
        gy = py_bot - frac * (py_bot - py_top)
        curve_pts.append((gx, gy))
    fill_poly = [(px0, py_bot)] + curve_pts + [(px1, py_bot)]
    c.poly(fill_poly, c.mix(spot, paper, 0.88))
    _hatch_poly(c, fill_poly, 90, 5.0, c.mix(spot, paper, 0.55), 0.55)
    c.path(_open_d(curve_pts), None, spot, 1.5)
    c.line(px0, py_bot, px1, py_bot, ink, 0.8)
    c.text(px0, py_bot + 10, 'W01', 6.2, mid, 'mono')
    c.text((px0 + px1) * 0.5, py_bot + 10, f'JUN 21 · {max_hm}', 6.2, spot, 'mono', 'center')
    c.text(px1, py_bot + 10, 'W52', 6.2, mid, 'mono', 'right')

    c.text(W - 46, 1336, 'SIGNAL-WAVEFIELD // 2027', 7.4, ink, 'mono', 'right', tracking=0.8)
    c.text(W - 46, 1349, '365 REAL DAYS // MONDAY FIRST', 6.6, mid, 'mono', 'right')


# =============================================================================
# 5. SIGNAL-CIRCUIT  (Annual, Landscape 1414 x 1000)
# =============================================================================

def draw_circuit(c):
    W, H = c.w, c.h
    paper, ink, spot, mid, hair = c.colors
    pour = c.mix(ink, paper, 0.90)
    wk_pour = c.mix(spot, paper, 0.91)

    # Outer PCB silkscreen frame & 4 machined corner mounting fiducials
    c.rect(28, 28, W - 56, H - 56, None, ink, 1.3)
    c.rect(34, 34, W - 68, H - 68, None, hair, 0.65)
    for fx, fy in ((46, 46), (W - 46, 46), (46, H - 46), (W - 46, H - 46)):
        c.circle(fx, fy, 7.5, paper, ink, 1.0)
        c.circle(fx, fy, 3.2, None, spot, 0.9)
        _reg_mark(c, fx, fy, 11.5, mid, 0.55)

    # Top Silkscreen Header
    c.text(72, 86, '2027', 50, ink, 'bold', tracking=-2.0)
    c.rect(210, 48, 5, 40, spot)
    c.text(226, 70, 'LOGIC BOARD', 24, ink, 'bold', tracking=1.6)
    c.text(226, 87, '12 IC MODULES  /  365 SOLDER PADS  /  CHRONOLOGICAL CLOCK BUS', 8.8, mid, 'mono', tracking=0.7)

    c.text(W - 72, 66, 'REV 2027.01  //  NON-LEAP 365D', 8.6, ink, 'mono', 'right', tracking=0.7)
    c.text(W - 72, 83, '261 WORK PINS  /  104 WEEKEND PINS  /  ISO W53–W52', 8.0, spot, 'mono', 'right', tracking=0.6)
    c.line(62, 102, W - 62, 102, ink, 1.0)

    # Subtle ground-plane CAD Schraffur pours cleanly clear of outer IC metallic pins
    _hatch_rect(c, 41, 118, 16, 346, 45, 5.0, pour, 0.48)
    _hatch_rect(c, W - 57, 118, 16, 346, -45, 5.0, pour, 0.48)
    _hatch_rect(c, 41, 594, 16, 338, 45, 5.0, pour, 0.48)
    _hatch_rect(c, W - 57, 594, 16, 338, -45, 5.0, pour, 0.48)

    # Bank layout: H1 (JAN-JUN) top, H2 (JUL-DEC) bottom
    cw, ch = 190.0, 334.0
    gap_x = 28.0
    x_start = (W - (6 * cw + 5 * gap_x)) * 0.5  # 67pt
    y_top_bank = 124.0
    y_bot_bank = 594.0

    # Central Master System Bus & 365-tick Clock Timing Strip (balanced 14pt bus corridor above!)
    bus_y0, bus_y1 = 486.0, 570.0
    c.rect(72, bus_y0, W - 144, bus_y1 - bus_y0, c.mix(paper, hair, 0.12), ink, 1.0)
    c.text(84, bus_y0 + 16, 'SYSTEM CLOCK BUS  /  DOY 001–365  /  Q1–Q4', 7.4, ink, 'mono', tracking=0.8)
    c.text(W - 84, bus_y0 + 16, 'SIGNAL: LAST-DAY PIN  ->  NEXT-MONTH PIN 01', 7.4, spot, 'mono', 'right', tracking=0.7)

    # 365 vertical timing ticks spanning the central bus
    tx0, tx1 = 84.0, W - 84.0
    tw = tx1 - tx0
    t_dim, t_hi = [], []
    base_y = bus_y0 + 62
    for doy in range(1, 366):
        cur = date(2027, 1, 1) + timedelta(days=doy - 1)
        tx = tx0 + (doy - 1) / 364.0 * tw
        if cur.day == 1:
            t_hi.append((tx, base_y - 36, tx, base_y + 6))
            q = (cur.month - 1) // 3 + 1
            c.text(tx + 3, base_y + 17, f'{calendar.month_abbr[cur.month].upper()}', 6.4, spot if cur.month in (1, 4, 7, 10) else ink, 'mono')
            if cur.month in (1, 4, 7, 10):
                c.rect(tx - 1, base_y - 38, 18, 9, spot)
                c.text(tx + 8, base_y - 31.2, f'Q{q}', 5.8, paper, 'mono', 'center')
        elif cur.weekday() >= 5:
            t_dim.append((tx, base_y - 20, tx, base_y))
        else:
            t_dim.append((tx, base_y - 12, tx, base_y))
    c.path(_seg_path(t_dim), None, mid, 0.7)
    c.path(_seg_path(t_hi), None, spot, 1.35)
    c.line(tx0, base_y + 2, tx1, base_y + 2, ink, 0.85)

    # Subtle vertical inter-chip background bus rails
    for k in range(5):
        bx = x_start + (k + 1) * cw + k * gap_x
        c.line(bx + 9, y_top_bank + 12, bx + 9, y_top_bank + ch - 12, hair, 0.6)
        c.line(bx + 19, y_top_bank + 12, bx + 19, y_top_bank + ch - 12, hair, 0.6)
        c.line(bx + 9, y_bot_bank + 12, bx + 9, y_bot_bank + ch - 12, hair, 0.6)
        c.line(bx + 19, y_bot_bank + 12, bx + 19, y_bot_bank + ch - 12, hair, 0.6)

    # Store pad coordinates for chronological emerald trace wiring
    pin_first = {}
    pin_last = {}
    chip_boxes = {}

    for m in range(1, 13):
        bank = 0 if m <= 6 else 1
        idx = (m - 1) % 6
        cx = x_start + idx * (cw + gap_x)
        cy = y_top_bank if bank == 0 else y_bot_bank
        chip_boxes[m] = (cx, cy, cw, ch)
        cal, n_days, doy1, doye, wk_counts, workdays, weekends, iso_a, iso_b, row_isos = _month_stats(m)
        mname = calendar.month_abbr[m].upper()

        # Metallic IC package side pins aligned with actual active rows
        pin_segs = []
        for k in range(6):
            py_pin = cy + 122 + k * 31
            pin_segs.append((cx - 5, py_pin, cx, py_pin))
            pin_segs.append((cx + cw, py_pin, cx + cw + 5, py_pin))
        for k in range(7):
            px_pin = cx + 18 + k * 25.6
            pin_segs.append((px_pin, cy - 5, px_pin, cy))
            pin_segs.append((px_pin, cy + ch, px_pin, cy + ch + 5))
        c.path(_seg_path(pin_segs), None, ink, 1.35)

        # IC body with authentic Pin-1 orientation chamfer on top-left corner
        chm = 10.0
        pkg = [
            (cx + chm, cy), (cx + cw, cy), (cx + cw, cy + ch),
            (cx, cy + ch), (cx, cy + chm),
        ]
        c.poly(pkg, paper, ink, 1.55)
        inner = [
            (cx + chm + 3, cy + 4), (cx + cw - 4, cy + 4), (cx + cw - 4, cy + ch - 4),
            (cx + 4, cy + ch - 4), (cx + 4, cy + chm + 3),
        ]
        c.poly(inner, None, hair, 0.65)
        # Orientation dot next to chamfer
        c.circle(cx + 12, cy + 14, 2.5, spot)

        # Chip Silkscreen Header
        c.text(cx + 21, cy + 31, f'{m:02d}', 20.5, ink, 'bold', tracking=-0.6)
        c.text(cx + 52, cy + 30, mname, 14.5, ink, 'bold', tracking=1.0)
        c.text(cx + cw - 11, cy + 20, f'{n_days}-PIN', 7.4, spot, 'mono', 'right')
        c.text(cx + cw - 11, cy + 30, f'{doy1:03d}–{doye:03d}', 6.4, mid, 'mono', 'right')
        c.line(cx + 8, cy + 39, cx + cw - 8, cy + 39, ink, 0.9)

        # Die Heatsink CAD Schraffur + Real Weekday Count Fan-out Traces
        die_y = cy + 45
        die_h = 40.0
        c.rect(cx + 10, die_y, cw - 20, die_h, c.mix(hair, paper, 0.62), mid, 0.7)
        _hatch_rect(c, cx + 12, die_y + 2, 46, die_h - 4, 45, 3.8, ink, 0.45)
        # Live mini bar-chart of EXACT weekday occurrences (4 vs 5) in this month!
        gx_pad = 24.4
        gx0 = cx + 9.5
        for col in range(7):
            bx = gx0 + col * gx_pad + gx_pad * 0.5
            cnt = wk_counts[col]
            bh = 15 if cnt == 4 else 22
            mx_bar = cx + 70 + col * 15.5
            c.rect(mx_bar, die_y + die_h - 4 - bh, 9.5, bh, spot if (cnt == 5 or col >= 5) else ink)
            c.text(mx_bar + 4.7, die_y + 9.8, str(cnt), 6.0, ink if cnt == 5 else mid, 'mono', 'center')
            c.text(bx, cy + 98, WD_SHORT[col], 7.0, spot if col >= 5 else ink, 'bold', 'center')

        # Subtle hatched ground-plane copper pour underneath SAT/SUN columns
        grid_y0 = cy + 104.0
        cell_h = 32.0
        c.rect(gx0 + 5 * gx_pad, grid_y0, 2 * gx_pad, 6 * cell_h, wk_pour)
        _hatch_rect(c, gx0 + 5 * gx_pad, grid_y0, 2 * gx_pad, 6 * cell_h, -45, 5.2, c.mix(spot, paper, 0.76), 0.45)

        # BGA 7x6 Solder-Pad Calendar Matrix
        for r in range(6):
            for col in range(7):
                px = gx0 + col * gx_pad
                py = grid_y0 + r * cell_h
                pcx, pcy = px + gx_pad * 0.5, py + cell_h * 0.5
                dnum = cal[r][col] if r < len(cal) else 0
                if dnum == 0:
                    # Unpopulated NC pad
                    c.rect(px + 4.5, py + 8.5, gx_pad - 9, cell_h - 17, None, hair, 0.55)
                    c.line(px + 6.5, py + 10.5, px + gx_pad - 6.5, py + cell_h - 10.5, hair, 0.45)
                    continue

                cur = date(2027, m, dnum)
                is_wk = col >= 5
                is_first = dnum == 1
                is_last = dnum == n_days
                is_astro = cur in ASTRONOMICAL

                if is_first:
                    pin_first[m] = (pcx, pcy, px, py)
                    c.rect(px + 2.5, py + 4.5, gx_pad - 5, cell_h - 9, spot, ink, 0.9)
                    tcol = paper
                elif is_last:
                    pin_last[m] = (pcx, pcy, px + gx_pad, py)
                    c.rect(px + 2.5, py + 4.5, gx_pad - 5, cell_h - 9, ink, spot, 1.1)
                    tcol = paper
                elif is_astro:
                    c.rect(px + 2.5, py + 4.5, gx_pad - 5, cell_h - 9, paper, spot, 1.25)
                    tcol = spot
                else:
                    c.rect(px + 2.5, py + 4.5, gx_pad - 5, cell_h - 9, paper, spot if is_wk else mid, 0.75)
                    tcol = spot if is_wk else ink

                c.text(pcx, pcy + 3.6, str(dnum), 10.2, tcol, 'bold' if (is_first or is_last or is_wk) else 'sans', 'center')
                # Micro solder via dot at pad top corner
                c.circle(px + 5.6, py + 7.6, 1.3, paper if (is_first or is_last) else (spot if col == 0 else mid))
                c.day(cur, pcx, pcy)

        # Bottom Package Checksum Footer (exact Mon..Sun count checksum + ISO range)
        fy = cy + ch - 26.0
        c.line(cx + 8, fy, cx + cw - 8, fy, ink, 0.8)
        checksum = '·'.join(str(x) for x in wk_counts)
        c.text(cx + 11, fy + 16, f'CHK {checksum}', 6.6, ink, 'mono')
        c.text(cx + cw - 11, fy + 16, f'W{iso_a:02d}–{iso_b:02d}', 6.6, mid, 'mono', 'right')

    # Chronological Emerald Signal Traces wiring ALL 12 IC Modules in series!
    for m in range(1, 12):
        lx, ly, edge_rx, _ = pin_last[m]
        nx, ny, edge_lx, _ = pin_first[m + 1]
        c_end_x = chip_boxes[m][0] + cw
        c_nxt_x = chip_boxes[m + 1][0]
        if m != 6:
            # Inter-chip vertical routing channel between adjacent months
            ch_x = c_end_x + gap_x * 0.5
            pts = [
                (edge_rx, ly),
                (c_end_x + 5, ly),
                (ch_x, ly),
                (ch_x, ny),
                (c_nxt_x - 5, ny),
                (edge_lx, ny),
            ]
            tr_d = _open_d(_chamfer_open(pts, 7.0))
            c.path(tr_d, None, paper, 4.6)
            c.path(tr_d, None, spot, 2.0)
            c.circle(c_end_x + 5, ly, 2.5, paper, spot, 1.2)
            c.circle(c_nxt_x - 5, ny, 2.5, paper, spot, 1.2)
        else:
            # Hero H1 -> H2 inter-bank bus rollover (JUN 30 -> JUL 01!)
            r_bus_x = W - 49.0
            bus_mid_y = (y_top_bank + ch + bus_y0) * 0.5  # Centered precisely at 472
            l_bus_x = 49.0
            pts = [
                (edge_rx, ly),
                (r_bus_x, ly),
                (r_bus_x, bus_mid_y),
                (l_bus_x, bus_mid_y),
                (l_bus_x, ny),
                (edge_lx, ny),
            ]
            tr_d = _open_d(_chamfer_open(pts, 11.0))
            c.path(tr_d, None, paper, 5.6)
            c.path(tr_d, None, spot, 2.3)
            c.circle(edge_rx, ly, 2.8, spot)
            c.circle(edge_lx, ny, 2.8, spot)
            c.rect(W * 0.5 - 66, bus_mid_y - 7.5, 132, 15, paper, spot, 0.9)
            c.text(W * 0.5, bus_mid_y + 2.6, 'H1 -> H2 // 181 -> 182', 6.4, spot, 'mono', 'center')

    # Bottom silkscreen metadata
    c.text(72, 954, 'SIGNAL-CIRCUIT  //  2027 PCB SCHEMATIC', 7.4, mid, 'mono', tracking=0.8)
    c.text(W - 72, 954, 'MONDAY FIRST  //  NC = UNPOPULATED PAD  //  PIN 01 = MONTH START', 7.4, mid, 'mono', 'right', tracking=0.7)


def draw(c, i, month):
    if i == 0:
        draw_wiretower(c, month)
    elif i == 1:
        draw_transit(c, month)
    elif i == 2:
        draw_scanline(c, month)
    elif i == 3:
        draw_wavefield(c)
    elif i == 4:
        draw_circuit(c)
