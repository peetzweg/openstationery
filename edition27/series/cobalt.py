"""Airy cobalt blue technical stationery. Micro-calendar year index and radial month wheel."""
from calendar import Calendar, day_abbr, day_name, month_abbr, month_name, monthrange
from datetime import date, timedelta
from math import cos, sin, tau

BLUE = ('ffffff', '083ada', '164bf0', '7594f4', 'd4e0ff')
DESIGNS = [
    ('day-train', 'Day train', 'year', 'P', BLUE,
     'Two weeks per line with a twelve-month micro-calendar ribbon above. Airy weekend bands and open reservation circles keep writing space clear.'),
    ('date-wheel', 'Date wheel', 'month', 'L', BLUE,
     'A seven-column month grid beneath a flat radial date wheel, adjacent mini-calendars and a dedicated weekend-plan column.'),
]
JAN = date(2027, 1, 1)
DAY = timedelta(days=1)


def _path(points):
    return 'M' + ' '.join(f'{x:.3f},{y:.3f}' for x, y in points)


def _tw(c, text, size, font='sans', tracking=0):
    f, tr = c.type_style(text, font, tracking)
    return c.width(text, size, f, tr)


def _hatch(c, x, y, w, h, gap, color, pen):
    if w <= 0 or h <= 0:
        return
    pieces = []
    t = gap * 0.5
    while t < w + h:
        u, v = max(0.0, t - h), min(t, w)
        if v > u:
            pieces.append(_path([(x + u, y + t - u), (x + v, y + t - v)]))
        t += gap
    if pieces:
        c.path(''.join(pieces), None, color, pen)


def _mark(c, x, y, w, h, wash=True):
    """Restrained, airy weekend texture that stays clear of handwritten notes."""
    p, k, a, b, l = c.colors
    if w <= 0 or h <= 0:
        return
    if wash:
        c.rect(x, y, w, h, c.mix(p, l, 0.42))
    if c.weekends == 'hatch':
        _hatch(c, x, y, w, h, max(4.2, h * 0.46), c.mix(p, b, 0.72), 0.42)
    elif c.weekends == 'tint':
        c.rect(x, y, w, h, c.mix(p, l, 0.88))
    else:
        step = max(4.2, h * 0.48)
        cols = max(1, int(w / step))
        ox = (w - (cols - 1) * step) * 0.5
        for i in range(cols):
            for r in (0.34, 0.68):
                c.circle(x + ox + i * step, y + h * r, 0.55, c.mix(p, a, 0.55))


def _arc_band(c, cx, cy, r_in, r_out, a0, a1, fill, stroke=None, sw=0):
    """Flat annular sector between angles a0 and a1 (radians)."""
    steps = max(4, int(abs(a1 - a0) * 18) + 2)
    pts = []
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        pts.append((cx + r_out * cos(t), cy + r_out * sin(t)))
    for i in range(steps, -1, -1):
        t = a0 + (a1 - a0) * i / steps
        pts.append((cx + r_in * cos(t), cy + r_in * sin(t)))
    c.poly(pts, fill, stroke, sw)


