"""Edition 27 editorial typography calendar series (8 monthly 2027 designs).

Each design is an individual typographic composition on the fixed 2027 Monday-
first calendar (ISO weeks). Pure stdlib, drawing solely through the Edition 27
canvas API using each design's 5-color palette.
"""

from datetime import date
import calendar
import math

YEAR = 2027
CAL = calendar.Calendar(firstweekday=0)
DOW_SHORT = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
DOW_MED = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
DOW_ONE = ['M', 'T', 'W', 'T', 'F', 'S', 'S']

DESIGNS = [
    (
        'bodoni-folio',
        'Bodoni Folio',
        'month',
        'P',
        ('f8f5ef', '191715', '8e1f26', 'b7aea2', 'ded7cb'),
        'High-fashion literary serif calendar with an oversized italic masthead, open horizontal-ruled writing cells, and a notes band.',
    ),
    (
        'monolith-31',
        'Monolith',
        'month',
        'P',
        ('ffffff', '0f0f0f', 'e0311d', '8c8c8c', 'ececeb'),
        'Ultra-minimalist poster led by a colossal two-digit month numeral above a crisp, boxless vermilion-accented date matrix.',
    ),
    (
        'rationalist-sheet',
        'Rationalist Sheet',
        'month',
        'L',
        ('f4f5f6', '111214', '0046c7', '6e7681', 'dde4f0'),
        'Swiss modular 12-column landscape planner pairing a bold signal-blue index spine and mini adjacent months with spacious writing cells.',
    ),
    (
        'chronicle-31',
        'Chronicle 31',
        'month',
        'L',
        ('f7f3ea', '22211e', '1d5b3e', 'b8432b', 'ddd5c5'),
        'Vernacular timetable-inspired linear ribbon setting all days side by side as vertical ledger columns with project lanes and notes.',
    ),
    (
        'vermilion-broadsheet',
        'Broadsheet',
        'month',
        'P',
        ('efe9dc', '141311', 'c92a1e', 'c7921b', 'd8d0c0'),
        'Double-ruled cultural broadsheet with a Cooper slab headline, edition stamp, and a generous two-column daily almanac for writing.',
    ),
    (
        'nocturne-arch',
        'Nocturne',
        'month',
        'P',
        ('141517', 'f2ede2', 'd4a259', '7a7d84', '222428'),
        'Sculptural dark-ground wall poster framing a monumental Bodoni numeral inside a fine brass arch over luminous minimal dates.',
    ),
    (
        'vertical-tempo',
        'Vertical Tempo',
        'month',
        'L',
        ('f1f2f5', '121d38', 'e6425b', '6d7891', 'dfe3ec'),
        'Experimental Dutch-modernist landscape sheet with a rotated full-height spine title, oversized date numerals, and hatched empty slots.',
    ),
    (
        'color-field',
        'Color Field',
        'month',
        'L',
        ('f9f6ef', '151513', 'e04f16', '0e5a64', 'd9a426'),
        'Collectible Bauhaus geometric print panel whose lead color shifts seasonally alongside a crisp right-hand monthly grid.',
    ),
]


# ---------------------------------------------------------------------------
# Shared geometry & typography helpers
# ---------------------------------------------------------------------------

def _month_name(m):
    return calendar.month_name[m]


def _month_abbr(m):
    return calendar.month_abbr[m].upper()


def _month_days(m):
    return calendar.monthrange(YEAR, m)[1]


def _prev_next(m):
    pm = 12 if m == 1 else m - 1
    nm = 1 if m == 12 else m + 1
    return pm, nm


def _iso_week_of(m, d):
    return date(YEAR, m, d).isocalendar()[1]


def _week_range_label(m):
    w0 = _iso_week_of(m, 1)
    w1 = _iso_week_of(m, _month_days(m))
    return f'W{w0:02d}-W{w1:02d}'


def _fit_size(c, text, max_w, max_h, font, tracking_ratio=0.0):
    """Largest font size whose measured width <= max_w and cap height <= max_h."""
    probe = 100.0
    trk = probe * tracking_ratio
    mw = c.width(text, probe, font=font, tracking=trk)
    if mw <= 0:
        return max_h / 0.72
    by_w = probe * (max_w / mw)
    by_h = max_h / 0.72
    return min(by_w, by_h)


def _vbaseline(cy, size, cap=0.72):
    """Baseline y so uppercase/numeral cap height is centered vertically on cy."""
    return cy + size * (cap * 0.5)


def _arch_pts(cx, top_y, bottom_y, half_w, segs=64):
    """Closed polygon for a clean round-headed architectural arch."""
    r = half_w
    spring_y = top_y + r
    pts = [(cx - r, bottom_y), (cx - r, spring_y)]
    for k in range(1, segs):
        ang = math.pi + math.pi * (k / segs)
        pts.append((cx + r * math.cos(ang), spring_y + r * math.sin(ang)))
    pts.append((cx + r, spring_y))
    pts.append((cx + r, bottom_y))
    return pts


def _sector_pts(cx, cy, r, deg_start, deg_end, segs=48, include_center=True):
    """Closed polygon for a circular sector/arc wedge (degrees clockwise from +X)."""
    pts = [(cx, cy)] if include_center else []
    for k in range(segs + 1):
        ang = math.radians(deg_start + (deg_end - deg_start) * (k / segs))
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _draw_mini_month(c, x, y, w, h, m, ink, muted, accent, year, font_num='mono', font_hdr='bold'):
    """Ultra-clean compact adjacent-month calendar block inside (x, y, w, h)."""
    title = f'{_month_abbr(m)} {year}'
    c.text(x, y + 12, title, 10.5, ink, font=font_hdr, tracking=1.0)
    c.text(x + w, y + 12, f'{m:02d}', 9.5, muted, font='mono', align='right')
    c.line(x, y + 18, x + w, y + 18, c.mix(ink, muted, 0.5), sw=0.8)

    col_w = w / 7.0
    dow_y = y + 32
    for col, ch in enumerate(c.headings(DOW_ONE)):
        clr = accent if c.weekday(col) == 6 else muted
        c.text(x + (col + 0.5) * col_w, dow_y, ch, 8.2, clr, font='mono', align='center')

    weeks = c.weeks(m,year)
    grid_top = y + 40
    row_h = (h - 40) / 6.0
    num_size = min(col_w * 0.48, row_h * 0.62)
    for r_idx, wk in enumerate(weeks):
        cy = grid_top + (r_idx + 0.5) * row_h
        for col, d_val in enumerate(wk):
            if d_val == 0:
                continue
            cx = x + (col + 0.5) * col_w
            clr = accent if c.weekday(col) == 6 else ink
            c.text(cx, _vbaseline(cy, num_size), str(d_val), num_size, clr, font=font_num, align='center')


# ---------------------------------------------------------------------------
# 0. Bodoni Folio (Portrait) — High-fashion literary serif + real writing space
# ---------------------------------------------------------------------------

