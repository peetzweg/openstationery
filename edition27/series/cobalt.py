"""One tooth per day. The twelve wheels of the year separate on the month sheets."""
from calendar import day_abbr, day_name, month_abbr, month_name, monthrange
from datetime import date, timedelta
from math import cos, sin, tau

BLUE = ('ffffff', '083ada', '164bf0', '7594f4', 'd4e0ff')
DESIGNS = [
    ('day-train', 'Day train', 'year', 'P', BLUE,
     'Two weeks per line. The twelve wheels have one tooth per day. Fill a circle to reserve a Saturday or Sunday.'),
    ('date-wheel', 'Date wheel', 'month', 'L', BLUE,
     'A month in seven columns, with a separate line for each weekend. The weekend dates are picked out on the wheel.'),
]
JAN = date(2027, 1, 1)
DAY = timedelta(days=1)


def _path(points):
    return 'M' + ' '.join(f'{x:.3f},{y:.3f}' for x, y in points)


def _ellipse(c, x, y, rx, ry, fill, stroke=None, width=.6):
    arc = f'A{rx} {ry} 0 1 0'
    c.path(f'M{x-rx} {y}{arc} {x+rx} {y}{arc} {x-rx} {y}Z', fill, stroke, width)


def _shaft(c, left, right, y, r, slope=.55):
    """Horizontal turned part. Gradually close up the lines towards the shade."""
    p, k, a, b, _ = c.colors
    _ellipse(c, left, y, r*slope, r, p, k)
    c.rect(left, y-r, right-left, 2*r, p)
    for i in (-1, 1):
        c.line(left, y+i*r, right, y+i*r, k, .82)
    n = max(4, round(r*1.12))
    for j in range(1, n):
        t = 1-1.82*(j/n)**1.65
        v = y+r*t
        dx = r*slope*(1-t*t)**.5
        c.line(left-dx, v, right-dx, v, k if j < n*.69 else b, .48)
    _ellipse(c, right, y, r*slope, r, p, k, .72)
    _ellipse(c, right, y, r*slope*.66, r*.66, None, a, .5)


def _gear(c, x, y, r, month, slope, deep, large=False):
    """Axonometric front and cut sides of a toothed disc, with a pierced web."""
    p, k, a, b, l = c.colors
    count = monthrange(2027, month)[1]
    pitch = tau/count
    start = -tau/4
    pen = .95 if large else .54

    def point(theta, radius, shift=0):
        return x + shift + r*slope*radius*cos(theta), y + r*radius*sin(theta)

    def ring(radius, fill=None, stroke=k, width=pen):
        _ellipse(c, x, y, r*radius*slope, r*radius, fill, stroke, width)

    teeth = [point(start+(i+u)*pitch, radius) for i in range(count)
             for u, radius in ((-.36,.91),(-.21,1),(.21,1),(.36,.91))]
    # A thin crest and hatching on the faces seen from the left.
    back = [(u-deep, v) for u, v in teeth]
    c.poly(back, p, k, pen)
    for j in range(len(teeth)):
        i = j-1
        if teeth[j][1] >= teeth[i][1]:
            continue
        c.poly([back[i], teeth[i], teeth[j], back[j]], l if j%4 else p, k, pen)
        for t in ((.25,.5,.75) if large else (.5,)):
            xx, yy = [s + t*(f-s) for s, f in zip(teeth[i], teeth[j])]
            c.line(xx-deep, yy, xx, yy, a, pen*.58)
    c.poly(teeth, p, k, pen*1.35)
    ring(.87)
    ring(.68)
    ring(.636, l, k, pen*.78)
    ring(.59, p)
    for j in range(count):
        theta = start+j*pitch
        weekend = date(2027, month, j+1).weekday() >= 5
        if weekend:
            c.poly([point(theta+i*pitch, s) for i,s in
                    ((-.48,.682),(-.48,.87),(.48,.87),(.48,.682))], k)
        c.line(*point(theta-.5*pitch, .68), *point(theta-.5*pitch, .87), a, pen*.68)
        if large:
            tx, ty = point(theta, .775)
            c.text(tx, ty+2.55, j+1, 7.25, p if weekend else k, 'bold', 'center', 7.2)
        elif not weekend:
            c.circle(*point(theta,.773), .64, a)
    # Holes have a recessed rear edge. The indexed bolt ring turns each month.
    holes = 6 if large else 5
    for j in range(holes):
        angle = tau*(j + month/12)/holes
        u, v = point(angle, .428)
        rad = r*.121
        _ellipse(c, u, v, rad*slope, rad, k, k, pen)
        _ellipse(c, u-rad*slope*.29, v, rad*slope*.71, rad*.91, p, k, pen*.7)
        if large:
            for d in (-.12, .12):
                u, v = point(angle+tau*(.5+d)/holes, .492)
                _ellipse(c, u, v, 1.88*slope, 1.88, k)
            angle += tau/(2*holes)
            for z in range(-4, 5):
                c.line(*point(angle+z*.035, .29), *point(angle+z*.052, .57), b, .56)
    ring(.25, p)
    ring(.216, p, k, pen*.76)
    _shaft(c, x, x+r*.16, y, r*.161, slope)
    _ellipse(c, x+r*.16, y, r*slope*.067, r*.067, k)


