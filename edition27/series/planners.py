"""Eight original year-at-a-glance 2027 calendar planners for Edition 27.

Each design explores a distinct practical structure (outside horizontal 21-day
wrap and vertical 14-day columns) with unmistakable month anchors, aligned
Monday-first weeks, and generous handwriting space.
"""

from datetime import date, timedelta
import calendar
import math

YEAR = 2027
JAN1 = date(YEAR, 1, 1)
DEC31 = date(YEAR, 12, 31)
WEEKDAYS_SHORT = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
WEEKDAYS_1 = ('M', 'T', 'W', 'T', 'F', 'S', 'S')
MONTHS_SHORT = tuple(calendar.month_abbr[m].upper() for m in range(1, 13))
MONTHS_FULL = tuple(calendar.month_name[m].upper() for m in range(1, 13))
MONTHS_TITLE = tuple(calendar.month_name[m] for m in range(1, 13))

DESIGNS = [
    (
        'swiss-matrix-37',
        'Swiss Weekday Matrix',
        'year',
        'L',
        ('f7f5ef', '111214', 'e02f1a', '274463', 'cfc5b2'),
        'Twelve month rows aligned to a 37-column weekday grid so every Monday-Sunday lines up vertically.',
    ),
    (
        'neon-ribbon-53',
        'Acid Week Ribbon',
        'year',
        'L',
        ('f4f5f1', '0e1015', 'a6f200', '00b8ec', 'ff2c82'),
        'Continuous 53-week Gantt ribbon across seven tall weekday rows with electric month-span bands.',
    ),
    (
        'noir-ledger-12',
        'Nocturne Pen Ledger',
        'year',
        'P',
        ('fbfaf6', '151513', 'c4281c', '5d5c56', 'c9c6bd'),
        'Refined black-pen architectural ledger of twelve vertical month columns with stepped Monday rules.',
    ),
    (
        'quarter-towers-4',
        'Quarterly Field Sheet',
        'year',
        'L',
        ('f2efe6', '181c22', '1e459c', 'd97814', '466b58'),
        'Four equal 14-week quarter towers side by side with vertical month spines and drafting-grade cells.',
    ),
    (
        'monolith-cascade-53',
        'Continuous Spine Almanac',
        'year',
        'P',
        ('ffffff', '101114', '5134d9', 'ef4a23', 'bec7d6'),
        'Uninterrupted 53-row vertical year flow with wide single-line writing strips and tectonic month contours.',
    ),
    (
        'atelier-blocks-4x3',
        'Bodoni Atelier Grid',
        'year',
        'L',
        ('f6f1e6', '1c1714', '1e513e', 'b65439', '9e8145'),
        'Warm museum 4x3 calendar in Bodoni serif with fixed six-row month pitch and ruled handwriting lines.',
    ),
    (
        'obsidian-punch-28',
        'Nightshift Four-Week Wrap',
        'year',
        'P',
        ('11141a', 'f4f3ee', 'c6ff00', '00d4ff', 'ff5538'),
        'Full-bleed obsidian frame with crisp writeable cells wrapped four weeks across and an index panel.',
    ),
    (
        'bauhaus-ledger-2x6',
        'Bauhaus Bimonthly Sheet',
        'year',
        'P',
        ('f7f5f0', '121212', 'd92b21', '1f54a3', 'e0a51b'),
        'Bold geometric 2x6 bimonthly wall poster with wide horizontal writing cells and primary month flags.',
    ),
]


# ---------------------------------------------------------------------------
# Shared calendar helpers (pure stdlib)
# ---------------------------------------------------------------------------

def _all_days():
    """Yield every real date of 2027 in order."""
    d = JAN1
    while d <= DEC31:
        yield d
        d += timedelta(days=1)


def _week_rows():
    """Return all Monday-Sunday weeks intersecting 2027 (53 rows)."""
    start = JAN1 - timedelta(days=JAN1.weekday())
    end = DEC31 + timedelta(days=6 - DEC31.weekday())
    rows = []
    cur = start
    while cur <= end:
        rows.append([cur + timedelta(days=k) for k in range(7)])
        cur += timedelta(days=7)
    return rows


def _week_label(mon_date):
    """ISO week number of the Monday representing a row (W53 for Dec 28 2026)."""
    return f'{mon_date.isocalendar()[1]:02d}'


def _month_dim(m):
    return calendar.monthrange(YEAR, m)[1]


def _base_y(cy, size, k=0.35):
    """Baseline y so uppercase glyphs of `size` center optically around `cy`."""
    return cy + size * k


def _hatch_rect(c, x, y, w, h, color, step=9, sw=0.55):
    """Clip-free 45-degree diagonal hatching inside a rectangle."""
    if w <= 0 or h <= 0:
        return
    d = step
    while d < w + h:
        x1 = x + max(0.0, d - h)
        y1 = y + min(h, d)
        x2 = x + min(w, d)
        y2 = y + max(0.0, d - w)
        c.line(x1, y1, x2, y2, color, sw)
        d += step


def _dotted_hline(c, x1, x2, y, color, dash=2.2, gap=3.0, sw=0.5):
    cur = x1
    while cur < x2:
        nxt = min(x2, cur + dash)
        c.line(cur, y, nxt, y, color, sw)
        cur += dash + gap


def _stepped_contour_from_segments(c, segments, color, sw=2.2):
    """Draw a set of horizontal/vertical boundary line segments."""
    for x1, y1, x2, y2 in segments:
        c.line(x1, y1, x2, y2, color, sw)


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def draw(c, i, month):
    del month  # all 8 designs are 'year'
    fn = (
        _draw_swiss_matrix_37,
        _draw_neon_ribbon_53,
        _draw_noir_ledger_12,
        _draw_quarter_towers_4,
        _draw_monolith_cascade_53,
        _draw_atelier_blocks_4x3,
        _draw_obsidian_punch_28,
        _draw_bauhaus_ledger_2x6,
    )[i]
    fn(c)


# ---------------------------------------------------------------------------
# 0. swiss-matrix-37 (Landscape)
#    12 horizontal month rows x 37 weekday-aligned columns
# ---------------------------------------------------------------------------