def _draw_bodoni_folio(c, m):
    W, H = c.w, c.h
    paper, ink, oxblood, stone, whisper = c.colors
    rule_soft = c.mix(whisper, paper, 0.25)
    rule_mid = c.mix(stone, paper, 0.35)
    muted_txt = c.mix(ink, paper, 0.52)

    ml, mr = 58.0, 58.0
    mt, mb = 52.0, 48.0
    cw = W - ml - mr

    # Top running folio line
    quarter = (m - 1) // 3 + 1
    c.text(ml, mt + 10, f'FOLIO {m:02d} / 12', 9.5, muted_txt, font='mono', tracking=1.4)
    c.text(W * 0.5, mt + 10, str(YEAR), 10.0, ink, font='sans', align='center', tracking=3.8)
    c.text(W - mr, mt + 10, f'Q{quarter}  {_week_range_label(m)}', 9.5, muted_txt, font='mono', align='right', tracking=1.0)
    c.line(ml, mt + 20, W - mr, mt + 20, ink, sw=1.0)
    c.line(ml, mt + 24, W - mr, mt + 24, oxblood, sw=0.7)

    # Hero editorial zone: italic month title (left) + colossal serif ordinal (right)
    hero_top = mt + 36
    hero_bot = 438.0
    hero_h = hero_bot - hero_top

    # Colossal serif ordinal resting cleanly near hero baseline
    num_str = f'{m:02d}'
    num_size = _fit_size(c, num_str, cw * 0.50, hero_h * 0.80, 'serif', tracking_ratio=-0.04)
    c.text(
        W - mr + 4,
        hero_bot - 14,
        num_str,
        num_size,
        c.mix(whisper, paper, 0.08),
        font='serif',
        align='right',
        tracking=-num_size * 0.04,
    )
    # Crisp thin oxblood echo rule piercing lower hero right corner
    c.line(W - mr - cw * 0.34, hero_bot - 12, W - mr, hero_bot - 12, oxblood, sw=1.2)

    # Delicate month name in Bodoni Moda italic, title case
    mname = _month_name(m)
    title_size = _fit_size(c, mname, cw * 0.49, 118.0, 'italic')
    title_size = min(title_size, 116.0)
    title_y = hero_top + hero_h * 0.66
    c.text(ml - 2, title_y, mname, title_size, ink, font='italic')

    # Refined editorial metadata stack beneath month title
    ndays = _month_days(m)
    first_dow = DOW_MED[date(YEAR, m, 1).weekday()]
    c.line(ml, title_y + 22, ml + 42, title_y + 22, oxblood, sw=1.4)
    c.text(
        ml,
        title_y + 42,
        f'{ndays} DAYS  /  BEGINS {first_dow.upper()}',
        9.5,
        muted_txt,
        font='mono',
        tracking=1.1,
    )

    # Subtle vertical accent dividing hero meta? No, keep pure poise with double rule
    c.line(ml, hero_bot, W - mr, hero_bot, ink, sw=1.3)
    c.line(ml, hero_bot + 4, W - mr, hero_bot + 4, rule_mid, sw=0.6)

    # Calendar grid region with generous writing space (constant 6-row pitch!)
    wk_margin = 34.0
    gx = ml + wk_margin
    gw = cw - wk_margin
    col_w = gw / 7.0

    dow_y = hero_bot + 30
    for col, lbl in enumerate(c.headings(DOW_SHORT)):
        cx = gx + (col + 0.5) * col_w
        clr = oxblood if c.weekday(col) == 6 else muted_txt if c.weekday(col) == 5 else ink
        c.text(cx, dow_y, lbl, 9.2, clr, font='sans', align='center', tracking=1.6)
    c.line(ml, dow_y + 12, W - mr, dow_y + 12, rule_mid, sw=0.8)

    grid_top = dow_y + 16
    footer_y = H - mb - 22
    grid_bot = footer_y - 20
    row_h = (grid_bot - grid_top) / 6.0

    weeks = c.weeks(m)
    for r_idx in range(6):
        ry = grid_top + r_idx * row_h
        ry_bot = ry + row_h
        if r_idx < len(weeks):
            wk = weeks[r_idx]
            # ISO week label tucked in left gutter
            first_real = next((d_val for d_val in wk if d_val != 0), None)
            if first_real is not None:
                iso_w = c.row_week(m,wk)
                c.text(
                    ml,
                    ry + 25,
                    f'W{iso_w:02d}',
                    8.8,
                    c.mix(ink, paper, 0.42),
                    font='mono',
                    tracking=0.6,
                )
            for col, d_val in enumerate(wk):
                if d_val == 0:
                    continue
                cell_x = gx + col * col_w
                cx = cell_x + col_w * 0.5
                cy = ry + row_h * 0.5
                is_sun = c.weekday(col) == 6
                is_sat = c.weekday(col) == 5
                num_clr = oxblood if is_sun else (c.mix(ink, paper, 0.30) if is_sat else ink)

                # Small delicate hairline tick over Sunday numerals
                if is_sun:
                    c.line(cell_x + 4, ry + 1, cell_x + 26, ry + 1, oxblood, sw=1.4)

                c.text(cell_x + 8, ry + 32, str(d_val), 25.0, num_clr, font='serif')
                c.day(date(YEAR, m, d_val), cx, cy)

            # Pure editorial horizontal rule (no vertical cages)
            c.line(gx, ry_bot, W - mr, ry_bot, rule_soft, sw=0.8)
            c.line(ml, ry_bot, gx - 10, ry_bot, c.mix(whisper, paper, 0.3), sw=0.5)
        else:
            # Turn unused bottom week rows into a graceful ruled NOTES band
            if r_idx == len(weeks):
                c.text(ml, ry + 26, 'Notes', 18.0, c.mix(ink, paper, 0.25), font='italic')
                c.text(W - mr, ry + 24, f'{mname.upper()} {YEAR}', 8.0, stone, font='mono', align='right', tracking=1.0)
            n_lines = 3
            for k in range(n_lines):
                ly = ry + row_h * ((k + 1) / (n_lines + 0.35))
                if r_idx == len(weeks) and k == 0:
                    c.line(gx, ly, W - mr, ly, rule_soft, sw=0.6)
                else:
                    c.line(ml, ly, W - mr, ly, rule_soft, sw=0.6)
            c.line(ml, ry_bot, W - mr, ry_bot, rule_soft, sw=0.6)

    # Editorial footer
    pm, nm = _prev_next(m)
    c.line(ml, footer_y - 4, W - mr, footer_y - 4, rule_mid, sw=0.7)
    c.text(ml, footer_y + 13, f'PREV  {_month_abbr(pm)} {pm:02d}', 8.8, muted_txt, font='mono', tracking=1.0)
    c.text(W * 0.5, footer_y + 13, f'{_month_abbr(m)}  {YEAR}', 9.0, ink, font='sans', align='center', tracking=2.6)
    c.text(W - mr, footer_y + 13, f'{nm:02d} {_month_abbr(nm)}  NEXT', 8.8, muted_txt, font='mono', align='right', tracking=1.0)


# ---------------------------------------------------------------------------
# 1. Monolith (Portrait) — Huge sculptural numerals + floating minimal matrix
# ---------------------------------------------------------------------------

