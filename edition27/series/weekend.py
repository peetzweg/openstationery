"""Off duty. Wide weekends, loose type, and compressible work weeks."""
from calendar import month_name, month_abbr, day_name, monthrange
from datetime import date,timedelta
from math import sin,cos,pi
from .flow import DAYS,wd,ab,anchor,groups,rows
from .forms import hatch,dims
from .plotter import dots

CLUB=('fffaf0','1a211e','e34324','144cae','ffbf18')
POOL=('fffdf2','142224','00795c','eb4b1f','ffcb25')
PEN=('ffffff','1038ba','0b2f99','7595e1','e9efff')
BLACK=('ffffff','121212','232323','919191','eeeeee')
DESIGNS=[
 ('tide-21','Tide 21','year','L',PEN,'Three weeks per line. Each weekend opens out to a pair of wider fields. A solid month tab and a fine connecting rule carry the date across the sheet.'),
 ('counterfoil','Counterfoil','year','P',BLACK,'A long register of tear-off week tickets. Circle a punch to reserve a weekend. Month tabs and ISO week numbers sit at opposite ends.'),
 ('index-twelve','Index twelve','year','L',PEN,'Twelve upright month strips on a shared weekday ruler. January through December start at their true weekday offsets.'),
 ('playbook','Playbook','year','L',CLUB,'Twelve bright month blocks. The pennants follow the quarters and shaded weekend squares leave space for short plans.'),
 ('long-weekend','Long weekend','month','L',CLUB,'Loose Cooper lettering, primary shapes and extra room on Saturdays and Sundays. The seven hanging forms above the month follow the widths of the seven days.'),
 ('slipcase','Slipcase','month','P',BLACK,'Each week is a folded paper sleeve. The shallow drawing at the top indexes the weeks in this month. A change of edge marks the weekend.'),
 ('field-trip','Field trip','month','P',POOL,'A different stack of shapes each month. The rounded display letters sit over open daily columns with weekend tickets and a line for one priority.'),
 ('soundings','Soundings','month','L',PEN,'A folded tide chart at the edge of a ruled agenda. The two halves run down the sheet, leaving a separate ledger for weekend ideas.'),
]


def reserve(c,d,x,y,w,h,top=18):
    c.day(d,x+w/2,y+h/2)
    c.field(d,x+3,y+top,w-6,h-top-2)


def lanes(c,total,ratio):
    unit=total/(5+2*ratio)
    x=0
    for j in range(7):
        a=c.weekday(j)
        w=unit*(ratio if a>=5 else 1)
        yield x,w,a
        x+=w