def _hatch(c, x, y, w, h, gap, color, pen):
    pieces = []
    t = gap/2
    while t < w+h:
        u, v = max(0, t-h), min(t, w)
        pieces.append(_path([(x+u, y+t-u), (x+v, y+t-v)]))
        t += gap
    c.path(''.join(pieces), None, color, pen)


def _mark(c, x, y, w, h):
    """A small, writable weekend switch with the texture kept above the notes."""
    p, k, a, b, _ = c.colors
    if c.weekends == 'hatch':
        _hatch(c, x, y, w, h, .34*h, a, .076*h)
    elif c.weekends == 'tint':
        c.rect(x, y, w, h, c.mix(p, k, .24))
    else:
        for i in range(int(w/(h*.44))):
            c.circle(x+(i+.5)*h*.44, y+h*.5, h*.098, b)


def _dim(c, x1, x2, y, text, size, vertical=False):
    p, k, a, b, _ = c.colors

    def pt(x, d):
        return (y+d, x) if vertical else (x, y+d)

    c.line(*pt(x1, 0), *pt(x2, 0), a, .6)
    for q in (x1, x2):
        c.line(*pt(q, -5), *pt(q, 5), k, .7)
        c.line(*pt(q-3, 3), *pt(q+3, -3), k, 1)
    w = c.width(text, size, 'bold', .56)+10
    q = (x1+x2)/2
    if vertical:
        c.rect(y-size*.56, q-w/2, size*1.16, w, p)
    else:
        c.rect(q-w/2, y-size*.56, w, size*1.16, p)
    c.text(*pt(q, size*.36), text, size, k, 'bold', 'center',
           tracking=.56, rotate=-90 if vertical else 0)