def _draw_monolith(c, m):
    W, H = c.w, c.h
    paper, ink, vermilion, gray, fog = c.colors
    ml, mr = 46.0, 46.0
    mt, mb = 44.0, 44.0
    cw = W - ml - mr

    # Subtle top Swiss register bar
    meta_gray = c.mix(ink, paper, 0.38)
    c.text(ml, mt + 11, str(YEAR), 11.5, ink, font='bold', tracking=3.2)
    c.text(ml + 116, mt + 11, f'Q{(m - 1) // 3 + 1}', 11.0, meta_gray, font='mono', tracking=1.4)
    c.text(W - mr, mt + 11, f'{_month_days(m)} DAYS  /  {_week_range_label(m)}', 10.8, meta_gray, font='mono', align='right', tracking=1.0)
    c.line(ml, mt + 24, W - mr, mt + 24, ink, sw=1.4)

    # Colossal sculptural month numeral filling the upper half as pure image
    num_str = f'{m:02d}'
    mono_top = mt + 44
    mono_bot = 742.0
    mono_h = mono_bot - mono_top
    # Fit carefully so it spans boldly without clipping
    num_size = _fit_size(c, num_str, cw * 0.96, mono_h * 0.88, 'black', tracking_ratio=-0.04)
    num_y = mono_top + mono_h * 0.50 + num_size * 0.36
    c.text(
        W * 0.5,
        num_y,
        num_str,
        num_size,
        ink,
        font='black',
        align='center',
        tracking=-num_size * 0.04,
    )

    # Surgical vermilion dot echoing the ordinal right under the top hairline
    c.circle(W - mr - 9, mono_top + 14, 9.0, vermilion)

    # Crisp horizontal datum beneath the monolith
    c.line(ml, mono_bot + 16, W - mr, mono_bot + 16, ink, sw=2.4)

    # Monumental clean month name band right underneath datum
    mname = _month_name(m).upper()
    name_y = mono_bot + 66
    c.text(ml, name_y, mname, 42.0, ink, font='bold', tracking=5.2)
    c.text(W - mr, name_y - 4, f'{m:02d} / 12', 13.0, vermilion, font='mono', align='right', tracking=1.2)
    c.line(ml, mono_bot + 86, W - mr, mono_bot + 86, fog, sw=1.4)

    # Razor-minimal boxless floating date matrix (fixed 6-row pitch)
    wk_pad = 54.0
    gx = ml + wk_pad
    gw = cw - wk_pad
    col_w = gw / 7.0

    dow_y = mono_bot + 120
    for col, ch in enumerate(c.headings(DOW_SHORT)):
        cx = gx + (col + 0.5) * col_w
        clr = vermilion if c.weekday(col) == 6 else gray
        c.text(cx, dow_y, ch, 10.0, clr, font='mono', align='center', tracking=1.4)
    c.line(ml, dow_y + 14, W - mr, dow_y + 14, ink, sw=1.0)

    grid_top = dow_y + 24
    footer_y = H - mb - 14
    grid_bot = footer_y - 30
    row_h = (grid_bot - grid_top) / 6.0

    weeks = c.weeks(m)
    num_s = 32.0
    for r_idx, wk in enumerate(weeks):
        cy = grid_top + (r_idx + 0.5) * row_h
        first_real = next((d_val for d_val in wk if d_val != 0), None)
        if first_real is not None:
            iso_w = c.row_week(m,wk)
            c.text(ml, _vbaseline(cy, 11.2), f'{iso_w:02d}', 11.2, meta_gray, font='mono')

        for col, d_val in enumerate(wk):
            if d_val == 0:
                continue
            cx = gx + (col + 0.5) * col_w
            is_sun = c.weekday(col) == 6
            is_sat = c.weekday(col) == 5
            clr = vermilion if is_sun else (c.mix(ink, paper, 0.35) if is_sat else ink)
            c.text(cx, _vbaseline(cy, num_s), f'{d_val:02d}', num_s, clr, font='bold', align='center')
            c.day(date(YEAR, m, d_val), cx, cy)

        # Ultra-light row guide line
        c.line(gx, grid_top + (r_idx + 1) * row_h, W - mr, grid_top + (r_idx + 1) * row_h, fog, sw=1.0)

    # Bottom hairline + minimal month scale bar (12 ticks, current month vermilion)
    tick_y = footer_y - 2
    tick_gap = 18.0
    tick_start = W * 0.5 - (11 * tick_gap) * 0.5
    for k in range(1, 13):
        tx = tick_start + (k - 1) * tick_gap
        if k == m:
            c.rect(tx - 5, tick_y - 8, 10, 10, vermilion)
        else:
            c.circle(tx, tick_y - 3, 2.2, c.mix(gray, paper, 0.35))
    c.text(ml, footer_y + 1, f'{_month_abbr(m)}', 9.5, ink, font='mono', tracking=1.6)
    c.text(W - mr, footer_y + 1, str(YEAR), 9.5, gray, font='mono', align='right', tracking=1.6)


# ---------------------------------------------------------------------------
# 2. Rationalist Sheet (Landscape) — Swiss 12-col modular grid + writing space
# ---------------------------------------------------------------------------

def _draw_rationalist(c, m):
    W, H = c.w, c.h
    paper, ink, blue, slate, tint = c.colors
    ml, mr = 38.0, 38.0
    mt, mb = 36.0, 36.0
    gutter = 14.0
    grid_w = W - ml - mr
    col12 = (grid_w - 11 * gutter) / 12.0

    # Left spine = columns 1..4; Right calendar = columns 5..12
    left_x = ml
    left_w = 4 * col12 + 3 * gutter
    right_x = ml + left_w + gutter
    right_w = W - mr - right_x

    # Top Swiss masthead band across full width
    c.rect(left_x, mt, left_w, 290.0, blue)
    # Giant white numeral anchored bottom-left of blue block
    num_str = f'{m:02d}'
    num_size = _fit_size(c, num_str, left_w - 40, 210.0, 'narrow', tracking_ratio=-0.02)
    c.text(
        left_x + 22,
        mt + 270.0,
        num_str,
        num_size,
        paper,
        font='narrow',
        tracking=-num_size * 0.02,
    )
    c.text(left_x + 24, mt + 32, f'EDITION {YEAR}', 10.5, paper, font='mono', tracking=1.8)
    c.text(left_x + left_w - 22, mt + 32, f'Q{(m - 1) // 3 + 1}', 12.0, paper, font='bold', align='right', tracking=1.2)

    # Month name boldly in narrow condensed below the blue monolith
    mname = _month_name(m).upper()
    name_size = _fit_size(c, mname, left_w - 2, 106.0, 'narrow', tracking_ratio=0.01)
    name_size = min(name_size, 112.0)
    name_cy = (mt + 290.0 + mt + 422.0) * 0.5
    c.text(left_x, _vbaseline(name_cy, name_size, 0.72), mname, name_size, ink, font='narrow', tracking=name_size * 0.01)

    # Factual Swiss specification table
    spec_top = mt + 422.0
    c.line(left_x, spec_top, left_x + left_w, spec_top, ink, sw=2.2)
    specs = [
        ('YEAR', str(YEAR)),
        ('DAYS', str(_month_days(m))),
        ('FIRST DAY', DOW_SHORT[date(YEAR, m, 1).weekday()]),
        ('ISO WEEKS', _week_range_label(m)),
    ]
    row_s = 34.0
    for idx, (k_lbl, v_lbl) in enumerate(specs):
        ry = spec_top + idx * row_s
        c.text(left_x, ry + 22, k_lbl, 10.0, slate, font='mono', tracking=1.0)
        c.text(left_x + left_w, ry + 22, v_lbl, 11.5, ink, font='bold', align='right', tracking=0.8)
        c.line(left_x, ry + row_s, left_x + left_w, ry + row_s, c.mix(slate, paper, 0.62), sw=0.8)

    # Quiet month-progress bar (12 segments)
    bar_y = spec_top + 4 * row_s + 26.0
    seg_gap = 6.0
    seg_w = (left_w - 11 * seg_gap) / 12.0
    for k in range(1, 13):
        sx = left_x + (k - 1) * (seg_w + seg_gap)
        clr = blue if k == m else (ink if k < m else tint)
        c.rect(sx, bar_y, seg_w, 8.0, clr)
    c.text(left_x, bar_y + 24, '01', 8.5, slate, font='mono')
    c.text(left_x + left_w, bar_y + 24, '12', 8.5, slate, font='mono', align='right')

    # Adjacent mini calendars pinned bottom-left (genuinely useful stationery)
    pm, nm = _prev_next(m)
    mini_h = 178.0
    mini_y = H - mb - mini_h
    mini_gap = 22.0
    mini_w = (left_w - mini_gap) * 0.5
    c.line(left_x, mini_y - 18, left_x + left_w, mini_y - 18, ink, sw=1.2)
    _draw_mini_month(c, left_x, mini_y, mini_w, mini_h, pm, ink, slate, blue, YEAR - (m == 1))
    _draw_mini_month(c, left_x + mini_w + mini_gap, mini_y, mini_w, mini_h, nm, ink, slate, blue, YEAR + (m == 12))

    # Right 8 columns: spacious Swiss desk-calendar writing grid
    c.line(right_x, mt, right_x + right_w, mt, ink, sw=3.2)
    c.text(right_x, mt + 24, f'{mname} {YEAR}  -  MONTHLY SCHEDULE', 11.0, ink, font='bold', tracking=1.6)
    c.text(right_x + right_w, mt + 24, _week_range_label(m), 10.5, blue, font='mono', align='right', tracking=1.0)

    dow_top = mt + 42
    dow_h = 34.0
    col_w = right_w / 7.0
    # Solid dark weekday strip with clean typography
    c.rect(right_x, dow_top, right_w, dow_h, ink)
    for col, lbl in enumerate(c.headings(DOW_SHORT)):
        cx = right_x + (col + 0.5) * col_w
        if c.weekday(col) == 6:
            c.rect(right_x + col * col_w, dow_top, col_w, dow_h, blue)
        c.text(cx, _vbaseline(dow_top + dow_h * 0.5, 10.5), lbl, 10.5, paper, font='bold', align='center', tracking=1.4)

    grid_top = dow_top + dow_h
    grid_bot = H - mb
    grid_h = grid_bot - grid_top
    row_h = grid_h / 6.0

    # Weekend subtle tint wash across full 6-row column
    for day in (5,6):
        c.rect(right_x + c.column(day)*col_w, grid_top, col_w, grid_h, c.mix(tint, paper, 0.35))

    weeks = c.weeks(m)
    rule_clr = c.mix(slate, paper, 0.45)

    for r_idx in range(6):
        ry = grid_top + r_idx * row_h
        if r_idx < len(weeks):
            wk = weeks[r_idx]
            for col in range(7):
                cell_x = right_x + col * col_w
                d_val = wk[col]
                if d_val != 0:
                    cx = cell_x + col_w * 0.5
                    cy = ry + row_h * 0.5
                    is_sun = c.weekday(col) == 6
                    is_sat = c.weekday(col) == 5
                    num_clr = blue if is_sun else (slate if is_sat else ink)
                    c.text(cell_x + 11, ry + 32, f'{d_val:02d}', 24.0, num_clr, font='bold')
                    if c.weekday(col) == 0:
                        iso_w = _iso_week_of(m, d_val)
                        c.text(cell_x + col_w - 9, ry + 18, f'W{iso_w:02d}', 8.2, slate, font='mono', align='right')
                    c.day(date(YEAR, m, d_val), cx, cy)
                else:
                    # Subtle Swiss corner tick for out-of-month cells
                    c.line(cell_x + 10, ry + 12, cell_x + 22, ry + 12, c.mix(slate, paper, 0.65), sw=0.8)
            # Clean vertical rules inside active week rows
            for col in range(1, 7):
                vx = right_x + col * col_w
                c.line(vx, ry, vx, ry + row_h, rule_clr, sw=0.7)
            c.line(right_x, ry + row_h, right_x + right_w, ry + row_h, ink if r_idx == len(weeks) - 1 else rule_clr, sw=1.1 if r_idx == len(weeks) - 1 else 0.8)
        else:
            # Unused row(s) become a single crisp NOTES band
            c.rect(right_x, ry, right_w, row_h, paper)
            if r_idx == len(weeks):
                c.text(right_x + 12, ry + 26, 'NOTES', 10.0, blue, font='bold', tracking=1.8)
            for k in range(1, 4):
                ly = ry + row_h * (k / 4.0)
                if r_idx == len(weeks) and k == 1:
                    c.line(right_x + 76, ly, right_x + right_w - 12, ly, c.mix(slate, paper, 0.60), sw=0.6)
                else:
                    c.line(right_x + 12, ly, right_x + right_w - 12, ly, c.mix(slate, paper, 0.60), sw=0.6)
            c.line(right_x, ry + row_h, right_x + right_w, ry + row_h, ink if r_idx == 5 else c.mix(slate, paper, 0.60), sw=1.4 if r_idx == 5 else 0.7)

    # Outer vertical rules for crisp Swiss closure
    c.line(right_x, grid_top, right_x, grid_bot, ink, sw=1.1)
    c.line(right_x + right_w, grid_top, right_x + right_w, grid_bot, ink, sw=1.1)