def tide(c):
    p,k,a,b,l=c.colors
    margin=35
    week=448
    cells=list(lanes(c,week,1.58))
    c.text(32,74,'2027',54,k,'bold',tracking=-4)
    for i in range(12):
        c.line(180+4*i,75,180+4*i,43+12*cos(i/2),k,2)
    for r,series in rows(c,21):
        y=33+r*52
        coords=[]
        for d in series:
            col=(d-anchor(c)).days%21
            x,w,dow=cells[col%7]
            x+=margin+week*(col//7)
            coords.append((x,w))
            if dow>=5:c.rect(x,y+13,w,37,l)
            if d.day==1:
                c.rect(x,y+1,2.7,49,k)
                c.rect(x,y+12,21,15,k)
            if col%7==0 or d.day==1:
                c.line(x,y+12,x,y+50,k,1.4)
            else:c.line(x,y+12,x,y+20,k,.68)
            c.text(x+4,y+24,d.day,13,p if d.day==1 else k,'bold',tracking=-.65)
            c.text(x+w-4,y+23,c.weekday_label(dow,wd(d)),9,k,'mono','right')
            if dow>=5:
                c.circle(x+w-29,y+19.5,3.8,None,k,1)
                hatch(c,x+22,y+15,w-58,9,k,3,.65)
            c.line(x+4,y+46,x+w-4,y+46,b,.47)
            reserve(c,d,x,y,w,51,27)
        i=0
        for g in groups(series):
            d=g[0]
            x=coords[i][0]
            i+=len(g)
            X=sum(coords[i-1])
            tag=month_name[d.month].upper() if X-x>135 else ab(d)
            text=c.month_label(d.month,f'{d.month:02}  {tag}')
            tfont,ttrack=c.type_style(text,'bold',.42)
            width=min(X-x-1,c.width(text,10,tfont,ttrack)+10)
            if d.day==1:
                c.path(f'M{x} {y}h{width}l7 6 -7 6 H{x}Z' if X-x-width>=8 else f'M{x} {y}h{width}v12H{x}Z',k)
            c.text(x+4,y+9.5,text,10,p if d.day==1 else k,'bold',maxw=width-7,tracking=.42)
            if X-x-width>14:
                c.line(x+width+9,y+6,X-3,y+6,b,.58)
                c.circle(X-4,y+6,1.8,k)
            c.line(x,y+12,X,y+12,k,.8)
    for i in range(3):
        x=927+i*153
        c.text(x,934,c.label(['HOLD','CONFIRMED','AWAY'][i]),9,k,'mono')
        c.circle(x-10,931,3.8,k if i==1 else None,k,1)
        if i==2:c.line(x-13,934,x-7,928,k,1)
        c.line(x-15,960,x+118,960,b,.7)


def counterfoil(c):
    p,k,a,b,l=c.colors
    c.text(35,90,'2027',74,k,'bold',tracking=-5)
    x0=119
    w=112
    h=23.34
    for j in range(7):
        x=x0+w*j
        dow=c.weekday(j)
        c.text(x,134,c.weekday_label(dow,day_name[dow][:3].upper()),16,k,'mono')
        if dow>=5:
            for n in range(14):c.circle(x+4+n*7.9,104,2.4,k)
    c.text(43,134,c.label('MONTH'),10,k,'mono')
    c.text(950,134,c.label('WK'),10,k,'mono','right')
    for r,ds in rows(c,7):
        y=146+h*r
        mon=anchor(c)+timedelta(days=r*7+c.column(0))
        c.text(952,y+16,f'{mon.isocalendar().week:02}',12,k,'mono','right')
        name=ds[-1]
        new=any(d.day==1 for d in ds)
        if new:
            c.rect(40,y,67,h,k,r=2)
            c.text(45,y+16,c.month_label(name.month,ab(name)),15,p,'bold',maxw=38,tracking=-.8)
            c.text(101,y+15,f'{name.month:02}',10,p,'mono','right')
        else:
            c.line(41,y,41,y+h,k,.7)
            c.text(46,y+15,c.month_label(name.month,ab(name)),10,b,'mono',maxw=56)
        for d in ds:
            x=x0+w*c.column(d.weekday())
            if d.weekday()>4:
                c.rect(x,y,w-1,h,l)
                c.circle(x+w-9,y+h/2,4,None,k,.8)
            if d.day<=7:c.line(x,y,x+w,y,k,1.5)
            else:
                c.path(''.join(f'M{x+i*4} {y}h2' for i in range(28)),None,b,.65)
            if d.day==1:
                c.rect(x,y,23,h,k)
                c.text(x+26,y+15,c.month_label(d.month,ab(d)),9,k,'bold',maxw=22)
            c.text(x+3,y+16,d.day,14,p if d.day==1 else k,'bold',tracking=-.7)
            c.day(d,x+w/2,y+h/2)
            u=50 if d.day==1 else 24
            c.field(d,x+u,y+2,w-u-(17 if d.weekday()>=5 else 4),h-4)
        c.circle(919,y+h/2,3,None,k,.65)
    c.line(40,146+h*53,953,146+h*53,k,1)


def twelve(c):
    p,k,a,b,l=c.colors
    c.text(31,93,'2027',73,k,'sans',tracking=-5.4)
    # A running miniature repeats the position of every weekend in the year.
    for i,d in enumerate(DAYS):
        x=262+3.05*i
        c.line(x,86,x,40 if d.day==1 else 58 if d.weekday()>4 else 77,k,1.8 if d.weekday()>4 else .8)
        if d.day==1:c.text(x+4,50,c.month_label(d.month,ab(d)),11,k,'mono')
    top=156
    h=21.7
    for r in range(37):
        y=top+r*h
        j=c.weekday(r)
        if j>=5:c.rect(37,y,1340,h,l)
        for x in (41,1347):
            c.text(x,y+14,c.weekday_label(j,day_name[j][:3].upper()),10,k,'mono',maxw=30)
        c.line(37,y,1377,y,k if j==c.first else b,.9 if j==c.first else .41)
    for m in range(1,13):
        x=77+(m-1)*105
        offset=c.column(date(2027,m,1).weekday())
        n=monthrange(2027,m)[1]
        c.rect(x,113,102,37,k)
        c.text(x+6,140,c.month_label(m,month_abbr[m]),24,p,'bold',maxw=66,tracking=-1)
        c.text(x+96,138,f'{m:02}',12,p,'mono','right')
        if offset:hatch(c,x+1,top+1,100,offset*h-2,b,5,.65)
        if 37-n-offset:hatch(c,x+1,top+h*(offset+n)+1,100,h*(37-offset-n)-2,b,5,.65)
        for i in range(n):
            d=date(2027,m,i+1)
            y=top+h*(i+offset)
            if not i:c.rect(x,y,24,h,k)
            c.line(x,y,x,y+h,k,.87)
            c.text(x+4,y+15,i+1,13,p if not i else k,'bold',tracking=-.63)
            c.day(d,x+51,y+h*.5)
            c.field(d,x+26,y+2,74,h-4)
    c.line(1337,top,1337,top+37*h,k,.87)
    c.line(37,top+37*h,1377,top+37*h,k,.87)


def blocks(c,x,y,u,n,axis=False):
    p,k,a,b,l=c.colors
    ink=[a,b,l,k]
    for i in range(4):
        t=(i+n)%4
        X=x+(0 if axis else i*u)
        Y=y+(i*u if axis else 0)
        color=ink[(i+n//3)%4]
        if t==0:c.circle(X+u/2,Y+u/2,u/2,color)
        if t==1:c.path(f'M{X} {Y+u}a{u} {u} 0 0 1 {u} {-u}v{u}Z',color)
        if t==2:
            c.poly([(X,Y+u),(X+u,Y),(X+u,Y+u)],color)
            c.circle(X+.22*u,Y+.22*u,.22*u,ink[(i+2)%4])
        if t==3:
            for j in range(3):c.rect(X+j*u/3,Y,u/3.08,u,color,r=u/6.2)


def playbook(c):
    p,k,a,b,l=c.colors
    c.text(32,116,'2027',108,k,'slab',tracking=-7)
    for i in range(3):blocks(c,343+i*343,41,85,i*3)
    for m in range(1,13):
        x=37+337*((m-1)%4)
        y=153+272*((m-1)//4)
        color=(a,b,k,a)[(m-1)//3]
        c.text(x,y+36,c.month_label(m),39,color,'slab',maxw=245,tracking=-1.8)
        c.text(x+322,y+33,f'{m:02}',18,color,'bold','right')
        for j in range(7):
            x0=x+j*46.5
            dow=c.weekday(j)
            if dow>4:c.rect(x0,y+43,46.5,214,c.mix(p,l,.31))
            c.text(x0+3,y+56,c.weekday_label(dow,day_name[dow][:2].upper()),11,k,'bold')
        for i,wk in enumerate(c.weeks(m)):
            for j,number in enumerate(wk):
                if not number:continue
                d=date(2027,m,number)
                u,v=x+j*46.5,y+61+i*32.5
                c.line(u,v,u+46.5,v,k,.73)
                c.text(u+2,v+12,number,12.5,k,'bold',tracking=-.4)
                reserve(c,d,u,v,46.5,32.5,14)


def long_weekend(c,m):
    p,k,a,b,l=c.colors
    slots=list(lanes(c,1323,1.91))
    ws=c.weeks(m)
    h=676/len(ws)
    c.text(41,197,c.month_label(m),151,k,'cooper-i',tracking=-4,maxw=919)
    c.text(1370,194,'2027',81,a,'slab','right',tracking=-5)
    for j,(u,w,dow) in enumerate(slots):
        x=45+u
        hue=(a,l,b,k)[(m+j//2+j)%4]
        v=23+7*((j+m)%3)
        if (j+m)%3==0:
            c.path(f'M{x} 34h{w-4}v{v/2}Q{x+w/2} {34+v*1.65} {x} {34+v/2}Z',hue)
        elif (j+m)%3==1:
            for i in range(5):c.rect(x+i*w/5,34,w/5-4,v,hue,r=min(v,w/5-4)/2)
        else:c.poly([(x,34),(x+w-4,34),(x+w-4,34+v)],hue)
        if dow>4:c.rect(x,243,w-1,39,b if dow==5 else a)
        c.text(x+7,271,c.weekday_label(dow,day_name[dow],True),23,p if dow>4 else k,'slab',tracking=-.75,maxw=w-13)
        for r,wk in enumerate(ws):
            y=282+r*h
            c.line(x,y,x+w,y,k,1.55)
            n=wk[j]
            if not n:
                if j==0 or wk[j-1]:c.text(x+6,y+25,c.label('Notes'),14,k,'bold')
                continue
            d=date(2027,m,n)
            c.text(x+7,y+35,n,36,k,'slab',tracking=-1.8)
            if dow>=5:
                c.circle(x+w-19,y+22,8,None,k,1.2)
                for i in (0,1):
                    c.line(x+8,y+h-12-i*29,x+w-13,y+h-12-i*29,c.mix(p,k,.38),.62)
            else:dots(c,x+12,y+52,w-26,h-65,17)
            c.line(x,y,x,y+12,k,2)
            reserve(c,d,x,y,w,h,43)
    c.line(45,958,1368,958,k,1.5)


def slipcase(c,m):
    p,k,a,b,l=c.colors
    weeks=c.weeks(m)
    c.text(40,138,c.month_label(m),119 if c.lang=='hi' else 130,k,'bold',tracking=-8,maxw=665)
    c.text(947,138,'2027',66,k,'sans','right',tracking=-4)
    for j in range(len(weeks)):
        u=746+34*j
        c.poly([(u,73),(u+19,54),(u+30,54),(u+11,73)],k)
        c.rect(u,73,11,7,None,k,.85)
        c.poly([(u+11,80),(u+30,61),(u+30,54),(u+11,73)],l,k,.74)
    h=1086/len(weeks)
    for j in range(7):
        x=69+j*123
        dow=c.weekday(j)
        dims(c,x,x+123,220,c.weekday_label(dow,day_name[dow][:3].upper()),15)
        if dow>=5:hatch(c,x,177,122,22,k,4,.72)
    for i,wk in enumerate(weeks):
        y=266+i*h
        depth=24+5*sin((i+m)*1.23)
        length=h-depth-24
        c.poly([(69,y),(930,y),(930,y+length),(69,y+length)],p,k,1.25)
        c.poly([(45,y+depth),(69,y),(69,y+length),(45,y+length+depth)],k)
        c.text(61,y+length/2+13,f'W{c.row_week(m,wk):02}',10,p,'mono','center',rotate=-90)
        c.poly([(45,y+depth+length),(69,y+length),(930,y+length),(906,y+length+depth)],l,k,1.2)
        for j,n in enumerate(wk):
            x=69+123*j
            c.line(x,y+length,x-24,y+length+depth,k,.77)
            if j:c.line(x,y,x,y+length,k,.84)
            if not n:
                hatch(c,x+4,y+4,115,length-8,b,8,.6)
                continue
            d=date(2027,m,n)
            c.text(x+6,y+35,n,34,k,'sans',tracking=-1.8)
            if d.weekday()>4:
                for t in range(4,119,4):c.line(x+t,y+length,x+t-24,y+length+depth,k,.85)
            c.text(x+111,y+27,f'{d.timetuple().tm_yday:03}',10,k,'mono','right')
            dots(c,x+10,y+55,103,length-69,12)
            reserve(c,d,x,y,123,length,44)


def field_trip(c,m):
    p,k,a,b,l=c.colors
    weeks=c.weeks(m)
    c.text(31,188,c.month_label(m),165,k,'bounce',maxw=720,tracking=-4)
    c.text(950,86,f'{m:02}',51,k,'bounce','right')
    c.text(950,163,'2027',48,k,'bounce','right',tracking=-1)
    for i in range(2):blocks(c,44+456*i,266,114,m+i*2)
    h=872/len(weeks)
    for j in range(7):
        x=45+130*j
        dow=c.weekday(j)
        c.text(x+3,458,c.weekday_label(dow,day_name[dow][:3]),27,a if dow>=5 else k,'bounce',maxw=120)
        for i,wk in enumerate(weeks):
            y=474+i*h
            n=wk[j]
            if not n:continue
            d=date(2027,m,n)
            if dow>=5:
                c.rect(x,y,124,39,b if dow==6 else a,r=19.5)
                c.circle(x+106,y+19,6,p)
            else:c.line(x,y,x+124,y,k,1.45)
            c.text(x+9,y+30,n,28,p if dow>=5 else k,'bounce')
            c.line(x+7,y+h-20,x+116,y+h-20,c.mix(p,k,.55),.66)
            reserve(c,d,x,y,124,h,47)


def soundings(c,m):
    p,k,a,b,l=c.colors
    c.text(37,156,c.month_label(m),136,k,'sans',tracking=-9,maxw=740)
    c.text(1368,162,'2027',114,k,'bold','right',tracking=-8)
    for i in range(68):
        points=[]
        for j in range(121):
            x=856+2*j
            y=101+47*sin(j*pi/64+i/19+m*pi/6)+i*.78-26
            points.append(f'{x} {y:.2f}')
        c.path('M'+'L'.join(points),None,k,.68)
    count=monthrange(2027,m)[1]
    for col in range(2):
        x=45+482*col
        for i in range(16):
            n=i+1+col*16
            y=234+45*i
            if n>count:
                hatch(c,x+1,y+1,453,43,b,8,.56)
                continue
            d=date(2027,m,n)
            if d.weekday()>4:c.rect(x,y,455,45,l)
            if d.weekday()==c.first:
                c.rect(x,y,42,45,k)
            c.text(x+6,y+31,f'{n:02}',24,p if d.weekday()==c.first else k,'bold',tracking=-1)
            c.text(x+49,y+28,c.weekday_label(d.weekday(),wd(d)),14,k,'mono')
            c.line(x,y,x+455,y,k if d.weekday()==c.first else b,1.7 if d.weekday()==c.first else .66)
            c.circle(x+439,y+22,5,None,k,1)
            c.day(d,x+220,y+22.5)
            c.field(d,x+92,y+4,329,37)
        c.line(x,954,x+455,954,k,1)
    x=1009
    weekends=[d for d in DAYS if d.month==m and d.weekday()>=5]
    c.text(x,222,c.label('Weekend plans'),24,k,'bold',maxw=355,tracking=-1)
    pitch=720/len(weekends)
    for i,d in enumerate(weekends):
        y=234+i*pitch
        c.line(x,y,1368,y,k,1)
        c.text(x+4,y+21,f'{c.weekday_label(d.weekday(),wd(d))}  {d.day:02}',13,k,'mono')
        dots(c,x+12,y+34,335,pitch-42,13)
    c.line(x,954,1368,954,k,1)


def draw(c,i,month):
    if i<4:(tide,counterfoil,twelve,playbook)[i](c)
    else:(long_weekend,slipcase,field_trip,soundings)[i-4](c,month)
