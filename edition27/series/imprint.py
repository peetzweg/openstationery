"""Type in relief. Two calendar posters drawn from original display alphabets."""
import calendar
from datetime import date
from math import atan, cos, degrees, pi, sin

DESIGNS = [
    ('overcrank', 'Overcrank', 'year', 'P',
     ('f5f2e9', '12110e', 'ff3809', 'a82c12', 'ffffff'),
     'Four twisting figures cast in vermilion, with January to June on the left and July to December on the right.'),
    ('concertina', 'Concertina', 'month', 'P',
     ('101011', 'fffef6', 'dcff29', 'ff7650', 'bcb7ff'),
     'The folds of three monumental letters open into weekly strips. Read each strip from left to right.'),
]


def _figure(n, u, top):
    """Cable numerals. Interpolate the control net of each face through the depth."""
    dy = (1-u)*73
    dx = (1-u)*47
    scale = .95 + .05*u
    skew = .32*u-.10
    twist = (1-u)*.13

    def pt(x, y):
        x, y = x-190, y-130
        return (500+dx-12+scale*x - skew*y,
                top+dy+130+y*scale + twist*x)

    def xy(x, y):
        a,b = pt(x,y)
        return f'{a:.2f},{b:.2f}'

    def bez(points):
        return ' '.join(xy(*p) for p in points)

    if n=='2':
        return (f'M{xy(5,102)} C{bez([(5,21),(83,-4),(197,-4)])} '
                f'C{bez([(308,-4),(377,16),(377,81)])} '
                f'C{bez([(377,149),(282,164),(197,184)])} '
                f'L{xy(169,191)} L{xy(377,191)} L{xy(377,260)} L{xy(5,260)} '
                f'L{xy(5,207)} C{bez([(5,160),(60,138),(139,119)])} '
                f'C{bez([(215,100),(242,96),(242,77)])} '
                f'C{bez([(242,63),(222,58),(196,58)])} '
                f'C{bez([(154,58),(139,70),(139,102)])} Z')
    if n=='0':
        return (f'M{xy(190,-4)} C{bez([(328,-4),(381,33),(381,128)])} '
                f'C{bez([(381,224),(328,264),(190,264)])} '
                f'C{bez([(52,264),(-1,224),(-1,128)])} '
                f'C{bez([(-1,33),(52,-4),(190,-4)])} Z '
                f'M{xy(190,63)} C{bez([(144,63),(135,85),(135,128)])} '
                f'C{bez([(135,171),(144,197),(190,197)])} '
                f'C{bez([(236,197),(245,171),(245,128)])} '
                f'C{bez([(245,85),(236,63),(190,63)])} Z')
    return (f'M{xy(1,0)} L{xy(366,0)} L{xy(366,69)} '
            f'C{bez([(274,117),(239,165),(239,260)])} L{xy(80,260)} '
            f'C{bez([(80,172),(153,111),(247,75)])} '
            f'L{xy(1,75)} Z')


def _annual(c):
    _, ink, orange, rust, white = c.colors
    for i, n in reversed(list(enumerate('2027'))):
        # Overlap the end of one extrusion and the beginning of the next.
        top = 41+327*i
        for j in range(63):
            t = j/62
            shade = .5+.5*cos(t*3*pi+.12)
            tone = c.mix(ink,rust,shade**4)
            rib = c.mix(orange,white,.82*shade**7)
            c.path(_figure(n,t,top), orange if j==62 else tone,
                   ink if j==62 else rib, 1.5 if j==62 else .42+.5*shade)
    for m in range(1,13):
        weeks = c.weeks(m)
        x = 33 if m<=6 else 749
        y = 33+226*((m-1)%6)
        c.line(x,y,x+218,y,ink,2.2)
        c.text(x-1,y+37,calendar.month_abbr[m].upper(),47,ink,'narrow',tracking=-1.3)
        c.text(x+218,y+37,f'/{m:02}',33,ink,'italic','right',tracking=-1)
        for k,name in enumerate(c.headings(calendar.day_abbr[:])):
            wknd=c.weekday(k)>=5
            cx=x+(k+.5)*218/7
            c.text(cx,y+60,name[:2].upper(),12.5,rust if wknd else ink,'mono','center')
            for j,week in enumerate(weeks):
                d=week[k]
                if not d:
                    continue
                cy=y+80+24.5*j
                c.text(cx,cy+6.9,d,19,rust if wknd else ink,'bold','center',tracking=-.65)
                c.day(date(2027,m,d),cx,cy)