# ---------------------------------------------------------------------------
# 3. Chronicle 31 (Landscape) — Vernacular linear 31-day vertical column ribbon
# ---------------------------------------------------------------------------

def _draw_chronicle(c, m):
    W, H = c.w, c.h
    paper, ink, forest, terracotta, sand = c.colors
    ml, mr = 38.0, 38.0
    mt, mb = 38.0, 36.0
    cw = W - ml - mr
    ndays = _month_days(m)
    mname = _month_name(m).upper()

    # Top railway/timetable masthead
    c.line(ml, mt, W - mr, mt, ink, sw=2.6)
    title_str = f'{mname}  {YEAR}'
    title_size = _fit_size(c, title_str, cw * 0.64, 72.0, 'narrow', tracking_ratio=0.015)
    c.text(ml, mt + 76, title_str, title_size, ink, font='narrow', tracking=title_size * 0.015)

    # Right index fraction & subtle legend
    frac_str = f'{m:02d}/12'
    c.text(W - mr, mt + 62, frac_str, 52.0, forest, font='mono', align='right', tracking=-1.0)
    c.text(
        W - mr,
        mt + 84,
        f'LINEAR SCHEDULE   Q{(m - 1) // 3 + 1}   {ndays} DAYS   {_week_range_label(m)}',
        10.2,
        c.mix(ink, paper, 0.30),
        font='mono',
        align='right',
        tracking=1.0,
    )

    # Legend swatches on hairline divider
    bar_y = mt + 98
    c.line(ml, bar_y, W - mr, bar_y, ink, sw=1.2)
    c.rect(ml, bar_y - 3, cw * (m / 12.0), 3.0, forest)

    # Fixed 31-day pitch so every sheet in the 12-month edition aligns identically
    label_w = 0.0
    ribbon_x = ml + label_w
    ribbon_w = cw - label_w
    col_w = ribbon_w / 31.0

    wk_band_y = bar_y + 12
    wk_band_h = 26.0
    hdr_y = wk_band_y + wk_band_h
    hdr_h = 66.0
    grid_top = hdr_y + hdr_h
    notes_h = 112.0
    grid_bot = H - mb - notes_h - 16.0
    grid_h = grid_bot - grid_top

    # Compute ISO week spans across the active days
    week_spans = []
    cur_wk = None
    cur_start = None
    for d in range(1, ndays + 1):
        wk = _iso_week_of(m, d)
        if wk != cur_wk:
            if cur_wk is not None:
                week_spans.append((cur_wk, cur_start, d - 1))
            cur_wk = wk
            cur_start = d
    if cur_wk is not None:
        week_spans.append((cur_wk, cur_start, ndays))

    # Draw ISO week bracket headers
    for wk_num, d0, d1 in week_spans:
        x0 = ribbon_x + (d0 - 1) * col_w + 1.5
        x1 = ribbon_x + d1 * col_w - 1.5
        cx = (x0 + x1) * 0.5
        c.line(x0, wk_band_y + 18, x1, wk_band_y + 18, forest, sw=1.2)
        c.line(x0, wk_band_y + 13, x0, wk_band_y + 21, forest, sw=1.0)
        c.line(x1, wk_band_y + 13, x1, wk_band_y + 21, forest, sw=1.0)
        if (d1 - d0 + 1) >= 2:
            c.text(cx, wk_band_y + 12, f'W{wk_num:02d}', 9.5, forest, font='mono', align='center', tracking=0.5)
        else:
            c.text(cx, wk_band_y + 12, f'{wk_num:02d}', 8.4, forest, font='mono', align='center')

    # Vertical day columns 1..31
    wk_wash = c.mix(sand, paper, 0.50)
    sun_wash = c.mix(terracotta, paper, 0.88)
    rule_v = c.mix(sand, paper, 0.15)
    rule_h = c.mix(sand, paper, 0.35)

    for col in range(31):
        d = col + 1
        cx0 = ribbon_x + col * col_w
        cx_mid = cx0 + col_w * 0.5
        if d <= ndays:
            dow = date(YEAR, m, d).weekday()
            is_sat = dow == 5
            is_sun = dow == 6
            # Background tint for weekends
            if is_sun:
                c.rect(cx0, hdr_y, col_w, hdr_h + grid_h, sun_wash)
                c.rect(cx0, hdr_y, col_w, 5.0, terracotta)
            elif is_sat:
                c.rect(cx0, hdr_y, col_w, hdr_h + grid_h, wk_wash)
                c.rect(cx0, hdr_y, col_w, 3.0, c.mix(terracotta, paper, 0.45))

            # Day column header: weekday initial + bold narrow numeral
            dow_clr = terracotta if is_sun else (c.mix(terracotta, ink, 0.4) if is_sat else c.mix(ink, paper, 0.35))
            num_clr = terracotta if is_sun else ink
            c.text(cx_mid, hdr_y + 22, DOW_ONE[dow], 10.5, dow_clr, font='mono', align='center')
            c.text(cx_mid, hdr_y + 55, f'{d:02d}', 24.0, num_clr, font='narrow', align='center')
            # Metadata marker centered in the main day strip
            c.day(date(YEAR, m, d), cx_mid, grid_top + grid_h * 0.5)
        else:
            # Quiet hatched tail columns for 28/30-day months (preserves series pitch)
            c.rect(cx0, hdr_y, col_w, hdr_h + grid_h, c.mix(sand, paper, 0.62))
            for sy in range(int(hdr_y + 18), int(grid_bot), 22):
                c.line(cx0 + 6, sy, cx0 + col_w - 6, sy - 8, c.mix(sand, paper, 0.12), sw=0.7)

        # Vertical column divider (slightly stronger before Mondays)
        is_mon = d <= ndays and date(YEAR, m, d).weekday() == 0
        c.line(
            cx0,
            hdr_y,
            cx0,
            grid_bot,
            ink if (col == 0 or is_mon) else rule_v,
            sw=1.2 if (col == 0 or is_mon) else 0.7,
        )

    c.line(ribbon_x + ribbon_w, hdr_y, ribbon_x + ribbon_w, grid_bot, ink, sw=1.2)
    c.line(ribbon_x, hdr_y, ribbon_x + ribbon_w, hdr_y, ink, sw=1.4)
    c.line(ribbon_x, grid_top, ribbon_x + ribbon_w, grid_top, ink, sw=1.6)

    # 10 horizontal ledger lanes spanning active days (real project/schedule writing space!)
    n_lanes = 10
    lane_h = grid_h / n_lanes
    active_end_x = ribbon_x + ndays * col_w
    for k in range(1, n_lanes):
        ly = grid_top + k * lane_h
        is_major = (k == 5)
        c.line(ribbon_x, ly, active_end_x, ly, forest if is_major else rule_h, sw=1.0 if is_major else 0.7)
    c.line(ribbon_x, grid_bot, ribbon_x + ribbon_w, grid_bot, ink, sw=1.4)

    # Bottom ruled NOTES / PRIORITIES strip
    ny = grid_bot + 16.0
    c.text(ml, ny + 18, 'NOTES  /  PRIORITIES', 10.0, forest, font='mono', tracking=1.6)
    pm, nm = _prev_next(m)
    c.text(W - mr, ny + 18, f'PREV {_month_abbr(pm)}  /  NEXT {_month_abbr(nm)}', 9.2, c.mix(ink, paper, 0.42), font='mono', align='right', tracking=1.0)
    # 3 clean ruled horizontal bands split into two balanced halves
    mid_x = W * 0.5
    c.line(mid_x, ny + 30, mid_x, H - mb, rule_v, sw=0.9)
    for k in range(3):
        ly = ny + 32 + k * 27.0
        c.line(ml, ly + 22, mid_x - 20, ly + 22, rule_v, sw=0.7)
        c.line(mid_x + 20, ly + 22, W - mr, ly + 22, rule_v, sw=0.7)
    c.line(ml, H - mb, W - mr, H - mb, ink, sw=1.6)