def _draw_swiss_matrix_37(c):
    W, H = c.w, c.h
    paper, ink, red, slate, sand = c.colors
    mix = c.mix

    ml, mr, mt, mb = 36, 36, 34, 30
    rail_w = 114
    header_h = 84
    col_hdr_h = 24
    col_ftr_h = 22
    footer_h = 20

    gx = ml + rail_w
    gw = W - ml - mr - rail_w
    gy = mt + header_h + col_hdr_h
    gh = H - mt - mb - header_h - col_hdr_h - col_ftr_h - footer_h
    cw = gw / 37.0
    rh = gh / 12.0

    # Palette derivations
    hair = mix(ink, paper, 0.84)
    grid_line = mix(ink, paper, 0.72)
    wknd_tint = mix(sand, paper, 0.62)
    wknd_head = mix(sand, paper, 0.36)
    row_alt = mix(slate, paper, 0.96)
    muted = mix(ink, paper, 0.45)
    soft_rule = mix(ink, paper, 0.88)
    empty_bg = mix(ink, paper, 0.965)

    # Masthead: strict Swiss asymmetric grid
    c.rect(ml, mt, 152, 6.0, red)
    c.text(ml, mt + 53, '2027', 50, ink, font='black', tracking=-1.5, maxw=152)
    tx_head = ml + 178
    c.text(tx_head, mt + 25, 'ANNUAL WEEKDAY MATRIX', 15.5, ink, font='narrow', tracking=1.6)
    c.text(
        tx_head,
        mt + 44,
        'Every vertical column shares the same weekday from January through December  /  Monday first  /  365 days',
        8.5,
        muted,
        font='sans',
        maxw=W - mr - tx_head - 220,
    )

    # Right quarter key bars aligned to visual poise
    qx = W - mr - 196
    c.rect(qx, mt + 14, 196, 2.0, ink)
    for qi, (ql, qc) in enumerate((('Q1', red), ('Q2', slate), ('Q3', red), ('Q4', slate))):
        bx = qx + qi * 50
        c.rect(bx, mt + 22, 12, 12, qc)
        c.text(bx + 17, mt + 31.5, ql, 9.5, ink, font='mono', maxw=28)
    c.text(qx, mt + 50, 'SAT / SUN SHADED', 7.5, muted, font='mono', tracking=0.5)
    c.rect(qx + 106, mt + 43, 18, 8.5, wknd_tint, stroke=grid_line, sw=0.5)

    # Column weekday header and footer strips
    c.rect(ml, gy - col_hdr_h, W - ml - mr, col_hdr_h, ink)
    c.text(ml + 10, _base_y(gy - col_hdr_h / 2, 8.5), 'MONTH', 8.5, paper, font='mono', tracking=1.2)
    c.text(ml + rail_w - 10, _base_y(gy - col_hdr_h / 2, 8.0), 'DAYS', 8.0, mix(paper, ink, 0.25), font='mono', align='right')

    for col in range(37):
        wd = col % 7
        cx = gx + col * cw
        is_wknd = wd >= 5
        if is_wknd:
            c.rect(cx, gy - col_hdr_h, cw, col_hdr_h, red if wd == 6 else slate)
        lbl = WEEKDAYS_SHORT[wd][:2]
        fg = paper if not is_wknd else paper
        c.text(cx + cw / 2, _base_y(gy - col_hdr_h / 2, 7.6), lbl, 7.6, fg, font='mono', align='center')

        # Bottom repeated weekday strip
        c.rect(cx, gy + gh, cw, col_ftr_h, wknd_head if is_wknd else mix(ink, paper, 0.93))
        c.text(
            cx + cw / 2,
            _base_y(gy + gh + col_ftr_h / 2, 7.2),
            lbl,
            7.2,
            red if wd == 6 else ink,
            font='mono',
            align='center',
        )

    # Month rows
    for m in range(1, 13):
        ry = gy + (m - 1) * rh
        first = date(YEAR, m, 1)
        offset = first.weekday()
        dim = _month_dim(m)
        q_idx = (m - 1) // 3
        m_accent = red if q_idx in (0, 2) else slate

        # Row background wash for alternating readability
        if m % 2 == 0:
            c.rect(ml, ry, W - ml - mr, rh, row_alt)

        # Left month rail block
        c.rect(ml, ry, 5.5, rh, m_accent)
        c.text(ml + 12, ry + 24, f'{m:02d}', 19, m_accent, font='mono')
        c.text(ml + 12, ry + 45, MONTHS_SHORT[m - 1], 21, ink, font='narrow', maxw=68)
        c.text(ml + 12, ry + 59, MONTHS_FULL[m - 1], 6.4, muted, font='sans', tracking=0.45, maxw=94)
        c.text(ml + rail_w - 8, ry + 16, f'{dim}D', 7.2, muted, font='mono', align='right')

        # Small month-start weekday marker
        c.text(
            ml + rail_w - 8,
            ry + 59,
            f'W{first.isocalendar()[1]:02d}',
            6.8,
            m_accent,
            font='mono',
            align='right',
        )

        # Subtle empty leading/trailing zones so real month spans snap clearly
        for col in range(37):
            cx = gx + col * cw
            is_wknd = (col % 7) >= 5
            day_num = col - offset + 1
            if 1 <= day_num <= dim:
                d_obj = date(YEAR, m, day_num)
                if is_wknd:
                    c.rect(cx, ry, cw, rh, wknd_tint)
                # Subtle mid-cell dashed writing guide
                _dotted_hline(c, cx + 3.2, cx + cw - 3.2, ry + rh * 0.62, soft_rule, dash=1.6, gap=2.4, sw=0.45)
                # Stronger highlight on 1st of month
                if day_num == 1:
                    c.rect(cx, ry, cw, 14.5, m_accent)
                    c.text(cx + cw / 2, _base_y(ry + 7.4, 8.6), '1', 8.6, paper, font='bold', align='center')
                    c.rect(cx, ry, 2.2, rh, m_accent)
                else:
                    num_col = red if (col % 7) == 6 else (slate if (col % 7) == 5 else ink)
                    c.text(cx + 3.6, ry + 11.8, str(day_num), 8.8, num_col, font='bold')
                    # Tiny ISO week tag on every Monday
                    if (col % 7) == 0:
                        c.text(cx + cw - 3.0, ry + 10.6, f'W{d_obj.isocalendar()[1]:02d}', 5.3, muted, font='mono', align='right')
                # Register date at cell center
                c.day(d_obj, cx + cw / 2, ry + rh / 2)
            else:
                c.rect(cx, ry, cw, rh, empty_bg)
                # Sparse corner hatch marker to keep open memo zone subtle
                if is_wknd:
                    c.line(cx + 3, ry + rh - 3, cx + cw - 3, ry + 3, mix(sand, paper, 0.72), 0.35)

        # Clean open memo rule inside trailing slots when >= 4 empty slots exist
        trail_start = offset + dim
        if 37 - trail_start >= 4:
            tx = gx + trail_start * cw + 6
            tw = (37 - trail_start) * cw - 12
            c.text(tx, ry + 11.5, f'{MONTHS_SHORT[m - 1]} NOTES', 5.8, muted, font='mono', tracking=0.5, maxw=tw)
            c.line(tx, ry + rh * 0.42, tx + tw, ry + rh * 0.42, hair, 0.45)
            c.line(tx, ry + rh * 0.68, tx + tw, ry + rh * 0.68, hair, 0.45)

        # Vertical grid lines inside row
        for col in range(38):
            lx = gx + col * cw
            is_week_div = (col % 7 == 0)
            c.line(lx, ry, lx, ry + rh, mix(ink, paper, 0.48) if is_week_div else hair, 0.9 if is_week_div else 0.45)

        # Strong quarter divider between Mar/Apr, Jun/Jul, Sep/Oct
        is_q_top = m in (4, 7, 10)
        c.line(ml, ry, W - mr, ry, ink if is_q_top else grid_line, 2.0 if is_q_top else 0.75)

    # Outer crisp framing rules
    c.rect(ml, gy, W - ml - mr, gh, None, stroke=ink, sw=1.4)
    c.line(gx, gy - col_hdr_h, gx, gy + gh + col_ftr_h, ink, 1.4)

    # Footer
    fy = H - mb - 4
    c.text(ml, fy, '2027  /  MON-SUN ALIGNED  /  ISO 8601 WEEKS', 7.2, muted, font='mono', tracking=0.6)
    c.text(W - mr, fy, 'JAN 1 FRI  --  DEC 31 FRI  --  365 DAYS', 7.2, muted, font='mono', align='right', tracking=0.5)


# ---------------------------------------------------------------------------
# 1. neon-ribbon-53 (Landscape)
#    7 weekday rows x 53 ISO-week columns — continuous electric Gantt ribbon
# ---------------------------------------------------------------------------

