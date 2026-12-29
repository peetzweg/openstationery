"""Typographic ASCII art, TUI framing, and Swiss editorial IBM Plex Mono calendars for 2027."""
import calendar
from datetime import date, timedelta
import math

YEAR = 2027
LAT_RAD = math.radians(47.37)  # 47.37 N (Zurich)
NEW_MOON_DOY = 7.85            # 2027-01-07 20:24 UTC
SYNODIC_MONTH = 29.53058867

WEEKDAYS_3 = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
WEEKDAYS_2 = ('MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU')
WEEKDAYS_1 = ('M', 'T', 'W', 'T', 'F', 'S', 'S')

ASTRONOMICAL = {
    date(2027, 3, 20): 'VERNAL EQX',
    date(2027, 6, 21): 'SUMMER SOL',
    date(2027, 9, 23): 'AUTUMN EQX',
    date(2027, 12, 22): 'WINTER SOL',
}

# Three distinct palettes:
# 1. White paper / Swiss cobalt blue (light monthly with pen-note whitespace)
# 2. Dark terminal green phosphor (landscape CRT monthly)
# 3. Warm black / ivory & amber (portrait annual)
BLUE_PAPER = ('ffffff', '0a257a', '0d4bff', '6e89c4', 'dce6fb')
PHOSPHOR = ('070d09', 'd8ffe0', '32f264', '4f8a5e', '16291c')
WARM_BLACK = ('141210', 'f4efe6', 'f29e2e', '877d72', '28231e')

DESIGNS = [
    (
        'linefeed',
        'Linefeed',
        'month',
        'P',
        BLUE_PAPER,
        'An oversized month number made of shaded characters. A strip marks each weekend above an open grid with space to write.',
    ),
    (
        'phosphor',
        'Phosphor',
        'month',
        'L',
        PHOSPHOR,
        'Green type on a dark terminal. Each row charts approximate daylight at 47.37° north and the phase of the moon.',
    ),
    (
        'teletype-27',
        'Teletype 27',
        'year',
        'P',
        WARM_BLACK,
        'An amber and ivory almanac. Read the year across 53 columns or use the twelve month panels below.',
    ),
]

# Crisp 11x11 architectural Swiss-grotesk digit bitmaps for monumental ASCII typography.
DIGITS_11 = {
    '0': (
        '..#######..',
        '.#########.',
        '###.....###',
        '##.......##',
        '##.....####',
        '##....#####',
        '##...###.##',
        '##..###..##',
        '###.....###',
        '.#########.',
        '..#######..',
    ),
    '1': (
        '....####...',
        '..######...',
        '.#######...',
        '####.###...',
        '.....###...',
        '.....###...',
        '.....###...',
        '.....###...',
        '.....###...',
        '.##########',
        '.##########',
    ),
    '2': (
        '.########..',
        '##########.',
        '##......###',
        '........###',
        '.......###.',
        '.....####..',
        '...####....',
        '.####......',
        '###........',
        '###########',
        '###########',
    ),
    '3': (
        '.########..',
        '##########.',
        '##......###',
        '........###',
        '....######.',
        '....######.',
        '........###',
        '........###',
        '##......###',
        '##########.',
        '.########..',
    ),
    '4': (
        '......####.',
        '.....#####.',
        '....######.',
        '...###.###.',
        '..###..###.',
        '.###...###.',
        '###########',
        '###########',
        '.......###.',
        '.......###.',
        '.......###.',
    ),
    '5': (
        '##########.',
        '##########.',
        '###........',
        '###........',
        '#########..',
        '##########.',
        '........###',
        '........###',
        '##......###',
        '##########.',
        '.########..',
    ),
    '6': (
        '..#######..',
        '.#########.',
        '###.....##.',
        '###........',
        '##########.',
        '###########',
        '###.....###',
        '###.....###',
        '###.....###',
        '.#########.',
        '..#######..',
    ),
    '7': (
        '###########',
        '###########',
        '##.....###.',
        '......###..',
        '.....###...',
        '....###....',
        '....###....',
        '...###.....',
        '...###.....',
        '...###.....',
        '...###.....',
    ),
    '8': (
        '.########..',
        '##########.',
        '###.....###',
        '###.....###',
        '.#########.',
        '.#########.',
        '###.....###',
        '###.....###',
        '###.....###',
        '##########.',
        '.########..',
    ),
    '9': (
        '..#######..',
        '.#########.',
        '###.....###',
        '###.....###',
        '###.....###',
        '###########',
        '.##########',
        '........###',
        '.##.....###',
        '.#########.',
        '..#######..',
    ),
}

# Compact 10x9 architectural digits for annual 2027 masthead.
DIGITS_9 = {
    '0': (
        '.########.',
        '##########',
        '##......##',
        '##....####',
        '##...##.##',
        '##..##..##',
        '##......##',
        '##########',
        '.########.',
    ),
    '2': (
        '.########.',
        '##########',
        '##......##',
        '.......###',
        '.....####.',
        '...####...',
        '.####.....',
        '##########',
        '##########',
    ),
    '7': (
        '##########',
        '##########',
        '##....###.',
        '.....###..',
        '....###...',
        '...###....',
        '...###....',
        '..###.....',
        '..###.....',
    ),
}


def _fmt(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def _segs(lines):
    return ''.join(f'M{_fmt(x1)} {_fmt(y1)}L{_fmt(x2)} {_fmt(y2)}' for x1, y1, x2, y2 in lines)


def _crosses(pts, r=3.2):
    out = []
    for x, y in pts:
        out.append(f'M{_fmt(x-r)} {_fmt(y)}L{_fmt(x+r)} {_fmt(y)}M{_fmt(x)} {_fmt(y-r)}L{_fmt(x)} {_fmt(y+r)}')
    return ''.join(out)


def _daylight_bounds(d):
    """Return (sunrise_hour, sunset_hour, daylight_hours) for 2027 date d at 47.37 N."""
    doy = d.timetuple().tm_yday
    decl = math.radians(23.44) * math.sin(2.0 * math.pi * (doy - 80) / 365.0)
    cos_ha = max(-1.0, min(1.0, -math.tan(LAT_RAD) * math.tan(decl)))
    dl = (2.0 / 15.0) * math.degrees(math.acos(cos_ha))
    # Gentle equation-of-time shift (~15 min) for realistic asymmetry
    b = 2.0 * math.pi * (doy - 81) / 365.0
    eot_hr = (9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)) / 60.0
    noon = 12.25 - eot_hr
    return noon - dl / 2.0, noon + dl / 2.0, dl