# ---------------------------------------------------------------------------
# 4. Broadsheet (Portrait) — Double-ruled newspaper masthead + 2-col almanac
# ---------------------------------------------------------------------------

def _draw_broadsheet(c, m):
    W, H = c.w, c.h
    paper, ink, scarlet, ochre, putty = c.colors
    ml, mr = 42.0, 42.0
    mt, mb = 38.0, 38.0
    cw = W - ml - mr
    ndays = _month_days(m)
    mname = _month_name(m)

    # Classic double-rule newspaper nameplate
    c.line(ml, mt, W - mr, mt, ink, sw=3.6)
    c.line(ml, mt + 6, W - mr, mt + 6, ink, sw=1.0)

    c.text(ml, mt + 25, str(YEAR), 11.0, ink, font='mono', tracking=2.0)
    c.text(W * 0.5, mt + 25, f'ALMANAC  /  MONTH {m:02d} OF 12', 10.2, ink, font='mono', align='center', tracking=1.6)
    c.text(W - mr, mt + 25, f'Q{(m - 1) // 3 + 1}  {_week_range_label(m)}', 10.2, scarlet, font='mono', align='right', tracking=1.0)
    c.line(ml, mt + 34, W - mr, mt + 34, ink, sw=1.0)

    # Monumental Cooper slab headline + circular scarlet edition stamp
    stamp_r = 44.0
    stamp_cx = W - mr - stamp_r - 2
    stamp_cy = mt + 114.0
    avail_title_w = cw - stamp_r * 2 - 28.0
    title_size = _fit_size(c, mname, avail_title_w, 120.0, 'slab')
    title_size = min(title_size, 118.0)
    c.text(ml - 2, mt + 144.0, mname, title_size, ink, font='slab')

    # Crisp circular stamp (no fancy icons, pure typographic print mark)
    c.circle(stamp_cx, stamp_cy, stamp_r, scarlet)
    c.circle(stamp_cx, stamp_cy, stamp_r - 5.5, None, stroke=paper, sw=1.1)
    c.text(stamp_cx, _vbaseline(stamp_cy - 4, 34.0), f'{m:02d}', 34.0, paper, font='narrow', align='center')
    c.text(stamp_cx, stamp_cy + 24, _month_abbr(m), 9.5, paper, font='mono', align='center', tracking=1.4)

    # Headline closing rule
    mast_bot = mt + 168.0
    c.line(ml, mast_bot, W - mr, mast_bot, ink, sw=2.6)
    c.line(ml, mast_bot + 5, W - mr, mast_bot + 5, ink, sw=0.9)

    # Sub-banner strip with crisp weekday stats
    sub_y = mast_bot + 25
    c.text(ml, sub_y, f'{ndays} DAYS', 10.2, ink, font='mono', tracking=1.1)
    n_weekends = sum(1 for d in range(1, ndays + 1) if date(YEAR, m, d).weekday() >= 5)
    c.text(W * 0.5, sub_y, f'{ndays - n_weekends} WEEKDAYS  /  {n_weekends} WEEKEND DAYS', 9.8, c.mix(ink, paper, 0.30), font='mono', align='center', tracking=0.9)
    c.text(W - mr, sub_y, f'BEGINS {DOW_SHORT[date(YEAR, m, 1).weekday()]}', 10.2, scarlet, font='mono', align='right', tracking=1.1)
    c.line(ml, sub_y + 11, W - mr, sub_y + 11, ink, sw=1.4)

    # Two-column daily almanac writing ledger: Left = days 1..16, Right = days 17..31
    body_top = sub_y + 20
    footer_y = H - mb - 20
    body_bot = footer_y - 12
    body_h = body_bot - body_top
    col_gap = 28.0
    col_w = (cw - col_gap) * 0.5
    left_x = ml
    right_x = ml + col_w + col_gap
    row_h = body_h / 16.0  # Fixed pitch: 16 rows in every column across all months

    # Crisp central newspaper column rule
    c.line(W * 0.5, body_top, W * 0.5, body_bot, ink, sw=1.2)

    rule_row = c.mix(putty, paper, 0.18)
    ochre_wash = c.mix(ochre, paper, 0.80)
    scarlet_wash = c.mix(scarlet, paper, 0.89)

    for d in range(1, ndays + 1):
        is_left = d <= 16
        rx = left_x if is_left else right_x
        r_idx = (d - 1) if is_left else (d - 17)
        ry = body_top + r_idx * row_h
        cy = ry + row_h * 0.5
        dow = date(YEAR, m, d).weekday()
        is_sun = dow == 6
        is_sat = dow == 5
        is_mon = dow == 0

        if is_sun:
            c.rect(rx, ry + 1, col_w, row_h - 2, scarlet_wash)
            c.rect(rx, ry + 1, 5.0, row_h - 2, scarlet)
        elif is_sat:
            c.rect(rx, ry + 1, col_w, row_h - 2, ochre_wash)
            c.rect(rx, ry + 1, 4.0, row_h - 2, ochre)

        # Day numeral + weekday label
        num_clr = scarlet if is_sun else ink
        dow_clr = scarlet if is_sun else (c.mix(ink, ochre, 0.45) if is_sat else c.mix(ink, paper, 0.35))
        c.text(rx + 14, _vbaseline(cy, 25.0), f'{d:02d}', 25.0, num_clr, font='narrow')
        c.text(rx + 56, cy - 4, DOW_SHORT[dow], 10.0, dow_clr, font='mono', tracking=0.8)
        if is_mon:
            c.text(rx + 56, cy + 14, f'W{_iso_week_of(m, d):02d}', 8.8, c.mix(ink, paper, 0.42), font='mono')

        # Subtle ruled writing line baseline inside each daily cell
        c.line(rx + 96, ry + row_h - 14, rx + col_w - 6, ry + row_h - 14, c.mix(putty, paper, 0.42), sw=0.6)
        c.line(rx, ry + row_h, rx + col_w, ry + row_h, ink if is_sun else rule_row, sw=1.1 if is_sun else 0.8)

        # Day metadata centered inside the writing cell
        c.day(date(YEAR, m, d), rx + col_w * 0.5, cy)

    # Boxed Almanac Notes block in unused bottom rows of column 2 (for 28/30-day months)
    used_right = ndays - 16
    if used_right < 16:
        box_y = body_top + used_right * row_h + 6
        box_h = body_bot - box_y - 2
        if box_h > 40:
            c.rect(right_x, box_y, col_w, box_h, c.mix(putty, paper, 0.55), stroke=ink, sw=1.2)
            c.text(right_x + 12, box_y + 19, 'MEMORANDUM', 9.2, scarlet, font='mono', tracking=1.6)
            c.line(right_x + 12, box_y + 26, right_x + col_w - 12, box_y + 26, ink, sw=0.7)
            line_y = box_y + 50
            while line_y < box_y + box_h - 8:
                c.line(right_x + 12, line_y, right_x + col_w - 12, line_y, c.mix(putty, ink, 0.25), sw=0.6)
                line_y += 26

    # Double-rule broadsheet footer
    pm, nm = _prev_next(m)
    c.line(ml, footer_y - 4, W - mr, footer_y - 4, ink, sw=1.0)
    c.line(ml, footer_y, W - mr, footer_y, ink, sw=2.4)
    c.text(ml, footer_y + 16, f'PREV: {_month_name(pm).upper()}', 8.8, ink, font='mono', tracking=0.8)
    c.text(W * 0.5, footer_y + 16, f'{mname.upper()} {YEAR}', 9.0, scarlet, font='mono', align='center', tracking=1.8)
    c.text(W - mr, footer_y + 16, f'NEXT: {_month_name(nm).upper()}', 8.8, ink, font='mono', align='right', tracking=0.8)


