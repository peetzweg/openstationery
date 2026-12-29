"""Calendars drawn as working drawings. The grid is the illustration."""
from datetime import date,timedelta
from calendar import month_name, day_name, monthrange
from math import sin,cos,pi
from .flow import DAYS,groups,ab,wd
from .posters import dotcross,flowfield,linepath

INK=('ffffff','161616','111111','878787','ededed')
SIGNAL=('fafbf8','161719','f33d1a','868885','ebece9')
BLUE=('ffffff','111521','134aff','868b96','e8ecf5')

DESIGNS=[
 ('section-21','Section 21','year','L',INK,'Twenty-one days across at a fixed weekday pitch. Heavy cuts mark month boundaries. Each dimension line gives the month again.'),
 ('parallel','Parallel','year','P',SIGNAL,'Seven long writing lanes. Follow the stepped boundary across the first week of a new month.'),
 ('splices','Splice','year','P',INK,'Fourteen days per line. End ticks and half-tone patches mark the actual length of each month.'),
 ('plan-view','Plan view','year','L',BLUE,'Four quarter plans made of seven-day rooms. The week runs down, the quarter runs across.'),
 ('section-a','Section A–A','month','L',INK,'Seven bays with a ruled dimension chain. Put a short note below each date. Short headers distinguish weekends.'),
 ('fins','Day plates','month','P',SIGNAL,'Seven day columns on separated weekly plates. Every ledge is a day. The offset edge makes a place for a one-line annotation.'),
 ('atelier','Drawing office','month','P',BLUE,'Workday register with week cuts, fields for two parallel schedules and a rolling day count.'),
 ('marginalia','Marginalia','month','P',INK,'A light registration grid and a fine pencil baseline. The month is indexed by a strip of daily marks.'),
 ('track','Column studies','month','L',SIGNAL,'Seven columns of dates, with the hours running across each one. The workday ruler covers 08 to 18.'),
 ('drift','Drift','month','P',('fafaf8','131313','ea3b1a','3857b9','c8c8c2'),'A different current runs through the unoccupied days of each month. Fine horizontal rules leave room to write.')
]


def offset(c,d):
    return (d.weekday()-c.first)%7

def colday(c,j):
    return (c.first+j)%7

def dims(c,x,X,y,name,size=10,bg=None):
    p,k,*_=c.colors
    ww=X-x
    c.line(x,y,X,y,k,.7)
    for t in (x,X):
        c.line(t,y-7,t,y+7,k,.68)
        c.line(t-3.5,y+3.5,t+3.5,y-3.5,k,1.1)
    w=min(c.width(name,size,*c.type_style(name,'mono'))+11,ww-8)
    c.rect((x+X-w)/2,y-size*.67,w,size*1.3,bg or p)
    c.text((x+X)/2,y+size*.35,name,size,k,'mono','center',w-7)


def hatch(c,x,y,w,h,t,step=5,sw=.75):
    z=step/2
    segs=[]
    while z<w+h:
        u=max(0,z-h)
        v=min(w,z)
        segs.append(f'M{x+u:.2f} {y+z-u:.2f}L{x+v:.2f} {y+z-v:.2f}')
        z+=step
    c.path(''.join(segs),None,t,sw)


def weekend(c,x,y,w,h,mark=6):
    p,k,a,b,l=c.colors
    if c.weekends=='hatch':
        hatch(c,x,y,w,h,c.mix(p,b,.54) if c.slug in ('section-21','splices','parallel','plan-view') else b,max(4,mark*.67),.65)
    elif c.weekends=='tint':
        c.rect(x,y,w,h,c.mix(p,a,.15))
    else:
        c.circle(x+w-mark*.65,y+mark*.65,mark*.48,a)


def strip(c,month):
    start=date(2027,month,1)
    for i in range(-offset(c,start),42-offset(c,start)):
        d=start+timedelta(days=i)
        yield d if d.month==month else None


