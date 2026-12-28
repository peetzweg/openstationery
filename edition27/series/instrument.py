"""Engraved date scales. Orthographic drums and a swept, one-vane-per-day wheel."""
import calendar
from datetime import date
from math import cos, sin, pi, tau, sqrt, degrees, atan

PAPER = ('ffffff', '0a0a0a', '434343', '898989', 'd4d4d4')
DESIGNS = [
    ('day-drum', 'Day drum', 'year', 'P', PAPER,
     'Twelve engraved drums share a day scale. Read across each rim, with weekends reversed.'),
    ('impeller', 'Impeller', 'month', 'P', PAPER,
     'Read clockwise from the top. Each vane carries one date and each change of week opens a gap.'),
]


def path(points):
    return 'M' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in points)


def arc(c, x, y, r, h, start=0, stop=tau, stroke=None, width=.7, fill=None):
    n = max(10, int(abs(stop - start) * sqrt(r) * 1.6))
    pts = [(x + r * cos(t), y + h * sin(t))
           for t in (start + (stop-start)*j/n for j in range(n+1))]
    c.path(path(pts), fill, stroke or c.colors[1], width)


def axial(c, x, y, r, h, depth, black=False):
    """Turned boss with a tool line at its lower lip."""
    p, k, *_ = c.colors
    fill, edge = (k, p) if black else (p, k)
    c.rect(x-r, y, 2*r, depth, fill, k)
    arc(c, x, y+depth, r, h, fill=fill)
    arc(c, x, y, r, h, fill=p, width=1.2)
    if depth > 5:
        arc(c, x, y+depth-2.8, r, h, 0, pi, edge)


def year(c):
    p, k, *_ = c.colors
    cx, R, H = 522, 416, 125
    pitch = 83
    y0 = 259
    # An eccentric cam shifts one twelfth of a turn per month.
    jan1 = date(2027,1,1).weekday()
    for m in range(12, 0, -1):
        cy = y0+(m-1)*pitch
        offset = 32*sin(tau*(m-1)/12)
        x0 = cx+offset
        count = calendar.monthrange(2027, m)[1]
        r = 407 + (count-30)*5
        h = H*r/R
        def rim(x):
            return cy + h*sqrt(max(0, 1-((x-x0)/r)**2))

        axial(c, x0, cy, r, h, 50)
        # Black lower edge and a radiused, finely knurled outer shoulder.
        for dy, sw in [(2.6,.7), (46,.75), (49,3.8)]:
            arc(c,x0,cy+dy,r,h,0,pi,k,sw)
        for side in (-1, 1):
            for j in range(74):
                t = j*.0088
                x = x0+side*r*cos(t)
                y = cy+h*sin(t)
                c.line(x,y,x,y+48,k,1.33+.68*cos(t*14))
        # One raised sector for every date. A common projected pitch keeps
        # numerals open on the steep portions of the scale.
        step = 21.1
        left = x0-count*step/2
        for day in range(1, count+1):
            when = date(2027,m,day)
            x = left+(day-.5)*step
            y = rim(x)
            slant = atan((rim(x+1)-rim(x-1))/2)
            angle = degrees(slant)
            weekend = when.weekday() >= 5
            ink = p if weekend else k
            l, u = x-step/2, x+step/2
            if weekend:
                c.poly([(l,rim(l)), (u,rim(u)), (u,rim(u)+49), (l,rim(l)+49)],k,k,.5)
            c.line(l,rim(l)+3,l,rim(l)+10,ink,.85)
            c.line(l,rim(l)+39,l,rim(l)+46,ink,.7)
            c.day(when,x,y+20)
            c.text(x-5.5*sin(slant),y+24,f'{day:02}',15.5,ink,'sans','center',
                   maxw=18.4-7*sin(slant)**2,tracking=-.65,rotate=angle)
            c.text(x-3*sin(slant),y+37,when.strftime('%a')[:2].upper(),8.7,ink,'bold','center',tracking=.3,rotate=angle)

        # Concentric machining lines on the crown.
        for inset, sw in [(5,.65),(10,1.1),(26,1),(33,.65),(72,1.1),(78,.6)]:
            arc(c,x0,cy,r-inset,h-inset*H/R,width=sw)
        ticks = []
        for j in range(365):
            theta = tau*j/365-pi/2
            end = 26 if (j+jan1-c.first) % 7 == 0 else 17
            ticks.append(path((x0+cos(theta)*(r-i), cy+sin(theta)*(r-i)*H/R)
                              for i in [10,end]))
        c.path(''.join(ticks),None,k,.65)
        if m > 1:
            axial(c,cx,cy-43,295,89,43,True)
        else:
            for j in range(12):
                theta = tau*j/12-pi/2
                x, y = x0+cos(theta)*(r-53), cy+sin(theta)*(r-53)*H/R
                arc(c,x,y,10,3.2,width=1)
                arc(c,x,y,7.3,2.2,fill=k)
            arc(c,x0,cy,310,94,fill=k)
            for inset in range(4,18,4):
                arc(c,x0,cy+inset,304,91,pi,tau,p,.7)
            axial(c,cx,cy-3,241,73,15,True)
            for rad in (232,224,220,177,170):
                arc(c,cx,cy-3,rad,rad*H/R)
            axial(c,cx,cy-29,128,39,26,True)
            arc(c,cx,cy-29,114,34.4)
            arc(c,cx,cy-29,88,26.5,fill=k)

        c.text(40,cy+28,calendar.month_abbr[m].upper(),14,k,'bold',tracking=.3)
        c.line(40,cy+36,x0-r-6,cy+36,k,.65)
        c.circle(x0-r-6,cy+36,1.7,k)

    c.text(37,114,'2027',99,k,tracking=-7)
    c.text(704,68,'365',17,k,'sans','right')
    c.text(704,84,'DAYS',9.5,k,'bold','right',tracking=.5)
    c.line(720,54,720,85,k,.75)
    for i in range(7):
        x = 746 + 33*i
        wd = c.weekday(i)
        if wd >= 5:
            c.rect(x-15,49,30,41,k)
        ink = p if wd >= 5 else k
        c.text(x,68,53 if wd==jan1 else 52,17,ink,'sans','center')
        c.text(x,84,calendar.day_abbr[wd].upper(),9.5,ink,'bold','center')