# ---------------------------------------------------------------------------
# 5. Nocturne (Portrait) — Dark sculptural arch + luminous brass/ivory dates
# ---------------------------------------------------------------------------

def _draw_nocturne(c, m):
    W, H = c.w, c.h
    ground, ivory, brass, ash, slate = c.colors
    ml, mr = 64.0, 64.0
    mt, mb = 50.0, 48.0
    cw = W - ml - mr
    mname = _month_name(m).upper()

    # Whisper-fine top edition register
    ash_hi = c.mix(ash, ivory, 0.30)
    c.text(ml, mt + 10, str(YEAR), 10.5, brass, font='mono', tracking=3.2)
    c.text(W * 0.5, mt + 10, f'Q{(m - 1) // 3 + 1}', 10.0, ash_hi, font='mono', align='center', tracking=2.4)
    c.text(W - mr, mt + 10, f'{m:02d} / 12', 10.5, ash_hi, font='mono', align='right', tracking=1.8)
    c.line(ml, mt + 24, W - mr, mt + 24, c.mix(brass, ground, 0.55), sw=0.8)

    # Sculptural Roman arch housing a colossal Bodoni numeral
    arch_cx = W * 0.5
    arch_top = 128.0
    arch_bot = 682.0
    arch_hw = 236.0
    # Soft slate inner silhouette
    c.poly(_arch_pts(arch_cx, arch_top, arch_bot, arch_hw, segs=72), slate)
    # Outer crisp brass arch frame
    c.poly(_arch_pts(arch_cx, arch_top - 10, arch_bot, arch_hw + 10, segs=72), None, stroke=brass, sw=1.3)
    # Tiny inner brass keystone diamond at crown
    ky = arch_top - 26.0
    c.poly([(arch_cx, ky - 7), (arch_cx + 6, ky), (arch_cx, ky + 7), (arch_cx - 6, ky)], brass)

    # Monumental ivory serif month numeral floating poised inside the arch
    num_str = str(m)
    num_size = _fit_size(c, num_str, arch_hw * 1.48, 355.0, 'serif')
    num_size = min(num_size, 370.0)
    num_cy = (arch_top + arch_hw * 0.55 + arch_bot) * 0.5
    c.text(arch_cx, _vbaseline(num_cy, num_size, 0.70), num_str, num_size, ivory, font='serif', align='center')

    # Delicate brass baseline horizon under the arch
    c.line(ml, arch_bot, W - mr, arch_bot, brass, sw=1.2)
    c.circle(arch_cx - arch_hw - 10, arch_bot, 3.0, brass)
    c.circle(arch_cx + arch_hw + 10, arch_bot, 3.0, brass)

    # Wide-tracked luxury uppercase Bodoni month name below horizon
    name_y = arch_bot + 72.0
    name_trk = 10.0 if len(mname) <= 7 else 6.0
    name_size = _fit_size(c, mname, cw - 20, 42.0, 'serif', tracking_ratio=name_trk / 42.0)
    name_size = min(name_size, 42.0)
    c.text(arch_cx, name_y, mname, name_size, ivory, font='serif', align='center', tracking=name_trk)
    c.text(
        arch_cx,
        name_y + 30.0,
        f'{_month_days(m)} DAYS   /   {_week_range_label(m)}',
        10.0,
        ash_hi,
        font='mono',
        align='center',
        tracking=2.0,
    )

    # Minimal floating date matrix (open air, pure brass Sunday accents)
    gx = ml + 16.0
    gw = cw - 32.0
    col_w = gw / 7.0

    dow_y = name_y + 78.0
    for col, lbl in enumerate(c.headings(DOW_SHORT)):
        cx = gx + (col + 0.5) * col_w
        clr = brass if c.weekday(col) == 6 else ash_hi
        c.text(cx, dow_y, lbl, 9.6, clr, font='mono', align='center', tracking=1.6)
    c.line(gx, dow_y + 14, gx + gw, dow_y + 14, c.mix(ash, ground, 0.55), sw=0.8)

    grid_top = dow_y + 28.0
    footer_y = H - mb - 16.0
    grid_bot = footer_y - 34.0
    row_h = (grid_bot - grid_top) / 6.0

    weeks = c.weeks(m)
    num_s = 25.0
    for r_idx, wk in enumerate(weeks):
        cy = grid_top + (r_idx + 0.5) * row_h
        for col, d_val in enumerate(wk):
            if d_val == 0:
                continue
            cx = gx + (col + 0.5) * col_w
            is_sun = c.weekday(col) == 6
            is_sat = c.weekday(col) == 5
            clr = brass if is_sun else (c.mix(ivory, ground, 0.35) if is_sat else ivory)
            c.text(cx, _vbaseline(cy, num_s), f'{d_val:02d}', num_s, clr, font='sans', align='center')
            if is_sun:
                c.circle(cx, cy + 21.0, 2.0, brass)
            c.day(date(YEAR, m, d_val), cx, cy)
        if r_idx < len(weeks) - 1:
            c.line(gx, grid_top + (r_idx + 1) * row_h, gx + gw, grid_top + (r_idx + 1) * row_h, c.mix(slate, ground, 0.2), sw=0.6)

    # Quiet centered footer with brass divider ticks
    pm, nm = _prev_next(m)
    c.line(ml, footer_y - 10, W - mr, footer_y - 10, c.mix(brass, ground, 0.60), sw=0.7)
    c.text(ml, footer_y + 11, f'PREV  {_month_abbr(pm)}', 9.5, ash_hi, font='mono', tracking=1.6)
    c.text(arch_cx, footer_y + 11, f'{_month_abbr(m)}  {YEAR}', 9.6, brass, font='mono', align='center', tracking=2.6)
    c.text(W - mr, footer_y + 11, f'{_month_abbr(nm)}  NEXT', 9.5, ash_hi, font='mono', align='right', tracking=1.6)


# ---------------------------------------------------------------------------
# 6. Vertical Tempo (Landscape) — Rotated full-height spine + Dutch Crouwel tiles
# ---------------------------------------------------------------------------