def _draw_neon_ribbon_53(c):
    W, H = c.w, c.h
    paper, ink, lime, cyan, magenta = c.colors
    mix = c.mix

    ml, mr, mt, mb = 32, 32, 30, 30
    rail_w = 56
    header_h = 84
    month_bar_h = 30
    wk_hdr_h = 18
    wk_ftr_h = 18
    note_strip_h = 56

    weeks = _week_rows()
    ncols = len(weeks)  # 53

    gx = ml + rail_w
    gw = W - ml - mr - rail_w
    gy = mt + header_h + month_bar_h + wk_hdr_h
    gh = H - mt - mb - header_h - month_bar_h - wk_hdr_h - wk_ftr_h - note_strip_h
    cw = gw / ncols
    rh = gh / 7.0

    # Derive crisp high-contrast neon tints on light writeable paper
    m_colors = [lime, cyan, magenta]
    m_tints = [mix(col, paper, 0.87) for col in m_colors]
    m_wknd_tints = [mix(col, paper, 0.72) for col in m_colors]
    hair = mix(ink, paper, 0.82)
    muted = mix(ink, paper, 0.44)
    out_year = mix(ink, paper, 0.94)

    # Masthead: sharp electric modernist header
    c.rect(ml, mt, W - ml - mr, 58, ink)
    c.rect(ml, mt + 58, W - ml - mr, 4, lime)
    c.text(ml + 18, mt + 44, '2027', 46, lime, font='black', tracking=-1.4)
    c.text(ml + 178, mt + 28, 'CONTINUOUS WEEK RIBBON', 17, paper, font='narrow', tracking=1.8)
    c.text(
        ml + 178,
        mt + 44,
        '53 ISO weeks left to right  /  7 weekday lanes  /  Zigzag month contours mark exact day boundaries',
        8.2,
        mix(paper, ink, 0.30),
        font='mono',
    )

    # Right neon swatch legend
    lx_base = W - mr - 230
    c.rect(lx_base, mt + 10, 16, 10, lime)
    c.text(lx_base + 22, mt + 18.5, 'JAN · APR · JUL · OCT', 6.8, paper, font='mono', maxw=190)
    c.rect(lx_base, mt + 24, 16, 10, cyan)
    c.text(lx_base + 22, mt + 32.5, 'FEB · MAY · AUG · NOV', 6.8, paper, font='mono', maxw=190)
    c.rect(lx_base, mt + 38, 16, 10, magenta)
    c.text(lx_base + 22, mt + 46.5, 'MAR · JUN · SEP · DEC', 6.8, paper, font='mono', maxw=190)

    # Month span bar above weeks: anchored to the column containing each month's 1st day
    mb_y = mt + header_h
    c.rect(ml, mb_y, rail_w, month_bar_h + wk_hdr_h, mix(ink, paper, 0.90))
    c.text(ml + rail_w / 2, _base_y(mb_y + month_bar_h / 2, 7.6), 'MONTH', 7.6, ink, font='mono', align='center')
    c.text(ml + rail_w / 2, _base_y(mb_y + month_bar_h + wk_hdr_h / 2, 7.0), 'WK', 7.0, muted, font='mono', align='center')

    month_first_col = {}
    for col_idx, wk in enumerate(weeks):
        for row_idx, d_obj in enumerate(wk):
            if d_obj.year == YEAR and d_obj.day == 1:
                month_first_col[d_obj.month] = col_idx

    for m in range(1, 13):
        sc = month_first_col[m]
        ec = month_first_col[m + 1] if m < 12 else ncols
        mx = gx + sc * cw
        mw = (ec - sc) * cw
        mc = m_colors[(m - 1) % 3]
        txt_col = ink
        c.rect(mx + 1, mb_y, max(1.0, mw - 2), month_bar_h - 3, mc)
        c.text(mx + 5.5, _base_y(mb_y + (month_bar_h - 3) / 2, 13.5), f'{m:02d} {MONTHS_SHORT[m - 1]}', 13.5, txt_col, font='narrow', maxw=mw - 9)
        # Quarter corner micro-tick
        if m in (1, 4, 7, 10):
            c.rect(mx + 1, mb_y - 9, 24, 9, ink)
            c.text(mx + 13, _base_y(mb_y - 4.5, 6.2), f'Q{(m - 1)//3 + 1}', 6.2, paper, font='mono', align='center')

    # ISO week header and footer bands
    for col_idx, wk in enumerate(weeks):
        wx = gx + col_idx * cw
        wlbl = _week_label(wk[0])
        is_even = col_idx % 2 == 0
        c.rect(wx, gy - wk_hdr_h, cw, wk_hdr_h, mix(ink, paper, 0.93) if is_even else paper)
        c.text(wx + cw / 2, _base_y(gy - wk_hdr_h / 2, 6.6), wlbl, 6.6, ink, font='mono', align='center')

        c.rect(wx, gy + gh, cw, wk_ftr_h, ink if (col_idx % 4 == 0) else mix(ink, paper, 0.92))
        c.text(
            wx + cw / 2,
            _base_y(gy + gh + wk_ftr_h / 2, 6.4),
            wlbl,
            6.4,
            paper if (col_idx % 4 == 0) else muted,
            font='mono',
            align='center',
        )

    # Left weekday rail
    for r in range(7):
        ry = gy + r * rh
        is_wknd = r >= 5
        c.rect(ml, ry, rail_w, rh, ink if is_wknd else mix(ink, paper, 0.94))
        c.text(
            ml + rail_w / 2,
            _base_y(ry + rh / 2, 13.0),
            WEEKDAYS_SHORT[r],
            13.0,
            lime if r == 5 else (magenta if r == 6 else ink),
            font='narrow',
            align='center',
        )

    # Draw 365 day cells (tall vertical tickets: ~24 x 104u)
    contour_segs = []
    for col_idx, wk in enumerate(weeks):
        wx = gx + col_idx * cw
        for r, d_obj in enumerate(wk):
            ry = gy + r * rh
            if d_obj.year != YEAR:
                c.rect(wx, ry, cw, rh, out_year)
                _hatch_rect(c, wx + 2, ry + 2, cw - 4, rh - 4, mix(ink, paper, 0.87), step=10, sw=0.45)
                continue

            m = d_obj.month
            is_wknd = r >= 5
            mc = m_colors[(m - 1) % 3]
            bg = m_wknd_tints[(m - 1) % 3] if is_wknd else m_tints[(m - 1) % 3]
            c.rect(wx, ry, cw, rh, bg)

            # Subtle ruled writing lines inside each tall ticket
            for frac in (0.34, 0.56, 0.78):
                _dotted_hline(c, wx + 2.5, wx + cw - 2.5, ry + rh * frac, mix(ink, paper, 0.85), dash=1.4, gap=2.1, sw=0.4)

            if d_obj.day == 1:
                # Unmistakable solid neon anchor cap on 1st of month
                c.rect(wx, ry, cw, 22, ink)
                c.text(wx + cw / 2, _base_y(ry + 7.5, 6.2), MONTHS_SHORT[m - 1], 6.2, mc, font='mono', align='center', maxw=cw - 2)
                c.text(wx + cw / 2, _base_y(ry + 16.5, 9.0), '1', 9.0, paper, font='black', align='center')
            else:
                c.text(
                    wx + cw / 2,
                    ry + 12.2,
                    str(d_obj.day),
                    8.5,
                    ink,
                    font='bold' if is_wknd else 'sans',
                    align='center',
                )
                # Micro month dot strip at bottom corner on Mondays for effortless orientation
                if r == 0:
                    c.rect(wx + 2.5, ry + rh - 4.0, cw - 5.0, 2.4, mc)

            # Collect month-boundary contour edges (right & bottom neighbors in different month)
            prev_day = d_obj - timedelta(days=1)
            if prev_day.year == YEAR and prev_day.month != m:
                if r > 0:
                    contour_segs.append((wx, ry, wx + cw, ry))
                else:
                    contour_segs.append((wx, ry, wx, ry + rh))
            # Check vertical neighbor to the left
            if col_idx > 0:
                left_d = weeks[col_idx - 1][r]
                if left_d.year == YEAR and left_d.month != m:
                    contour_segs.append((wx, ry, wx, ry + rh))

            c.day(d_obj, wx + cw / 2, ry + rh / 2)

    # Crisp base grid
    for col_idx in range(ncols + 1):
        lx = gx + col_idx * cw
        c.line(lx, gy, lx, gy + gh, hair, 0.45)
    for r in range(8):
        ly = gy + r * rh
        c.line(ml, ly, W - mr, ly, ink if r == 5 else hair, 1.3 if r == 5 else 0.5)

    # Step contour overlay marking exact month boundaries
    _stepped_contour_from_segments(c, contour_segs, ink, sw=2.3)

    # Outer border
    c.rect(ml, gy, W - ml - mr, gh, None, stroke=ink, sw=1.4)

    # Bottom 12-column month index / key dates writing strip
    ny = gy + gh + wk_ftr_h + 10
    nh = note_strip_h - 14
    col_nw = (W - ml - mr) / 12.0
    for m in range(1, 13):
        nx = ml + (m - 1) * col_nw
        mc = m_colors[(m - 1) % 3]
        c.rect(nx + 1.5, ny, col_nw - 3.0, nh, paper, stroke=hair, sw=0.55)
        c.rect(nx + 1.5, ny, col_nw - 3.0, 4.0, mc)
        c.text(nx + 6, ny + 14.5, f'{m:02d} {MONTHS_SHORT[m - 1]}', 7.2, ink, font='mono', maxw=col_nw - 12)
        c.line(nx + 6, ny + 26, nx + col_nw - 6, ny + 26, mix(ink, paper, 0.80), 0.45)
        c.line(nx + 6, ny + 35, nx + col_nw - 6, ny + 35, mix(ink, paper, 0.80), 0.45)


# ---------------------------------------------------------------------------
# 2. noir-ledger-12 (Portrait)
#    12 vertical month columns x 31 day rows — refined black-pen stationery
# ---------------------------------------------------------------------------