def _annual(c):
    p, k, a, b, l = c.colors
    left, top, right, bottom = 54, 117, c.w-34, c.h-34
    step, pitch = (right-left)/14, (bottom-top)/27
    first = JAN - DAY*c.column(JAN.weekday())
    c.text(29, 94, '2027', 84, k, 'bold', tracking=-6.1)

    # The day train. Keep a single continuous spindle behind all twelve discs.
    x0 = left+3*step
    dx = (right-x0)/12
    _shaft(c, x0, right-3, 61, 4)
    for m in range(1, 13):
        x = x0+dx*(m-.5)
        days = monthrange(2027, m)[1]
        _shaft(c, x-17, x-12, 61, 10.1)
        _gear(c, x+4, 61, days, m, .59, 7)
        c.text(x, 105, month_abbr[m].upper(), 9.5, k, 'bold', 'center', tracking=.65)
        if m < 12:
            c.line(x+dx*.5, 98, x+dx*.5, 105, b, .58)

    # Date cells share a baseline. Each month's first day breaks the top rule
    # and turns down its left side. The margin identifies the month at line start.
    edges = {}
    for row in range(27):
        y = top+pitch*row
        start = first+DAY*(14*row)
        stop = min(start+13*DAY, date(2027,12,31))
        start = max(start, JAN)
        edges.setdefault(start.month, y)
        x1 = left+(start-first).days%14*step
        x2 = left+((stop-first).days%14+1)*step
        c.line(x1, y, x2, y, k, .98)
        if row == 0:
            c.line(left, y+pitch, x1, y+pitch, k, .98)
        if row >= 25:
            c.line(x1, y+pitch, x2, y+pitch, k, .98)
        c.line(x2, y, x2, y+pitch, k, .72)
        for j in range((stop-start).days+1):
            d = start+DAY*j
            x = x1+j*step
            wk = d.weekday()
            is_new = d.day == 1
            if is_new:
                c.line(x, y, x, y+pitch, k, 2.35)
                c.rect(x, y, step, 14.6, k)
                c.text(x+12.6, y+10.9, month_abbr[d.month].upper(), 9.2, p,
                       'bold', maxw=16 if wk == 0 else 20.5)
            else:
                boundary = wk == c.first
                c.line(x, y, x, y+pitch, k if boundary else b, 1.03 if boundary else .5)
            if wk >= 5:
                if not is_new:
                    _mark(c, x+23, y+3.4, 10.2, 8.4)
                c.circle(x+step-7.5, y+7.6, 3.75, None, p if is_new else k, .85)
            elif wk == 0:
                c.text(x+(30.5 if is_new else 25), y+10.6, f'W{d.isocalendar().week:02}',
                       8.1, p if is_new else a, 'sans', maxw=14.2 if is_new else 16)
            ink = p if is_new else k
            c.text(x+3.8, y+11.9, d.day, 13.35, ink, 'bold', tracking=-.43)
            c.text(x+step-(15 if wk>=5 else 3.3), y+10.9, day_abbr[wk][:2].upper(), 9.1, ink,
                   'bold' if wk >= 5 else 'sans', 'right', maxw=13.8, tracking=.3)
            c.day(d, x+step/2, y+(14.6+pitch)/2)
            c.field(d,x+3,y+16,step-6,pitch-18)

    edges[13] = bottom
    for m in range(1, 13):
        _dim(c, edges[m], edges[m+1], 38, month_name[m].upper(), 10.3, True)

    # Use the empty lead-in and tail of the year, never a writing cell, for the key.
    y = top+pitch*.5
    _mark(c, left+2, y-5.8, 24, 11.6)
    c.text(left+33, y+4.1, 'Weekend', 11.8, k)
    c.circle(left+108, y, 4.65, None, k, 1.05)
    c.text(left+119, y+4.1, 'Fill to reserve the day', 11.8, k)
    x = x2+16
    c.text(x, bottom-pitch+12, 'Next year', 12.2, k, 'bold', tracking=-.22)
    for j in range(2):
        v = bottom-(1-j)*pitch*.49
        c.line(x, v, right, v, b, .56)


def _mechanism(c, month, x, y):
    """Separate the driven gear, arbor, collars, and indexed month wheel."""
    p, k, a, b, l = c.colors
    for level in (-8, 0, 8):
        pieces = [_path([(j, y+level), (j+6, y+level)]) for j in range(x-26, x+417, 10)]
        c.path(''.join(pieces), None, b if level else a, .49)
    for off, length, radius in [(-14, 58, 8), (-3, 10, 22), (12, 4, 25),
                                (77, 12, 48), (94, 4, 48), (122, 57, 8),
                                (139, 9, 27), (153, 5, 27),
                                (317, 87, 8), (337, 9, 34), (352, 7, 34), (381, 12, 14)]:
        _shaft(c, x+off, x+off+length, y, radius)
        if radius >= 22:
            for j in range(0, 24, 3 if radius < 34 else 1):
                u = x+off+length
                t = j*tau/24
                c.line(u+.55*.74*radius*cos(t), y+.74*radius*sin(t),
                       u+.55*.94*radius*cos(t), y+.94*radius*sin(t), k, .7)
            _ellipse(c, x+off+length, y, .55*radius*.44, radius*.44, p, k, .8)
            _ellipse(c, x+off+length, y, .55*radius*.35, radius*.35, k)
            if radius >= 34:
                # Halftone ring on the face of the retaining washer.
                for j in range(60):
                    theta = tau*j/60
                    for rad in (.5, .56, .62):
                        c.circle(u+.55*radius*rad*cos(theta), y+radius*rad*sin(theta),
                                 .41+.25*sin(theta), a)
    for off in (32, 168):
        for j in range(6):
            _ellipse(c, x+off+j*1.72, y, 4.4, 8, None, a, .57)
    _gear(c, x+255, y, 69, month, .74, 15, True)