def _draw_vertical_tempo(c, m):
    W, H = c.w, c.h
    paper, navy, coral, pewter, mist = c.colors
    ml, mr = 38.0, 38.0
    mt, mb = 36.0, 36.0
    mname = _month_name(m).upper()

    # Left vertical monumental spine
    spine_x = ml
    spine_w = 212.0
    c.rect(spine_x, mt, spine_w, H - mt - mb, mist)
    # Coral vertical accent razor bar along right edge of spine
    c.rect(spine_x + spine_w - 8, mt, 8, H - mt - mb, coral)

    # Horizontal month index top-left of spine
    c.text(spine_x + 20, mt + 36, f'{m:02d}', 34.0, coral, font='narrow')
    c.text(spine_x + spine_w - 22, mt + 34, str(YEAR), 11.5, navy, font='mono', align='right', tracking=1.6)
    c.line(spine_x + 20, mt + 48, spine_x + spine_w - 22, mt + 48, navy, sw=1.4)

    # Full-height rotated month name (-90° clockwise reads bottom-to-top)
    rot_avail_h = (H - mt - mb) - 165.0
    rot_size = _fit_size(c, mname, rot_avail_h, spine_w - 68.0, 'black', tracking_ratio=0.02)
    rot_size = min(rot_size, 134.0)
    rot_cx = spine_x + (spine_w - 8) * 0.5
    rot_cy = mt + 68.0 + rot_avail_h * 0.5
    # With -90° clockwise rotation, baseline lies to the RIGHT of glyph center by cap_h/2
    c.text(
        rot_cx + rot_size * 0.36,
        rot_cy,
        mname,
        rot_size,
        navy,
        font='black',
        align='center',
        tracking=rot_size * 0.02,
        rotate=-90,
    )

    # Bottom spine metadata
    c.line(spine_x + 20, H - mb - 52, spine_x + spine_w - 22, H - mb - 52, navy, sw=1.2)
    c.text(spine_x + 20, H - mb - 26, f'{_month_days(m)} DAYS', 10.0, navy, font='mono', tracking=1.2)
    c.text(spine_x + spine_w - 22, H - mb - 26, f'Q{(m - 1) // 3 + 1}', 10.0, coral, font='mono', align='right', tracking=1.2)

    # Main Dutch-modernist oversized date tile grid (7 cols × 6 fixed rows)
    gx = spine_x + spine_w + 26.0
    gw = W - mr - gx
    col_w = gw / 7.0

    # Bold weekday header strip
    hdr_y = mt
    hdr_h = 54.0
    for col, lbl in enumerate(c.headings(DOW_SHORT)):
        cx0 = gx + col * col_w
        is_sun = c.weekday(col) == 6
        is_sat = c.weekday(col) == 5
        bg = coral if is_sun else (c.mix(navy, pewter, 0.28) if is_sat else navy)
        c.rect(cx0, hdr_y, col_w - 2, hdr_h, bg)
        c.text(cx0 + 12, hdr_y + 24, DOW_ONE[col], 18.0, paper, font='narrow')
        c.text(cx0 + col_w - 12, hdr_y + 43, lbl, 9.8, paper, font='mono', align='right', tracking=1.0)

    grid_top = hdr_y + hdr_h + 10.0
    footer_y = H - mb - 22.0
    grid_bot = footer_y - 14.0
    grid_h = grid_bot - grid_top
    row_h = grid_h / 6.0

    weeks = c.weeks(m)
    rule_c = c.mix(pewter, paper, 0.45)

    for r_idx in range(6):
        ry = grid_top + r_idx * row_h
        for col in range(7):
            cx0 = gx + col * col_w
            cw_cell = col_w - 2
            ch_cell = row_h - 2
            d_val = weeks[r_idx][col] if r_idx < len(weeks) else 0
            is_sun = c.weekday(col) == 6
            is_sat = c.weekday(col) == 5

            if d_val != 0:
                if is_sun:
                    c.rect(cx0, ry, cw_cell, ch_cell, c.mix(coral, paper, 0.90))
                elif is_sat:
                    c.rect(cx0, ry, cw_cell, ch_cell, c.mix(mist, paper, 0.35))
                else:
                    c.rect(cx0, ry, cw_cell, ch_cell, paper)

                # Oversized crisp narrow numeral anchoring bottom-left of tile
                num_clr = coral if is_sun else (c.mix(navy, pewter, 0.35) if is_sat else navy)
                num_size = min(ch_cell * 0.72, cw_cell * 0.58)
                c.text(cx0 + 13, ry + ch_cell - 16, f'{d_val:02d}', num_size, num_clr, font='narrow')

                # Top-right ISO week stamp on Mondays + micro dot on Sundays
                if c.weekday(col) == 0:
                    c.text(cx0 + cw_cell - 10, ry + 20, f'W{_iso_week_of(m, d_val):02d}', 8.8, pewter, font='mono', align='right')
                elif is_sun:
                    c.circle(cx0 + cw_cell - 14, ry + 16, 4.0, coral)

                # Crisp hairline border framing each tile
                c.rect(cx0, ry, cw_cell, ch_cell, None, stroke=rule_c, sw=0.9)
                c.day(date(YEAR, m, d_val), cx0 + cw_cell * 0.5, ry + ch_cell * 0.5)
            else:
                # Intentional Crouwel architectural cross-hatch on empty slots
                c.rect(cx0, ry, cw_cell, ch_cell, c.mix(mist, paper, 0.50), stroke=rule_c, sw=0.7)
                step = 18.0
                d_max = cw_cell + ch_cell
                s = step
                while s < d_max:
                    x1 = cx0 + max(0.0, s - ch_cell)
                    y1 = ry + min(ch_cell, s)
                    x2 = cx0 + min(cw_cell, s)
                    y2 = ry + max(0.0, s - cw_cell)
                    c.line(x1, y1, x2, y2, c.mix(pewter, paper, 0.65), sw=0.7)
                    s += step

    # Bottom technical baseline strip
    c.line(gx, grid_bot + 1, W - mr, grid_bot + 1, navy, sw=1.2)
    c.line(gx, footer_y - 4, W - mr, footer_y - 4, navy, sw=1.4)
    pm, nm = _prev_next(m)
    c.text(gx, footer_y + 15, f'{mname}  {YEAR}   /   {_week_range_label(m)}', 9.2, navy, font='mono', tracking=1.2)
    c.text(W - mr, footer_y + 15, f'PREV {_month_abbr(pm)}  |  NEXT {_month_abbr(nm)}', 9.2, pewter, font='mono', align='right', tracking=1.0)


# ---------------------------------------------------------------------------
# 7. Color Field (Landscape) — Collectible Bauhaus poster + crisp right grid
# ---------------------------------------------------------------------------

