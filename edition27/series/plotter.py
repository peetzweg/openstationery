"""Writing in blueprint ink. Each sheet reserves a pen-safe area per day."""
from calendar import day_name, month_name, monthrange
from datetime import date, timedelta
from math import sin, pi
from .flow import DAYS, ab, wd, rows, groups, anchor
from .forms import hatch, dims

BLUE = ('ffffff','073fce','002b9c','779dec','e8f1ff')
DYE = ('ffffff','0c45fa','001e68','7e9be8','ecf2ff')
RULER = ('ffffff','1127b3','001b66','7794df','f0f3ff')
DESIGNS = [
    ('blueprint-21','Blueprint 21','year','L',BLUE,'Three continuous weeks per line. A solid blue tab marks the first day of every month. The little dot fields take two short lines of handwriting at A1.'),
    ('perforation','Perforation','year','P',RULER,'A fortnight on each line. Follow the stepped month cuts down the page. Punch marks separate Saturdays and Sundays from the week.'),
    ('weekend-index','Weekend index','year','L',DYE,'Two banks of weeks. Saturday and Sunday each have double the writing space. Month names repeat at the leading edge and changes are flagged inside the week.'),
    ('reservoir','Reservoir','month','L',DYE,'The amount of room reflects the day. Saturday and Sunday expand into double-width dotted fields. Use the small circles to check off a daily priority.'),
    ('carbon-copy','Carbon copy','month','P',BLUE,'Lifted weekly sheets, divided into open daily panels. The depth of each fold marks the end of one week and the start of the next.'),
    ('daybook','Daybook','month','P',RULER,'One unbroken agenda with a wider planning column and a narrow reminder column. Week numbers sit on the spine. A fine clock scale marks the working day.'),
]


def dots(c,x,y,w,h,step=9):
    # Small square marks survive reduction better than subpixel circles.
    columns, rows = int(w/step), int(h/step)
    x += (w-columns*step)*.5
    y += (h-rows*step)*.5
    c.path(''.join(f'M{x+i*step:.2f} {y+j*step:.2f}h1' for i in range(columns+1)
                   for j in range(rows+1)),None,c.colors[3],1)


def blueprint(c):
    p,k,a,b,l=c.colors
    left,top=35,33
    w,h=64,52
    c.text(left-3,top+42,'2027',55,k,'bold',tracking=-4.2)
    for i in range(3):
        hatch(c,left+153+i*20,top+3,17,39,k,3.2+i*1.8,1.05)
    for row,dates in rows(c,21):
        y=top+row*h
        for g in groups(dates):
            d=g[0]
            x=left+(d-anchor(c)).days%21*w
            end=x+len(g)*w
            title=month_name[d.month].upper() if len(g)>=3 else ab(d)
            # The month continues as a ledge when it wraps to a new line.
            tab=min(124,len(g)*w-5)
            if d.day==1:
                c.rect(x,y,tab,13,k)
            else:
                c.line(x,y+1,x+tab,y+1,k,1)
                c.rect(x,y,2,13,k)
            c.text(x+5,y+10,c.month_label(d.month,f'{d.month:02}  {title}'),10,p if d.day==1 else k,'bold',maxw=tab-9,tracking=.32)
            if end-x>tab+28:
                c.line(x+tab+3,y+6.5,end-3,y+6.5,b,.62)
                for i in range(1,len(g)):
                    u=x+i*w
                    if u>x+tab+3:
                        n=5 if c.column(g[i].weekday())==0 else 2
                        c.line(u,y+6.5-n,u,y+6.5+n,k,.72)
                c.line(end-4,y+3,end-4,y+10,k,.8)
            c.line(x,y+13,end,y+13,k,.85)
            c.line(end,y+13,end,y+h-2,b,.58)
            for i,day in enumerate(g):
                u=x+i*w
                off=day.weekday()>4
                if off:c.rect(u,y+13,w,h-15,l)
                if day.day==1:
                    c.rect(u,y+12,23,16,k)
                    c.rect(u,y+13,3,h-14,k)
                elif day.weekday()==c.first:c.line(u,y+13,u,y+h-2,k,1.15)
                else:c.line(u,y+13,u,y+h-2,b,.55)
                c.text(u+5,y+25.7,f'{day.day:02}',13,p if day.day==1 else a,'bold',tracking=-.65)
                c.text(u+w-4,y+24.5,c.weekday_label(day.weekday(),wd(day)),9.2,k,'mono','right')
                if off:hatch(c,u+26,y+16,12,9,k,3,1)
                dots(c,u+7,y+32,49,15,7.8)
                c.day(day,u+w/2,y+32)
                c.field(day,u+4,y+29,w-7,20)
    # A ruled notes area occupies the otherwise empty end of December.
    x=left+(DAYS[-1]-anchor(c)).days%21*w+w+14
    c.text(x,top+17*h+10,c.label('NOTES'),10,k,'mono')
    for j in range(3):c.line(x,top+17*h+14+j*16,1379,top+17*h+14+j*16,b,.7)