def _fmt_hhmm(hours):
    mins = int(round(hours * 60))
    return f'{mins // 60:02}:{mins % 60:02}'


def _moon_phase(d):
    """Return (phase_0_to_1, two_char_block_glyph, is_peak_full_or_new)."""
    doy = d.timetuple().tm_yday
    age = ((doy - NEW_MOON_DOY) % SYNODIC_MONTH) / SYNODIC_MONTH
    prev_age = (((doy - 1) - NEW_MOON_DOY) % SYNODIC_MONTH) / SYNODIC_MONTH
    if age < 0.06 or age >= 0.94:
        glyph = '░░'
    elif age < 0.19:
        glyph = '░▐'
    elif age < 0.31:
        glyph = '░█'
    elif age < 0.44:
        glyph = '▒█'
    elif age < 0.56:
        glyph = '██'
    elif age < 0.69:
        glyph = '█▒'
    elif age < 0.81:
        glyph = '█░'
    else:
        glyph = '▌░'
    # Detect crossing 0.0 (new) or 0.5 (full)
    peak = ''
    if prev_age > 0.85 and age < 0.15:
        peak = 'N'
    elif prev_age < 0.5 <= age:
        peak = 'F'
    return age, glyph, peak


def _draw_ascii_bitmap(c, text_digits, font_map, x0, y0, size, primary, accent, shadow, phase=0.0):
    """Render batched multi-layer ASCII art numerals with date-driven density wave and shadow."""
    gap = 2
    rows_n = len(next(iter(font_map.values())))
    cols_per = len(next(iter(font_map.values()))[0])
    total_cols = len(text_digits) * cols_per + (len(text_digits) - 1) * gap
    grid = [[False] * total_cols for _ in range(rows_n)]
    for idx, ch in enumerate(text_digits):
        bmp = font_map[ch]
        off = idx * (cols_per + gap)
        for r in range(rows_n):
            for k in range(cols_per):
                if bmp[r][k] == '#':
                    grid[r][off + k] = True

    ch_step = 1.3 * size
    cw_step = 0.6 * size
    # Baseline of row 0 so top of full block aligns with y0
    y_base0 = y0 + 0.95 * size

    # Layer 1: Cast shadow (+1 col, +1 row) in subtle ASCII shade
    for r in range(rows_n):
        buf = [' '] * (total_cols + 1)
        for k in range(total_cols):
            if grid[r][k]:
                # Shadow falls at (r+1, k+1) if not occupied by foreground
                occ = (r + 1 < rows_n and k + 1 < total_cols and grid[r + 1][k + 1])
                if not occ:
                    buf[k + 1] = '░'
        line = ''.join(buf).rstrip()
        if line.strip():
            c.text(x0, y_base0 + (r + 1) * ch_step, line, size, shadow, 'mono')

    # Layer 2 & 3: Foreground split into primary ink and accent phase wave
    for r in range(rows_n):
        pri_buf = [' '] * total_cols
        acc_buf = [' '] * total_cols
        for k in range(total_cols):
            if not grid[r][k]:
                continue
            # Date-driven diagonal typographic wave across the numeral
            u = (k / max(1, total_cols - 1)) * 1.15 + (r / max(1, rows_n - 1)) * 0.75 - phase
            wave = math.sin(u * math.pi * 1.65)
            # Top-left rim highlight gets accent wave; deep core gets solid primary
            if wave > 0.58:
                acc_buf[k] = '▓' if wave < 0.85 else '█'
            elif wave > 0.30:
                acc_buf[k] = '▒'
            else:
                pri_buf[k] = '█' if wave < -0.15 else '▓'
        pri_line = ''.join(pri_buf).rstrip()
        acc_line = ''.join(acc_buf).rstrip()
        y_b = y_base0 + r * ch_step
        if pri_line.strip():
            c.text(x0, y_b, pri_line, size, primary, 'mono')
        if acc_line.strip():
            c.text(x0, y_b, acc_line, size, accent, 'mono')

    return (total_cols + 1) * cw_step, (rows_n + 1) * ch_step


# ---------------------------------------------------------------------------
# Design 0: LINEFEED (Monthly, Portrait, White paper / Blue, Pen-safe space)
# ---------------------------------------------------------------------------