def section(c,count):
    p,k,a,b,l=c.colors
    n=(365+offset(c,DAYS[0])+count-1)//count
    left=43
    width=c.w-2*left
    cw=width/count
    top=42
    rh=(c.h-84)/n
    anchor=DAYS[0]-timedelta(days=offset(c,DAYS[0]))
    c.text(left-2,top+rh-6,'2027',rh*1.1,k,'bold',tracking=-rh*.065)
    for i in range(n):
        dates=[d for d in DAYS if (d-anchor).days//count==i]
        y=top+i*rh
        for g in groups(dates):
            start=g[0]
            x=left+(start-anchor).days%count*cw
            X=x+cw*len(g)
            name=(f'{start.month:02}   '+month_name[start.month].upper()) if len(g)>=2 else ab(start)
            dims(c,x,X,y+8,name,11.4)
            c.line(x,y+16,X,y+16,k,.7)
            for j,d in enumerate(g):
                xx=x+j*cw
                if d.weekday()>4:weekend(c,xx+1,y+33,cw-2,rh-35)
                if d.day==1:
                    c.line(xx,y+16,xx,y+rh,k,2.4)
                    c.rect(xx,y+16,cw,16,k)
                elif offset(c,d)==0:
                    c.line(xx,y+16,xx,y+rh,k,1.15)
                else:
                    c.line(xx,y+16,xx,y+rh,b,.58)
                c.text(xx+4,y+29,d.day,13.8,p if d.day==1 else k,'bold')
                if d.day==1:
                    c.text(xx+16,y+28,ab(d),9.2,p,'bold',maxw=20)
                c.text(xx+cw-4,y+28,wd(d),9.2,p if d.day==1 else k,'mono','right')
                c.day(d,xx+cw/2,y+rh*.65)
                c.field(d,xx+3,y+33,cw-6,rh-34)
            c.line(X,y+16,X,y+rh,k,.86)
            c.line(x,y+rh,X,y+rh,k,.85)
    if count==14:
        for i in range(3):
            x=c.w-left-42*i
            hatch(c,x-36,c.h-68,36,26,k,4+i*2)
    for x in (24,c.w-24):
        for y in (24,c.h-24):dotcross(c,x,y,k)


def parallel(c):
    p,k,a,b,l=c.colors
    c.text(37,104,'2027',47,k,'bold',tracking=-3,maxw=106)
    x0=165
    for i in range(7):
        x=x0+i*113
        j=colday(c,i)
        c.text(x+4,101,day_name[j][:3],27,a if j>4 else k,'sans',tracking=-1)
        if j>4:hatch(c,x,57,109,14,k)
    anchor=DAYS[0]-timedelta(days=offset(c,DAYS[0]))
    for g in groups(DAYS):
        row=((g[0]-anchor).days+3)//7
        yy=130+row*23.4
        c.text(39,yy+22,ab(g[0]),26,k,'bold',tracking=-1.4)
        c.text(40,yy+40,f'{g[0].month:02}',12,a,'mono')
        c.line(40,yy-3,146,yy-3,k,1)
        for d in g:
            j=offset(c,d)
            i=(d-anchor).days//7
            x=x0+j*113
            y=130+i*23.4
            if d.weekday()>4:weekend(c,x+25,y+1,85,21)
            c.line(x,y,x+113,y,k if d.day<=7 else b,1.75 if d.day<=7 else .6)
            c.line(x,y,x,y+23.4,k if d.day==1 else b,2.4 if d.day==1 else .55)
            if d.day==1:
                c.rect(x,y,24,23.4,a)
                c.rect(x+24,y+1,31,20,p)
                c.text(x+27,y+15,ab(d),10,a,'bold')
            c.text(x+4,y+16.5,d.day,13.8,p if d.day==1 else k,'bold')
            c.day(d,x+55,y+12)
            c.field(d,x+(56 if d.day==1 else 26),y+2,54 if d.day==1 else 84,19)
    c.line(x0,1370.2,956,1370.2,k,1)


def plan(c):
    p,k,a,b,l=c.colors
    for i in range(4):
        x0=76+674*(i%2)
        y0=130+451*(i//2)
        g=[d for d in DAYS if (d.month-1)//3==i]
        start=g[0]-timedelta(days=offset(c,g[0]))
        c.text(x0-35,y0-37,f'Q{i+1}',27,k,'bold',tracking=-1.5)
        for month in groups(g):
            x1=x0+(month[0]-start).days/7*44
            x2=x0+((month[-1]-start).days+1)/7*44
            dims(c,x1,x2,y0-46,month_name[month[0].month].upper(),13)
        for j in range(7):
            c.text(x0-10,y0+j*48+16,day_name[colday(c,j)][:2].upper(),12,k,'mono','right')
        for d in g:
            x=x0+((d-start).days//7)*44
            y=y0+offset(c,d)*48
            if d.weekday()>4:weekend(c,x+1,y+19,42,28)
            c.rect(x,y,44,48,None,b,.63)
            if d.day==1:c.rect(x,y,44,18,a)
            c.text(x+4,y+14,d.day,14,p if d.day==1 else k,'bold')
            c.text(x+41,y+14,ab(d) if d.day==1 else '',8.5,p,'mono','right')
            if d.day<=7:c.line(x,y,x,y+48,a,2.2)
            if d.day==1:c.line(x,y,x+44,y,a,2.2)
            if d.day>monthrange(2027,d.month)[1]-7:c.line(x+44,y,x+44,y+48,a,2.2)
            c.day(d,x+22,y+24)
            c.field(d,x+3,y+19,38,27)
        for j in range(14):
            monday=start+timedelta(days=j*7+(1 if c.first else 0))
            c.text(x0+j*44+22,y0-9,f'W{monday.isocalendar().week:02}',10,b,'mono','center')
    c.text(39,50,'2027',32,k,'bold',tracking=-2)
    c.line(142,40,1373,40,k,1)


def index(c,m,top=120):
    p,k,a,b,l=c.colors
    c.text(43,top,month_name[m],85,k,'sans',tracking=-5,maxw=c.w-400)
    c.text(c.w-46,top,'2027',38,k,'bold','right',tracking=-2)
    c.text(c.w-46,top-45,f'{m:02} / 12',13,k,'mono','right')
    c.line(48,top+26,c.w-48,top+26,k,1.2)


def section_a(c,m):
    p,k,a,b,l=c.colors
    index(c,m)
    top=221
    step=180
    for i in range(7):
        x=77+step*i
        j=colday(c,i)
        dims(c,x,x+step,top-29,day_name[j].upper(),14)
        c.line(x,top-38,x,top+712,b,.6)
    for i in range(6):
        y=top+i*118
        c.text(58,y+19,chr(65+i),13,k,'mono','right')
        c.text(1356,y+19,chr(65+i),13,k,'mono')
        c.line(65,y,1348,y,k,1.65)
    c.line(77,929,1337,929,k,1.65)
    c.line(1337,top-38,1337,929,b,.6)
    for i,d in enumerate(strip(c,m)):
        x=77+step*(i%7)
        y=top+118*(i//7)
        if d:
            if d.weekday()>4:weekend(c,x+50,y+5,126,21,10)
            c.text(x+7,y+28,d.day,26,k,'bold',tracking=-1.2)
            if d.weekday()<5:c.text(x+170,y+22,f'{d.timetuple().tm_yday:03}',11,b,'mono','right')
            for j in range(3):
                c.line(x+7,y+54+24*j,x+170,y+54+24*j,b,.45)
            c.day(d,x+90,y+59)
            c.field(d,x+7,y+33,163,78)
        else:
            c.line(x+3,y+115,x+177,y+3,b,.6)
        c.line(x,y,x,y+14,k,3.8)
    for x in (46,1368):
        for y in (193,930):dotcross(c,x,y,k,7)


def fins(c,m):
    p,k,a,b,l=c.colors
    index(c,m)
    for i in range(7):
        x=58+i*126
        c.text(x+5,221,day_name[colday(c,i)][:3],19,k,'sans')
        for j in range(45):
            c.line(x,235+j*24,x,241+j*24,b,.6)
    for i,d in enumerate(strip(c,m)):
        x=58+(i%7)*126
        y=326+(i//7)*177
        if d:
            off=44 if d.weekday()>4 else 0
            y-=off
            c.poly([(x,y),(x+31,y-31),(x+157,y-31),(x+126,y)],p,k,1.05)
            c.rect(x,y,126,82,p,k,1.1)
            c.poly([(x+126,y),(x+157,y-31),(x+157,y+51),(x+126,y+82)],p,k,1.05)
            for j in range(5,82,5):c.line(x+126,y+j,x+157,y+j-31,b,.6)
            if off:
                weekend(c,x+7,y+7,111,25,11)
                c.rect(x+4,y+3,40,31,p)
            c.text(x+8,y+28,d.day,26,a if off else k,'bold',tracking=-1.1)
            c.line(x+8,y+63,x+118,y+63,b,.55)
            c.day(d,x+63,y+41)
            c.field(d,x+7,y+35,109,38)
    c.line(47,1344,953,1344,k,1)
    c.text(47,1367,'+1     SAT / SUN',11,k,'mono')


def atelier(c,m):
    p,k,a,b,l=c.colors
    index(c,m)
    dates=[d for d in DAYS if d.month==m]
    for x,X,s in [(47,191,'DATE'),(191,536,'A'),(536,879,'B'),(879,953,'DAY')]:
        dims(c,x,X,177,s,12)
        c.line(x,194,x,1358,b,.65)
    for j,d in enumerate(dates):
        y=195+j*37.5
        if d.weekday()>4:weekend(c,122,y+3,65,31,11)
        if offset(c,d)==0:
            c.line(46,y,954,y,a,1.7)
            c.rect(47,y,40,37.5,a)
        else:c.line(47,y,953,y,b,.6)
        c.text(51,y+26,f'{d.day:02}',22,p if offset(c,d)==0 else k,'bold',tracking=-.7)
        c.text(94,y+24,wd(d)[:2],13,k,'mono')
        c.text(949,y+24,f'{d.timetuple().tm_yday:03}',14,k,'mono','right')
        for x in (204,549):
            c.circle(x,y+18,5,None,b,.7)
        c.day(d,372,y+18)
        c.field(d,216,y+2,312,33)
    c.line(47,1358,953,1358,k,1.5)


def margins(c,m):
    p,k,a,b,l=c.colors
    index(c,m)
    for i,d in enumerate(strip(c,m)):
        x=52+i%7*128
        y=289+i//7*158
        if i<7:
            c.text(x+7,y-29,day_name[colday(c,i)][:3],17,k,'sans')
        dotcross(c,x,y,k)
        if d:
            if d.weekday()>=5:weekend(c,x+40,y+12,76,15,11)
            c.text(x+8,y+28,d.day,20,k,'bold',tracking=-.9)
            c.line(x+7,y+129,x+116,y+129,b,.55)
            c.day(d,x+64,y+79)
            c.field(d,x+7,y+37,111,109)
    for j in range(7):dotcross(c,948,289+j*158,k)
    for i in range(7):dotcross(c,52+i*128,1237,k)
    for i in range(monthrange(2027,m)[1]):
        d=date(2027,m,i+1)
        x=52+i*29
        c.line(x,1348,x,1348-(42 if d.weekday()>4 else 18),k,2)
        if d.day==1 or offset(c,d)==0:c.text(x,1371,f'{d.day:02}',11,k,'mono')


def track(c,m):
    p,k,a,b,l=c.colors
    index(c,m)
    for i,d in enumerate(strip(c,m)):
        x=45+i%7*189
        y=209+i//7*123
        if i<7:dims(c,x,x+189,y-24,day_name[colday(c,i)][:3],16)
        if not d:continue
        c.line(x,y,x+182,y,k,1)
        c.text(x+3,y+44,d.day,43,k,'sans',tracking=-2)
        if d.weekday()>4:weekend(c,x+75,y+6,107,39,12)
        for j in range(11):
            xx=x+5+j*17
            c.line(xx,y+107,xx,y+(95 if j%5==0 else 101),a if j==5 else k,1)
            if j%5==0:c.text(xx,y+91,f'{8+j:02}',9.7,k,'mono','center')
        c.line(x+5,y+107,x+175,y+107,k,1)
        c.day(d,x+94,y+60)
        c.field(d,x+4,y+49,174,31)


def drift(c,m):
    p,k,a,b,l=c.colors
    index(c,m)
    slots=list(strip(c,m))
    for i,d in enumerate(slots):
        x=52+i%7*128
        y=327+i//7*163
        if i<7:
            dims(c,x,x+128,293,day_name[colday(c,i)][:3].upper(),13)
        if not d:continue
        c.line(x,y,x+122,y,k,1.1)
        c.text(x+4,y+31,d.day,26,k,'bold',tracking=-1)
        if d.weekday()>4:weekend(c,x+49,y+7,70,23,10)
        c.day(d,x+62,y+81)
        c.field(d,x+5,y+36,112,117)
    # Merge consecutive empty bays so the etching spills across columns.
    flowfield(c,47,159,907,101,m+2027)
    for i in range(0,42,7):
        for j in range(7):
            if slots[i+j] or (j and not slots[i+j-1]):continue
            n=next((k-j for k in range(j,7) if slots[i+k]),7-j)
            flowfield(c,52+j*128,327+(i//7)*163,128*n-8,148,m*100+i+j)
    c.text(50,1362,f'{date(2027,m,1).timetuple().tm_yday:03}    —    {date(2027,m,monthrange(2027,m)[1]).timetuple().tm_yday:03}',11,k,'mono')


def draw(c,i,month):
    if i==0:section(c,21)
    elif i==1:parallel(c)
    elif i==2:section(c,14)
    elif i==3:plan(c)
    else:(section_a,fins,atelier,margins,track,drift)[i-4](c,month)