def perforation(c):
    p,k,a,b,l=c.colors
    cw,rh=60,49
    x0=119
    c.text(36,68,'2027',36,k,'bold',tracking=-2.4,maxw=73)
    for i in range(14):
        x=x0+i*cw
        day=c.weekday(i)
        c.text(x+4,65,c.weekday_label(day,day_name[day][:3]),15,k,'sans',tracking=-.65)
        if day>4:hatch(c,x,36,cw-2,10,k,4)
        else:c.line(x,41,x+cw-2,41,b,.7)
    for r,ds in rows(c,14):
        y=77+r*rh
        for index,g in enumerate(groups(ds)):
            d=g[0]
            x=x0+(d-anchor(c)).days%14*cw
            X=x+cw*len(g)
            # The split gutter indexes both months when a row straddles the cut.
            y0=y+index*22
            if d.day==1:
                c.rect(37,y0,72,21,k)
            c.text(41,y0+15,c.month_label(d.month,ab(d)),14,p if d.day==1 else k,'bold',tracking=-.6)
            c.text(104,y0+14,f'{d.month:02}',10,p if d.day==1 else k,'mono','right')
            if index:c.line(39,y+21,108,y+21,k,.6)
            for i,t in enumerate(g):
                u=x+i*cw
                if t.day<=14:
                    c.line(u,y,u+cw,y,k,2)
                else:c.line(u,y,u+cw,y,b,.66)
                if t.day==1:
                    c.line(u,y,u,y+rh,k,2.2)
                    c.rect(u,y,cw,17,k)
                    c.text(u+cw-4,y+12,c.month_label(t.month,ab(t)),10,p,'bold','right')
                elif t.weekday()>=5:
                    for j in range(3):c.circle(u+cw-6-j*7,y+9,2.55,k)
                if t.day!=1:c.line(u,y,u,y+9,k,.8)
                c.text(u+4,y+13,t.day,14,p if t.day==1 else k,'bold',tracking=-.5)
                for j in range(2):c.line(u+4,y+30+j*14,u+cw-4,y+30+j*14,b,.42)
                c.day(t,u+cw/2,y+rh/2)
                c.field(t,u+3,y+18,cw-6,rh-20)
            c.line(X,y,X,y+9,k,.8)
        if r==0:
            hatch(c,x0,y,(ds[0]-anchor(c)).days*cw-6,rh-4,k,4,.78)
        if r==26:
            x=x0+((ds[-1]-anchor(c)).days%14+1)*cw
            c.line(x0,y+rh,x,y+rh,k,1)
            hatch(c,x+6,y,x0+14*cw-x-6,rh,k,4,.78)


def spans(c,width):
    x=0
    for i in range(7):
        dow=c.weekday(i)
        w=width*(2 if dow>4 else 1)/9
        yield x,w,dow
        x+=w