def rotor(c,m):
    p, k, *_ = c.colors
    n = calendar.monthrange(2027,m)[1]
    cx,cy = 500,655
    squash = .885
    step = tau/n
    # The starting weekday sets blade rake, the month sets the phase.
    phase = tau*(m-1)/12
    rake = .86+date(2027,m,1).weekday()*.065
    def xy(t, r, z=0):
        return cx+r*sin(t),cy-r*cos(t)*squash+z

    # Separate the indexed ring and the hub along the shaft.
    z = 230
    axial(c,cx,cy+z,352,352*squash,16,True)
    for radius in (345,340,315,307,292):
        arc(c,cx,cy+z,radius,radius*squash)
    for j in range(n*10):
        theta = j*step/10
        c.line(*xy(theta,340,z),*xy(theta,315 if j%10==0 else 328,z),k,.8)
    axial(c,cx,cy+z-26,272,272*squash,26,True)
    for radius in (265,258,229):
        arc(c,cx,cy+z-26,radius,radius*squash)
    for j in range(n):
        x,y = xy(step*(j+.5),244,z-26)
        arc(c,x,y,9,9*squash)
        arc(c,x,y,5,5*squash,fill=k)
    axial(c,cx,cy+102,220,220*squash,102,True)
    for j in range(15,100,5):
        arc(c,cx,cy+102+j,220,220*squash,0,pi,p,.7)

    # Blade camber oscillates across the twelve leaves of the calendar.
    def sweep(v):
        return rake*v*v*cos(phase) + sin(phase)*.36*sin(tau*v)

    def vane(theta, w, depth):
        # A ruled surface between an inner bearing and the outer scale.
        def rail(u):
            return [xy(theta + w*u - sweep(t), 370-220*t, depth)
                    for t in (i/48 for i in range(49))]
        return rail(-.5) + rail(.5)[::-1]

    # Recessed black walls. The swept hatching follows the curvature of
    # the upper surface, opening up on the illuminated side of each blade.
    for depth in (26,0):
        for j in range(n):
            when = date(2027,m,j+1)
            t = (j+.5)*step
            gap = .19 if c.column(when.weekday())==0 or j==0 else .03
            theta, w = t+gap*step/2, step*(1-gap)
            c.poly(vane(theta,w,depth),p if depth==0 else k,k,.85)
            if depth: continue
            strokes=[]
            for l in range(1,22):
                frac = (l/22)**1.85
                pts = []
                for i in range(38):
                    v = i/37
                    u = -.5+frac*(.66+.29*cos(t+phase+v*3))
                    pts.append(xy(theta+w*u-sweep(v),370-220*v))
                strokes.append(path(pts))
            c.path(''.join(strokes),None,k,.92)
            # Rim segments comprise the day scale, including the weekend keys.
            weekend = when.weekday()>=5
            edge, ink = (k,p) if weekend else (p,k)
            def rim(r):
                return [xy(theta+w*(i/10-.5),r) for i in range(11)]
            c.poly(rim(370)+rim(454)[::-1],edge,k,1.25)
            c.path(path(rim(446)),None,ink,.75)
            for i in range(1,10):
                tt=theta+w*(i/10-.5)
                c.line(*xy(tt,446),*xy(tt,454 if i==5 else 450),ink,.9)
            x,y = xy(theta,408)
            c.day(when,x,y-6)
            c.text(x,y+2,f'{j+1:02}',28,ink,'sans','center',tracking=-1.3)
            c.text(x,y+20,when.strftime('%a').upper(),11,ink,'bold','center',tracking=.4)

    # An index on the face of the twelve-position inner race advances
    # one pitch each month. The shaft is bored through.
    axial(c,cx,cy-24,156,156*squash,25,True)
    for radius in (150,146,113,109):
        arc(c,cx,cy-24,radius,radius*squash)
    for j in range(12):
        t = tau*j/12
        if j==m-1:
            c.poly([xy(t+sign*i*.012,r,-24) for sign,r in [(1,146),(-1,113)]
                    for i in range(-20,21)],k)
        x,y = xy(t,129,-24)
        arc(c,x,y,8,8*squash,stroke=p if j==m-1 else k)
        arc(c,x,y,5,5*squash,fill=p if j==m-1 else k)
    axial(c,cx,cy-39,95,95*squash,15,True)
    for r in (90,84,81):
        arc(c,cx,cy-39,r,r*squash)
    arc(c,cx,cy-39,71,71*squash,fill=k)
    for j in range(6,41,4):
        arc(c,cx,cy-39+j,69,69*squash,pi,tau,p,.7)
    c.text(38,128,calendar.month_name[m],104,k,tracking=-4.5)
    c.text(953,127,'2027',38,k,'sans','right',tracking=-2)
    c.text(43,1356,f'{m:02} / 12',17,k,'bold',tracking=-.4)
    c.text(953,1356,f'{n} DAYS',12,k,'bold','right',tracking=.6)


def draw(c,i,month):
    if i == 0:
        year(c)
    else:
        rotor(c,month)
