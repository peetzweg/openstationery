"""Paper terminals: restrained white-paper monospace ASCII/TUI calendars for 2027."""
import calendar
from datetime import date, timedelta

YEAR = 2027
WEEKDAYS_3 = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')
WEEKDAYS_2 = ('MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU')
WEEKDAYS_1 = ('M', 'T', 'W', 'T', 'F', 'S', 'S')

# Four white-paper palettes:
# 1. Single-cobalt on white
# 2. Charcoal black + vermilion typewriter-ribbon accent on white
# 3. Archival black on white (portrait annual)
# 4. Graphite black on white (landscape annual)
COBALT = ('ffffff', '0b38b5', '0b38b5', '6f8fde', 'eef3ff')
RIBBON = ('ffffff', '141312', 'cf3017', '7d7a74', 'f8eeeb')
INK_1 = ('ffffff', '121212', '121212', '7a7a77', 'f1f1ef')
INK_2 = ('ffffff', '141413', '141413', '767672', 'f2f2f0')

DESIGNS = [
    (
        'carriage',
        'Carriage',
        'month',
        'P',
        COBALT,
        'Single cobalt ink on white paper. A typewriter-density month numeral tops an open ASCII box grid and a dot-ruled notes tray.',
    ),
    (
        'tabstop',
        'Tabstop',
        'month',
        'L',
        RIBBON,
        'Two-color typewriter ribbon layout. Half-month writing lines sit beside an ASCII week map and a full-height dot-grid notes column.',
    ),
    (
        'fanfold',
        'Fanfold',
        'year',
        'P',
        INK_1,
        'Twelve continuous month columns in black ink, stepped to their true lengths with dynamic week-start dividers and open daily boxes.',
    ),
    (
        'telegrid',
        'Telegrid',
        'year',
        'L',
        INK_2,
        'Twelve ASCII-framed month windows with whisper dot shadows, tucked date numerals for open writing, and a 53-week cadence strip.',
    ),
]