def _draw_noir_ledger_12(c):
    W, H = c.w, c.h
    paper, ink, crimson, graphite, ash = c.colors
    mix = c.mix

    ml, mr, mt, mb = 32, 32, 36, 30
    idx_w = 24
    header_h = 104
    col_hdr_h = 44
    footer_h = 26

    gx = ml + idx_w
    gw = W - ml - mr - idx_w
    gy = mt + header_h + col_hdr_h
    gh = H - mt - mb - header_h - col_hdr_h - footer_h
    cw = gw / 12.0
    rh = gh / 31.0

    hair = mix(ink, paper, 0.85)
    soft = mix(ink, paper, 0.92)
    wknd_bg = mix(ash, paper, 0.62)
    sun_bg = mix(ash, paper, 0.48)
    muted = mix(graphite, paper, 0.15)
    note_bg = mix(ash, paper, 0.84)

    # Refined editorial masthead
    c.text(ml, mt + 58, '2027', 68, ink, font='serif', tracking=-1.0)
    c.text(ml + 178, mt + 31, 'VERTICAL YEAR LEDGER', 12.5, ink, font='bold', tracking=2.4)
    c.line(ml + 178, mt + 39, W - mr, mt + 39, ink, 0.85)
    c.text(
        ml + 178,
        mt + 55,
        'Twelve months side by side  ·  Rows 01–31  ·  Bold top rules mark every Monday',
        8.6,
        muted,
        font='italic',
    )
    # Right subtle metadata block
    c.text(W - mr, mt + 29, '365 DAYS  /  ISO 53 WEEKS', 7.4, muted, font='mono', align='right', tracking=0.8)
    # Mini legend: weekend & Monday line
    leg_x = W - mr - 178
    c.rect(leg_x, mt + 68, 12, 9, sun_bg, stroke=hair, sw=0.5)
    c.text(leg_x + 17, mt + 75.5, 'SAT / SUN', 6.8, muted, font='mono')
    c.line(leg_x + 74, mt + 72.5, leg_x + 92, mt + 72.5, ink, 1.8)
    c.text(leg_x + 97, mt + 75.5, 'MON START', 6.8, muted, font='mono')
    c.circle(leg_x + 152, mt + 72.5, 2.3, crimson)
    c.text(leg_x + 159, mt + 75.5, 'SUN', 6.8, crimson, font='mono')

    # Thin double rule above column headers
    c.line(ml, mt + header_h - 8, W - mr, mt + header_h - 8, ink, 1.3)
    c.line(ml, mt + header_h - 5, W - mr, mt + header_h - 5, ink, 0.45)

    # Top-left row index corner
    c.rect(ml, gy - col_hdr_h, idx_w, col_hdr_h, mix(ink, paper, 0.94))
    c.text(ml + idx_w / 2, _base_y(gy - col_hdr_h / 2, 7.0), 'NO', 7.0, muted, font='mono', align='center')

    # Left day-number index rail (1..31)
    for row in range(31):
        ry = gy + row * rh
        if row % 2 == 1:
            c.rect(ml, ry, idx_w, rh, mix(ink, paper, 0.96))
        c.text(ml + idx_w / 2, _base_y(ry + rh / 2, 7.4), f'{row + 1:02d}', 7.4, muted, font='mono', align='center')
        c.line(ml, ry, ml + idx_w, ry, hair, 0.45)

    # 12 month columns
    for m in range(1, 13):
        mx = gx + (m - 1) * cw
        dim = _month_dim(m)
        is_q_start = m in (1, 4, 7, 10)

        # Month header block
        if is_q_start:
            c.rect(mx, gy - col_hdr_h, cw, 3.2, crimson)
        c.text(mx + 6, gy - 20, f'{m:02d}', 18, crimson if is_q_start else ink, font='serif')
        c.text(mx + cw - 5, gy - 23, f'Q{(m - 1)//3 + 1}', 6.6, muted, font='mono', align='right')
        c.text(mx + 6, gy - 7.5, MONTHS_SHORT[m - 1], 11.5, ink, font='narrow', tracking=0.9)
        c.text(mx + cw - 5, gy - 7.5, f'{dim}', 6.8, muted, font='mono', align='right')

        # Day rows 1..31
        for day_num in range(1, 32):
            ry = gy + (day_num - 1) * rh
            if day_num <= dim:
                d_obj = date(YEAR, m, day_num)
                wd = d_obj.weekday()
                is_sat = wd == 5
                is_sun = wd == 6
                is_mon = wd == 0

                if is_sun:
                    c.rect(mx, ry, cw, rh, sun_bg)
                elif is_sat:
                    c.rect(mx, ry, cw, rh, wknd_bg)

                # Subtle fine writing rule inside every day row (for straight pen lines)
                _dotted_hline(c, mx + 24, mx + cw - 4.5, ry + rh * 0.72, soft, dash=1.2, gap=2.2, sw=0.4)

                # Day number + weekday initial
                num_color = crimson if is_sun else ink
                c.text(mx + 5, ry + 11.8, str(day_num), 8.2, num_color, font='bold' if (is_mon or is_sun) else 'sans')
                c.text(
                    mx + 18.5,
                    ry + 11.4,
                    WEEKDAYS_1[wd],
                    6.6,
                    crimson if is_sun else muted,
                    font='mono',
                )
                # ISO week micro-badge stamped cleanly on every Monday right edge
                if is_mon:
                    c.text(mx + cw - 4.2, ry + 10.6, f'W{d_obj.isocalendar()[1]:02d}', 5.7, graphite, font='mono', align='right')
                # Thin crimson pin dot on Sundays
                if is_sun:
                    c.circle(mx + cw - 6.5, ry + 8.0, 1.5, crimson)

                # Horizontal cell divider — bold ink rule on every Monday creates unmistakable stepped wave
                c.line(mx, ry, mx + cw, ry, ink if is_mon else hair, 1.55 if is_mon else 0.45)

                c.day(d_obj, mx + cw / 2, ry + rh / 2)
            else:
                # Repurpose unused tail days into a crisp ruled month-summary box
                c.rect(mx, ry, cw, rh, note_bg)
                c.line(mx, ry, mx + cw, ry, hair, 0.4)

        if dim < 31:
            ny = gy + dim * rh
            nh = (31 - dim) * rh
            c.line(mx, ny, mx + cw, ny, ink, 0.9)
            _hatch_rect(c, mx + 1, ny + 1, cw - 2, min(nh - 2, 10), mix(ash, paper, 0.52), step=6, sw=0.4)
            if 31 - dim >= 2:
                c.text(mx + 5.5, ny + 21, 'NOTES', 5.8, muted, font='mono', tracking=0.7)
            for k in range(1, 31 - dim):
                c.line(mx + 5, ny + k * rh + rh * 0.55, mx + cw - 5, ny + k * rh + rh * 0.55, mix(ink, paper, 0.80), 0.45)

        # Vertical column divider (heavier on quarter breaks)
        is_q_div = m in (4, 7, 10)
        c.line(mx, gy - col_hdr_h, mx, gy + gh, ink if is_q_div else mix(ink, paper, 0.55), 1.5 if is_q_div else 0.7)

    # Outer frame & final closing lines
    c.rect(ml, gy, W - ml - mr, gh, None, stroke=ink, sw=1.15)
    c.line(ml, gy - col_hdr_h, W - mr, gy - col_hdr_h, ink, 0.9)
    c.line(ml, gy, W - mr, gy, ink, 1.15)

    # Footer
    fy = H - mb - 4
    c.text(ml, fy, '2027  ·  NOCTURNE VERTICAL LEDGER  ·  FINE PEN EDITION', 6.8, muted, font='mono', tracking=0.7)
    c.text(W - mr, fy, 'MONDAY FIRST  ·  ISO 8601', 6.8, muted, font='mono', align='right', tracking=0.6)


# ---------------------------------------------------------------------------
# 3. quarter-towers-4 (Landscape)
#    4 equal vertical Quarter Towers x 14 aligned Mon-Sun rows
# ---------------------------------------------------------------------------

def _draw_quarter_towers_4(c):
    W, H = c.w, c.h
    paper, ink, cobalt, amber, sage = c.colors
    mix = c.mix

    ml, mr, mt, mb = 32, 32, 30, 28
    header_h = 74
    footer_h = 22
    tower_gap = 20
    spine_w = 24
    wk_w = 20
    tower_hdr_h = 30
    dow_h = 18

    total_w = W - ml - mr
    tower_w = (total_w - 3 * tower_gap) / 4.0
    grid_y = mt + header_h + tower_hdr_h + dow_h
    grid_h = H - mt - mb - header_h - tower_hdr_h - dow_h - footer_h
    nrows = 14  # All four quarters of 2027 span exactly 14 Mon-Sun rows!
    rh = grid_h / nrows
    inner_grid_w = tower_w - spine_w - wk_w
    cw = inner_grid_w / 7.0

    # Month colors inside each quarter: crisp 3-tone rhythm
    m_accents = (cobalt, amber, sage)
    m_tints = tuple(mix(col, paper, 0.91) for col in m_accents)
    wknd_overlay = mix(ink, paper, 0.925)
    hair = mix(ink, paper, 0.80)
    muted = mix(ink, paper, 0.44)
    empty_bg = mix(ink, paper, 0.965)

    # Masthead: technical drafting header
    c.text(ml, mt + 48, '2027', 52, ink, font='narrow', tracking=0.6)
    c.line(ml + 128, mt + 10, ml + 128, mt + 52, ink, 1.3)
    c.text(ml + 144, mt + 27, 'QUARTERLY FIELD SHEET', 17, ink, font='narrow', tracking=1.6)
    c.text(
        ml + 144,
        mt + 44,
        'Four aligned 14-week towers  /  Every quarter starts clean, every week runs Mon–Sun',
        8.8,
        muted,
        font='sans',
    )

    # Right color key for the 3 months of each quarter
    kx = W - mr - 270
    c.line(kx, mt + 15, W - mr, mt + 15, ink, 1.0)
    for idx, (label, col) in enumerate((('MONTH 1 (JAN/APR/JUL/OCT)', cobalt), ('MONTH 2 (FEB/MAY/AUG/NOV)', amber), ('MONTH 3 (MAR/JUN/SEP/DEC)', sage))):
        row_y = mt + 26 + idx * 12.5
        c.rect(kx, row_y - 6.8, 11, 7.8, col)
        c.text(kx + 16, row_y, label, 6.8, ink, font='mono', maxw=250)

    # Subtle full-width rule below masthead
    c.line(ml, mt + header_h - 10, W - mr, mt + header_h - 10, ink, 1.2)

    for q in range(4):
        tx = ml + q * (tower_w + tower_gap)
        gx = tx + spine_w + wk_w
        m_start = q * 3 + 1
        m_end = m_start + 2
        q_months = (m_start, m_start + 1, m_end)

        q_first = date(YEAR, m_start, 1)
        q_last = date(YEAR, m_end, _month_dim(m_end))
        start_mon = q_first - timedelta(days=q_first.weekday())
        end_sun = q_last + timedelta(days=6 - q_last.weekday())

        q_weeks = []
        cur = start_mon
        while cur <= end_sun:
            q_weeks.append([cur + timedelta(days=k) for k in range(7)])
            cur += timedelta(days=7)

        # Tower header bar
        c.rect(tx, mt + header_h, tower_w, tower_hdr_h, ink)
        c.text(tx + 9, _base_y(mt + header_h + tower_hdr_h / 2, 16), f'Q{q + 1}', 16, paper, font='black')
        c.text(
            tx + tower_w - 9,
            _base_y(mt + header_h + tower_hdr_h / 2, 8.5),
            f'{MONTHS_SHORT[m_start - 1]} – {MONTHS_SHORT[m_end - 1]}',
            8.5,
            mix(paper, ink, 0.12),
            font='mono',
            align='right',
        )

        # Column headers strip (spine corner + WK + Mon..Sun)
        c.rect(tx, grid_y - dow_h, spine_w + wk_w, dow_h, mix(ink, paper, 0.89))
        c.text(tx + spine_w + wk_w / 2, _base_y(grid_y - dow_h / 2, 6.2), 'WK', 6.2, muted, font='mono', align='center')
        for wd in range(7):
            cx = gx + wd * cw
            is_wknd = wd >= 5
            c.rect(cx, grid_y - dow_h, cw, dow_h, mix(amber, paper, 0.82) if is_wknd else mix(ink, paper, 0.94))
            c.text(cx + cw / 2, _base_y(grid_y - dow_h / 2, 6.8), WEEKDAYS_SHORT[wd][:2], 6.8, ink, font='mono', align='center')

        # Left vertical month spine blocks (compute row bounds for each month inside tower)
        for local_i, m in enumerate(q_months):
            rows_with_m = [r for r, wk in enumerate(q_weeks) if any(d.year == YEAR and d.month == m for d in wk)]
            # Anchor spine cleanly without overlapping: start at first row where >=4 days or first row not claimed
            r_top = rows_with_m[0]
            r_bot = rows_with_m[-1]
            # Exact visual span proportional to center of month rows
            sy1 = grid_y + r_top * rh
            sy2 = grid_y + (r_bot + 1) * rh
            if local_i == 1:
                # Start strictly after month 0's mid row if shared
                sy1 += rh * 0.5
            if local_i == 2:
                sy1 += rh * 0.5
            if local_i == 0 and any(d.year == YEAR and d.month == q_months[1] for d in q_weeks[r_bot]):
                sy2 -= rh * 0.5
            if local_i == 1 and any(d.year == YEAR and d.month == q_months[2] for d in q_weeks[r_bot]):
                sy2 -= rh * 0.5
            mc = m_accents[local_i]
            sh = max(4.0, sy2 - sy1)
            c.rect(tx, sy1 + 0.5, spine_w, max(2.0, sh - 1.0), mc)
            # Rotated month label on spine
            c.text(
                tx + spine_w / 2 + 3.6,
                sy1 + sh / 2,
                MONTHS_FULL[m - 1],
                9.5,
                paper,
                font='narrow',
                align='center',
                tracking=1.1,
                rotate=-90,
                maxw=sh - 12,
            )

        # Draw rows and cells + collect thick month-boundary contours
        contour_segs = []
        for r, wk in enumerate(q_weeks):
            ry = grid_y + r * rh
            # ISO week gutter
            c.rect(tx + spine_w, ry, wk_w, rh, mix(ink, paper, 0.96) if r % 2 == 0 else paper)
            c.text(tx + spine_w + wk_w / 2, _base_y(ry + rh / 2, 6.4), _week_label(wk[0]), 6.4, muted, font='mono', align='center')

            for wd, d_obj in enumerate(wk):
                cx = gx + wd * cw
                in_q = (d_obj.year == YEAR) and (m_start <= d_obj.month <= m_end)
                if not in_q:
                    c.rect(cx, ry, cw, rh, empty_bg)
                    # Quiet dashed inner cross to signify carryover slot owned by neighbor quarter
                    c.line(cx + 5, ry + rh - 5, cx + cw - 5, ry + 5, mix(ink, paper, 0.89), 0.45)
                    c.text(cx + cw / 2, _base_y(ry + rh / 2, 6.2), f'{d_obj.day}', 6.2, mix(ink, paper, 0.72), font='mono', align='center')
                    continue

                local_m = d_obj.month - m_start
                mc = m_accents[local_m]
                bg = m_tints[local_m]
                c.rect(cx, ry, cw, rh, bg)
                if wd >= 5:
                    # Subtle diagonal stripe differentiates weekends inside tinted month
                    _hatch_rect(c, cx + 1, ry + 1, cw - 2, rh - 2, mix(mc, paper, 0.84), step=9, sw=0.45)

                # Thin ruled handwriting baseline near lower third
                c.line(cx + 4, ry + rh * 0.65, cx + cw - 4, ry + rh * 0.65, mix(ink, paper, 0.87), 0.4)

                if d_obj.day == 1:
                    # Prominent month-start flag inside cell
                    c.rect(cx, ry, cw, 13.5, mc)
                    c.text(cx + 3.5, _base_y(ry + 6.8, 7.3), f'1 {MONTHS_SHORT[d_obj.month - 1]}', 7.3, paper, font='bold', maxw=cw - 5)
                else:
                    c.text(cx + 3.8, ry + 11.4, str(d_obj.day), 8.6, ink if wd < 5 else mc, font='bold')

                # Contour detection against left/top neighbors inside same quarter
                if wd > 0:
                    left_d = wk[wd - 1]
                    if left_d.year == YEAR and m_start <= left_d.month <= m_end and left_d.month != d_obj.month:
                        contour_segs.append((cx, ry, cx, ry + rh))
                if r > 0:
                    top_d = q_weeks[r - 1][wd]
                    if top_d.year == YEAR and m_start <= top_d.month <= m_end and top_d.month != d_obj.month:
                        contour_segs.append((cx, ry, cx + cw, ry))

                c.day(d_obj, cx + cw / 2, ry + rh / 2)

        # Base grid lines
        for wd in range(8):
            lx = gx + wd * cw
            c.line(lx, grid_y, lx, grid_y + grid_h, hair, 0.45)
        for r in range(nrows + 1):
            ly = grid_y + r * rh
            c.line(tx + spine_w, ly, tx + tower_w, ly, hair, 0.5)

        # Month-boundary contour overlay
        _stepped_contour_from_segments(c, contour_segs, ink, sw=2.1)

        # Strong tower outer border
        c.rect(tx, mt + header_h, tower_w, tower_hdr_h + dow_h + grid_h, None, stroke=ink, sw=1.2)
        c.line(gx, grid_y - dow_h, gx, grid_y + grid_h, ink, 0.85)
        c.line(tx, grid_y, tx + tower_w, grid_y, ink, 0.9)

    # Footer
    fy = H - mb - 3
    c.text(ml, fy, '2027  ·  FOUR-TOWER QUARTERLY SHEET  ·  14 ALIGNED WEEKS PER QUARTER', 7.0, muted, font='mono', tracking=0.5)
    c.text(W - mr, fy, 'ISO 8601  ·  MONDAY FIRST  ·  365 UNIQUE DAYS', 7.0, muted, font='mono', align='right', tracking=0.5)