def _draw_color_field(c, m):
    W, H = c.w, c.h
    bone, ink, orange, teal, ochre = c.colors
    ml, mr = 38.0, 38.0
    mt, mb = 38.0, 38.0
    mname = _month_name(m).upper()

    # Rotate the lead/secondary/tertiary Bauhaus colors seasonally by month
    triad = [orange, teal, ochre]
    lead = triad[(m - 1) % 3]
    sec = triad[m % 3]
    tert = triad[(m + 1) % 3]

    # Left collectible geometric art-print panel
    px, py = ml, mt
    pw = 674.0
    ph = H - mt - mb
    c.rect(px, py, pw, ph, bone, stroke=ink, sw=2.0)

    # Upper geometric color-field composition (variant cycles cleanly across 4 modes)
    art_h = ph - 172.0
    art_bot = py + art_h
    variant = (m - 1) % 4

    if variant == 0:
        # Giant lead block + bottom-right teal quarter-circle + ochre disc
        c.rect(px, py, pw * 0.62, art_h, lead)
        c.rect(px + pw * 0.62, py, pw * 0.38, art_h * 0.45, ink)
        c.rect(px + pw * 0.62, py + art_h * 0.45, pw * 0.38, art_h * 0.55, tert)
        c.poly(_sector_pts(px + pw, art_bot, pw * 0.48, 180, 270, segs=56), sec)
        c.circle(px + pw * 0.62, py + art_h * 0.45, 72.0, bone)
        c.circle(px + pw * 0.62, py + art_h * 0.45, 34.0, ink)
    elif variant == 1:
        # Split horizontal strata + towering semicircle arch
        c.rect(px, py, pw, art_h * 0.52, sec)
        c.rect(px, py + art_h * 0.52, pw, art_h * 0.48, lead)
        c.poly(_sector_pts(px + pw * 0.5, art_bot, pw * 0.42, 180, 360, segs=64), tert)
        c.circle(px + pw * 0.24, py + art_h * 0.26, 86.0, bone)
        c.rect(px + pw * 0.72, py + 44, 128, 128, ink)
    elif variant == 2:
        # Bold diagonal Bauhaus cut + counterpoised circles cleanly clear of numeral
        c.rect(px, py, pw, art_h, lead)
        c.poly([(px, art_bot), (px + pw, py), (px + pw, art_bot)], sec)
        c.poly([(px, py), (px + pw * 0.48, py), (px, py + art_h * 0.54)], ink)
        c.circle(px + pw * 0.72, py + art_h * 0.42, 98.0, tert)
        c.circle(px + pw * 0.72, py + art_h * 0.42, 40.0, bone)
    else:
        # Architectural offset column stack + crisp half disc
        c.rect(px, py, pw * 0.34, art_h, ink)
        c.rect(px + pw * 0.34, py, pw * 0.66, art_h, tert)
        c.poly(_sector_pts(px + pw * 0.34, py + art_h * 0.5, art_h * 0.38, -90, 90, segs=60), lead)
        c.rect(px + pw * 0.68, py + art_h * 0.56, pw * 0.32, art_h * 0.44, sec)
        c.circle(px + pw * 0.17, py + art_h * 0.20, 56.0, bone)

    # Monumental crisp month numeral set bold across the poster panel
    num_str = f'{m:02d}'
    num_s = _fit_size(c, num_str, pw * 0.68, art_h * 0.56, 'black', tracking_ratio=-0.04)
    # Place cleanly bottom-left of art field over a razor-crisp ink plinth or directly in high-contrast bone
    c.text(
        px + 28,
        art_bot - 28,
        num_str,
        num_s,
        bone if variant in (0, 2, 3) else ink,
        font='black',
        tracking=-num_s * 0.04,
    )

    # Bottom typography caption bar of the art panel (always high contrast bone paper)
    c.line(px, art_bot, px + pw, art_bot, ink, sw=2.4)
    title_size = _fit_size(c, mname, pw - 56, 76.0, 'narrow', tracking_ratio=0.02)
    title_size = min(title_size, 82.0)
    c.text(px + 26, art_bot + 94.0, mname, title_size, ink, font='narrow', tracking=title_size * 0.02)
    c.line(px + 26, art_bot + 114.0, px + pw - 26, art_bot + 114.0, ink, sw=1.1)
    c.text(px + 26, art_bot + 144.0, f'{YEAR}   /   EDITION {m:02d} OF 12', 11.0, ink, font='mono', tracking=1.6)
    c.circle(px + pw - 42, art_bot + 140.0, 9.0, lead)
    c.circle(px + pw - 68, art_bot + 140.0, 9.0, sec)
    c.circle(px + pw - 94, art_bot + 140.0, 9.0, tert)

    # Right side: razor-clean functional calendar block
    rx = px + pw + 34.0
    rw = W - mr - rx
    col_w = rw / 7.0

    # Top bar mirroring poster discipline (always high-contrast quarter label on black)
    c.rect(rx, py, rw, 58.0, ink)
    c.text(rx + 20, py + 39, f'{mname}  {YEAR}', 24.0, bone, font='narrow', tracking=1.4)
    q_clr = ochre if lead == teal else lead
    c.text(rx + rw - 18, py + 37, f'Q{(m - 1) // 3 + 1}', 14.0, q_clr, font='mono', align='right', tracking=1.2)

    # Weekday header labels (darken ochre slightly on bone paper for crisp legibility)
    sun_ink = c.mix(ochre, ink, 0.30) if lead == ochre else lead
    dow_y = py + 94.0
    for col, lbl in enumerate(c.headings(DOW_SHORT)):
        cx = rx + (col + 0.5) * col_w
        clr = sun_ink if c.weekday(col) == 6 else (c.mix(ink, bone, 0.42) if c.weekday(col) == 5 else ink)
        c.text(cx, dow_y, lbl, 10.5, clr, font='bold', align='center', tracking=1.2)
    c.line(rx, dow_y + 14, rx + rw, dow_y + 14, ink, sw=2.0)

    # Generous 7x6 balanced matrix
    grid_top = dow_y + 22.0
    footer_top = H - mb - 122.0
    grid_h = footer_top - grid_top
    row_h = grid_h / 6.0

    weeks = c.weeks(m)
    rule_soft = c.mix(ink, bone, 0.82)
    day1_txt = ink if lead == ochre else bone
    for r_idx in range(6):
        ry = grid_top + r_idx * row_h
        if r_idx < len(weeks):
            wk = weeks[r_idx]
            for col, d_val in enumerate(wk):
                if d_val == 0:
                    continue
                cx = rx + (col + 0.5) * col_w
                cy = ry + row_h * 0.5
                is_sun = c.weekday(col) == 6
                is_sat = c.weekday(col) == 5

                if d_val == 1:
                    # Signature Bauhaus marker dot highlighting Day 1
                    c.circle(cx, cy, min(col_w, row_h) * 0.36, lead)
                    c.text(cx, _vbaseline(cy, 29.0), str(d_val), 29.0, day1_txt, font='bold', align='center')
                else:
                    clr = sun_ink if is_sun else (c.mix(ink, bone, 0.36) if is_sat else ink)
                    c.text(cx, _vbaseline(cy, 29.0), str(d_val), 29.0, clr, font='bold', align='center')
                    if is_sun:
                        c.circle(cx, cy + 25.0, 2.8, sun_ink)

                c.day(date(YEAR, m, d_val), cx, cy)
            c.line(rx, ry + row_h, rx + rw, ry + row_h, rule_soft, sw=0.9)
        else:
            # Quiet bottom ruled notes band on 4/5-row months (label once only)
            if r_idx == len(weeks):
                c.text(rx + 6, ry + 26, 'NOTES', 9.5, sec, font='mono', tracking=1.6)
            c.line(rx, ry + row_h * 0.55, rx + rw, ry + row_h * 0.55, rule_soft, sw=0.7)
            c.line(rx, ry + row_h, rx + rw, ry + row_h, rule_soft, sw=0.7)

    # Bottom crisp index card
    c.line(rx, footer_top, rx + rw, footer_top, ink, sw=2.2)
    c.text(rx, footer_top + 32, 'DAYS', 9.5, c.mix(ink, bone, 0.48), font='mono', tracking=1.2)
    c.text(rx, footer_top + 60, str(_month_days(m)), 26.0, ink, font='narrow')

    c.text(rx + rw * 0.34, footer_top + 32, 'WEEKS', 9.5, c.mix(ink, bone, 0.48), font='mono', tracking=1.2)
    c.text(rx + rw * 0.34, footer_top + 60, _week_range_label(m), 22.0, ink, font='narrow')

    c.text(rx + rw * 0.72, footer_top + 32, 'BEGINS', 9.5, c.mix(ink, bone, 0.48), font='mono', tracking=1.2)
    c.text(rx + rw * 0.72, footer_top + 60, DOW_SHORT[date(YEAR, m, 1).weekday()], 22.0, sun_ink, font='narrow')

    pm, nm = _prev_next(m)
    c.line(rx, H - mb - 34, rx + rw, H - mb - 34, rule_soft, sw=0.9)
    c.text(rx, H - mb - 10, f'PREV  {_month_abbr(pm)} {pm:02d}', 9.5, c.mix(ink, bone, 0.42), font='mono', tracking=1.0)
    c.text(rx + rw, H - mb - 10, f'{nm:02d} {_month_abbr(nm)}  NEXT', 9.5, c.mix(ink, bone, 0.42), font='mono', align='right', tracking=1.0)
    c.line(rx, H - mb, rx + rw, H - mb, ink, sw=2.0)


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

_DRAWERS = [
    _draw_bodoni_folio,
    _draw_monolith,
    _draw_rationalist,
    _draw_chronicle,
    _draw_broadsheet,
    _draw_nocturne,
    _draw_vertical_tempo,
    _draw_color_field,
]


def draw(c, i, month):
    if not (0 <= i < len(_DRAWERS)):
        raise ValueError(f'Unknown design index: {i}')
    if not (1 <= month <= 12):
        raise ValueError(f'Invalid month: {month}')
    _DRAWERS[i](c, month)