def _weekend_list(c, month, x, right):
    """Include the other half of a weekend even across page boundaries."""
    p, k, a, b, l = c.colors
    c.text(x, 48, 'Weekend plans', 21, k, 'bold', tracking=-.65)
    day = date(2027, month, 1)
    sat = day+DAY*((5-day.weekday())%7) if day.weekday()!=6 else day-DAY
    i = 0
    while sat.month == month or (sat+DAY).month == month:
        sun = sat+DAY
        label = f'{sat.day}–{sun.day}'
        if sat.month != sun.month:
            label = f'{month_abbr[sat.month]} {sat.day}–{month_abbr[sun.month]} {sun.day}'
        y = 70+i*22
        c.circle(x+5.3, y-4.1, 4.8, None, k, .9)
        c.text(x+20, y, label, 13.8, k, 'bold', maxw=86)
        c.line(x+116, y+2, right, y+2, b, .7)
        i += 1
        sat += DAY*7


def _monthly(c, month):
    p, k, a, b, l = c.colors
    left, right, top, bottom = 66, c.w-36, 211, c.h-36
    width = (right-left)/7
    weeks = c.weeks(month)
    pitch = (bottom-top)/len(weeks)
    c.text(35, 63, '2027', 37, k, 'bold', tracking=-2)
    c.text(31, 143, month_name[month], 87, k, 'sans', maxw=447, tracking=-5.4)
    _mechanism(c, month, 520, 99)
    _weekend_list(c, month, 958, right)
    for j in range(7):
        x = left+j*width
        name = day_name[c.weekday(j)].upper()
        _dim(c, x, x+width, top-18, name, 14)
    c.text(35, top-13, 'WK', 11, k, 'bold')
    for row, week in enumerate(weeks):
        y = top+row*pitch
        c.line(left, y, right, y, k, 1.15)
        c.text(52, y+25, f'{c.row_week(month,week):02}', 14, k, 'bold', 'right')
        for j, n in enumerate(week):
            x = left+j*width
            if not n:
                if j == 0 or week[j-1]:
                    # Merge an unused run into a single memo field.
                    c.line(x, y, x, y+pitch, a, .75)
                    c.text(x+9, y+24, 'Notes', 15.5, k, 'bold', tracking=-.25)
                continue
            d = date(2027, month, n)
            c.line(x, y, x, y+pitch, b, .73)
            c.line(x, y, x, y+6, k, 1.45)
            c.text(x+8, y+27.5, n, 28.5, k, 'bold', tracking=-1.42)
            if d.weekday() >= 5:
                _mark(c, x+51, y+8, width-89, 18)
                c.circle(x+width-18, y+17, 7.45, None, k, 1.02)
            # Tiny baseline guides stop at the edge, leaving the interior clear.
            for t in range(1, 1+int((pitch-35)//24)):
                v = y+30+24*t
                for xx in (x, x+width-4):
                    c.line(xx, v, xx+4, v, b, .67)
            c.day(d, x+width/2, y+(pitch+34)/2)
            c.field(d,x+6,y+34,width-12,pitch-39)
    c.line(left, top, left, bottom, k, .85)
    c.line(right, top, right, bottom, k, .85)
    c.line(left, bottom, right, bottom, k, 1.15)


def draw(c, i, month):
    if i == 0:
        _annual(c)
    else:
        _monthly(c, month)