# ---------------------------------------------------------------------------
# 4. monolith-cascade-53 (Portrait)
#    Single uninterrupted 53-row vertical column — ultra-wide daily strips
# ---------------------------------------------------------------------------

def _draw_monolith_cascade_53(c):
    W, H = c.w, c.h
    paper, ink, violet, coral, mist = c.colors
    mix = c.mix

    ml, mr, mt, mb = 30, 30, 30, 28
    rail_w = 68
    wk_w = 28
    header_h = 74
    dow_h = 20
    footer_h = 18

    weeks = _week_rows()
    nrows = len(weeks)  # 53

    gx = ml + rail_w + wk_w
    gw = W - ml - mr - rail_w - wk_w
    gy = mt + header_h + dow_h
    gh = H - mt - mb - header_h - dow_h - footer_h
    cw = gw / 7.0
    rh = gh / nrows  # ~23.5u tall x 120.5u wide — wide sentence-length daily lines!

    even_bg = paper
    odd_bg = mix(mist, paper, 0.68)
    wknd_even = mix(violet, paper, 0.94)
    wknd_odd = mix(coral, paper, 0.93)
    hair = mix(ink, paper, 0.80)
    muted = mix(ink, paper, 0.44)
    out_bg = mix(ink, paper, 0.955)

    # Masthead: high-impact Swiss monolith
    c.rect(ml, mt, rail_w + wk_w, 58, violet)
    c.text(ml + (rail_w + wk_w) / 2, mt + 36, '2027', 27, paper, font='black', align='center', tracking=-0.5)
    c.text(ml + (rail_w + wk_w) / 2, mt + 50, '53 WEEKS', 6.8, mix(paper, violet, 0.25), font='mono', align='center', tracking=0.7)

    c.text(gx + 6, mt + 25, 'CONTINUOUS SPINE ALMANAC', 22, ink, font='narrow', tracking=1.3)
    c.text(
        gx + 6,
        mt + 44,
        'Uninterrupted Monday-to-Sunday stream  /  Wide single-line writing strips  /  Tectonic month borders',
        8.6,
        muted,
        font='sans',
        maxw=gw - 190,
    )
    # Compact alternating month key
    c.rect(W - mr - 160, mt + 14, 14, 14, violet)
    c.text(W - mr - 140, mt + 24, 'ODD MONTHS (JAN, MAR...)', 6.5, ink, font='mono', maxw=140)
    c.rect(W - mr - 160, mt + 33, 14, 14, coral)
    c.text(W - mr - 140, mt + 43, 'EVEN MONTHS (FEB, APR...)', 6.5, ink, font='mono', maxw=140)

    # Weekday header bar
    c.rect(ml, gy - dow_h, rail_w, dow_h, ink)
    c.text(ml + rail_w / 2, _base_y(gy - dow_h / 2, 7.2), 'MONTH', 7.2, paper, font='mono', align='center', tracking=0.8)
    c.rect(ml + rail_w, gy - dow_h, wk_w, dow_h, mix(ink, paper, 0.85))
    c.text(ml + rail_w + wk_w / 2, _base_y(gy - dow_h / 2, 6.8), 'WK', 6.8, ink, font='mono', align='center')
    for wd in range(7):
        cx = gx + wd * cw
        is_wknd = wd >= 5
        c.rect(cx, gy - dow_h, cw, dow_h, ink if is_wknd else mix(ink, paper, 0.92))
        c.text(
            cx + cw / 2,
            _base_y(gy - dow_h / 2, 8.6),
            WEEKDAYS_SHORT[wd],
            8.6,
            paper if is_wknd else ink,
            font='mono',
            align='center',
            tracking=1.0,
        )

    # Left continuous month anchor rail: compute vertical range where each month owns the row
    # (row belongs to month `m` if >=4 days in that row are in month `m`, avoiding overlaps)
    row_owner = []
    for wk in weeks:
        counts = {}
        for d_obj in wk:
            if d_obj.year == YEAR:
                counts[d_obj.month] = counts.get(d_obj.month, 0) + 1
        row_owner.append(max(counts, key=counts.get))

    spans = []
    cur_m = row_owner[0]
    start_r = 0
    for r in range(1, nrows):
        if row_owner[r] != cur_m:
            spans.append((cur_m, start_r, r - 1))
            cur_m = row_owner[r]
            start_r = r
    spans.append((cur_m, start_r, nrows - 1))

    for m, r1, r2 in spans:
        sy = gy + r1 * rh
        sh = (r2 - r1 + 1) * rh
        mc = violet if m % 2 == 1 else coral
        c.rect(ml, sy + 0.6, rail_w, max(2.0, sh - 1.2), mc)
        cy_m = sy + sh / 2
        c.text(ml + rail_w / 2, _base_y(cy_m - 14.5, 8.6), f'{m:02d}', 8.6, mix(paper, mc, 0.20), font='mono', align='center')
        c.text(ml + rail_w / 2, _base_y(cy_m + 2.0, 17.0), MONTHS_SHORT[m - 1], 17.0, paper, font='black', align='center', maxw=rail_w - 8)
        c.text(ml + rail_w / 2, sy + sh - 5.5, f'{_month_dim(m)}D', 6.2, mix(paper, mc, 0.22), font='mono', align='center')

    # Draw 53 rows x 7 wide writing strips + collect stepped month contour lines
    contour_segs = []
    for r, wk in enumerate(weeks):
        ry = gy + r * rh
        # Week number gutter
        row_m = row_owner[r]
        c.rect(ml + rail_w, ry, wk_w, rh, mix(violet if row_m % 2 == 1 else coral, paper, 0.91))
        c.text(ml + rail_w + wk_w / 2, _base_y(ry + rh / 2, 6.8), _week_label(wk[0]), 6.8, ink, font='mono', align='center')

        for wd, d_obj in enumerate(wk):
            cx = gx + wd * cw
            if d_obj.year != YEAR:
                c.rect(cx, ry, cw, rh, out_bg)
                _hatch_rect(c, cx + 2, ry + 2, cw - 4, rh - 4, mix(ink, paper, 0.89), step=10, sw=0.4)
                continue

            m = d_obj.month
            is_odd = (m % 2 == 1)
            is_wknd = wd >= 5
            mc = violet if is_odd else coral

            if is_wknd:
                bg = wknd_even if is_odd else wknd_odd
            else:
                bg = even_bg if is_odd else odd_bg
            c.rect(cx, ry, cw, rh, bg)

            if d_obj.day == 1:
                # Bold inverted month-start badge right inside the strip
                badge_w = 46
                c.rect(cx + 1.2, ry + 1.2, badge_w, rh - 2.4, mc)
                c.text(
                    cx + 1.2 + badge_w / 2,
                    _base_y(ry + rh / 2, 8.2),
                    f'1 {MONTHS_SHORT[m - 1]}',
                    8.2,
                    paper,
                    font='bold',
                    align='center',
                )
            else:
                num_col = mc if wd == 6 else ink
                c.text(cx + 6.5, _base_y(ry + rh / 2, 9.0), str(d_obj.day), 9.0, num_col, font='bold' if is_wknd else 'sans')
                # Faint vertical separator tick between day number and writing space
                c.line(cx + 23.0, ry + 5.5, cx + 23.0, ry + rh - 5.5, mix(ink, paper, 0.86), 0.5)

            # Collect bold tectonic contour segments between different months (and 2026->Jan 1)
            if wd > 0:
                left_d = wk[wd - 1]
                if left_d.year != YEAR or left_d.month != m:
                    contour_segs.append((cx, ry, cx, ry + rh))
            if r > 0:
                top_d = weeks[r - 1][wd]
                if top_d.year != YEAR or top_d.month != m:
                    contour_segs.append((cx, ry, cx + cw, ry))

            c.day(d_obj, cx + cw / 2, ry + rh / 2)

    # Crisp internal grid lines
    for wd in range(8):
        lx = gx + wd * cw
        c.line(lx, gy, lx, gy + gh, ink if wd == 5 else hair, 1.0 if wd == 5 else 0.45)
    for r in range(nrows + 1):
        ly = gy + r * rh
        c.line(ml + rail_w, ly, W - mr, ly, hair, 0.45)

    # Heavy tectonic contour dividing every single month boundary across the year
    _stepped_contour_from_segments(c, contour_segs, ink, sw=2.4)

    # Outer border
    c.rect(ml, gy, W - ml - mr, gh, None, stroke=ink, sw=1.35)

    # Footer
    fy = H - mb - 3
    c.text(ml, fy, '2027  /  CONTINUOUS 53-WEEK SPINE  /  THICK CONTOURS MARK MONTH CHANGES', 6.8, muted, font='mono', tracking=0.5)
    c.text(W - mr, fy, 'JAN 1 FRI – DEC 31 FRI', 6.8, muted, font='mono', align='right', tracking=0.5)