# A condensed ten-unit alphabet. Inner loops describe the counters.
_TYPE = {
    'A': ('2.6,0 7.4,0 10,10 6.2,10 5.95,8 4.05,8 3.8,10 0,10',
          '5,1 3.6,6.1 6.4,6.1'),
    'C': ('2,0 8,0 10,1 10,4 6,4 6,1.8 4,1.8 4,8.2 6,8.2 6,6 10,6 10,9 8,10 2,10 0,9 0,1',),
    'D': ('0,0 7.5,0 10,1.4 10,8.6 7.5,10 0,10','4,1.7 4,8.3 6,8.3 6,1.7'),
    'E': ('0,0 10,0 10,1.9 4,1.9 4,4 9,4 9,6 4,6 4,8.1 10,8.1 10,10 0,10',),
    'F': ('0,0 10,0 10,1.9 4,1.9 4,4 9,4 9,6 4,6 4,10 0,10',),
    'J': ('2,0 10,0 10,8.9 8,10 2,10 0,8.9 0,6.1 3.6,6.1 3.6,8.3 5.9,8.3 5.9,1.65 2,1.65',),
    'L': ('0,0 4,0 4,8.1 10,8.1 10,10 0,10',),
    'M': ('0,0 4,0 5,4.7 6,0 10,0 10,10 7.2,10 7.2,4.2 5.9,10 4.1,10 2.8,4.2 2.8,10 0,10',),
    'N': ('0,0 3.3,0 7.5,6.6 7.5,0 10,0 10,10 6.7,10 2.5,3.4 2.5,10 0,10',),
    'O': ('2,0 8,0 10,1 10,9 8,10 2,10 0,9 0,1','4,1.7 4,8.3 6,8.3 6,1.7'),
    'P': ('0,0 8,0 10,1 10,5.1 8,6.1 4,6.1 4,10 0,10','4,1.7 4,4.4 6,4.4 6,1.7'),
    'S': ('2,0 8,0 10,1 10,3.3 6,3.3 6,1.7 4,1.7 4,3.5 10,5.6 10,9 8,10 2,10 0,9 0,6.7 4,6.7 4,8.3 6,8.3 6,6.5 0,4.4 0,1',),
    'T': ('0,0 10,0 10,1.9 7,1.9 7,10 3,10 3,1.9 0,1.9',),
    'U': ('0,0 4,0 4,8.2 6,8.2 6,0 10,0 10,9 8,10 2,10 0,9',),
    'V': ('0,0 4,0 5,7.8 6,0 10,0 8,10 2,10',),
    'Y': ('0,0 4,0 5,4.2 6,0 10,0 7,6.4 7,10 3,10 3,6.4',),
    'R': ('0,0 8,0 10,1 10,4.2 8,5.15 10,6.1 10,10 6,10 6,6 4,6 4,10 0,10','4,1.7 4,4.2 6,4.2 6,1.7'),
    'B': ('0,0 8,0 10,1 10,4.1 8,5 10,5.9 10,9 8,10 0,10','4,1.7 4,4.2 6,4.2 6,1.7','4,5.8 4,8.3 6,8.3 6,5.8'),
    'G': ('2,0 8,0 10,1 10,3.5 6,3.5 6,1.8 4,1.8 4,8.2 6,8.2 6,6 5,6 5,4.5 10,4.5 10,9 8,10 2,10 0,9 0,1',),
}


def _lettering(name):
    """Set the abbreviation at full width. Its vertical axis is still 0–10."""
    return [
        [(58 + 302*j + 28*x, y) for x, y in (map(float, p.split(',')) for p in s.split())]
        for j, char in enumerate(name[:3].upper()) for s in _TYPE[char]
    ]


def _spans(loops, a, b):
    """Match the two edges of each inked stroke between successive vertices."""
    edges = []
    for loop in loops:
        for (x0, y0), (x1, y1) in zip(loop[-1:] + loop, loop):
            if min(y0, y1) <= (a+b)/2 < max(y0, y1):
                slope = (x1-x0)/(y1-y0)
                edges.append((x0 + (a-y0)*slope, x0 + (b-y0)*slope))
    edges.sort(key=sum)
    return zip(edges[::2], edges[1::2])