def _arc_stroke(c, cx, cy, r, a0, a1, color, sw):
    steps = max(3, int(abs(a1 - a0) * 20) + 1)
    pts = [(cx + r * cos(a0 + (a1 - a0) * i / steps),
            cy + r * sin(a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]
    c.path(_path(pts), None, color, sw)


def _reg_cross(c, x, y, arm, color, sw=0.45):
    c.line(x - arm, y, x + arm, y, color, sw)
    c.line(x, y - arm, x, y + arm, color, sw)


def _vector_arrow(c, x, y, length, color, sw=0.58):
    """Draw a tiny right-pointing arrow in vector paths (locale/font independent)."""
    c.line(x, y, x + length, y, color, sw)
    c.path(_path([(x + length - 2.4, y - 2.1), (x + length + 0.2, y), (x + length - 2.4, y + 2.1)]),
           None, color, sw)


def _pair_label(c, x, y, left_txt, right_txt, size, color, font='mono', maxw=None, tracking=0.0):
    """Draw two localized tokens separated by a crisp vector slash (safe for CJK subsets)."""
    gap = size * 0.95
    half = (maxw - gap) * 0.5 if maxw else None
    w1 = _tw(c, left_txt, size, font, tracking)
    if half and w1 > half:
        w1 = half
    w2 = _tw(c, right_txt, size, font, tracking)
    if half and w2 > half:
        w2 = half
    c.text(x, y, left_txt, size, color, font, maxw=half, tracking=tracking)
    sx = x + w1 + gap * 0.5
    c.line(sx - size * 0.18, y + size * 0.06, sx + size * 0.18, y - size * 0.72, color, max(0.55, size * 0.075))
    c.text(x + w1 + gap, y, right_txt, size, color, font, maxw=half, tracking=tracking)
    return w1 + gap + w2


def _year_ribbon(c, x0, right, top_y=32):
    """Twelve miniature 7-column calendar matrices aligned to c.first."""
    p, k, a, b, l = c.colors
    bay = (right - x0) / 12
    grid_w = min(46.0, bay - 12.0)
    col_w = grid_w / 7
    row_h = 5.6
    cal = Calendar(c.first)
    hair = c.mix(p, b, 0.55)
    soft_day = c.mix(p, b, 0.44)
    # Subtle quarter brackets along the top edge.
    for q in range(4):
        qx1 = x0 + q * 3 * bay + 1.5
        qx2 = x0 + (q + 1) * 3 * bay - 1.5
        c.line(qx1, top_y - 3.5, qx2, top_y - 3.5, hair, 0.55)
        c.line(qx1, top_y - 3.5, qx1, top_y - 0.8, a, 0.68)
        c.line(qx2, top_y - 3.5, qx2, top_y - 0.8, a, 0.68)
        c.text((qx1 + qx2) * 0.5, top_y - 6.8, f'Q{q + 1}' if c.lang=='en' else f'{q+1}/4', 6.3, c.mix(p, a, 0.86), 'mono', 'center', tracking=0.55)
    for m in range(1, 13):
        bx = x0 + (m - 1) * bay + (bay - grid_w) * 0.5
        days = monthrange(2027, m)[1]
        c.text(bx, top_y + 8.0, c.month_label(m, month_abbr[m].upper()), 7.2, k, 'bold', maxw=grid_w - 13.5, tracking=0.25)
        c.text(bx + grid_w, top_y + 8.0, f'{days}', 6.2, c.mix(p, a, 0.78), 'mono', 'right')
        c.line(bx, top_y + 11.4, bx + grid_w, top_y + 11.4, k, 0.65)
        weeks = cal.monthdayscalendar(2027, m)
        gy0 = top_y + 15.2
        for r, week in enumerate(weeks):
            for col, dnum in enumerate(week):
                if not dnum:
                    continue
                dow = c.weekday(col)
                dx = bx + col * col_w
                dy = gy0 + r * row_h
                if dow >= 5:
                    c.rect(dx + 0.55, dy + 0.55, col_w - 1.1, row_h - 1.3, c.mix(p, a, 0.88 if dnum == 1 else 0.74))
                elif dnum == 1:
                    c.rect(dx + 0.55, dy + 0.55, col_w - 1.1, row_h - 1.3, k)
                else:
                    c.rect(dx + 0.8, dy + 0.85, col_w - 1.6, row_h - 1.9, soft_day)
        # Proportional month-length datum rule beneath each mini matrix.
        ry = top_y + 53.5
        c.line(bx, ry, bx + grid_w, ry, c.mix(p, l, 0.90), 1.45)
        c.line(bx, ry, bx + grid_w * (days / 31), ry, a, 1.45)
        c.line(bx, ry - 2.0, bx, ry + 2.0, k, 0.55)
        if m < 12:
            div_x = x0 + m * bay
            c.line(div_x, top_y + 2, div_x, ry + 1, c.mix(p, l, 0.85 if m % 3 else 0.35), 0.5 if m % 3 else 0.7)


def _mini_month_card(c, x, y, w, year, month, highlight_prev_next=True):
    """Crisp, pen-free reference mini-calendar aligned to c.first."""
    p, k, a, b, l = c.colors
    col_w = w / 7
    hair = c.mix(p, b, 0.55)
    soft = c.mix(p, l, 0.50)
    # Header: month label + year.
    c.text(x, y + 8.5, c.month_label(month, month_abbr[month].upper()), 8.0, k, 'bold', maxw=w - 28, tracking=0.25)
    c.text(x + w, y + 8.2, f'{year}', 6.6, c.mix(p, a, 0.65), 'mono', 'right')
    c.line(x, y + 12.2, x + w, y + 12.2, k, 0.95)
    # Weekday initials row with subtle weekend tint column behind.
    cal = Calendar(c.first)
    weeks = cal.monthdayscalendar(year, month)
    row_h = 11.4
    grid_top = y + 25.0
    for col in range(7):
        dow = c.weekday(col)
        cx = x + (col + 0.5) * col_w
        if dow >= 5:
            c.rect(x + col * col_w, y + 12.8, col_w, 11.2 + len(weeks) * row_h, soft)
        label = c.weekday_label(dow, day_abbr[dow][0])
        c.text(cx, y + 20.6, label, 6.0, k if dow >= 5 else c.mix(p, a, 0.72), 'mono', 'center')
    c.line(x, y + 23.6, x + w, y + 23.6, hair, 0.45)
    for r, week in enumerate(weeks):
        ry = grid_top + r * row_h
        for col, dnum in enumerate(week):
            if not dnum:
                continue
            dow = c.weekday(col)
            cx = x + (col + 0.5) * col_w
            c.text(cx, ry + 8.1, dnum, 6.6, k if dow >= 5 else c.mix(p, k, 0.72),
                   'bold' if dow >= 5 else 'sans', 'center')
    bot_y = grid_top + len(weeks) * row_h + 1.0
    c.line(x, bot_y, x + w, bot_y, hair, 0.45)


def _mini_preview_grid(c, x, y, w, h, year, month):
    """Pure graphic dot-matrix mini calendar (no day numerals) for the next-year tail."""
    p, k, a, b, l = c.colors
    cal = Calendar(c.first)
    weeks = cal.monthdayscalendar(year, month)
    col_w = w / 7
    row_h = h / len(weeks)
    for r, week in enumerate(weeks):
        for col, dnum in enumerate(week):
            if not dnum:
                continue
            dow = c.weekday(col)
            dx = x + col * col_w + 0.7
            dy = y + r * row_h + 0.7
            fill = a if dow >= 5 else c.mix(p, b, 0.52)
            c.rect(dx, dy, col_w - 1.4, row_h - 1.4, fill)


def _annual(c):
    p, k, a, b, l = c.colors
    left, top, right, bottom = 54, 117, c.w - 34, c.h - 34
    step, pitch = (right - left) / 14, (bottom - top) / 27
    first = JAN - DAY * c.column(JAN.weekday())
    hair = c.mix(p, b, 0.58)
    rule_mid = c.mix(p, k, 0.62)
    guide_tick = c.mix(p, b, 0.42)
    lead_cols = (JAN - first).days

    # Left masthead: restrained editorial year numeral + universal metadata strip.
    c.line(30, 28, 224, 28, k, 1.15)
    c.text(28, 78, '2027', 63, k, 'bold', tracking=-3.2)
    c.line(30, 86, 224, 86, hair, 0.55)
    c.text(30, 97.5, '365', 7.3, a, 'mono')
    c.text(30 + c.width('365', 7.3, 'mono') + 4.5, 97.5, c.label('DAYS'), 7.2, a, 'mono', maxw=68, tracking=0.35)
    c.text(224, 97.5, 'W01-W52' if c.lang=='en' else '01-52', 7.2, c.mix(p, a, 0.78), 'mono', 'right', tracking=0.25)

    # Top information graphic: 12-month micro-calendar ribbon.
    _year_ribbon(c, 250, right, top_y=41)

    # Subtle 14-column weekday header ruler right above the fortnight grid.
    for col in range(14):
        dow = c.weekday(col)
        cx = left + col * step
        is_wknd = dow >= 5
        if is_wknd:
            c.rect(cx + 0.4, top - 11.5, step - 0.8, 9.5, c.mix(p, l, 0.46))
        c.text(cx + step * 0.5, top - 4.2, c.weekday_label(dow, day_abbr[dow][:2].upper()),
               6.6, k if is_wknd else c.mix(p, a, 0.78), 'bold' if is_wknd else 'mono', 'center', tracking=0.45)
        if col == 7:
            c.line(cx, top - 11.5, cx, top - 1.5, k, 0.85)
        elif col > 0:
            c.line(cx, top - 8.5, cx, top - 3.5, hair, 0.45)

    # Date grid: airy baseline rhythm, crisp stepped month boundaries, roomy writing fields.
    month_rows = {m: [] for m in range(1, 13)}
    last_x2 = right
    for row in range(27):
        y = top + pitch * row
        start = first + DAY * (14 * row)
        stop = min(start + 13 * DAY, date(2027, 12, 31))
        start = max(start, JAN)
        month_rows[start.month].append(row)
        x1 = left + (start - first).days % 14 * step
        x2 = left + ((stop - first).days % 14 + 1) * step
        if row == 26:
            last_x2 = x2

        c.line(x1, y, x2, y, rule_mid, 0.78)
        if row == 0:
            c.line(left, y + pitch, x1, y + pitch, rule_mid, 0.78)
        if row >= 25:
            c.line(x1, y + pitch, x2, y + pitch, rule_mid, 0.78)
        c.line(x2, y, x2, y + pitch, rule_mid, 0.68)

        for j in range((stop - start).days + 1):
            d = start + DAY * j
            col_idx = (d - first).days % 14
            x = x1 + j * step
            wk = d.weekday()
            is_new = d.day == 1
            is_wknd = wk >= 5
            hdr_h = 14.5

            # Weekend header treatment keeps the lower writing field clean white.
            if is_wknd and not is_new:
                _mark(c, x + 0.4, y + 0.4, step - 0.8, hdr_h - 0.4)

            # Stepped month contour: crisp ink along the first week-segment of a month.
            if d.day <= 14:
                c.line(x, y, x + step, y, k, 1.35 if is_new else 0.95)

            # Vertical cell rule hierarchy.
            if is_new:
                c.rect(x, y, step, hdr_h, k)
                c.line(x, y, x, y + pitch, k, 2.05)
            elif col_idx == 7:
                c.line(x, y, x, y + pitch, k, 1.05)
            elif wk == c.first:
                c.line(x, y, x, y + pitch, rule_mid, 0.88)
            else:
                c.line(x, y, x, y + pitch, hair, 0.45)

            # Subtle horizontal header hairline + delicate side writing-line ticks.
            if not is_new:
                c.line(x + 0.5, y + hdr_h, x + step - 0.5, y + hdr_h, c.mix(p, l, 0.88), 0.45)
            mid_y = y + 16 + (pitch - 18) * 0.5
            c.line(x + 0.8, mid_y, x + 3.2, mid_y, guide_tick, 0.42)
            c.line(x + step - 3.2, mid_y, x + step - 0.8, mid_y, guide_tick, 0.42)

            ink = p if is_new else k
            # Standalone day numeral (matched by preflight/audit regex).
            c.text(x + 4.1, y + 11.1, d.day, 11.2, ink, 'bold', tracking=-0.28)

            if is_new:
                mlabel = c.month_label(d.month, month_abbr[d.month].upper())
                m_maxw = 17.0 if (is_wknd or wk == 0) else 25.0
                c.text(x + 12.6, y + 10.6, mlabel, 7.2, p, 'bold', maxw=m_maxw, tracking=0.18)

            if wk == 0:
                wk_code = f'W{d.isocalendar().week:02}' if c.lang=='en' else f'{d.isocalendar().week:02}'
                if is_new:
                    c.text(x + step - 17.6, y + 10.3, wk_code, 5.5, c.mix(p, l, 0.92), 'mono', 'right', maxw=13.0)
                else:
                    c.text(x + 21.8, y + 10.3, wk_code, 6.4, c.mix(p, a, 0.76), 'mono', maxw=15.0)

            wk_lbl = c.weekday_label(wk, day_abbr[wk][:2].upper())
            if is_wknd:
                c.text(x + step - 15.2, y + 10.5, wk_lbl, 7.1, p if is_new else a,
                       'bold' if is_new else 'mono', 'right', maxw=13.0)
                c.circle(x + step - 7.8, y + 7.3, 3.35, None if is_new else p, p if is_new else k, 0.85)
            else:
                c.text(x + step - 3.8, y + 10.5, wk_lbl, 7.1, p if is_new else c.mix(p, k, 0.62),
                       'mono', 'right', maxw=13.0)

            c.day(d, x + step / 2, y + (14.6 + pitch) / 2)
            c.field(d, x + 3, y + 16, step - 6, pitch - 18)

    # Left margin vertical month spine with clean rotated labels and hairline ticks.
    spine_x = 45.5
    edges = {m: top + pitch * min(month_rows[m]) for m in range(1, 13)}
    edges[13] = bottom
    for m in range(1, 13):
        y0, y1 = edges[m], edges[m + 1]
        c.line(spine_x, y0 + 1.4, spine_x, y1 - 1.4, k if m % 2 else a, 1.5)
        c.line(spine_x - 4.5, y0, spine_x + 2.5, y0, k, 0.6)
        mlabel = c.month_label(m, month_name[m].upper())
        c.text(spine_x - 8.5, (y0 + y1) * 0.5, mlabel, 7.6, k, 'bold', 'center',
               maxw=(y1 - y0) - 8, tracking=0.85, rotate=-90)
    c.line(spine_x - 4.5, bottom, spine_x + 2.5, bottom, k, 0.6)

    # Empty lead-in area: quiet universal legend (zero prose, fully localized).
    lead_w = lead_cols * step
    ly = top + pitch * 0.5
    _mark(c, left + 8, ly - 6.0, 24, 12.0)
    c.rect(left + 8, ly - 6.0, 24, 12.0, None, hair, 0.48)
    _pair_label(c, left + 39, ly + 3.4,
                c.weekday_label(5, day_abbr[5][:2].upper()),
                c.weekday_label(6, day_abbr[6][:2].upper()),
                8.8, k, 'mono', maxw=66, tracking=0.2)
    # Minimalist open -> filled circle key for reserving days.
    kx = left + min(124, lead_w * 0.50)
    c.line(kx - 10, ly - 9, kx - 10, ly + 9, hair, 0.48)
    c.circle(kx + 4, ly, 4.3, p, k, 0.92)
    _vector_arrow(c, kx + 13, ly, 12, a, 0.68)
    c.circle(kx + 34, ly, 4.3, k, k, 0.92)
    # Week-start indicator sample.
    if lead_w > 220:
        wx = kx + 54
        c.line(wx - 10, ly - 9, wx - 10, ly + 9, hair, 0.48)
        c.line(wx, ly - 7, wx, ly + 7, rule_mid, 1.0)
        c.text(wx + 6, ly + 2.9, 'W01' if c.lang=='en' else '01', 7.4, c.mix(p, a, 0.80), 'mono', tracking=0.25)
        _reg_cross(c, left + lead_w - 18, ly, 4.0, hair, 0.45)

    # Empty tail area: 2028 micro-preview + ruled notes lines.
    tx = last_x2 + 16
    tail_w = right - tx
    preview_w = 72.0
    notes_right = right - preview_w - 18
    c.text(tx, bottom - pitch + 12.4, c.label('NOTES'), 7.4, k, 'mono', maxw=76, tracking=0.7)
    # Vector-arrow year transition label (safe across all 5 languages).
    w28 = c.width('2028', 6.8, 'mono')
    c.text(notes_right, bottom - pitch + 12.4, '2028', 6.8, c.mix(p, a, 0.72), 'mono', 'right')
    _vector_arrow(c, notes_right - w28 - 16, bottom - pitch + 10.0, 11.5, c.mix(p, a, 0.68), 0.58)
    c.text(notes_right - w28 - 20.5, bottom - pitch + 12.4, '2027', 6.8, c.mix(p, a, 0.72), 'mono', 'right')
    for j in range(2):
        vy = bottom - (1 - j) * pitch * 0.34 - 5
        c.line(tx, vy, notes_right, vy, hair, 0.52)
    if tail_w > preview_w + 60:
        px = right - preview_w
        c.line(px - 9, bottom - pitch + 5, px - 9, bottom - 4, hair, 0.45)
        c.text(px, bottom - pitch + 11.4, c.month_label(1, month_abbr[1].upper()), 6.5, k, 'bold', maxw=38)
        c.text(px + preview_w, bottom - pitch + 11.4, '2028', 6.2, a, 'mono', 'right')
        _mini_preview_grid(c, px, bottom - pitch + 15.5, preview_w, pitch - 19.5, 2028, 1)


def _radial_month_wheel(c, month, cx, cy, r_outer=67):
    """Flat, restrained radial date wheel with weekend arcs and a 12-month inner ring."""
    p, k, a, b, l = c.colors
    days = monthrange(2027, month)[1]
    pitch = tau / days
    start = -tau / 4
    hair = c.mix(p, b, 0.55)
    soft = c.mix(p, l, 0.68)

    # Outer registration frame & subtle N/E/S/W datum ticks.
    c.circle(cx, cy, r_outer, None, hair, 0.55)
    for q in range(4):
        th = start + q * tau / 4
        c.line(cx + (r_outer - 0.4) * cos(th), cy + (r_outer - 0.4) * sin(th),
               cx + (r_outer + 3.4) * cos(th), cy + (r_outer + 3.4) * sin(th), a, 0.65)
    c.circle(cx, cy, r_outer - 5.0, None, c.mix(p, l, 0.90), 0.4)
    c.circle(cx, cy, r_outer - 20.0, None, hair, 0.45)

    for j in range(days):
        d = date(2027, month, j + 1)
        th = start + j * pitch
        t0, t1 = th - pitch * 0.48, th + pitch * 0.48
        is_wknd = d.weekday() >= 5
        is_new = d.day == 1
        if is_wknd:
            _arc_band(c, cx, cy, r_outer - 19.6, r_outer - 5.2, t0, t1, soft)
            _arc_stroke(c, cx, cy, r_outer - 5.2, t0, t1, k, 1.8)
            # Fine radial separator between Saturday and Sunday slices.
            if d.weekday() == 5:
                sp = th + pitch * 0.5
                c.line(cx + (r_outer - 19.6) * cos(sp), cy + (r_outer - 19.6) * sin(sp),
                       cx + (r_outer - 5.2) * cos(sp), cy + (r_outer - 5.2) * sin(sp), p, 0.72)
            # Pick out weekend dates cleanly in the label ring.
            lx = cx + (r_outer - 12.6) * cos(th)
            ly = cy + (r_outer - 12.6) * sin(th)
            c.text(lx, ly + 2.05, d.day, 5.8, k, 'bold', 'center')
        else:
            tx1 = cx + (r_outer - 16.0) * cos(th)
            ty1 = cy + (r_outer - 16.0) * sin(th)
            tx2 = cx + (r_outer - 5.8) * cos(th)
            ty2 = cy + (r_outer - 5.8) * sin(th)
            c.line(tx1, ty1, tx2, ty2, k if is_new else hair, 1.15 if is_new else 0.58)
            if is_new:
                lx = cx + (r_outer - 24.0) * cos(th)
                ly = cy + (r_outer - 24.0) * sin(th)
                c.text(lx, ly + 1.9, '1', 5.4, a, 'mono', 'center')
        # Subtle week-boundary spoke tick extending slightly inward.
        if d.weekday() == c.first:
            sp = th - pitch * 0.5
            c.line(cx + (r_outer - 22.8) * cos(sp), cy + (r_outer - 22.8) * sin(sp),
                   cx + (r_outer - 19.8) * cos(sp), cy + (r_outer - 19.8) * sin(sp), a, 0.72)
        if is_new:
            c.circle(cx + (r_outer + 0.2) * cos(th), cy + (r_outer + 0.2) * sin(th), 1.9, k)

    # Inner 12-month concentric year ring (current month highlighted in cobalt).
    r_in, r_mid = 23.5, 31.8
    for m in range(1, 13):
        a0 = start + (m - 1) * (tau / 12) + 0.032
        a1 = start + m * (tau / 12) - 0.032
        if m == month:
            fill = k
        elif m < month:
            fill = c.mix(p, b, 0.52)
        else:
            fill = c.mix(p, l, 0.80)
        _arc_band(c, cx, cy, r_in, r_mid, a0, a1, fill)

    # Centered month index and day count.
    c.text(cx, cy + 3.0, f'{month:02}', 16.5, k, 'bold', 'center', tracking=-0.5)
    c.line(cx - 10, cy + 7.4, cx + 10, cy + 7.4, hair, 0.45)
    c.text(cx, cy + 14.8, f'{days}', 6.6, a, 'mono', 'center')


def _year_progress_bar(c, x, y, w, month):
    """Proportional 12-month bar indicating where the active month sits in 2027."""
    p, k, a, b, l = c.colors
    gap = 2.4
    usable = w - gap * 11
    cx = x
    for m in range(1, 13):
        mw = usable * (monthrange(2027, m)[1] / 365)
        if m == month:
            c.rect(cx, y, mw, 5.2, k)
        elif m < month:
            c.rect(cx, y + 1.0, mw, 3.2, c.mix(p, b, 0.52))
        else:
            c.rect(cx, y + 1.0, mw, 3.2, c.mix(p, l, 0.85))
        if m in (1, 4, 7, 10):
            c.text(cx, y + 13.0, f'{m:02}', 5.8, a if m == month else c.mix(p, a, 0.78), 'mono')
        cx += mw + gap
    c.text(x + w, y + 13.0, '12', 5.8, a if month == 12 else c.mix(p, a, 0.78), 'mono', 'right')


def _weekend_list(c, month, x, right):
    """Include the other half of a weekend even across month boundaries."""
    p, k, a, b, l = c.colors
    hair = c.mix(p, b, 0.55)
    day = date(2027, month, 1)
    sat = day + DAY * ((5 - day.weekday()) % 7) if day.weekday() != 6 else day - DAY
    weekends = []
    while sat.month == month or (sat + DAY).month == month:
        weekends.append((sat, sat + DAY))
        sat += DAY * 7

    _pair_label(c, x, 48,
                c.weekday_label(5, day_abbr[5].upper()),
                c.weekday_label(6, day_abbr[6].upper()),
                11.0, k, 'mono', maxw=200, tracking=0.7)
    c.text(right, 48, f'{len(weekends):02}', 11.0, a, 'mono', 'right')
    c.line(x, 54.5, right, 54.5, k, 0.95)

    pitch = min(22.5, 112.0 / max(1, len(weekends)))
    y0 = 73.0 + (112.0 - pitch * len(weekends)) * 0.25
    for i, (sat_d, sun_d) in enumerate(weekends):
        y = y0 + i * pitch
        c.circle(x + 5.2, y - 3.6, 4.4, p, k, 0.85)
        if sat_d.month == sun_d.month:
            d1, d2 = str(sat_d.day), str(sun_d.day)
            n1_w = c.width(d1, 11.6, 'bold')
            c.text(x + 18, y, d1, 11.6, k, 'bold')
            c.line(x + 18 + n1_w + 3.0, y - 4.0, x + 18 + n1_w + 8.8, y - 4.0, k, 1.05)
            c.text(x + 18 + n1_w + 11.8, y, d2, 11.6, k, 'bold')
        else:
            # Separate localized month labels and ASCII dates with a vector dash.
            m1 = c.month_label(sat_d.month, month_abbr[sat_d.month])
            m2 = c.month_label(sun_d.month, month_abbr[sun_d.month])
            d1 = str(sat_d.day)
            d2 = str(sun_d.day)
            sz = 9.8
            t1_w = _tw(c, m1, sz, 'bold')
            n1_w = c.width(d1, sz, 'bold')
            c.text(x + 18, y, m1, sz, k, 'bold', maxw=26)
            t1_w = min(t1_w, 26)
            cx = x + 18 + t1_w + 2.2
            c.text(cx, y, d1, sz, k, 'bold')
            cx += n1_w + 3.0
            c.line(cx, y - 3.4, cx + 5.2, y - 3.4, k, 0.95)
            cx += 8.2
            c.text(cx, y, m2, sz, k, 'bold', maxw=26)
            t2_w = min(_tw(c, m2, sz, 'bold'), 26)
            c.text(cx + t2_w + 2.2, y, d2, sz, k, 'bold')
        c.line(x + 120, y + 1.8, right, y + 1.8, hair, 0.56)


def _monthly(c, month):
    p, k, a, b, l = c.colors
    left, right, top, bottom = 66, c.w - 36, 211, c.h - 36
    width = (right - left) / 7
    weeks = c.weeks(month)
    pitch = (bottom - top) / len(weeks)
    days = monthrange(2027, month)[1]
    hair = c.mix(p, b, 0.58)
    rule_mid = c.mix(p, k, 0.72)

    # Top editorial masthead block (left).
    c.line(36, 36, 444, 36, k, 1.15)
    c.text(36, 56, '2027', 17.5, k, 'bold', tracking=-0.5)
    c.text(98, 55, f'{month:02} / 12', 11.0, a, 'mono', tracking=0.4)
    days_lbl = c.label('DAYS')
    dl_w = _tw(c, days_lbl, 9.4, 'mono', 0.35)
    c.text(444, 55, days_lbl, 9.4, c.mix(p, a, 0.76), 'mono', 'right', tracking=0.35)
    c.text(444 - dl_w - 5.0, 55, f'{days}', 9.4, c.mix(p, a, 0.76), 'mono', 'right')
    # Slightly raised baseline keeps descenders (January, February, May, July) clear of y=158.
    c.text(34, 134, c.month_label(month), 84, k, 'sans', maxw=408, tracking=-3.8)
    w_first = c.row_week(month, weeks[0])
    w_last = c.row_week(month, weeks[-1])
    c.line(36, 158, 444, 158, hair, 0.55)
    c.text(36, 170.5, f'W{w_first:02}-W{w_last:02}' if c.lang=='en' else f'{w_first:02}-{w_last:02}', 8.8, a, 'mono', tracking=0.35)
    d1_wd = date(2027, month, 1).weekday()
    dl_wd = date(2027, month, days).weekday()
    dl_txt = c.weekday_label(dl_wd, day_abbr[dl_wd].upper())
    d1_txt = c.weekday_label(d1_wd, day_abbr[d1_wd].upper())
    dl_tw = _tw(c, dl_txt, 8.8, 'mono')
    c.text(444, 170.5, dl_txt, 8.8, c.mix(p, a, 0.78), 'mono', 'right')
    _vector_arrow(c, 444 - dl_tw - 16.0, 167.8, 11.0, c.mix(p, a, 0.72), 0.58)
    c.text(444 - dl_tw - 21.0, 170.5, d1_txt, 8.8, c.mix(p, a, 0.78), 'mono', 'right')

    # Hairline editorial dividers between header bays.
    for vx in (466, 658, 954):
        c.line(vx, 36, vx, 172, hair, 0.52)

    # Center information graphic: flat radial date wheel.
    _radial_month_wheel(c, month, 562, 104, r_outer=67)

    # Adjacent reference bay: 12-month position bar + previous / next mini-calendars.
    _year_progress_bar(c, 678, 36, 256, month)
    py, pm = (2026, 12) if month == 1 else (2027, month - 1)
    ny, nm = (2028, 1) if month == 12 else (2027, month + 1)
    _mini_month_card(c, 678, 62, 118, py, pm)
    _mini_month_card(c, 816, 62, 118, ny, nm)

    # Right bay: weekend plan index.
    _weekend_list(c, month, 974, right)

    # Weekday column header strip (clean editorial rules, no CAD slash ticks).
    c.text(53, top - 7.8, 'W' if c.lang=='en' else '#', 8.8, a, 'mono', 'center')
    for j in range(7):
        x = left + j * width
        dow = c.weekday(j)
        is_wknd = dow >= 5
        if is_wknd:
            c.rect(x + 0.5, top - 24.5, width - 1, 23.5, c.mix(p, l, 0.44))
            _hatch(c, x + 0.5, top - 24.5, width - 1, 5.0, 4.8, c.mix(p, b, 0.68), 0.42)
        c.line(x, top - 25, x + width, top - 25, k if is_wknd else rule_mid, 1.35 if is_wknd else 0.78)
        name = c.weekday_label(dow, day_name[dow].upper(), True)
        c.text(x + width * 0.5, top - 7.8, name, 10.6, k if is_wknd else c.mix(p, k, 0.78),
               'bold' if is_wknd else 'mono', 'center', maxw=width - 14, tracking=1.0)
        if j > 0:
            c.line(x, top - 21, x, top - 3, hair, 0.45)

    # Calendar grid.
    for row, week in enumerate(weeks):
        y = top + row * pitch
        c.line(left, y, right, y, k if row == 0 else rule_mid, 1.15 if row == 0 else 0.85)
        c.line(58.5, y + 21, left, y + 21, hair, 0.48)
        c.text(54, y + 24.2, f'{c.row_week(month, week):02}', 10.5, c.mix(p, a, 0.82), 'mono', 'right')
        for j, n in enumerate(week):
            x = left + j * width
            if not n:
                if j == 0 or week[j - 1]:
                    # Compute span of consecutive empty cells for a calm Notes block.
                    span = 1
                    while j + span < 7 and not week[j + span]:
                        span += 1
                    bw = span * width
                    c.rect(x + 0.5, y + 0.5, bw - 1, pitch - 1, c.mix(p, l, 0.14))
                    c.line(x, y, x, y + pitch, hair, 0.55)
                    c.text(x + 11, y + 22, c.label('NOTES'), 9.5, a, 'mono', tracking=0.8)
                    for t in range(1, 1 + int((pitch - 35) // 24)):
                        v = y + 32 + 24 * t
                        c.line(x + 11, v, x + bw - 11, v, c.mix(p, l, 0.92), 0.5)
                continue

            d = date(2027, month, n)
            is_wknd = d.weekday() >= 5
            is_new = n == 1
            hdr_h = 31.5

            if is_wknd:
                _mark(c, x + 0.5, y + 0.5, width - 1, hdr_h - 0.5)
            c.line(x, y, x, y + pitch, k if is_new else hair, 2.2 if is_new else 0.58)
            if not is_new:
                c.line(x, y, x, y + 10, rule_mid, 1.05)

            # Date numeral + refined secondary metadata.
            c.text(x + 9.5, y + 25.5, n, 24.5, k, 'bold', tracking=-1.0)
            if is_new:
                c.text(x + 25, y + 22.0, c.month_label(month, month_abbr[month].upper()),
                       7.6, a, 'mono', maxw=56, tracking=0.4)
            doy = f'{d.timetuple().tm_yday:03}'
            if is_wknd:
                c.text(x + width - 31.5, y + 19.2, doy, 7.2, c.mix(p, a, 0.68), 'mono', 'right')
                c.circle(x + width - 16.5, y + 16.2, 6.7, p, k, 0.98)
            else:
                c.text(x + width - 9.5, y + 19.2, doy, 7.2, c.mix(p, a, 0.62), 'mono', 'right')

            # Faint header rule and airy marginal writing-line ticks.
            c.line(x + 0.5, y + hdr_h, x + width - 0.5, y + hdr_h, c.mix(p, l, 0.90), 0.45)
            for t in range(1, 1 + int((pitch - 35) // 24)):
                v = y + 32 + 24 * t
                c.line(x, v, x + 4.5, v, c.mix(p, b, 0.58), 0.55)
                c.line(x + width - 4.5, v, x + width, v, c.mix(p, b, 0.58), 0.55)

            c.day(d, x + width / 2, y + (pitch + 34) / 2)
            c.field(d, x + 6, y + 34, width - 12, pitch - 39)

    c.line(left, top, left, bottom, rule_mid, 0.92)
    c.line(right, top, right, bottom, rule_mid, 0.92)
    c.line(left, bottom, right, bottom, k, 1.15)


def draw(c, i, month):
    if i == 0:
        _annual(c)
    else:
        _monthly(c, month)