def draw_linefeed(c, m):
    paper, ink, accent, secondary, tint = c.colors
    ndays = calendar.monthrange(YEAR, m)[1]
    weeks = c.weeks(m, YEAR)
    nrows = len(weeks)
    d1 = date(YEAR, m, 1)
    d_last = date(YEAR, m, ndays)
    doy1 = d1.timetuple().tm_yday
    doy2 = d_last.timetuple().tm_yday
    w_first = c.row_week(m, weeks[0])
    w_last = c.row_week(m, weeks[-1])
    wknd_cnt = sum(1 for d in range(1, ndays + 1) if date(YEAR, m, d).weekday() >= 5)

    L, R = 40.0, 960.0
    # Top masthead double rule & bottom divider
    frame_lines = [
        (L, 40, R, 40),
        (L, 376, R, 376),
    ]
    c.path(_segs(frame_lines), None, ink, 1.8)
    c.path(_segs([(L, 45, R, 45), (366, 45, 366, 376)]), None, secondary, 0.75)

    # Left masthead: Monumental ASCII-shaded month numeral (01..12)
    # Centered cleanly in [40..366] x [45..376]; wave shifts by month & start weekday
    phase = (m - 1) * 0.17 + d1.weekday() * 0.09
    _draw_ascii_bitmap(
        c, f'{m:02}', DIGITS_11,
        x0=58.0, y0=60.0, size=18.8,
        primary=ink, accent=accent, shadow=c.mix(paper, secondary, 0.42),
        phase=phase,
    )

    # Right masthead: Swiss mono title + Live 31-day ASCII cadence strip
    rx = 390.0
    rw = R - rx  # 570
    c.text(rx, 74, '2027 · EDITION 27', 11.2, secondary, 'mono')
    c.text(R, 74, f'Q{(m - 1) // 3 + 1} · {m:02}/12', 11.2, accent, 'mono', 'right')

    c.text(rx - 2, 146, calendar.month_name[m].upper(), 62, ink, 'mono', maxw=rw, tracking=-2.0)

    # Subtle TUI horizontal rule aligned flush right
    c.text(rx, 173, '─' * 61, 15.57, c.mix(paper, secondary, 0.45), 'mono', maxw=rw)

    # Live 31-day ASCII cadence strip (flush left rx to flush right R = 960)
    c.text(rx, 198, 'MONTH CADENCE', 10.2, secondary, 'mono')
    c.text(R, 198, f'DOY {doy1:03}–{doy2:03} · {ndays} DAYS', 10.2, ink, 'mono', 'right')

    cad_size = 15.57  # cw = 9.342; 61 chars = 569.9pt (exact match to rw = 570)
    cad_x = rx
    row_top = []
    row_bar_ink = []
    row_bar_acc = []
    row_bar_dim = []
    row_wd_ink = []
    row_wd_acc = []
    for k in range(1, 32):
        sep = ' ' if k < 31 else ''
        if k <= ndays:
            dt_k = date(YEAR, m, k)
            wd = dt_k.weekday()
            is_start = (wd == c.first) or (k == 1)
            row_top.append(('┬' if is_start else '─') + ('─' if k < ndays else (' ' if k < 31 else '')))
            if wd >= 5:
                row_bar_ink.append(' ' + sep)
                row_bar_acc.append('█' + sep)
                row_bar_dim.append(' ' + sep)
                row_wd_ink.append(' ' + sep)
                row_wd_acc.append(WEEKDAYS_1[wd] + sep)
            else:
                row_bar_ink.append('│' + sep)
                row_bar_acc.append(' ' + sep)
                row_bar_dim.append(' ' + sep)
                row_wd_ink.append(WEEKDAYS_1[wd] + sep)
                row_wd_acc.append(' ' + sep)
        else:
            row_top.append('·' + sep)
            row_bar_ink.append(' ' + sep)
            row_bar_acc.append(' ' + sep)
            row_bar_dim.append('░' + sep)
            row_wd_ink.append(' ' + sep)
            row_wd_acc.append(' ' + sep)

    c.text(cad_x, 223, ''.join(row_top), cad_size, secondary, 'mono')
    c.text(cad_x, 242, ''.join(row_bar_ink), cad_size, ink, 'mono')
    c.text(cad_x, 242, ''.join(row_bar_acc), cad_size, accent, 'mono')
    dim_str = ''.join(row_bar_dim)
    if dim_str.strip():
        c.text(cad_x, 242, dim_str, cad_size, c.mix(paper, secondary, 0.35), 'mono')
    c.text(cad_x, 261, ''.join(row_wd_ink), cad_size, secondary, 'mono')
    c.text(cad_x, 261, ''.join(row_wd_acc), cad_size, accent, 'mono')

    # Clean TUI 3-column summary frame at bottom of right masthead
    box_y = 290.0
    box_h = 66.0
    box_w = rw / 3.0
    c.rect(rx, box_y, rw, box_h, None, secondary, 0.8)
    c.path(_segs([(rx + box_w, box_y, rx + box_w, box_y + box_h),
                  (rx + 2 * box_w, box_y, rx + 2 * box_w, box_y + box_h)]), None, secondary, 0.65)
    cards = [
        ('ISO WEEKS', f'W{w_first:02}–W{w_last:02}', f'{nrows} ROWS'),
        ('WEEKENDS', f'{wknd_cnt:02} DAYS', 'SAT · SUN'),
        ('WEEK START', 'SUNDAY' if c.first == 6 else 'MONDAY', 'SUN–SAT' if c.first == 6 else 'MON–SUN'),
    ]
    for idx, (lbl, val, sub) in enumerate(cards):
        cx0 = rx + idx * box_w + 12
        c.text(cx0, box_y + 18, lbl, 9.2, secondary, 'mono')
        c.text(cx0, box_y + 40, val, 17.0, accent if idx == 1 else ink, 'mono')
        c.text(cx0, box_y + 56, sub, 9.2, secondary, 'mono')

    # ------------------------------------------------------------------
    # Main TUI Monthly Calendar Grid (spacious white paper for pen notes)
    # ------------------------------------------------------------------
    gutter_w = 44.0
    grid_x = L + gutter_w        # 84.0
    grid_w = R - grid_x          # 876.0
    col_w = grid_w / 7.0         # 125.143
    hdr_y = 394.0
    hdr_h = 38.0
    grid_top = hdr_y + hdr_h     # 432.0
    grid_bot = 1354.0
    row_h = (grid_bot - grid_top) / nrows

    # Weekday header bar
    c.rect(L, hdr_y, gutter_w, hdr_h, c.mix(paper, tint, 0.65))
    c.text(L + gutter_w / 2, hdr_y + 24, 'WK', 11.0, secondary, 'mono', 'center')
    for j in range(7):
        dow = c.weekday(j)
        x = grid_x + j * col_w
        is_wknd = dow >= 5
        if is_wknd:
            c.rect(x, hdr_y, col_w, hdr_h, accent)
            c.text(x + col_w / 2, hdr_y + 24.5, WEEKDAYS_3[dow], 14.0, paper, 'mono', 'center', tracking=1.0)
        else:
            c.text(x + col_w / 2, hdr_y + 24.5, WEEKDAYS_3[dow], 14.0, ink, 'mono', 'center', tracking=1.0)

    # Pre-build airy ASCII hatch lines for unoccupied cells
    hatch_size = 10.5
    hatch_color = c.mix(paper, secondary, 0.30)
    guide_color = c.mix(paper, secondary, 0.30)
    pen_guides = []

    for r, week in enumerate(weeks):
        y = grid_top + r * row_h
        iso_wk = c.row_week(m, week)
        c.text(L + gutter_w / 2, y + 26, f'{iso_wk:02}', 12.2, secondary, 'mono', 'center')

        for j, day_num in enumerate(week):
            x = grid_x + j * col_w
            if not day_num:
                # Airy ASCII character hatch for out-of-month cells
                n_lines = max(4, int((row_h - 18) / 17.5))
                start_y = y + (row_h - (n_lines - 1) * 17.5) / 2 + 4
                for li in range(n_lines):
                    pat = '· / · / · / · /' if (li + j + r) % 2 == 0 else '/ · / · / · / ·'
                    c.text(x + col_w / 2, start_y + li * 17.5, pat, hatch_size, hatch_color, 'mono', 'center')
                continue

            d = date(YEAR, m, day_num)
            is_wknd = d.weekday() >= 5
            doy = d.timetuple().tm_yday

            # Top header inside cell: crisp reversed tag for weekends & 1st, clean ink for weekdays
            if is_wknd:
                c.rect(x + 0.8, y + 0.8, col_w - 1.6, 33.0, tint)
                c.rect(x + 7, y + 6, 38, 23, accent)
                c.text(x + 26, y + 23.5, f'{day_num:02}', 17.5, paper, 'mono', 'center')
                c.text(x + col_w - 9, y + 21.5, f'{doy:03}', 9.5, accent, 'mono', 'right')
            elif day_num == 1:
                c.rect(x + 7, y + 6, 38, 23, ink)
                c.text(x + 26, y + 23.5, f'{day_num:02}', 17.5, paper, 'mono', 'center')
                c.text(x + 51, y + 22, calendar.month_abbr[m].upper(), 10.5, accent, 'mono')
                c.text(x + col_w - 9, y + 21.5, f'{doy:03}', 9.5, secondary, 'mono', 'right')
            else:
                c.text(x + 10, y + 28, f'{day_num:02}', 22.0, ink, 'mono')
                c.text(x + col_w - 9, y + 21.5, f'{doy:03}', 9.5, secondary, 'mono', 'right')

            # Subtle edge ticks / pen-note whisper rules leaving ~80% pure white paper
            # Two delicate dotted-feel short margin ticks + faint bottom-zone rules
            note_top = y + 48.0
            note_bot = y + row_h - 14.0
            span = note_bot - note_top
            if span > 65:
                for frac in (0.36, 0.72):
                    gy = note_top + span * frac
                    pen_guides.append((x + 10, gy, x + col_w - 10, gy))

            if d in ASTRONOMICAL:
                c.text(x + 10, y + row_h - 9, ASTRONOMICAL[d], 8.6, accent, 'mono')

            c.day(d, x + col_w / 2, y + row_h / 2)

    # Batch faint pen-note baselines into a single SVG path
    if pen_guides:
        c.path(_segs(pen_guides), None, guide_color, 0.5)

    # Batch grid structural lines
    strong_lines = [
        (L, hdr_y, R, hdr_y),
        (L, grid_top, R, grid_top),
        (L, grid_bot, R, grid_bot),
        (L, hdr_y, L, grid_bot),
        (R, hdr_y, R, grid_bot),
        (grid_x, hdr_y, grid_x, grid_bot),
    ]
    mid_lines = []
    for r in range(1, nrows):
        y = grid_top + r * row_h
        mid_lines.append((L, y, R, y))
    for j in range(1, 7):
        x = grid_x + j * col_w
        mid_lines.append((x, grid_top, x, grid_bot))

    c.path(_segs(mid_lines), None, secondary, 0.65)
    c.path(_segs(strong_lines), None, ink, 1.35)

    # Crisp TUI '+' registration intersections along row/column grid crossings
    junctions = [
        (grid_x + j * col_w, grid_top + r * row_h)
        for r in range(1, nrows)
        for j in range(1, 7)
    ]
    c.path(_crosses(junctions, 3.0), None, ink, 0.9)

    # Footer
    c.text(L, 1378, f'LINEFEED · 2027-{m:02}', 10.0, secondary, 'mono')
    c.text((L + R) / 2, 1378, f'{calendar.month_name[m].upper()} · {ndays} DAYS · DOY {doy1:03}–{doy2:03}', 10.0, secondary, 'mono', 'center')
    c.text(R, 1378, f'WEEK START: {"SUNDAY" if c.first == 6 else "MONDAY"}', 10.0, secondary, 'mono', 'right')