def _facet(c, loops, accent, index, count, upper, lower):
    """Project strokes and counters onto a pleat. Each edge has a height and slope."""
    paper, white = c.colors[:2]
    direction = (-1)**index
    y0, slope0 = upper
    y1, slope1 = lower

    def point(x, t, overlap=0):
        x += 32*(.5-t)*direction
        y = y0 + t*(y1-y0) + (x-500)*(slope0 + t*(slope1-slope0))
        return f'{x:.2f},{y+overlap:.2f}'

    # Extra cuts exactly at the vertices keep all the corners crisp. A slight
    # overlap between bands avoids fine seams when a PDF viewer antialiases.
    slices = {round((index+i/56)*10/count, 8) for i in range(57)}
    start, end = min(slices), max(slices)
    slices.update(y for loop in loops for _, y in loop if start < y < end)
    cuts = sorted(slices)
    for a, b in zip(cuts, cuts[1:]):
        p, q = a*count/10 - index, b*count/10 - index
        bleed = min(.8, (1-q)*(y1-y0-460*abs(slope1-slope0)))
        paths = []
        for (l0, l1), (r0, r1) in _spans(loops, a, b):
            paths.append(f'M{point(l0,p)} {point(r0,p)} {point(r1,q,bleed)} {point(l1,q,bleed)}Z')
        u = max(0, p if direction == 1 else 1-q)
        shade = c.mix(accent, paper, .72*u**1.5)
        if u < .2:
            shade = c.mix(shade, white, .9*(1-u/.2)**2)
        c.path(' '.join(paths), shade)


def _recess(c, loops, y, dx, center, slope, half, shade):
    # The letter's cross section at the fold continues behind the dates.
    for (left, _), (right, _) in _spans(loops, y, y):
        left, right = left + dx, right + dx
        u = center + (left-500)*slope
        v = center + (right-500)*slope
        c.poly([(left, u-half), (right, v-half), (right, v+half), (left, u+half)], shade)


def _strip(c, m, week, accent, center, slope):
    theta = atan(slope)
    angle = degrees(theta)
    for col, d in enumerate(week):
        x = 44 + (col+.5)*928/7
        y = center + (x-500)*slope
        if not d:
            c.line(x-11, y-11*slope, x+11, y+11*slope, c.colors[1], 1)
            continue
        dt = date(2027, m, d)
        color = accent if dt.weekday() > 4 else c.colors[1]
        c.text(x-43, y-43*slope, calendar.day_abbr[dt.weekday()].upper(),
               17, color, 'mono', 'center', rotate=angle-90)
        c.text(x-23.5*sin(theta), y+23.5*cos(theta), f'{d:02}', 67, color,
               'narrow', 'center', tracking=.5, rotate=angle)
        c.day(dt, x, y)


def _month(c, m):
    paper, ink, *accents = c.colors
    accent = accents[(m-1)%3]
    name = calendar.month_name[m]
    c.text(34, 90, name, 76, ink, 'italic', tracking=-3.2)
    c.text(965, 90, '2027', 76, ink, 'black', 'right', tracking=-5)
    c.text(500, 80, f'( {m:02} / 12 )', 18, accent, 'mono', 'center')

    # Open a cut at each week. The two outside folds absorb the change
    # in length so consecutive weeks retain the same pitch down the spine.
    loops = _lettering(name)
    weeks = c.weeks(m)
    count = len(weeks) + 1
    half = 39
    tilt = (40 if len(weeks) == 6 else 51) / 460
    upper = (126, 0)
    for i, week in enumerate(weeks):
        center = 751 + (i-(len(weeks)-1)/2)*212
        slope = tilt * (-1)**i
        _facet(c, loops, accent, i, count, upper, (center-half, slope))
        _recess(c, loops, (i+1)*10/count, -16*(-1)**i, center, slope, half,
                c.mix(paper, accent, .10))
        _strip(c, m, week, accent, center, slope)
        upper = (center+half, slope)
    _facet(c, loops, accent, count-1, count, upper, (1376, 0))


def draw(c, i, month):
    if i == 0:
        _annual(c)
    else:
        _month(c, month)