# ---------------------------------------------------------------------------
# 5. atelier-blocks-4x3 (Landscape)
#    Warm museum 4x3 Bodoni serif grid — fixed 6-row pitch & lined write cells
# ---------------------------------------------------------------------------

def _draw_atelier_blocks_4x3(c):
    W, H = c.w, c.h
    paper, ink, forest, terracotta, brass = c.colors
    mix = c.mix

    ml, mr, mt, mb = 36, 36, 32, 28
    header_h = 74
    footer_h = 20
    gap_x = 22
    gap_y = 20

    card_w = (W - ml - mr - 3 * gap_x) / 4.0
    card_h = (H - mt - mb - header_h - footer_h - 2 * gap_y) / 3.0
    card_hdr_h = 34
    dow_h = 15
    wk_w = 17
    grid_w = card_w - wk_w
    cw = grid_w / 7.0
    rh = (card_h - card_hdr_h - dow_h) / 6.0  # Fixed 6-row pitch across ALL 12 months!

    hair = mix(ink, paper, 0.84)
    rule_soft = mix(ink, paper, 0.90)
    wknd_bg = mix(brass, paper, 0.88)
    sun_bg = mix(terracotta, paper, 0.90)
    muted = mix(ink, paper, 0.45)
    note_bg = mix(forest, paper, 0.945)

    # Refined serif masthead
    c.text(ml, mt + 48, '2027', 54, ink, font='serif', tracking=-0.8)
    c.line(ml + 148, mt + 14, ml + 148, mt + 49, brass, 1.0)
    c.text(ml + 166, mt + 27, 'ATELIER YEAR CALENDAR', 12.5, forest, font='bold', tracking=2.6)
    c.text(
        ml + 166,
        mt + 44,
        'Fixed six-row monthly grid  ·  Ruled baselines for neat handwriting  ·  Monday first',
        9.4,
        muted,
        font='italic',
    )
    # Right subtle season index
    sx = W - mr - 278
    for idx, (lbl, col) in enumerate((('Q1', forest), ('Q2', brass), ('Q3', terracotta), ('Q4', ink))):
        bx = sx + idx * 70
        c.circle(bx + 5, mt + 31, 4.0, col)
        c.text(bx + 13, mt + 34, f'{lbl}  {MONTHS_SHORT[idx * 3]}–{MONTHS_SHORT[idx * 3 + 2]}', 6.6, muted, font='mono', maxw=56)
    c.line(ml, mt + header_h - 10, W - mr, mt + header_h - 10, ink, 0.85)
    c.line(ml, mt + header_h - 7, W - mr, mt + header_h - 7, brass, 0.5)

    for m in range(1, 13):
        col_i = (m - 1) % 4
        row_i = (m - 1) // 4
        mx = ml + col_i * (card_w + gap_x)
        my = mt + header_h + row_i * (card_h + gap_y)
        gx = mx + wk_w
        gy = my + card_hdr_h + dow_h

        q_col = (forest, brass, terracotta, ink)[(m - 1) // 3]
        dim = _month_dim(m)
        first = date(YEAR, m, 1)
        offset = first.weekday()

        # Card header: generous Bodoni serif month title + tabular index
        c.rect(mx, my, card_w, 2.6, q_col)
        c.text(mx, my + 24.5, MONTHS_TITLE[m - 1], 21, ink, font='serif', maxw=card_w - 64)
        c.text(mx + card_w, my + 22, f'{m:02d}', 13.5, q_col, font='italic', align='right')
        c.text(mx + card_w, my + 30.5, f'{dim} DAYS', 5.6, muted, font='mono', align='right', tracking=0.5)

        # Weekday sub-header
        c.line(mx, my + card_hdr_h, mx + card_w, my + card_hdr_h, ink, 0.75)
        c.text(mx + wk_w / 2, _base_y(my + card_hdr_h + dow_h / 2, 5.4), 'W', 5.4, muted, font='mono', align='center')
        for wd in range(7):
            cx = gx + wd * cw
            c.text(
                cx + cw / 2,
                _base_y(my + card_hdr_h + dow_h / 2, 6.2),
                WEEKDAYS_SHORT[wd][:2],
                6.2,
                terracotta if wd == 6 else (forest if wd == 5 else muted),
                font='mono',
                align='center',
            )
        c.line(mx, gy, mx + card_w, gy, hair, 0.65)

        # 6 fixed week rows
        start_mon = first - timedelta(days=offset)
        last_real_row = (offset + dim - 1) // 7

        for r in range(6):
            ry = gy + r * rh
            wk_mon = start_mon + timedelta(days=r * 7)
            row_has_day = any((wk_mon + timedelta(days=k)).month == m for k in range(7))
            if row_has_day:
                c.text(mx + wk_w / 2, ry + 11.2, _week_label(wk_mon), 5.6, muted, font='mono', align='center')

            for wd in range(7):
                cx = gx + wd * cw
                day_num = r * 7 + wd - offset + 1
                if 1 <= day_num <= dim:
                    d_obj = date(YEAR, m, day_num)
                    if wd == 6:
                        c.rect(cx, ry, cw, rh, sun_bg)
                    elif wd == 5:
                        c.rect(cx, ry, cw, rh, wknd_bg)

                    # Ruled handwriting guide lines inside every cell
                    _dotted_hline(c, cx + 3.5, cx + cw - 3.5, ry + rh * 0.62, rule_soft, dash=1.6, gap=2.2, sw=0.4)
                    _dotted_hline(c, cx + 3.5, cx + cw - 3.5, ry + rh * 0.84, rule_soft, dash=1.6, gap=2.2, sw=0.35)

                    # Crisp serif date numeral
                    num_col = terracotta if wd == 6 else ink
                    if day_num == 1:
                        c.rect(cx, ry, 2.5, rh, q_col)
                    c.text(cx + 4.2, ry + 11.6, str(day_num), 9.6, num_col, font='serif')
                    c.day(d_obj, cx + cw / 2, ry + rh / 2)
                else:
                    # Subtle memo tint on unused slots
                    c.rect(cx, ry, cw, rh, note_bg)
                    if r == last_real_row + 1 and wd == 0:
                        c.text(cx + 4, ry + 10.5, 'NOTES', 5.2, mix(forest, paper, 0.45), font='mono', tracking=0.7)
                    c.line(cx + 4, ry + rh * 0.62, cx + cw - 4, ry + rh * 0.62, mix(forest, paper, 0.84), 0.35)

        # Hairline grid overlay
        for wd in range(8):
            lx = gx + wd * cw
            c.line(lx, gy, lx, gy + 6 * rh, hair, 0.45)
        for r in range(7):
            ly = gy + r * rh
            c.line(mx, ly, mx + card_w, ly, hair, 0.45)
        # Subtle closing card bottom rule
        c.line(mx, gy + 6 * rh, mx + card_w, gy + 6 * rh, mix(ink, paper, 0.55), 0.65)

    # Footer
    fy = H - mb - 3
    c.text(ml, fy, '2027  ·  MMXXVII  ·  ATELIER 4×3 EDITION', 6.8, muted, font='mono', tracking=0.7)
    c.text(W - mr, fy, 'FIXED SIX-ROW PITCH  ·  MONDAY FIRST  ·  ISO WEEKS', 6.8, muted, font='mono', align='right', tracking=0.5)


# ---------------------------------------------------------------------------
# 6. obsidian-punch-28 (Portrait)
#    Full-bleed obsidian frame with crisp light 28-col x 14-row punch cards
# ---------------------------------------------------------------------------

def _draw_obsidian_punch_28(c):
    W, H = c.w, c.h
    obsidian, chalk, lime, cyan, coral = c.colors
    mix = c.mix

    ml, mr, mt, mb = 30, 30, 32, 28
    rail_w = 50
    header_h = 84
    dow_h = 20
    footer_h = 22

    weeks = _week_rows()  # 53 weeks
    # Pack 4 weeks per row -> 14 rows (rows 0..12 full 4 wks, row 13 has W52 + generous index panel)
    nrows = 14
    ncols = 28

    gx = ml + rail_w
    gw = W - ml - mr - rail_w
    gy = mt + header_h + dow_h
    gh = H - mt - mb - header_h - dow_h - footer_h
    cw = gw / ncols  # ~31.8u wide
    rh = gh / nrows  # ~87.7u tall — vertical punch-card daily tickets!

    m_accents = (lime, cyan, coral)
    m_cell_bgs = tuple(mix(col, chalk, 0.90) for col in m_accents)
    m_wknd_bgs = tuple(mix(col, chalk, 0.78) for col in m_accents)
    muted_light = mix(chalk, obsidian, 0.36)
    grid_dark = mix(obsidian, chalk, 0.25)

    # Masthead on dark obsidian canvas
    c.text(ml, mt + 52, '2027', 58, lime, font='black', tracking=-1.5)
    c.text(ml + 186, mt + 25, 'NIGHTSHIFT FOUR-WEEK WRAP', 18, chalk, font='narrow', tracking=1.6)
    c.text(
        ml + 186,
        mt + 43,
        '28-day continuous punch-card rows  /  Crisp chalk write-cells  /  Electric month contours',
        8.6,
        muted_light,
        font='sans',
        maxw=520,
    )
    # 12 mini month anchor pills along lower masthead right
    pill_x0 = ml + 186
    pill_y = mt + 52
    pw = (W - mr - pill_x0) / 12.0
    for m in range(1, 13):
        px = pill_x0 + (m - 1) * pw
        mc = m_accents[(m - 1) % 3]
        c.rect(px + 1, pill_y, pw - 2, 16, mc)
        c.text(px + pw / 2, _base_y(pill_y + 8.0, 6.8), MONTHS_SHORT[m - 1], 6.8, obsidian, font='mono', align='center')

    # Column headers: 4 repeated Mon..Sun blocks with thick week gaps
    c.rect(ml, gy - dow_h, rail_w, dow_h, mix(obsidian, chalk, 0.14))
    c.text(ml + rail_w / 2, _base_y(gy - dow_h / 2, 6.8), 'WEEKS', 6.8, lime, font='mono', align='center')
    for col in range(ncols):
        wd = col % 7
        cx = gx + col * cw
        is_wknd = wd >= 5
        if is_wknd:
            c.rect(cx, gy - dow_h, cw, dow_h, mix(obsidian, chalk, 0.22))
        c.text(
            cx + cw / 2,
            _base_y(gy - dow_h / 2, 6.8),
            WEEKDAYS_SHORT[wd][:2],
            6.8,
            coral if wd == 6 else (cyan if wd == 5 else chalk),
            font='mono',
            align='center',
        )
        if wd == 0 and col > 0:
            c.line(cx, gy - dow_h, cx, gy + gh - rh, lime, 1.3)

    # Draw 14 rows of 4-week punch cards
    contour_segs = []
    # Map (row, col) -> date or None for contour checking
    grid_dates = [[None] * ncols for _ in range(nrows)]
    for wi, wk in enumerate(weeks):
        r = wi // 4
        blk = wi % 4
        for wd, d_obj in enumerate(wk):
            grid_dates[r][blk * 7 + wd] = d_obj

    for r in range(nrows):
        ry = gy + r * rh
        first_wi = r * 4
        last_wi = min(len(weeks) - 1, r * 4 + 3)
        w1 = _week_label(weeks[first_wi][0])
        w2 = _week_label(weeks[last_wi][0])

        # Row left rail: week range & months present
        c.rect(ml, ry + 1, rail_w - 2, rh - 2, mix(obsidian, chalk, 0.11))
        c.text(ml + (rail_w - 2) / 2, ry + 26, f'W{w1}', 8.2, lime, font='mono', align='center')
        if last_wi > first_wi:
            c.text(ml + (rail_w - 2) / 2, ry + 39, f'–W{w2}', 7.2, muted_light, font='mono', align='center')
        row_months = []
        for col in range(ncols):
            d_tmp = grid_dates[r][col]
            if d_tmp and d_tmp.year == YEAR and d_tmp.month not in row_months:
                row_months.append(d_tmp.month)
        if row_months:
            lbl = '/'.join(MONTHS_SHORT[m - 1] for m in row_months)
            c.text(ml + (rail_w - 2) / 2, ry + rh - 14, lbl, 6.2, chalk, font='mono', align='center', maxw=rail_w - 6)

        for col in range(ncols):
            cx = gx + col * cw
            d_obj = grid_dates[r][col]
            if d_obj is None:
                continue  # handled by index panel below

            if d_obj.year != YEAR:
                c.rect(cx + 0.5, ry + 1.0, cw - 1.0, rh - 2.0, mix(obsidian, chalk, 0.08))
                _hatch_rect(c, cx + 2.5, ry + 3, cw - 5, rh - 6, mix(obsidian, chalk, 0.18), step=9, sw=0.45)
                continue

            m = d_obj.month
            wd = col % 7
            is_wknd = wd >= 5
            mc = m_accents[(m - 1) % 3]
            bg = m_wknd_bgs[(m - 1) % 3] if is_wknd else m_cell_bgs[(m - 1) % 3]

            # Crisp light writeable card floating on obsidian frame
            c.rect(cx + 0.6, ry + 1.2, cw - 1.2, rh - 2.4, bg)

            # Fine horizontal writing ticks inside vertical ticket
            for frac in (0.34, 0.52, 0.70, 0.86):
                _dotted_hline(c, cx + 3.0, cx + cw - 3.0, ry + rh * frac, mix(obsidian, chalk, 0.80), dash=1.6, gap=2.4, sw=0.4)

            if d_obj.day == 1:
                # High-voltage month anchor banner across top of the 1st-of-month ticket
                c.rect(cx + 0.6, ry + 1.2, cw - 1.2, 22, obsidian)
                c.rect(cx + 0.6, ry + 1.2, cw - 1.2, 3.5, mc)
                c.text(cx + cw / 2, _base_y(ry + 10.5, 6.4), MONTHS_SHORT[m - 1], 6.4, mc, font='mono', align='center')
                c.text(cx + cw / 2, _base_y(ry + 18.8, 9.2), '1', 9.2, chalk, font='black', align='center')
            else:
                c.text(cx + cw / 2, ry + 13.5, str(d_obj.day), 9.2, obsidian, font='bold' if is_wknd else 'sans', align='center')
                if wd == 0:
                    c.text(cx + cw / 2, ry + 23.0, f'W{_week_label(d_obj)}', 5.2, mix(obsidian, chalk, 0.42), font='mono', align='center')

            # Subtle bottom color strip tying the cell unmistakably to its month
            c.rect(cx + 0.6, ry + rh - 4.0, cw - 1.2, 2.8, mc)

            # Contour borders against left / top neighbors in different month
            if col > 0:
                ld = grid_dates[r][col - 1]
                if ld and ld.year == YEAR and ld.month != m:
                    contour_segs.append((cx, ry, cx, ry + rh))
            if r > 0:
                td = grid_dates[r - 1][col]
                if td and td.year == YEAR and td.month != m:
                    contour_segs.append((cx, ry, cx + cw, ry))

            c.day(d_obj, cx + cw / 2, ry + rh / 2)

        # Crisp week-block vertical separators for rows 0..12
        if r < 13:
            for wk_sep in (7, 14, 21):
                sx = gx + wk_sep * cw
                c.line(sx, ry, sx, ry + rh, obsidian, 2.4)
                c.line(sx, ry, sx, ry + rh, mix(chalk, obsidian, 0.45), 0.7)

    # Thick neon stepped contour marking month changes
    _stepped_contour_from_segments(c, contour_segs, obsidian, sw=3.8)
    _stepped_contour_from_segments(c, contour_segs, lime, sw=1.4)

    # Repurpose the 21 empty slots on Row 13 into a ruled YEAR INDEX & KEY DATES panel
    px = gx + 7 * cw + 6
    py = gy + 13 * rh + 1.2
    pw_box = 21 * cw - 6
    ph_box = rh - 2.4
    c.rect(px, py, pw_box, ph_box, chalk)
    c.rect(px, py, pw_box, 16, lime)
    c.text(px + 10, _base_y(py + 8.0, 7.6), '2027 KEY DATES & PRIORITIES', 7.6, obsidian, font='mono', tracking=0.9)
    c.text(px + pw_box - 10, _base_y(py + 8.0, 6.8), 'Q1  /  Q2  /  Q3  /  Q4', 6.8, obsidian, font='mono', align='right')
    sub_w = pw_box / 4.0
    for q in range(4):
        sx = px + q * sub_w
        if q > 0:
            c.line(sx, py + 16, sx, py + ph_box, grid_dark, 0.55)
        c.text(sx + 8, py + 28, f'Q{q + 1}', 8.2, obsidian, font='bold')
        for l_idx in range(3):
            ly = py + 42 + l_idx * 15
            c.line(sx + 8, ly, sx + sub_w - 8, ly, mix(obsidian, chalk, 0.75), 0.5)

    # Footer
    fy = H - mb - 3
    c.text(ml, fy, '2027  /  FOUR-WEEK CONTINUOUS WRAP  /  365 CHALK WRITE CELLS', 6.8, muted_light, font='mono', tracking=0.6)
    c.text(W - mr, fy, 'MONDAY FIRST  /  ISO 8601', 6.8, muted_light, font='mono', align='right', tracking=0.5)


# ---------------------------------------------------------------------------
# 7. bauhaus-ledger-2x6 (Portrait)
#    Geometric 2x6 bimonthly wall poster — wide horizontal writing cells
# ---------------------------------------------------------------------------

def _draw_bauhaus_ledger_2x6(c):
    W, H = c.w, c.h
    paper, ink, bred, bblue, bochre = c.colors
    mix = c.mix

    ml, mr, mt, mb = 32, 32, 32, 28
    header_h = 80
    footer_h = 20
    gap_x = 24
    gap_y = 14

    card_w = (W - ml - mr - gap_x) / 2.0
    card_h = (H - mt - mb - header_h - footer_h - 5 * gap_y) / 6.0
    card_hdr_h = 26
    dow_h = 13
    wk_w = 20
    grid_w = card_w - wk_w
    cw = grid_w / 7.0
    rh = (card_h - card_hdr_h - dow_h) / 6.0  # Wide horizontal cells (~62 x 25.5u)

    bauhaus = (bred, bblue, bochre)
    hair = mix(ink, paper, 0.80)
    rule_soft = mix(ink, paper, 0.84)
    wknd_bg = mix(ink, paper, 0.935)
    muted = mix(ink, paper, 0.44)

    # Bold geometric Bauhaus masthead
    c.rect(ml, mt, 18, 56, bred)
    c.rect(ml + 20, mt, 18, 56, bblue)
    c.rect(ml + 40, mt, 18, 56, bochre)
    c.text(ml + 74, mt + 51, '2027', 58, ink, font='black', tracking=-1.8)
    c.text(W - mr, mt + 25, 'BIMONTHLY DESK SHEET', 18, ink, font='narrow', align='right', tracking=1.4)
    c.text(
        W - mr,
        mt + 43,
        'Twelve wide-format months paired left to right  /  Monday first  /  ISO week numbers',
        8.2,
        muted,
        font='sans',
        align='right',
    )
    # 12-dot rhythmic year bar across lower masthead
    bar_y = mt + 62
    bw = (W - mr - ml) / 12.0
    for m in range(1, 13):
        c.rect(ml + (m - 1) * bw, bar_y, bw - 2, 7.5, bauhaus[(m - 1) % 3])
    c.line(ml, mt + header_h - 4, W - mr, mt + header_h - 4, ink, 1.8)

    for m in range(1, 13):
        col_i = (m - 1) % 2
        row_i = (m - 1) // 2
        mx = ml + col_i * (card_w + gap_x)
        my = mt + header_h + row_i * (card_h + gap_y)
        gx = mx + wk_w
        gy = my + card_hdr_h + dow_h

        mc = bauhaus[(m - 1) % 3]
        txt_on_mc = ink if mc == bochre else paper
        dim = _month_dim(m)
        first = date(YEAR, m, 1)
        offset = first.weekday()
        start_mon = first - timedelta(days=offset)

        # Geometric month flag header
        c.rect(mx, my, 46, card_hdr_h, mc)
        c.text(mx + 23, _base_y(my + card_hdr_h / 2, 16.5), f'{m:02d}', 16.5, txt_on_mc, font='black', align='center')
        c.rect(mx + 46, my, card_w - 46, card_hdr_h, ink)
        c.text(mx + 56, _base_y(my + card_hdr_h / 2, 14.5), MONTHS_FULL[m - 1], 14.5, paper, font='narrow', tracking=1.4, maxw=card_w - 130)
        c.text(
            mx + card_w - 10,
            _base_y(my + card_hdr_h / 2, 7.2),
            f'Q{(m - 1)//3 + 1} · {dim}D',
            7.2,
            mix(paper, ink, 0.14),
            font='mono',
            align='right',
        )

        # Weekday strip
        c.rect(mx, my + card_hdr_h, card_w, dow_h, mix(ink, paper, 0.90))
        c.text(mx + wk_w / 2, _base_y(my + card_hdr_h + dow_h / 2, 5.8), 'WK', 5.8, muted, font='mono', align='center')
        for wd in range(7):
            cx = gx + wd * cw
            c.text(
                cx + cw / 2,
                _base_y(my + card_hdr_h + dow_h / 2, 6.2),
                WEEKDAYS_SHORT[wd],
                6.2,
                bred if wd == 6 else (bblue if wd == 5 else ink),
                font='mono',
                align='center',
            )

        # 6 fixed week rows
        for r in range(6):
            ry = gy + r * rh
            wk_mon = start_mon + timedelta(days=r * 7)
            row_active = any((wk_mon + timedelta(days=k)).month == m for k in range(7))
            if row_active:
                c.rect(mx, ry, wk_w, rh, mix(mc, paper, 0.90))
                c.text(mx + wk_w / 2, _base_y(ry + rh / 2, 5.8), _week_label(wk_mon), 5.8, ink, font='mono', align='center')
            else:
                c.rect(mx, ry, wk_w, rh, mix(ink, paper, 0.96))

            for wd in range(7):
                cx = gx + wd * cw
                day_num = r * 7 + wd - offset + 1
                if 1 <= day_num <= dim:
                    d_obj = date(YEAR, m, day_num)
                    if wd >= 5:
                        c.rect(cx, ry, cw, rh, wknd_bg)

                    # Crisp horizontal writing baseline
                    _dotted_hline(c, cx + 17, cx + cw - 3.5, ry + rh * 0.72, rule_soft, dash=1.6, gap=2.2, sw=0.4)

                    # Day numeral in clean top-left anchor
                    if day_num == 1:
                        c.rect(cx, ry, 16, rh, mc)
                        c.text(cx + 8, _base_y(ry + rh / 2, 8.8), '1', 8.8, txt_on_mc, font='black', align='center')
                    else:
                        c.text(
                            cx + 4.2,
                            ry + 10.6,
                            str(day_num),
                            8.2,
                            bred if wd == 6 else (bblue if wd == 5 else ink),
                            font='bold' if wd >= 5 else 'sans',
                        )

                    c.day(d_obj, cx + cw / 2, ry + rh / 2)
                else:
                    c.rect(cx, ry, cw, rh, mix(ink, paper, 0.965))
                    # Subtle geometric corner dot in empty cells for Bauhaus rhythm
                    c.circle(cx + cw / 2, ry + rh / 2, 0.9, mix(ink, paper, 0.80))

        # Crisp grid + strong outer box
        for wd in range(8):
            lx = gx + wd * cw
            c.line(lx, gy, lx, gy + 6 * rh, ink if wd == 5 else hair, 0.85 if wd == 5 else 0.45)
        for r in range(7):
            ly = gy + r * rh
            c.line(mx, ly, mx + card_w, ly, hair, 0.45)
        c.rect(mx, my, card_w, card_h, None, stroke=ink, sw=1.15)

    # Footer
    fy = H - mb - 3
    c.text(ml, fy, '2027  /  BAUHAUS BIMONTHLY POSTER  /  MONDAY FIRST', 6.8, muted, font='mono', tracking=0.6)
    c.text(W - mr, fy, 'JAN 1 FRI – DEC 31 FRI  /  365 DAYS', 6.8, muted, font='mono', align='right', tracking=0.5)