# ---------------------------------------------------------------------------
# Design 1: PHOSPHOR (Monthly, Landscape, Dark terminal green phosphor)
# ---------------------------------------------------------------------------

def draw_phosphor(c, m):
    bg, ink, accent, dim, grid = c.colors
    ndays = calendar.monthrange(YEAR, m)[1]
    weeks = c.weeks(m, YEAR)
    nrows = len(weeks)
    d1 = date(YEAR, m, 1)
    d_last = date(YEAR, m, ndays)
    doy1 = d1.timetuple().tm_yday
    doy2 = d_last.timetuple().tm_yday
    w_first = c.row_week(m, weeks[0])
    w_last = c.row_week(m, weeks[-1])

    # Compute month daylight bounds for header telemetry
    dls = [_daylight_bounds(date(YEAR, m, day)) for day in range(1, ndays + 1)]
    min_dl = min(v[2] for v in dls)
    max_dl = max(v[2] for v in dls)

    L, R = 40.0, 1374.0
    # Top TUI Header Bar (y = 36 .. 118)
    c.path(_segs([(L, 36, R, 36), (L, 41, R, 41), (L, 118, R, 118)]), None, dim, 1.0)
    c.path(_segs([(L, 36, L, 118), (R, 36, R, 118)]), None, dim, 1.0)
    # Glowing phosphor accent ticks at top corners
    c.path(_segs([(L, 36, L + 22, 36), (L, 36, L, 56), (R - 22, 36, R, 36), (R, 36, R, 56)]), None, accent, 2.0)

    c.text(L + 16, 94, f'{m:02}', 46, accent, 'mono', tracking=-1.5)
    c.text(L + 94, 94, calendar.month_name[m].upper(), 46, ink, 'mono', maxw=560, tracking=-1.2)

    # Restrained middle telemetry columns (no fake OS chrome)
    tx1, tx2 = 740.0, 972.0
    c.path(_segs([(tx1 - 18, 52, tx1 - 18, 104), (tx2 - 18, 52, tx2 - 18, 104)]), None, grid, 1.2)
    c.text(tx1, 69, f'DOY  {doy1:03}–{doy2:03}', 11.5, dim, 'mono')
    c.text(tx1, 92, f'DAYS {ndays:02} · Q{(m - 1) // 3 + 1}', 11.5, ink, 'mono')
    c.text(tx2, 69, f'DAYLIGHT 47°N  {_fmt_hhmm(min_dl)}–{_fmt_hhmm(max_dl)}', 11.5, dim, 'mono')
    c.text(tx2, 92, f'WEEKS W{w_first:02}–W{w_last:02} · {"SUN–SAT" if c.first == 6 else "MON–SUN"}', 11.5, ink, 'mono')

    c.text(R - 16, 94, '2027', 46, accent, 'mono', 'right', tracking=-1.5)

    # ------------------------------------------------------------------
    # Left Panel: 24-Hour ASCII Daylight & Lunar Topography (x = 40..478)
    # ------------------------------------------------------------------
    px0, px1 = 40.0, 478.0
    py0, py1 = 134.0, 922.0
    c.rect(px0, py0, px1 - px0, py1 - py0, None, dim, 1.0)
    c.rect(px0, py0, px1 - px0, 32.0, grid)
    c.text(px0 + 12, py0 + 21, 'SOLAR / LUNAR TOPOGRAPHY · 47°N', 11.0, accent, 'mono')
    c.text(px1 - 12, py0 + 21, f'{ndays}D', 11.0, ink, 'mono', 'right')

    # Column ruler aligned to exact character grid of the 32-col solar bar
    topo_x = px0 + 14.0
    topo_size = 12.6
    topo_cw = 0.6 * topo_size  # 7.56
    cols_h = 32                # 32 columns = 45 min per char
    wave_x = topo_x + 5 * topo_cw
    moon_x = wave_x + (cols_h + 2) * topo_cw

    ruler_y = py0 + 50.0
    c.text(topo_x, ruler_y, 'DAY', 10.8, dim, 'mono')
    c.text(wave_x, ruler_y, '00', 10.8, dim, 'mono', 'left')
    c.text(wave_x + 8 * topo_cw, ruler_y, '06', 10.8, dim, 'mono', 'center')
    c.text(wave_x + 16 * topo_cw, ruler_y, '12', 10.8, accent, 'mono', 'center')
    c.text(wave_x + 24 * topo_cw, ruler_y, '18', 10.8, dim, 'mono', 'center')
    c.text(wave_x + 32 * topo_cw, ruler_y, '24', 10.8, dim, 'mono', 'right')
    c.text(moon_x, ruler_y, 'MOON', 10.8, dim, 'mono')
    c.path(_segs([(px0 + 10, py0 + 58, px1 - 10, py0 + 58)]), None, grid, 1.0)

    # 31-slot vertical cadence ending cleanly at y = 866 (22pt above legend rule at 888)
    row_top0 = py0 + 76.0
    row_step = 21.8

    for day_num in range(1, ndays + 1):
        d = date(YEAR, m, day_num)
        sr, ss, dl = dls[day_num - 1]
        _, moon_g, peak = _moon_phase(d)
        is_wknd = d.weekday() >= 5
        wd_ch = WEEKDAYS_1[d.weekday()]
        yr = row_top0 + (day_num - 1) * row_step

        # Left day tag (e.g. '01F' — doesn't duplicate bare NUMBER labels)
        tag = f'{day_num:02}{wd_ch}'
        c.text(topo_x, yr, tag, topo_size, accent if is_wknd else dim, 'mono')

        # Build 3 color-batched ASCII density layers for the 32-col solar bar
        buf_dim = [' '] * cols_h
        buf_acc = [' '] * cols_h
        buf_ink = [' '] * cols_h
        for k in range(cols_h):
            hr = (k + 0.5) * 24.0 / cols_h
            # Distance inside daylight (>0 inside, <0 night)
            dist = min(hr - sr, ss - hr)
            if dist < -1.15:
                buf_dim[k] = '·'
            elif dist < -0.50:
                buf_dim[k] = '░'
            elif dist < 0.0:
                buf_dim[k] = '▒'
            elif dist < 1.15:
                if is_wknd:
                    buf_ink[k] = '▓'
                else:
                    buf_acc[k] = '▓'
            else:
                if is_wknd:
                    buf_ink[k] = '█'
                else:
                    buf_acc[k] = '█'

        s_dim = ''.join(buf_dim).rstrip()
        s_acc = ''.join(buf_acc).rstrip()
        s_ink = ''.join(buf_ink).rstrip()
        if s_dim.strip():
            c.text(wave_x, yr, s_dim, topo_size, c.mix(bg, dim, 0.72), 'mono')
        if s_acc.strip():
            c.text(wave_x, yr, s_acc, topo_size, accent, 'mono')
        if s_ink.strip():
            c.text(wave_x, yr, s_ink, topo_size, ink, 'mono')

        # Right lunar phase indicator
        m_col = ink if moon_g == '██' else (accent if peak else dim)
        c.text(moon_x, yr, moon_g + (peak if peak else ''), topo_size, m_col, 'mono')

    # Subtle marker for empty trailing rows in <31-day months
    if ndays < 31:
        for extra in range(ndays, 31):
            yr = row_top0 + extra * row_step
            c.text(topo_x, yr, '───', topo_size, grid, 'mono')
            c.text(wave_x, yr, '·' * cols_h, topo_size, grid, 'mono')
            c.text(moon_x, yr, '──', topo_size, grid, 'mono')

    # Bottom legend inside topography panel (clear 22pt margin below row 31)
    c.path(_segs([(px0 + 10, py1 - 34, px1 - 10, py1 - 34)]), None, grid, 0.9)
    c.text(px0 + 14, py1 - 13, '· NIGHT   ░▒ TWILIGHT   ▓█ DAYLIGHT   ██ FULL', 9.2, dim, 'mono')

    # ------------------------------------------------------------------
    # Right Panel: TUI Monthly Calendar Grid (x = 502 .. 1374)
    # ------------------------------------------------------------------
    gx0 = 502.0
    gutter_w = 52.0
    grid_x = gx0 + gutter_w      # 554.0
    grid_w = R - grid_x          # 820.0
    col_w = grid_w / 7.0         # 117.143
    hdr_y = py0                  # 134.0
    hdr_h = 38.0
    grid_top = hdr_y + hdr_h     # 172.0
    grid_bot = py1               # 922.0
    row_h = (grid_bot - grid_top) / nrows

    # Weekday Header Strip
    c.rect(gx0, hdr_y, gutter_w, hdr_h, grid)
    c.text(gx0 + gutter_w / 2, hdr_y + 24, 'WK', 11.2, dim, 'mono', 'center')
    for j in range(7):
        dow = c.weekday(j)
        x = grid_x + j * col_w
        is_wknd = dow >= 5
        if is_wknd:
            c.rect(x, hdr_y, col_w, hdr_h, accent)
            c.text(x + col_w / 2, hdr_y + 24.5, WEEKDAYS_3[dow], 14.0, bg, 'mono', 'center', tracking=1.0)
        else:
            c.rect(x, hdr_y, col_w, hdr_h, grid)
            c.text(x + col_w / 2, hdr_y + 24.5, WEEKDAYS_3[dow], 14.0, ink, 'mono', 'center', tracking=1.0)

    num_size = 42.0 if nrows == 5 else 35.0
    num_dy = 56.0 if nrows == 5 else 48.0
    empty_col = c.mix(bg, dim, 0.52)

    for r, week in enumerate(weeks):
        y = grid_top + r * row_h
        iso_wk = c.row_week(m, week)
        c.text(gx0 + gutter_w / 2, y + 30, f'W{iso_wk:02}', 12.0, dim, 'mono', 'center')

        for j, day_num in enumerate(week):
            x = grid_x + j * col_w
            if not day_num:
                # Quiet phosphor raster dots in unoccupied slots
                n_lines = 5 if nrows == 5 else 4
                step_l = (row_h - 24) / max(1, n_lines - 1)
                for li in range(n_lines):
                    c.text(x + col_w / 2, y + 18 + li * step_l, '· · · · · · ·', 10.2, empty_col, 'mono', 'center')
                continue

            d = date(YEAR, m, day_num)
            is_wknd = d.weekday() >= 5
            doy = d.timetuple().tm_yday
            sr, ss, dl = dls[day_num - 1]

            if is_wknd:
                c.rect(x + 0.8, y + 0.8, col_w - 1.6, row_h - 1.6, grid)
                c.rect(x + 0.8, y + 0.8, col_w - 1.6, 3.5, accent)

            # Monumental IBM Plex Mono date numeral
            c.text(x + 12, y + num_dy, f'{day_num:02}', num_size, accent if is_wknd else ink, 'mono', tracking=-1.5)

            # Top-right restrained DOY / month-start tag
            if day_num == 1:
                c.text(x + col_w - 10, y + 21, calendar.month_abbr[m].upper(), 10.5, accent, 'mono', 'right')
                c.text(x + col_w - 10, y + 35, f'{doy:03}', 9.2, dim, 'mono', 'right')
            else:
                c.text(x + col_w - 10, y + 21, f'{doy:03}', 9.5, dim, 'mono', 'right')

            if d in ASTRONOMICAL:
                c.text(x + 12, y + row_h - 28, ASTRONOMICAL[d], 8.6, accent, 'mono')

            # Restrained 1-line ASCII daylight window bar (12 slots = 2h each across 00..24h)
            bg_ch, fg_ch = [], []
            for slot in range(12):
                h_mid = (slot + 0.5) * 2.0
                if sr <= h_mid <= ss:
                    bg_ch.append(' ')
                    fg_ch.append('▓')
                else:
                    bg_ch.append('─')
                    fg_ch.append(' ')
            bar_y = y + row_h - 11
            c.text(x + 12, bar_y, ''.join(bg_ch), 8.6, c.mix(bg, dim, 0.65), 'mono')
            c.text(x + 12, bar_y, ''.join(fg_ch), 8.6, accent if is_wknd else dim, 'mono')
            c.text(x + col_w - 10, bar_y, _fmt_hhmm(dl), 8.4, dim, 'mono', 'right')

            c.day(d, x + col_w / 2, y + row_h / 2)

    # Batch TUI grid rules
    outer_lines = [
        (gx0, hdr_y, R, hdr_y),
        (gx0, grid_top, R, grid_top),
        (gx0, grid_bot, R, grid_bot),
        (gx0, hdr_y, gx0, grid_bot),
        (grid_x, hdr_y, grid_x, grid_bot),
        (R, hdr_y, R, grid_bot),
    ]
    inner_lines = []
    for r in range(1, nrows):
        y = grid_top + r * row_h
        inner_lines.append((gx0, y, R, y))
    for j in range(1, 7):
        x = grid_x + j * col_w
        inner_lines.append((x, grid_top, x, grid_bot))

    c.path(_segs(inner_lines), None, c.mix(bg, dim, 0.65), 0.75)
    c.path(_segs(outer_lines), None, dim, 1.15)
    junctions = [
        (grid_x + j * col_w, grid_top + r * row_h)
        for r in range(1, nrows)
        for j in range(1, 7)
    ]
    c.path(_crosses(junctions, 3.2), None, accent, 0.9)

    # Bottom status footer
    c.path(_segs([(L, 938, R, 938)]), None, dim, 0.85)
    c.text(L, 958, f'PHOSPHOR · 2027-{m:02}', 10.5, dim, 'mono')
    c.text((L + R) / 2, 958, 'LAT 47.37°N SOLAR ENVELOPE · SYNODIC LUNATION 29.53D', 10.5, dim, 'mono', 'center')
    c.text(R, 958, f'WEEK START: {"SUNDAY" if c.first == 6 else "MONDAY"}', 10.5, accent, 'mono', 'right')