def index(c):
    p,k,a,b,l=c.colors
    c.text(31,101,'2027',90,k,'bold',tracking=-7)
    # This scale is the real length of each month, in days.
    for i,d in enumerate(DAYS):
        x=299+i*2.95
        c.line(x,97,x,49 if d.day==1 else 68 if d.weekday()>4 else 87,k,1.9 if d.weekday()>4 else .8)
        if d.day==1:c.text(x+4,58,c.month_label(d.month,ab(d)),12,k,'mono')
    lanes=list(spans(c,605))
    for bank in range(2):
        x0=96+682*bank
        for u,w,dow in lanes:
            x=x0+u
            if dow>=5:c.rect(x,122,w-.9,22,k)
            c.text(x+5,138,c.weekday_label(dow,day_name[dow] if dow>4 else day_name[dow][:3],dow>4),15,p if dow>4 else k,'bold',tracking=-.5)
        c.line(x0-61,145,x0+605,145,k,1)
    for r,ds in rows(c,7):
        bank,j=divmod(r,27)
        x0=96+682*bank
        y=145+j*30
        first=ds[0]
        c.text(x0-59,y+19,c.month_label(first.month,ab(first)),12,k,'bold',tracking=-.3)
        mon=anchor(c)+timedelta(days=r*7+c.column(0))
        c.text(x0-6,y+19,f'{mon.isocalendar().week:02}',10,k,'mono','right')
        c.line(x0-61,y+30,x0+605,y+30,b,.55)
        for t in ds:
            u,w,dow=lanes[c.column(t.weekday())]
            x=x0+u
            if dow>4:c.rect(x,y+1,w,28,l)
            if t.day<=7:c.line(x,y,x+w,y,k,1.65)
            if t.day==1:
                c.rect(x,y,21,30,k)
                c.text(x+25,y+10,c.month_label(t.month,ab(t)),8.6,k,'bold')
            else:c.line(x,y,x,y+30,b,.54)
            c.text(x+3,y+18,t.day,13,p if t.day==1 else a,'bold',tracking=-.6)
            c.day(t,x+w/2,y+15)
            c.field(t,x+23,y+(12 if t.day==1 else 3),w-26,15 if t.day==1 else 24)
    hatch(c,717,933,666,21,k,4,.72)


def reservoir(c,m):
    p,k,a,b,l=c.colors
    name=c.month_label(m)
    c.text(35,145,name,126 if c.lang=='hi' else 139,k,'sans',maxw=719,tracking=-9)
    c.text(1372,82,'2027',48,k,'bold','right',tracking=-3.6)
    c.text(1372,143,f'{m:02} / 12',17,k,'mono','right')
    # A section through a periodic corrugated surface, drawn in one ink.
    for j in range(94):
        t=j/93
        x=798+388*t
        dy=39*sin(t*2*pi+m*pi/6)
        c.path(f'M{x:.2f} 148 q-38 {-54-dy:.2f} 0 -99 q52 {42+dy:.2f} 0 99Z',None,k,.77)
    weeks=c.weeks(m)
    rh=739/len(weeks)
    for col,(xx,w,dow) in enumerate(spans(c,1323)):
        x=45+xx
        if dow>=5:c.rect(x,189,w-1,31,k)
        c.text(x+7,211,c.weekday_label(dow,day_name[dow],True),19,p if dow>=5 else k,'bold',tracking=-.8)
        c.line(x,220,x,959,b,.7)
        for row,week in enumerate(weeks):
            y=220+row*rh
            c.line(x,y,x+w,y,k,1.35)
            if not week[col]:
                hatch(c,x+3,y+3,w-6,rh-6,b,9,.55)
                continue
            d=date(2027,m,week[col])
            c.text(x+7,y+33,d.day,32,k,'sans',tracking=-1.8)
            c.circle(x+w-16,y+21,5,None,k,.95)
            dots(c,x+13,y+47,w-26,rh-58,13)
            c.day(d,x+w/2,y+rh/2)
            c.field(d,x+6,y+39,w-12,rh-44)
    c.line(1368,220,1368,959,b,.7)
    c.line(45,959,1368,959,k,1.4)