# Bold 11x11 Swiss-grotesk numeral bitmaps (3-char stems) for crisp ASCII density sculpture.
DIGITS_11 = {
    '0': (
        '..#######..',
        '.#########.',
        '####...####',
        '###.....###',
        '###....####',
        '###...#####',
        '###..###.##',
        '###.....###',
        '####...####',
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
        '###.....###',
        '........###',
        '.......###.',
        '.....####..',
        '...#####...',
        '.#####.....',
        '####.......',
        '###########',
        '###########',
    ),
    '3': (
        '.########..',
        '##########.',
        '###.....###',
        '........###',
        '....######.',
        '....######.',
        '........###',
        '........###',
        '###.....###',
        '##########.',
        '.########..',
    ),
    '4': (
        '.....#####.',
        '....######.',
        '...#######.',
        '..####.###.',
        '.###...###.',
        '###....###.',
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
        '###.....###',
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
        '###....###.',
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

# Open inline architectural ASCII '2027' (9 rows x 42 chars) for Fanfold.
ASCII_2027_INLINE = (
    '+-------+  +-------+  +-------+  +-------+',
    '|///////|  |///////|  |///////|  |///////|',
    '+----+//|  |//+-+//|  +----+//|  +----+//|',
    '     |//|  |//| |//|       |//|       |//|',
    '+----+//|  |//| |//|  +----+//|      |//| ',
    '|///////|  |//| |//|  |///////|     |//|  ',
    '|//+----+  |//+-+//|  |//+----+    |//|   ',
    '|///////|  |///////|  |///////|    |//|   ',
    '+-------+  +-------+  +-------+    +--+   ',
)

# Clean rectilinear horizontal-ruled ASCII '2027' (7 rows x 38 chars) for Telegrid.
ASCII_2027_SCAN = (
    '+======+  +======+  +======+  +======+',
    '      ||  ||   /||        ||       // ',
    '     //   ||  / ||       //       //  ',
    '+=====+   || /  ||  +=====+      //   ',
    '||        ||/   ||  ||          //    ',
    '||        ||    ||  ||         //     ',
    '+======+  +======+  +======+   +==+   ',
)

# Exact IBM Plex Mono vertical center offset for '+', '-', '=', '|'.
MID_Y = 0.305


def _fmt(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def _segs(lines):
    return ''.join(f'M{_fmt(x1)} {_fmt(y1)}L{_fmt(x2)} {_fmt(y2)}' for x1, y1, x2, y2 in lines)


def _crosses(pts, r=2.6):
    out = []
    for x, y in pts:
        out.append(f'M{_fmt(x - r)} {_fmt(y)}L{_fmt(x + r)} {_fmt(y)}M{_fmt(x)} {_fmt(y - r)}L{_fmt(x)} {_fmt(y + r)}')
    return ''.join(out)


def _mono_mid(c, x, y_mid, text, size, color, align='left'):
    """Draw pure-ASCII mono text vertically centered on y_mid for box chars."""
    c.text(x, y_mid + MID_Y * size, text, size, color, 'mono', align)


def _ascii_numeral_sculpture(c, digits, x0, y0, size, ink, mid, shadow):
    """Render bold pure-ASCII density-contoured numerals (# = + :) with cast dot shadow."""
    gap = 2
    rows_n = len(DIGITS_11['0'])
    cols_p = len(DIGITS_11['0'][0])
    total_cols = len(digits) * cols_p + (len(digits) - 1) * gap
    grid = [[False] * total_cols for _ in range(rows_n)]
    for idx, ch in enumerate(digits):
        bmp = DIGITS_11[ch]
        off = idx * (cols_p + gap)
        for r in range(rows_n):
            for k in range(cols_p):
                if bmp[r][k] == '#':
                    grid[r][off + k] = True

    row_step = 1.16 * size
    y_base0 = y0 + 0.80 * size

    # Layer 1: cast dot shadow (+1 col, +1 row) where foreground is absent.
    for r in range(rows_n):
        buf = [' '] * (total_cols + 1)
        for k in range(total_cols):
            if grid[r][k]:
                occ = (r + 1 < rows_n and k + 1 < total_cols and grid[r + 1][k + 1])
                if not occ:
                    buf[k + 1] = ':'
        s = ''.join(buf).rstrip()
        if s.strip():
            c.text(x0, y_base0 + (r + 1) * row_step, s, size, shadow, 'mono')

    # Layer 2: strong sculptural foreground split into core (ink) and rim bevel (mid).
    for r in range(rows_n):
        hi = [' '] * total_cols
        lo = [' '] * total_cols
        for k in range(total_cols):
            if not grid[r][k]:
                continue
            n_up = r > 0 and grid[r - 1][k]
            n_dn = r + 1 < rows_n and grid[r + 1][k]
            n_lt = k > 0 and grid[r][k - 1]
            n_rt = k + 1 < total_cols and grid[r][k + 1]
            nbrs = int(n_up) + int(n_dn) + int(n_lt) + int(n_rt)
            if nbrs == 4:
                hi[k] = '#'
            elif nbrs == 3:
                if not n_dn or not n_rt:
                    hi[k] = '#' if (r + k) % 2 == 0 else '='
                else:
                    hi[k] = '=' if (n_lt and n_rt) else '+'
            else:
                lo[k] = '+' if (n_up or n_dn) and (n_lt or n_rt) else '='
        y_b = y_base0 + r * row_step
        s_lo = ''.join(lo).rstrip()
        s_hi = ''.join(hi).rstrip()
        if s_lo.strip():
            c.text(x0, y_b, s_lo, size, mid, 'mono')
        if s_hi.strip():
            c.text(x0, y_b, s_hi, size, ink, 'mono')


# ---------------------------------------------------------------------------
# Design 0: CARRIAGE (Monthly, Portrait 1000x1414, Single-Cobalt on White)
# ---------------------------------------------------------------------------

def draw_carriage(c, m):
    paper, ink, _, mid, tint = c.colors
    ndays = calendar.monthrange(YEAR, m)[1]
    weeks = c.weeks(m, YEAR)
    nrows = len(weeks)
    guide = c.mix(paper, mid, 0.50)
    soft = c.mix(paper, mid, 0.40)

    L, R = 44.0, 956.0
    W_LIVE = R - L  # 912.0

    # --- Top Masthead (y = 44..248) ---
    # Left: Bold pure-ASCII density-contoured month numeral (01..12).
    _ascii_numeral_sculpture(
        c, f'{m:02}',
        x0=46.0, y0=46.0, size=14.0,
        ink=ink, mid=mid, shadow=soft,
    )

    # Vertical ASCII ':' divider between numeral sculpture and header block.
    div_x = 304.0
    for step_y in range(52, 240, 14):
        _mono_mid(c, div_x, step_y, ':', 12.0, soft, 'center')

    # Right editorial header (x = 326..956, width = 630).
    rx = 326.0
    rw = R - rx  # 630.0
    c.text(rx, 66, '2027', 14.5, mid, 'mono', tracking=1.0)
    c.text(R, 66, f'{m:02} / 12', 14.5, ink, 'mono', 'right')

    # Localized month title.
    c.text(rx - 2, 134, c.month_label(m, calendar.month_name[m].upper()), 56.0, ink, 'mono', maxw=rw, tracking=-1.4)

    # Pure-ASCII horizontal rule aligned exactly across rx..R (71 chars).
    rule_sz = rw / (71 * 0.6)
    _mono_mid(c, rx, 158, '+' + '-' * 69 + '+', rule_sz, mid)

    # 31-day pure-ASCII rhythm strip spanning rx..R (61 chars: 31 days with spaces).
    cad_sz = rw / (61 * 0.6)
    r_top, r_wk_a, r_wk_b, r_nd = [], [], [], []
    for k in range(1, 32):
        sep = ' ' if k < 31 else ''
        if k <= ndays:
            dk = date(YEAR, m, k)
            wd = dk.weekday()
            is_start = (wd == c.first) or (k == 1)
            r_top.append(('+' if is_start else '-') + ('-' if k < ndays else sep))
            if wd >= 5:
                r_wk_a.append(' ' + sep)
                r_wk_b.append('#' + sep)
            else:
                r_wk_a.append('|' + sep)
                r_wk_b.append(' ' + sep)
            r_nd.append(' ' + sep)
        else:
            r_top.append('.' + sep)
            r_wk_a.append(' ' + sep)
            r_wk_b.append(' ' + sep)
            r_nd.append('.' + sep)

    _mono_mid(c, rx, 180, ''.join(r_top), cad_sz, mid)
    s_a = ''.join(r_wk_a).rstrip()
    s_b = ''.join(r_wk_b).rstrip()
    s_n = ''.join(r_nd).rstrip()
    if s_a.strip():
        _mono_mid(c, rx, 198, s_a, cad_sz, mid)
        _mono_mid(c, rx, 214, s_a, cad_sz, mid)
    if s_b.strip():
        _mono_mid(c, rx, 198, s_b, cad_sz, ink)
        _mono_mid(c, rx, 214, s_b, cad_sz, ink)
    if s_n.strip():
        _mono_mid(c, rx, 206, s_n, cad_sz, soft)

    # Bottom line of masthead: localized day count + numeric date span.
    c.text(rx, 240, f'{ndays}', 13.0, ink, 'mono')
    nd_w = c.width(f'{ndays} ', 13.0, 'mono')
    c.text(rx + nd_w, 240, c.label('DAYS'), 12.2, mid, 'mono')
    c.text(R, 240, f'01 - {ndays:02}', 13.0, mid, 'mono', 'right')

    # --- Main Monthly ASCII Grid (y = 264..1180) ---
    # Exact character grid: 1 + 3 (week gutter) + 1 + 7 * (13 + 1) = 103 chars.
    g_sz = W_LIVE / (103 * 0.6)  # 14.7573
    cw = 0.6 * g_sz              # 8.8544
    h_light = '+---' + '+-------------' * 7 + '+'
    h_double = '+===' + '+=============' * 7 + '+'
    v_pipes = '|   ' + '|             ' * 7 + '|'

    y_top_rule = 268.0
    y_hdr_mid = 292.0
    y_dbl_rule = 316.0
    grid_bot = 1178.0
    row_h = (grid_bot - y_dbl_rule) / nrows

    # Column inner spans (between vertical '|' centers).
    gut_cx = L + 2.5 * cw
    col_x0 = [L + (5 + j * 14) * cw for j in range(7)]
    col_in_w = 13 * cw  # 115.11pt clear inside pipes

    # Subtle cobalt tint wash behind weekend column headers.
    for j in range(7):
        dow = c.weekday(j)
        if dow >= 5:
            c.rect(col_x0[j] - 0.15 * cw, y_top_rule + 6.0, col_in_w + 0.3 * cw, y_dbl_rule - y_top_rule - 12.0, tint)

    # Top and double header ASCII rules + header vertical pipes.
    _mono_mid(c, L, y_top_rule, h_light, g_sz, ink)
    _mono_mid(c, L, y_hdr_mid, v_pipes, g_sz, ink)
    _mono_mid(c, L, y_dbl_rule, h_double, g_sz, ink)

    # Localized weekday column labels (separate c.text calls for full CJK support).
    for j in range(7):
        dow = c.weekday(j)
        is_wknd = dow >= 5
        lbl = c.weekday_label(dow, WEEKDAYS_3[dow])
        c.text(col_x0[j] + 8.0, y_hdr_mid + 5.0, lbl, 14.0, ink, 'mono', maxw=col_in_w - 44.0)
        if is_wknd:
            _mono_mid(c, col_x0[j] + col_in_w - 6.0, y_hdr_mid, '////', 11.2, mid, 'right')

    # Draw weekly rows.
    for r, week in enumerate(weeks):
        y0 = y_dbl_rule + r * row_h
        y1 = y0 + row_h
        iso_wk = c.row_week(m, week)

        # Weekend top header tint bands inside cells before vertical pipes.
        for j, day_num in enumerate(week):
            if day_num:
                d = date(YEAR, m, day_num)
                if d.weekday() >= 5:
                    c.rect(col_x0[j] - 0.1 * cw, y0 + 6.0, col_in_w + 0.2 * cw, 32.0, tint)

        # Stitched monospace '|' vertical dividers across full row height.
        pipe_top = y0 + 13.5
        pipe_bot = y1 - 13.5
        n_pipes = max(4, round((pipe_bot - pipe_top) / 16.5))
        pipe_step = (pipe_bot - pipe_top) / max(1, n_pipes)
        for p_idx in range(n_pipes + 1):
            _mono_mid(c, L, pipe_top + p_idx * pipe_step, v_pipes, g_sz, mid)

        # ISO week numeral in left gutter (pure digits, no English 'WK').
        c.text(gut_cx, y0 + 29.0, f'{iso_wk:02}', 11.0, mid, 'mono', 'center')

        # Populate the 7 cells in this week row.
        for j, day_num in enumerate(week):
            x_in = col_x0[j]
            cx = x_in + col_in_w / 2.0
            if not day_num:
                # Airy ASCII dot cadence for unoccupied cells.
                n_dot_rows = 4 if nrows == 5 else 3
                step_d = (row_h - 46.0) / max(1, n_dot_rows - 1)
                for dr in range(n_dot_rows):
                    pat = '.   .   .   .' if (dr + j) % 2 == 0 else '  .   .   .  '
                    c.text(cx, y0 + 30.0 + dr * step_d, pat, 11.0, soft, 'mono', 'center')
                continue

            d = date(YEAR, m, day_num)
            is_wknd = d.weekday() >= 5

            # Day numeral: solid cobalt badge on day 01, crisp mono on others.
            if day_num == 1:
                c.rect(x_in + 6.0, y0 + 10.0, 38.0, 24.0, ink)
                c.text(x_in + 25.0, y0 + 28.0, '01', 17.5, paper, 'mono', 'center')
            else:
                c.text(x_in + 8.0, y0 + 31.0, f'{day_num:02}', 22.0, ink, 'mono')

            if is_wknd:
                _mono_mid(c, x_in + col_in_w - 7.0, y0 + 22.0, '//', 11.0, mid, 'right')

            # Generous open white writing zone with whisper ASCII dot baselines.
            guide_top = y0 + 52.0
            guide_bot = y1 - 16.0
            n_guides = 3 if nrows == 5 else 2
            g_span = guide_bot - guide_top
            for gi in range(n_guides):
                gy = guide_top + g_span * (gi + 1) / (n_guides + 0.35)
                c.text(cx, gy, '. . . . . . . . .', 10.2, guide, 'mono', 'center')

            c.day(d, cx, y0 + row_h / 2.0)

        # Row bottom ASCII border.
        _mono_mid(c, L, y1, h_light, g_sz, ink if r == nrows - 1 else mid)

    # --- Bottom Open ASCII Notes Tray (y = 1204..1366) ---
    nt_top = 1206.0
    nt_bot = 1364.0
    _mono_mid(c, L, nt_top, '+--', g_sz, ink)
    notes_lbl = c.label('NOTES')
    notes_x = L + 3.8 * cw
    c.text(notes_x, nt_top + 4.5, notes_lbl, 13.5, ink, 'mono', maxw=160.0)
    lbl_w = min(160.0, c.width(notes_lbl, 13.5, c.type_style(notes_lbl, 'mono')[0]))
    dash_start_col = int((notes_x + lbl_w + 10.0 - L) / cw) + 1
    rem_chars = max(4, 103 - dash_start_col - 1)
    _mono_mid(c, L + dash_start_col * cw, nt_top, '-' * rem_chars + '+', g_sz, ink)

    # Side pipes for notes tray.
    nt_pipes = '|' + ' ' * 101 + '|'
    for py in range(1222, 1354, 16):
        _mono_mid(c, L, py, nt_pipes, g_sz, mid)

    # Four generous full-width handwriting lines with crisp dot leaders.
    dot_x0 = L + 4.8 * cw
    dot_sz = 10.8
    dot_pairs = int((R - 22.0 - dot_x0) / (2.0 * 0.6 * dot_sz))
    dot_row = '. ' * dot_pairs + '.'
    for li in range(4):
        ly = 1240.0 + li * 31.5
        c.text(L + 2.5 * cw, ly, '+', 11.0, mid, 'mono', 'center')
        c.text(dot_x0, ly, dot_row, dot_sz, guide, 'mono')

    _mono_mid(c, L, nt_bot, '+' + '-' * 101 + '+', g_sz, ink)


# ---------------------------------------------------------------------------
# Design 1: TABSTOP (Monthly, Landscape 1414x1000, Black + Vermilion on White)
# ---------------------------------------------------------------------------

def draw_tabstop(c, m):
    paper, ink, accent, mid, tint = c.colors
    ndays = calendar.monthrange(YEAR, m)[1]
    weeks = c.weeks(m, YEAR)
    guide = c.mix(paper, mid, 0.52)
    soft = c.mix(paper, mid, 0.42)
    faint = c.mix(paper, mid, 0.30)

    L, R = 44.0, 1370.0
    W_LIVE = R - L  # 1326.0

    # --- Top Typewriter Masthead (y = 40..152) ---
    # Left vermilion month number framed in crisp ASCII brackets.
    c.text(L, 106, '[', 52.0, mid, 'mono')
    c.text(L + 64.0, 108, f'{m:02}', 58.0, accent, 'mono', 'center', tracking=-2.5)
    c.text(L + 100.0, 106, ']', 52.0, mid, 'mono')

    # Localized month title.
    c.text(L + 152.0, 108, c.month_label(m, calendar.month_name[m].upper()), 56.0, ink, 'mono', maxw=740.0, tracking=-1.4)

    # Right year + localized day count.
    c.text(R, 108, '2027', 54.0, ink, 'mono', 'right', tracking=-2.0)
    days_lbl = c.label('DAYS')
    dl_w = c.width(days_lbl, 12.5, c.type_style(days_lbl, 'mono')[0])
    c.text(R, 56, days_lbl, 12.5, mid, 'mono', 'right')
    c.text(R - dl_w - 8.0, 56, f'{ndays}', 13.0, accent, 'mono', 'right')

    # Full-width typewriter tab-stop ruler (148 chars across 1326pt).
    ruler_n = 148
    ruler_sz = W_LIVE / (ruler_n * 0.6)
    ruler_cw = 0.6 * ruler_sz  # 8.9595
    scale_chars = ['|' if k % 10 == 0 else ('+' if k % 5 == 0 else '-') for k in range(ruler_n)]
    scale_chars[-1] = '|'
    _mono_mid(c, L, 144.0, ''.join(scale_chars), ruler_sz, mid)

    # Vermilion tab-stop carets aligned cleanly over the three pane starts and right edge.
    pane1_x, pane1_w = 44.0, 434.0
    pane2_x, pane2_w = 504.0, 434.0
    pane3_x, pane3_w = 966.0, 404.0
    for tx in (pane1_x + 0.5 * ruler_cw, pane2_x + 0.5 * ruler_cw, pane3_x + 0.5 * ruler_cw, R - 0.5 * ruler_cw):
        c.poly([(tx-3.1,128),(tx+3.1,128),(tx,134)],accent)

    # --- Panes 1 & 2: Two-Column Linear Typewriter Agenda (days 1-16 | 17-ndays) ---
    body_top = 166.0
    body_bot = 950.0
    row_h = (body_bot - body_top) / 16.0  # 49.0pt per day!
    p_chars = 56
    p_sz = pane1_w / (p_chars * 0.6)  # 12.917, cw = 7.75
    p_double = '=' * p_chars
    p_dash = '- ' * (p_chars // 2)
    p_end = '+' + '-' * (p_chars - 2) + '+'

    # Exact dot-leader width across the open handwriting lane (px + 140 .. px + pane1_w - 4).
    lane_dot_sz = 9.8
    lane_pairs = int((pane1_w - 144.0) / (2.0 * 0.6 * lane_dot_sz))
    lane_dots = '. ' * lane_pairs + '.'

    for day_num in range(1, ndays + 1):
        col = 0 if day_num <= 16 else 1
        r = (day_num - 1) if col == 0 else (day_num - 17)
        px = pane1_x if col == 0 else pane2_x
        y0 = body_top + r * row_h
        y_mid = y0 + row_h / 2.0

        d = date(YEAR, m, day_num)
        dow = d.weekday()
        is_wknd = dow >= 5
        is_start = (dow == c.first) or (day_num == 1)

        # Row top rule: crisp double '=' on week starts, light dashed rule otherwise.
        if is_start:
            _mono_mid(c, px, y0, p_double, p_sz, ink)
        else:
            _mono_mid(c, px, y0, p_dash, p_sz, soft)

        # Weekend treatment: whisper blush tint on date tab + 3pt vermilion ribbon bar.
        if is_wknd:
            c.rect(px + 38.0, y0 + 5.5, 88.0, row_h - 9.5, tint)
            c.rect(px + 38.0, y0 + 5.5, 3.2, row_h - 9.5, accent)

        # Tight, crisp monospace [wk] margin tag at every week start and top of column 2.
        if is_start or r == 0:
            mon = d + timedelta(days=c.column(0) - c.column(dow))
            iso_wk = mon.isocalendar().week
            wk_sz = 10.5
            wk_cw = 0.6 * wk_sz  # 6.3pt
            c.text(px + 2.0, y_mid + 4.0, '[', wk_sz, mid, 'mono')
            c.text(px + 2.0 + 2.0 * wk_cw, y_mid + 4.0, f'{iso_wk:02}', wk_sz, accent if is_start else mid, 'mono', 'center')
            c.text(px + 2.0 + 3.0 * wk_cw, y_mid + 4.0, ']', wk_sz, mid, 'mono')

        # Crisp date numeral & localized weekday.
        num_col = accent if is_wknd else ink
        wd_col = accent if is_wknd else mid
        c.text(px + 48.0, y_mid + 7.5, f'{day_num:02}', 21.5, num_col, 'mono')
        c.text(px + 86.0, y_mid + 5.5, c.weekday_label(dow, WEEKDAYS_3[dow]), 11.8, wd_col, 'mono', maxw=36.0)

        # Subtle vertical ASCII ':' separator into the open handwriting lane.
        _mono_mid(c, px + 130.0, y_mid, ':', 12.0, soft, 'center')

        # Open white handwriting lane (px + 140 .. px + 434 = 294pt wide) with subtle bottom dot line.
        c.text(px + 140.0, y0 + row_h - 10.0, lane_dots, lane_dot_sz, soft, 'mono')

        c.day(d, px + 66.0, y_mid)

    # Close both columns cleanly at their exact last day.
    _mono_mid(c, pane1_x, body_bot, p_end, p_sz, ink)
    end_r2 = ndays - 16
    _mono_mid(c, pane2_x, body_top + end_r2 * row_h, p_end, p_sz, ink)

    # --- Pane 3 Top: Pure-ASCII Month Topology Matrix (x = 966..1370, y = 166..374) ---
    m_chars = 44
    m_sz = pane3_w / (m_chars * 0.6)  # 15.303, cw = 9.1818
    m_cw = 0.6 * m_sz
    m_top_rule = '+' + '-' * (m_chars - 2) + '+'
    m_dbl_rule = '+' + '=' * (m_chars - 2) + '+'
    m_pipes = '|' + ' ' * (m_chars - 2) + '|'

    map_top = 166.0
    map_bot = 374.0
    _mono_mid(c, pane3_x, map_top, m_top_rule, m_sz, ink)
    _mono_mid(c, pane3_x, map_top + 22.0, m_pipes, m_sz, ink)
    _mono_mid(c, pane3_x, map_top + 42.0, m_dbl_rule, m_sz, ink)

    # Weekday headers aligned to 7 columns inside the ASCII map.
    wk_gut_x = pane3_x + 3.2 * m_cw
    map_div_x = pane3_x + 5.5 * m_cw
    _mono_mid(c, map_div_x, map_top + 22.0, ':', 11.5, soft, 'center')
    map_col_x = [pane3_x + (7.0 + j * 5.0) * m_cw for j in range(7)]
    for j in range(7):
        dow = c.weekday(j)
        c.text(map_col_x[j] + 1.5 * m_cw, map_top + 26.5, c.weekday_label(dow, WEEKDAYS_2[dow]), 11.2, accent if dow >= 5 else ink, 'mono', 'center', maxw=38.0)

    # 5 or 6 week rows vertically centered cleanly inside the topology frame.
    n_map_rows = len(weeks)
    map_inner_top = map_top + 58.0
    map_inner_bot = map_bot - 18.0
    map_row_step = (map_inner_bot - map_inner_top) / max(1, n_map_rows - 1) if n_map_rows > 1 else 28.0
    map_row0 = map_inner_top + (6.0 if n_map_rows == 5 else 2.0)
    if n_map_rows == 5:
        map_row_step = (map_inner_bot - map_row0 - 6.0) / 4.0

    for py in range(int(map_top + 56), int(map_bot - 6), 16):
        _mono_mid(c, pane3_x, py, m_pipes, m_sz, mid)

    for r, week in enumerate(weeks):
        ry = map_row0 + r * map_row_step
        iso_wk = c.row_week(m, week)
        c.text(wk_gut_x, ry + 4.0, f'{iso_wk:02}', 10.5, mid, 'mono', 'center')
        _mono_mid(c, map_div_x, ry, ':', 11.5, soft, 'center')
        for j, day_num in enumerate(week):
            cx = map_col_x[j] + 1.5 * m_cw
            if not day_num:
                _mono_mid(c, cx, ry, '.', 12.0, soft, 'center')
                continue
            d = date(YEAR, m, day_num)
            if day_num == 1:
                _mono_mid(c, cx, ry, '[#]', 12.5, accent, 'center')
            elif d.weekday() >= 5:
                _mono_mid(c, cx, ry, '==', 12.5, accent, 'center')
            else:
                _mono_mid(c, cx, ry, '++', 12.0, ink, 'center')

    _mono_mid(c, pane3_x, map_bot, m_top_rule, m_sz, ink)

    # --- Pane 3 Bottom: Full-Height Open ASCII Dot-Grid Notes (y = 398..950) ---
    n_top = 398.0
    n_bot = 950.0
    _mono_mid(c, pane3_x, n_top, '+--', m_sz, ink)
    notes_lbl = c.label('NOTES')
    nx = pane3_x + 3.8 * m_cw
    c.text(nx, n_top + 4.5, notes_lbl, 13.5, accent, 'mono', maxw=160.0)
    nw = min(160.0, c.width(notes_lbl, 13.5, c.type_style(notes_lbl, 'mono')[0]))
    d_col = int((nx + nw + 10.0 - pane3_x) / m_cw) + 1
    rem = max(4, m_chars - d_col - 1)
    _mono_mid(c, pane3_x + d_col * m_cw, n_top, '-' * rem + '+', m_sz, ink)

    for py in range(int(n_top + 16), int(n_bot - 6), 17):
        _mono_mid(c, pane3_x, py, m_pipes, m_sz, mid)

    # Tactile open ASCII dot grid symmetrically centered inside Notes pane.
    dot_sz = 11.4  # cw = 6.84 -> 4-char pitch = 27.36pt -> 13 intervals = 355.7pt inside 404pt!
    dot_str = '.   ' * 13 + '.'
    dot_cx = pane3_x + pane3_w / 2.0
    dot_left = dot_cx - c.width(dot_str, dot_sz, 'mono') / 2.0
    dot_step_y = 28.0
    for row_i in range(18):
        dy = n_top + 38.0 + row_i * dot_step_y
        if dy > n_bot - 18.0:
            break
        if row_i < 4:
            c.text(dot_left - 2.0, dy, '[ ]', 10.2, accent if row_i == 0 else mid, 'mono')
            c.text(dot_left + 4 * 0.6 * dot_sz, dy, '.   ' * 12 + '.', dot_sz, guide, 'mono')
        else:
            c.text(dot_left, dy, dot_str, dot_sz, guide, 'mono')

    _mono_mid(c, pane3_x, n_bot, m_top_rule, m_sz, ink)


# ---------------------------------------------------------------------------
# Design 2: FANFOLD (Year, Portrait 1000x1414, Black on White)
# ---------------------------------------------------------------------------

def draw_fanfold(c):
    paper, ink, _, mid, tint = c.colors
    soft = c.mix(paper, mid, 0.42)
    faint = c.mix(paper, mid, 0.28)

    # Restrained tractor-feed rings + vertical ':' perforation along left/right edges.
    for fy in range(62, 1368, 46):
        c.circle(34.0, fy, 3.6, None, soft, 0.9)
        c.circle(966.0, fy, 3.6, None, soft, 0.9)
    for py in range(52, 1372, 14):
        _mono_mid(c, 48.0, py, ':', 9.0, faint, 'center')
        _mono_mid(c, 952.0, py, ':', 9.0, faint, 'center')

    L, R = 62.0, 938.0
    W_LIVE = R - L  # 876.0

    # --- Top Masthead (y = 42..190) ---
    # Left: Open inline architectural ASCII '2027'.
    art_sz = 13.0
    art_step = 15.2
    for r_idx, line in enumerate(ASCII_2027_INLINE):
        yb = 56.0 + r_idx * art_step
        border_s = ''.join(ch if ch in '+-|' else ' ' for ch in line).rstrip()
        hatch_s = ''.join(ch if ch == '/' else ' ' for ch in line).rstrip()
        if hatch_s.strip():
            c.text(L, yb, hatch_s, art_sz, mid, 'mono')
        if border_s.strip():
            c.text(L, yb, border_s, art_sz, ink, 'mono')

    # Right: Compact 12-month ASCII length & weekend cadence profile (x = 434..938).
    rx = 434.0
    rw = R - rx  # 504.0
    box_chars = 66
    b_sz = rw / (box_chars * 0.6)  # 12.727, cw = 7.636
    _mono_mid(c, rx, 50.0, '+' + '-' * (box_chars - 2) + '+', b_sz, ink)
    _mono_mid(c, rx, 180.0, '+' + '-' * (box_chars - 2) + '+', b_sz, ink)
    for py in range(64, 174, 15):
        _mono_mid(c, rx, py, '|' + ' ' * (box_chars - 2) + '|', b_sz, mid)

    # Localized year day count top-right inside frame.
    c.text(rx + 18.0, 74.0, '01 - 12', 11.5, mid, 'mono')
    days_lbl = c.label('DAYS')
    dl_w = c.width(days_lbl, 11.0, c.type_style(days_lbl, 'mono')[0])
    c.text(R - 18.0, 74.0, days_lbl, 11.0, mid, 'mono', 'right')
    c.text(R - 18.0 - dl_w - 6.0, 74.0, '365', 11.5, ink, 'mono', 'right')

    # 12 miniature vertical ASCII cadence bars (height = days 28/30/31; '##' marks weekend weight).
    bar_x0 = rx + 26.0
    bar_step = (rw - 52.0) / 12.0
    for m in range(1, 13):
        nd = calendar.monthrange(YEAR, m)[1]
        wknds = sum(1 for d in range(1, nd + 1) if date(YEAR, m, d).weekday() >= 5)
        bx = bar_x0 + (m - 0.5) * bar_step
        levels = 5 if nd == 31 else (4 if nd == 30 else 3)
        wk_lv = 2 if wknds >= 9 else 1
        for lv in range(5):
            ly = 143.0 - lv * 11.8
            if lv < levels:
                ch = '==' if lv < wk_lv else '--'
                _mono_mid(c, bx, ly, ch, 10.6, ink if ch == '==' else mid, 'center')
            else:
                _mono_mid(c, bx, ly, '..', 10.0, soft, 'center')
        c.text(bx, 168.0, f'{m:02}', 9.6, ink, 'mono', 'center')
    _mono_mid(c, rx + 18.0, 154.0, '-' * 61, 12.7, soft)

    # --- Main 12-Column x 31-Row Continuous Fanfold Ledger (y = 204..1358) ---
    col_w = W_LIVE / 12.0  # 73.0
    h_sz = col_w / (10 * 0.6)  # 12.1667, cw = 7.30
    h_rule = ('+---------' * 12) + '+'
    h_dbl = ('+=========' * 12) + '+'
    h_x = L - 0.5 * 7.30  # Align '+' centers directly on L + m * col_w!

    y_hdr_top = 206.0
    y_hdr_bot = 256.0
    grid_top = 262.0
    row_h = 35.0  # 31 rows = 1085.0pt -> grid_bot = 1347.0
    grid_bot = grid_top + 31 * row_h

    _mono_mid(c, h_x, y_hdr_top, h_rule, h_sz, ink)
    _mono_mid(c, h_x, y_hdr_bot, h_dbl, h_sz, ink)

    # Month headers.
    for m in range(1, 13):
        x0 = L + (m - 1) * col_w
        nd = calendar.monthrange(YEAR, m)[1]
        c.text(x0 + 6.0, y_hdr_top + 21.0, f'{m:02}', 12.2, ink, 'mono')
        c.text(x0 + col_w - 6.0, y_hdr_top + 20.5, f'{nd}', 9.5, mid, 'mono', 'right')
        c.text(x0 + 6.0, y_hdr_top + 40.0, c.month_label(m, calendar.month_abbr[m].upper()), 13.0, ink, 'mono', maxw=col_w - 12.0)

    thin_lines = []
    strong_lines = []
    col_lines = [(L + m * col_w, y_hdr_top + 5.0, L + m * col_w, grid_bot) for m in range(13)]

    for m in range(1, 13):
        x0 = L + (m - 1) * col_w
        nd = calendar.monthrange(YEAR, m)[1]
        for day_num in range(1, 32):
            y0 = grid_top + (day_num - 1) * row_h
            if day_num > nd:
                if day_num == nd + 1:
                    strong_lines.append((x0, y0, x0 + col_w, y0))
                pat = '.  /  .' if (day_num + m) % 2 == 0 else '/  .  /'
                c.text(x0 + col_w / 2.0, y0 + 21.0, pat, 9.5, soft, 'mono', 'center')
                continue

            d = date(YEAR, m, day_num)
            dow = d.weekday()
            is_wknd = dow >= 5
            is_start = (dow == c.first)

            # Whisper paper-gray wash on weekends so diagonal year rhythm reads effortlessly.
            if is_wknd:
                c.rect(x0 + 0.6, y0 + 0.6, col_w - 1.2, row_h - 1.2, tint)

            # Horizontal separator: bold black rule on dynamic week starts, whisper hairline otherwise.
            if day_num > 1:
                if is_start:
                    strong_lines.append((x0, y0, x0 + col_w, y0))
                else:
                    thin_lines.append((x0 + 4.0, y0, x0 + col_w - 4.0, y0))

            # Day 01 reversed black flag; other days crisp open mono top-left.
            if day_num == 1:
                c.rect(x0 + 3.5, y0 + 3.5, 22.0, 14.5, ink)
                c.text(x0 + 14.5, y0 + 14.2, '01', 10.8, paper, 'mono', 'center')
                wd_x = x0 + 29.0
            else:
                c.text(x0 + 5.0, y0 + 14.5, f'{day_num:02}', 11.2, ink, 'mono')
                wd_x = x0 + 24.0

            # Localized single-character weekday beside date.
            c.text(wd_x, y0 + 14.0, c.weekday_label(dow, WEEKDAYS_1[dow]), 9.2, ink if is_wknd else mid, 'mono', maxw=16.0)

            # Subtle ISO week number tucked top-right on week-start rows (and day 1).
            if is_start or day_num == 1:
                mon = d + timedelta(days=c.column(0) - c.column(dow))
                iso_wk = mon.isocalendar().week
                c.text(x0 + col_w - 4.5, y0 + 13.0, f'{iso_wk:02}', 7.6, mid, 'mono', 'right')
            elif is_wknd:
                _mono_mid(c, x0 + col_w - 6.0, y0 + 10.0, ':', 9.0, mid, 'right')

            c.day(d, x0 + col_w / 2.0, y0 + row_h / 2.0)

    c.path(_segs(thin_lines), None, faint, 0.55)
    c.path(_segs(col_lines), None, mid, 0.75)
    c.path(_segs(strong_lines), None, ink, 1.35)

    # Crisp ASCII '+' intersections on column boundaries every 7 rows for tactile rhythm.
    cross_pts = [(L + m * col_w, grid_top + r * row_h) for m in range(13) for r in (7, 14, 21, 28)]
    c.path(_crosses(cross_pts, 2.6), None, ink, 0.85)

    # Closing ASCII bottom rule.
    _mono_mid(c, h_x, grid_bot + 5.0, h_rule, h_sz, ink)
    c.text(L, 1378.0, '2027', 11.0, mid, 'mono')
    c.text(R, 1378.0, '01 - 12', 11.0, mid, 'mono', 'right')


# ---------------------------------------------------------------------------
# Design 3: TELEGRID (Year, Landscape 1414x1000, Black on White)
# ---------------------------------------------------------------------------

def draw_telegrid(c):
    paper, ink, _, mid, tint = c.colors
    guide = c.mix(paper, mid, 0.52)
    soft = c.mix(paper, mid, 0.42)
    faint = c.mix(paper, mid, 0.28)

    L, R = 42.0, 1372.0
    W_LIVE = R - L  # 1330.0

    # --- Top Editorial Masthead (y = 38..150) ---
    # Left: Crisp rectilinear horizontal-ruled ASCII '2027'.
    s_sz = 12.2
    for idx, line in enumerate(ASCII_2027_SCAN):
        yb = 52.0 + idx * 14.0
        heavy = ''.join(ch if ch in '=+|' else ' ' for ch in line).rstrip()
        diag = ''.join(ch if ch == '/' else ' ' for ch in line).rstrip()
        if diag.strip():
            c.text(L, yb, diag, s_sz, mid, 'mono')
        if heavy.strip():
            c.text(L, yb, heavy, s_sz, ink, 'mono')

    # Right: Full-Year 53-Week x 7-Day Pure-ASCII Cadence Matrix (x = 368..1372).
    jan1 = date(YEAR, 1, 1)
    anchor = jan1 - timedelta(days=c.column(jan1.weekday()))
    mat_x = 396.0
    mat_w = R - mat_x  # 976.0
    n_wks = 53
    # 53 * 3 - 1 = 158 chars across 976pt -> cw = 6.1772, size = 10.295.
    mat_sz = mat_w / (158 * 0.6)
    mat_cw = 0.6 * mat_sz
    wk_pitch = 3.0 * mat_cw

    # Localized month labels aligned above exact starting week column.
    tick_segs = []
    for m in range(1, 13):
        wk_idx = (date(YEAR, m, 1) - anchor).days // 7
        mx = mat_x + wk_idx * wk_pitch
        c.text(mx, 48.0, c.month_label(m, calendar.month_abbr[m].upper()), 9.2, ink if m % 2 else mid, 'mono', maxw=52.0)
        tick_segs.append((mx + 2.0, 51.0, mx + 2.0, 55.5))
    c.path(_segs(tick_segs), None, mid, 0.75)

    # 7 weekday rows (pure 7-bit ASCII symbols: '#' 1st, '=' weekend, ':' odd month, '.' even month).
    mat_y0 = 65.0
    mat_step = 9.8
    for row_i in range(7):
        dow = c.weekday(row_i)
        ry = mat_y0 + row_i * mat_step
        c.text(370.0, ry + 0.5, c.weekday_label(dow, WEEKDAYS_1[dow]), 8.5, ink if dow >= 5 else mid, 'mono', maxw=22.0)
        b_hi = ['   '] * n_wks
        b_wk = ['   '] * n_wks
        b_od = ['   '] * n_wks
        b_ev = ['   '] * n_wks
        for w_idx in range(n_wks):
            d = anchor + timedelta(days=w_idx * 7 + row_i)
            if d.year != YEAR:
                continue
            if d.day == 1:
                b_hi[w_idx] = '## '
            elif d.weekday() >= 5:
                b_wk[w_idx] = '== '
            elif d.month % 2 == 1:
                b_od[w_idx] = ':: '
            else:
                b_ev[w_idx] = '.. '
        for buf, col in ((b_ev, soft), (b_od, mid), (b_wk, ink), (b_hi, ink)):
            s = ''.join(buf).rstrip()
            if s.strip():
                c.text(mat_x, ry, s, mat_sz, col, 'mono')

    # Bottom cadence week markers (stopping cleanly at week 46/48 well clear of '365 DAYS').
    for w_idx in (0, 9, 19, 29, 39, 45):
        c.text(mat_x + w_idx * wk_pitch, 137.0, f'{w_idx + 1:02}', 8.2, mid, 'mono')
    days_lbl = c.label('DAYS')
    dl_w = c.width(days_lbl, 8.8, c.type_style(days_lbl, 'mono')[0])
    c.text(R, 137.0, days_lbl, 8.8, mid, 'mono', 'right')
    c.text(R - dl_w - 5.0, 137.0, '365', 9.0, ink, 'mono', 'right')

    # Full-width ASCII double masthead divider.
    div_n = 160
    div_sz = W_LIVE / (div_n * 0.6)
    _mono_mid(c, L, 151.0, '+' + '=' * (div_n - 2) + '+', div_sz, ink)

    # --- Main 4x3 TUI ASCII Month Windows (y = 166..956) ---
    cols_p, rows_p = 4, 3
    gap_x, gap_y = 22.0, 22.0
    pw = (W_LIVE - (cols_p - 1) * gap_x) / cols_p  # 316.0
    ph = (956.0 - 166.0 - (rows_p - 1) * gap_y) / rows_p  # 248.667

    # Exact ASCII frame width: 50 chars across 316pt -> cw = 6.32, size = 10.533.
    f_chars = 50
    f_sz = pw / (f_chars * 0.6)
    f_cw = 0.6 * f_sz
    f_top = '+' + '-' * (f_chars - 2) + '+'
    f_dbl = '+' + '=' * (f_chars - 2) + '+'
    f_sub = '+----+-------------------------------------------+'
    f_shadow_h = '. ' * 25 + '.'

    inner_rules = []
    cross_pts = []

    for m in range(1, 13):
        mc = (m - 1) % cols_p
        mr = (m - 1) // cols_p
        px = L + mc * (pw + gap_x)
        py = 166.0 + mr * (ph + gap_y)

        ndays = calendar.monthrange(YEAR, m)[1]
        weeks = c.weeks(m, YEAR)

        # Whisper ASCII dot shadow along right & bottom edges of each window.
        c.text(px + 9.0, py + ph + 7.5, f_shadow_h, 10.2, soft, 'mono')
        for sy in range(int(py + 12), int(py + ph + 2), 11):
            c.text(px + pw + 3.5, sy, ':', 9.5, soft, 'mono')

        # Crisp ASCII top, title divider, header divider, bottom border.
        _mono_mid(c, px, py + 4.0, f_top, f_sz, ink)
        _mono_mid(c, px, py + 34.0, f_dbl, f_sz, ink)
        _mono_mid(c, px, py + 58.0, f_sub, f_sz, mid)
        _mono_mid(c, px, py + ph - 4.0, f_top, f_sz, ink)

        # Side frame borders (crisp subtle hairlines joined to '+' corners).
        inner_rules.extend([
            (px + 0.5 * f_cw, py + 8.0, px + 0.5 * f_cw, py + ph - 8.0),
            (px + pw - 0.5 * f_cw, py + 8.0, px + pw - 0.5 * f_cw, py + ph - 8.0),
        ])

        # Window title bar: reversed black month numeral + localized month name + day count.
        c.rect(px + 9.0, py + 11.0, 26.0, 16.5, ink)
        c.text(px + 22.0, py + 23.5, f'{m:02}', 11.2, paper, 'mono', 'center')
        c.text(px + 42.0, py + 24.0, c.month_label(m, calendar.month_name[m].upper()), 13.0, ink, 'mono', maxw=228.0)
        c.text(px + pw - 10.0, py + 23.0, f'{ndays}', 9.5, mid, 'mono', 'right')

        # Interior column coordinates: week gutter + 7 equal weekday columns.
        gut_x = px + 3.0 * f_cw
        div_x = px + 5.5 * f_cw
        grid_x0 = div_x + 3.0
        grid_w = (px + pw - 0.5 * f_cw - 3.0) - grid_x0
        col_w = grid_w / 7.0  # ~38.8pt

        row_top = py + 62.0
        row_bot = py + ph - 8.0
        row_h = (row_bot - row_top) / 6.0  # ~29.8pt

        # Weekend subtle column wash across header + calendar rows (excluding row 6 if notes row).
        active_rows = len(weeks)
        for j in range(7):
            dow = c.weekday(j)
            cx0 = grid_x0 + j * col_w
            if dow >= 5:
                c.rect(cx0 + 0.5, py + 38.0, col_w - 1.0, 16.5, tint)
                c.rect(cx0 + 0.5, row_top + 0.5, col_w - 1.0, active_rows * row_h - 1.0, tint)
            c.text(cx0 + col_w / 2.0, py + 49.5, c.weekday_label(dow, WEEKDAYS_2[dow]), 9.2, ink if dow >= 5 else mid, 'mono', 'center', maxw=col_w - 2.0)

        # Interior grid dividers + subtle '+' crossings.
        inner_rules.append((div_x, py + 38.0, div_x, row_top + active_rows * row_h))
        for j in range(1, 7):
            inner_rules.append((grid_x0 + j * col_w, row_top, grid_x0 + j * col_w, row_top + active_rows * row_h))
        for r in range(1, active_rows):
            ry = row_top + r * row_h
            inner_rules.append((px + 0.5 * f_cw + 3.0, ry, px + pw - 0.5 * f_cw - 3.0, ry))
            for j in range(1, 7):
                cross_pts.append((grid_x0 + j * col_w, ry))

        # Populate date rows with top-left tucked numerals for open daily handwriting space.
        for r, week in enumerate(weeks):
            y0 = row_top + r * row_h
            iso_wk = c.row_week(m, week)
            c.text(gut_x, y0 + 13.5, f'{iso_wk:02}', 8.2, mid, 'mono', 'center')

            for j, day_num in enumerate(week):
                cx0 = grid_x0 + j * col_w
                if not day_num:
                    c.text(cx0 + col_w / 2.0, y0 + 16.5, '.', 9.0, soft, 'mono', 'center')
                    continue
                d = date(YEAR, m, day_num)
                if day_num == 1:
                    c.rect(cx0 + 2.5, y0 + 2.2, 18.5, 12.5, ink)
                    c.text(cx0 + 11.75, y0 + 12.0, '01', 9.4, paper, 'mono', 'center')
                else:
                    c.text(cx0 + 4.0, y0 + 12.2, f'{day_num:02}', 10.2, ink, 'mono')
                c.day(d, cx0 + col_w / 2.0, y0 + row_h / 2.0)

        # On 5-row months, row 6 becomes a built-in monthly ASCII Notes line.
        if active_rows == 5:
            ny = row_top + 5 * row_h
            inner_rules.append((px + 0.5 * f_cw + 3.0, ny, px + pw - 0.5 * f_cw - 3.0, ny))
            n_lbl = c.label('NOTES')
            c.text(px + 10.0, ny + 18.0, n_lbl, 8.6, mid, 'mono', maxw=68.0)
            nw = min(68.0, c.width(n_lbl, 8.6, c.type_style(n_lbl, 'mono')[0]))
            dot_x = px + 16.0 + nw
            n_dots = max(4, int((px + pw - 14.0 - dot_x) / (2.0 * 0.6 * 9.0)))
            c.text(dot_x, ny + 18.0, '. ' * n_dots + '.', 9.0, guide, 'mono')

    c.path(_segs(inner_rules), None, faint, 0.6)
    c.path(_crosses(cross_pts, 1.9), None, mid, 0.65)


def draw(c, i, month):
    if i == 0:
        draw_carriage(c, month)
    elif i == 1:
        draw_tabstop(c, month)
    elif i == 2:
        draw_fanfold(c)
    else:
        draw_telegrid(c)