# ---------------------------------------------------------------------------
# Design 2: TELETYPE 27 (Annual, Portrait, Warm Black)
# ---------------------------------------------------------------------------

def draw_teletype(c):
    bg, ink, accent, dim, panel = c.colors
    L, R = 38.0, 962.0
    W_LIVE = R - L  # 924.0

    # Top double rule
    c.path(_segs([(L, 38, R, 38)]), None, ink, 1.8)
    c.path(_segs([(L, 43, R, 43)]), None, dim, 0.7)

    # Left masthead: Monumental ASCII-art '2027' (aligned flush with header box bottom)
    _, art_h = _draw_ascii_bitmap(
        c, '2027', DIGITS_9,
        x0=L + 2, y0=54.0, size=12.8,
        primary=ink, accent=accent, shadow=c.mix(bg, dim, 0.45),
        phase=0.22,
    )

    # Right masthead: TUI Annual Almanac Telemetry Frame
    tx0 = 438.0
    tw = R - tx0  # 524.0
    ty0, th = 54.0, 150.0
    c.rect(tx0, ty0, tw, th, None, dim, 0.85)
    c.rect(tx0, ty0, tw, 24.0, panel)
    c.text(tx0 + 12, ty0 + 16.5, 'ANNUAL TELETYPE · EDITION 27', 10.5, accent, 'mono')
    c.text(R - 12, ty0 + 16.5, '365D / 52W+1', 10.5, ink, 'mono', 'right')

    rows_meta = [
        ('SPAN', '01 JAN — 31 DEC 2027', ink),
        ('WEEKEND', '104 DAYS · SAT + SUN', accent),
        ('ORDER', 'SUNDAY FIRST (SUN–SAT)' if c.first == 6 else 'MONDAY FIRST (MON–SUN)', ink),
        ('SOLAR', 'MAR 20 · JUN 21 · SEP 23 · DEC 22', accent),
    ]
    for idx, (k_lbl, v_lbl, v_col) in enumerate(rows_meta):
        ry = ty0 + 48 + idx * 26.5
        c.text(tx0 + 14, ry, k_lbl, 10.5, dim, 'mono')
        c.text(tx0 + 104, ry, '│', 10.5, panel, 'mono')
        c.text(tx0 + 122, ry, v_lbl, 11.2, v_col, 'mono')

    # ------------------------------------------------------------------
    # Full-Width 53-Week x 7-Day ASCII Year Cadence Matrix (y = 216..354)
    # ------------------------------------------------------------------
    my0 = 216.0
    c.path(_segs([(L, my0, R, my0)]), None, dim, 0.75)

    jan1 = date(YEAR, 1, 1)
    anchor = jan1 - timedelta(days=c.column(jan1.weekday()))
    # 53 week columns; 3 chars per week ('██ ') at size=9.35 -> cw=5.61, 158 chars = 886.4pt
    n_wk_cols = 53
    mat_x = L + 34.0            # 72.0
    mat_size = 9.35             # cw = 5.61, ch = 12.15
    mat_cw = 0.6 * mat_size     # 5.61
    wk_pitch = 3 * mat_cw       # 16.83pt per week -> 53 * 16.83 - 5.61 = 886.4pt (flush to 958.4!)
    mat_row_top = my0 + 34.0
    mat_row_step = 12.3

    # Month start headers aligned above exact week column where each month begins
    tick_segs = []
    for m in range(1, 13):
        first_d = date(YEAR, m, 1)
        wk_idx = (first_d - anchor).days // 7
        mx = mat_x + wk_idx * wk_pitch
        c.text(mx, my0 + 15.5, calendar.month_abbr[m].upper(), 9.2, accent if m % 2 else ink, 'mono')
        tick_segs.append((mx + 2, my0 + 18.5, mx + 2, my0 + 23.5))
    c.path(_segs(tick_segs), None, dim, 0.8)

    # 7 weekday rows (batched per row per color, crisp spacing between every week & weekday!)
    odd_col = c.mix(bg, ink, 0.56)
    even_col = c.mix(bg, dim, 0.72)
    for row_i in range(7):
        dow = c.weekday(row_i)
        ry = mat_row_top + row_i * mat_row_step
        c.text(L + 4, ry + 0.5, WEEKDAYS_2[dow], 9.0, accent if dow >= 5 else dim, 'mono')

        b_ink = ['   '] * n_wk_cols
        b_acc = ['   '] * n_wk_cols
        b_odd = ['   '] * n_wk_cols
        b_evn = ['   '] * n_wk_cols

        for w_idx in range(n_wk_cols):
            d = anchor + timedelta(days=w_idx * 7 + row_i)
            if d.year != YEAR:
                continue
            if d in ASTRONOMICAL:
                b_ink[w_idx] = '██ '
            elif d.day == 1:
                b_ink[w_idx] = '█▌ '
            elif d.weekday() >= 5:
                b_acc[w_idx] = '▓▓ '
            elif d.month % 2 == 1:
                b_odd[w_idx] = '▒▒ '
            else:
                b_evn[w_idx] = '░░ '

        for buf, col in ((b_evn, even_col), (b_odd, odd_col), (b_acc, accent), (b_ink, ink)):
            s = ''.join(buf).rstrip()
            if s.strip():
                c.text(mat_x, ry, s, mat_size, col, 'mono')

    # Bottom cadence ruler (row 1: week numbers, row 2: clean non-overlapping legend)
    ruler_y = mat_row_top + 6 * mat_row_step + 14.5
    for w_idx in (0, 9, 19, 29, 39, 49, 52):
        wx = mat_x + w_idx * wk_pitch
        c.text(wx, ruler_y, f'W{w_idx + 1:02}', 8.2, dim, 'mono')
    c.text(L + 4, ruler_y + 13.5, '53-WEEK CADENCE', 8.2, dim, 'mono')
    c.text(R, ruler_y + 13.5, '█ 1ST / SOLAR   ▓ WEEKEND   ▒░ MONTH PARITY', 8.4, dim, 'mono', 'right')
    c.path(_segs([(L, 360, R, 360)]), None, ink, 1.1)

    # ------------------------------------------------------------------
    # Main 3 x 4 TUI Annual Calendar Panels (y = 372 .. 1352)
    # ------------------------------------------------------------------
    cols_p, rows_p = 3, 4
    gap_x, gap_y = 21.0, 17.5
    pw = (W_LIVE - (cols_p - 1) * gap_x) / cols_p  # 294.0
    ph = (1352.0 - 372.0 - (rows_p - 1) * gap_y) / rows_p  # 231.875

    panel_borders = []
    panel_rules = []
    corner_ticks = []
    empty_dot_col = c.mix(bg, dim, 0.36)

    for m in range(1, 13):
        mc = (m - 1) % cols_p
        mr = (m - 1) // cols_p
        px = L + mc * (pw + gap_x)
        py = 372.0 + mr * (ph + gap_y)

        ndays = calendar.monthrange(YEAR, m)[1]
        weeks = c.weeks(m, YEAR)
        doy1 = date(YEAR, m, 1).timetuple().tm_yday
        doy2 = date(YEAR, m, ndays).timetuple().tm_yday
        wknd_cnt = sum(1 for d in range(1, ndays + 1) if date(YEAR, m, d).weekday() >= 5)

        # Panel frame & recessed title bar
        c.rect(px, py, pw, 28.0, panel)
        panel_borders.extend([
            (px, py, px + pw, py),
            (px, py + ph, px + pw, py + ph),
            (px, py, px, py + ph),
            (px + pw, py, px + pw, py + ph),
        ])
        # Subtle bright corner brackets on top-left and top-right of each TUI panel
        corner_ticks.extend([
            (px, py, px + 9, py), (px, py, px, py + 9),
            (px + pw - 9, py, px + pw, py), (px + pw, py, px + pw, py + 9),
        ])

        # Month header
        c.text(px + 10, py + 19, f'{m:02}', 13.5, accent, 'mono')
        c.text(px + 34, py + 19, calendar.month_name[m].upper(), 13.5, ink, 'mono')
        c.text(px + pw - 10, py + 18.5, f'{ndays:02}D', 10.2, dim, 'mono', 'right')

        # Weekday header row & ISO week gutter
        wk_cx = px + 23.0
        div_x = px + 44.0
        day_x0 = px + 48.0
        col_w = (pw - 56.0) / 7.0  # 34.0

        c.text(wk_cx, py + 45, 'WK', 9.2, dim, 'mono', 'center')
        for j in range(7):
            dow = c.weekday(j)
            cx = day_x0 + (j + 0.5) * col_w
            c.text(cx, py + 45, WEEKDAYS_2[dow], 10.0, accent if dow >= 5 else dim, 'mono', 'center')

        panel_rules.extend([
            (px, py + 28, px + pw, py + 28),
            (px + 6, py + 53, px + pw - 6, py + 53),
            (div_x, py + 31, div_x, py + ph - 22),
            (px + 6, py + ph - 21, px + pw - 6, py + ph - 21),
        ])

        # Fixed 6-row cadence inside every month panel for Swiss alignment
        row_y0 = py + 71.0
        row_step = 24.8
        astro_in_m = None
        for r in range(6):
            ry = row_y0 + r * row_step
            if r >= len(weeks):
                c.text(wk_cx, ry + 3, '──', 8.5, empty_dot_col, 'mono', 'center')
                continue
            week = weeks[r]
            iso_wk = c.row_week(m, week)
            c.text(wk_cx, ry + 3.5, f'{iso_wk:02}', 9.6, dim, 'mono', 'center')

            for j, day_num in enumerate(week):
                cx = day_x0 + (j + 0.5) * col_w
                if not day_num:
                    c.text(cx, ry + 3.5, '··', 9.5, empty_dot_col, 'mono', 'center')
                    continue
                d = date(YEAR, m, day_num)
                is_wknd = d.weekday() >= 5
                if d in ASTRONOMICAL:
                    astro_in_m = (day_num, ASTRONOMICAL[d])

                if day_num == 1:
                    c.rect(cx - 12.5, ry - 9.8, 25.0, 18.0, ink)
                    num_col = bg
                elif d in ASTRONOMICAL:
                    c.rect(cx - 12.5, ry - 9.8, 25.0, 18.0, panel, accent, 1.0)
                    num_col = accent
                elif is_wknd:
                    c.rect(cx - 12.5, ry - 9.8, 25.0, 18.0, panel)
                    num_col = accent
                else:
                    num_col = ink

                c.text(cx, ry + 4.0, f'{day_num:02}', 13.6, num_col, 'mono', 'center')
                c.day(d, cx, ry)

        # Panel bottom footer
        c.text(px + 10, py + ph - 7.5, f'DOY {doy1:03}–{doy2:03}', 8.6, dim, 'mono')
        if astro_in_m:
            c.text(px + pw - 10, py + ph - 7.5, f'{astro_in_m[0]:02} {astro_in_m[1]}', 8.6, accent, 'mono', 'right')
        else:
            c.text(px + pw - 10, py + ph - 7.5, f'Q{(m - 1) // 3 + 1} · {wknd_cnt} WKND', 8.6, dim, 'mono', 'right')

    # Batch all panel borders & interior rules
    c.path(_segs(panel_rules), None, c.mix(bg, dim, 0.55), 0.65)
    c.path(_segs(panel_borders), None, dim, 0.85)
    c.path(_segs(corner_ticks), None, accent, 1.35)

    # Bottom sheet footer
    c.path(_segs([(L, 1364, R, 1364)]), None, dim, 0.75)
    c.text(L, 1381, 'TELETYPE 27 · 2027 ANNUAL ALMANAC', 10.0, dim, 'mono')
    c.text((L + R) / 2, 1381, '365 DAYS · 52 WEEKS + 1', 10.0, dim, 'mono', 'center')
    c.text(R, 1381, f'WEEK START: {"SUNDAY" if c.first == 6 else "MONDAY"}', 10.0, accent, 'mono', 'right')


def draw(c, i, month):
    if i == 0:
        draw_linefeed(c, month)
    elif i == 1:
        draw_phosphor(c, month)
    else:
        draw_teletype(c)

    # Replace the three dense stipple glyphs with a six-row pixel screen.
    # Small squares repeat cleanly at press size and avoid thousands of Beziers per line.
    from engine import shape
    for char,side in zip('░▒▓',(79,133,173)):
        glyphs,_,_=shape('mono',char)
        key='g-mono-'+str(glyphs[0][0])
        if key in c.defs:
            c.defs[key]=''.join(f'M{x-side//2} {y-side//2}h{side}v{side}h-{side}Z'
                                for x in (100,300,500) for y in range(-225,900,210))