def copy(c,m):
    p,k,a,b,l=c.colors
    weeks=c.weeks(m)
    step=1068/len(weeks)
    c.text(42,142,c.month_label(m),121,k,'bold',tracking=-8,maxw=680)
    c.text(944,142,'2027',77,k,'sans','right',tracking=-6)
    for j in range(7):
        x=49+125*j
        dow=c.weekday(j)
        dims(c,x,x+125,235,c.weekday_label(dow,day_name[dow][:3].upper()),16)
        if dow>4:hatch(c,x+5,185,115,23,k,4,.76)
    for i,week in enumerate(weeks):
        y=291+i*step
        depth=24
        h=step-42
        # The folded edge is deliberately outside the writing area.
        c.poly([(49,y),(73,y-depth),(948,y-depth),(924,y)],l,k,.9)
        c.poly([(924,y),(948,y-depth),(948,y-depth+h),(924,y+h)],k)
        for j in range(0,int(h),5):c.line(924,y+j,948,y+j-depth,p,.8)
        c.rect(49,y,875,h,None,k,1.1)
        for j,n in enumerate(week):
            x=49+125*j
            if j:c.line(x,y,x,y+h,k,.64)
            c.line(x,y,x+depth,y-depth,k,.68)
            if not n:
                hatch(c,x+4,y+4,117,h-8,b,7,.6)
                continue
            d=date(2027,m,n)
            if d.weekday()>4:
                c.rect(x,y,125,34,k)
            c.text(x+7,y+26,f'{n:02}',25,p if d.weekday()>4 else k,'bold',tracking=-1)
            c.text(x+119,y+23,f'{d.timetuple().tm_yday:03}',11,p if d.weekday()>4 else k,'mono','right')
            for z in range(58,int(h)-6,24):c.line(x+8,y+z,x+117,y+z,b,.52)
            c.day(d,x+62.5,y+h/2)
            c.field(d,x+6,y+38,113,h-44)


def daybook(c,m):
    p,k,a,b,l=c.colors
    c.text(38,180,f'{m:02}',192,k,'sans',tracking=-16)
    c.text(309,96,c.month_label(m),73 if c.lang=='hi' else 80,k,'sans',tracking=-5,maxw=517)
    c.text(309,173,'2027',75,k,'bold',tracking=-5)
    c.text(954,96,c.weekday_label(date(2027,m,1).weekday(),day_name[date(2027,m,1).weekday()][:3].upper()),14,k,'mono','right')
    c.text(954,171,f'{monthrange(2027,m)[1]} {c.label("DAYS")}',14,k,'mono','right')
    # Short ticks at each half-hour from 08.00 to 18.00.
    x0=536
    for j in range(21):
        x=x0+j*9
        c.line(x,243,x,227 if j%2==0 else 236,k,.85)
        if j%4==0:c.text(x,219,f'{8+j//2:02}',10,k,'mono','center')
    c.text(50,238,c.label('WEEK'),11,k,'mono')
    c.text(105,238,c.label('DAY'),11,k,'mono')
    c.text(247,238,c.label('AGENDA'),11,k,'mono')
    c.text(746,238,c.label('REMINDER'),11,k,'mono')
    h=1124/monthrange(2027,m)[1]
    for j in range(monthrange(2027,m)[1]):
        d=date(2027,m,j+1)
        y=245+h*j
        if d.weekday()>=5:
            c.rect(97,y,128,h,k)
            c.rect(225,y,728,h,l)
        if d.weekday()==c.first or not j:
            mon=d+timedelta(days=c.column(0)-c.column(d.weekday()))
            c.text(48,y+24,f'{mon.isocalendar().week:02}',19,k,'mono')
            c.line(48,y,953,y,k,1.7)
        else:c.line(98,y,953,y,b,.59)
        fg=p if d.weekday()>=5 else k
        c.text(104,y+26,f'{d.day:02}',24,fg,'bold',tracking=-1)
        c.text(162,y+24,c.weekday_label(d.weekday(),wd(d)),15,fg,'mono')
        c.circle(944,y+h/2,4.7,None,k,.86)
        for t in range(11):c.line(x0+t*18,y,x0+t*18,y+4,b,.7)
        c.day(d,162,y+h/2)
        c.field(d,240,y+2,480,h-4)
    c.line(732,246,732,1369,k,.75)
    c.line(48,1369,953,1369,k,1.2)


def draw(c,i,month):
    if i<3:(blueprint,perforation,index)[i](c)
    else:(reservoir,copy,daybook)[i-3](c,month)
