"""Re-cut the original Typst tables as native, language-aware stationery."""
from calendar import month_abbr, day_abbr, monthrange
from datetime import date, timedelta
from math import cos, sin, tau, ceil

BIC=('ffffff','102150','0042d8','7284aa','e9efff')
INK=('ffffff','141416','4d5056','87878c','efeff0')
VERM=('fffdf8','161517','d52c11','8d786c','f5ede2')
DESIGNS=[
 ('seven-lines','Seven lines','week','L',BIC,'A week in seven horizontal bands. Two ruled lines per day, a running month index and a dot grid for notes on every sheet.'),
 ('running-head','Running head','year','P',VERM,'Three weeks to a line. Each month opens with a vermilion tab and a stepped boundary that follows the days.'),
 ('six-pairs','Six pairs','year','P',VERM,'Two rows of six daily lists. Oversized italic month initials and red weekend dates keep a long plan easy to scan.'),
 ('orbit-365','Orbit 365','year','P',VERM,'A polar year chart. Follow each spoke outwards through one week. Month bands run around the rim, weekends in red.'),
 ('verso','Verso','year','P',INK,'A black typographic masthead over twelve compact calendars. The first of each month is set in reverse.'),
 ('big-year','Big year','year','L',('ffffff','1a1a1a','4d4d4d','b3b3b3','ebebeb'),
  'Three weeks per row on a single landscape sheet. Grey weekends and dark month flags guide the eye. Each day leaves room for a handwritten or typed note.'),
]
JAN=date(2027,1,1)
DAY=timedelta(days=1)

def month(c,m):
    return c.month_label(m,month_abbr[m].upper())

def weekday(c,j):
    return c.weekday_label(j,day_abbr[j].upper())

def draw(c,i,m):
    (weekly,running_head,six_pairs,orbit,verso,big_year)[i](c)

def weekly(c):
    p,k,a,s,t=c.colors
    first=c.week_start()
    c.text(46,128,f'{c.month:02}',117,a,'bold')
    c.text(1364,124,2027,66,k,'bold','right')
    for m in range(1,13):
        x=258+(m-1)*76
        active=any((first+d*DAY).replace(day=1)==date(2027,m,1) for d in range(7))
        c.text(x,92,month(c,m),15,a if active else k,'mono')
        c.line(x,117,x+67,117,a if active else s,8 if active else .8)
    for j in range(7):
        d=first+j*DAY
        y=186+109*j
        col=a if d.weekday()>=5 else k
        if d.weekday()>=5:c.rect(46,y,917,109,t)
        c.line(46,y,963,y,col,1.1)
        if d.year==2027:
            c.text(53,y+68,f'{d.day:02}',56,col,'bold')
            c.text(159,y+40,weekday(c,d.weekday()),17,col,'mono')
            c.text(159,y+69,month(c,d.month),17,col,'mono')
            c.day(d,90,y+45)
        for h in (47,90):c.line(238,y+h,948,y+h,s,.6)
    c.line(46,949,963,949,k)
    c.line(1008,186,1364,186,a,3)
    c.text(1008,232,c.label('Notes'),26,a,'bold')
    for j in range(18):
        for r in range(35):c.circle(1012+20*j,265+20*r,1.12,s)

def heading(c):
    p,k,a,s,t=c.colors
    c.text(40,109,2027,86,k,'bold')
    for m in range(1,13):
        x=311+(m-1)*(c.w-350)/12
        c.text(x,82,month(c,m),14,k,'mono')
        c.line(x,105,x+(c.w-350)/12-8,105,a if m%3==1 else s,5 if m%3==1 else .85)

def running_head(c):
    p,k,a,s,t=c.colors
    heading(c)
    cols=21
    rows=ceil(53*7/cols)
    x0,y0=57,161
    dx,dy=(c.w-80)/cols,(c.h-181)/rows
    for j in range(cols):
        wd=c.weekday(j)
        c.text(x0+j*dx+2,y0-7,weekday(c,wd),10,a if wd>=5 else k,'mono',maxw=dx-4)
    dates={}
    for idx in range(cols*rows):
        d=JAN+(idx-c.column(4))*DAY
        r,j=divmod(idx,cols)
        x,y=x0+dx*j,y0+dy*r
        if j==0 and idx<371:
            c.text(x0-7,y+13,f'{((d+DAY*c.column(0)).isocalendar().week):02}',10,s,'mono','right')
        if d.year!=2027:continue
        dates[j,r]=d
        if d.month%2==0:c.rect(x,y,dx,dy,t)
        if d.weekday()>=5:
            for off in (2,4):c.line(x+dx-4,y+off,x+dx-11,y+off,a,.8)
        c.day(d,x+dx/2,y+dy/2)
        fs=min(15,dy*.54,dx*.32)
        if d.day==1:
            wide=dx>=55
            c.rect(x,y,dx,min(dy,fs*(1.55 if wide else 2.6)),a)
            c.text(x+3,y+fs*1.12,1,fs,p,'bold')
            c.text(x+dx-3,y+fs*(1.08 if wide else 2.22),month(c,d.month),fs*.85,p,'bold','right',dx-6)
        else:c.text(x+3,y+fs*1.15,d.day,fs,a if d.weekday()>=5 else k,'bold' if d.weekday()>=5 else 'sans')
    for (j,r),d in dates.items():
        x,y=x0+dx*j,y0+dy*r
        for u,v in [(0,1),(1,0),(0,-1),(-1,0)]:
            other=dates.get((j+u,r+v))
            if other and u+v<0:continue
            edge=not other or d.month!=other.month
            X,Y=x+(u==1)*dx,y+(v==1)*dy
            c.line(X,Y,X+(not u)*dx,Y+(not v)*dy,a if edge else s,1.6 if edge else .45)

def six_pairs(c):
    p,k,a,s,t=c.colors
    heading(c)
    top,cap=158,102
    w=(c.w-72)/6
    h=(c.h-top-27)/2
    pitch=(h-cap-17)/31
    for z in range(12):
        mo=z+1
        x=44+z%6*w
        y=top+z//6*h
        c.text(x,y+76,month(c,mo)[0] if c.lang=='en' else month(c,mo),86,a,'italic',maxw=w-53)
        c.text(x+w-23,y+76,f'{mo:02}',16,k,'mono','right')
        for n in range(1,monthrange(2027,mo)[1]+1):
            d=date(2027,mo,n)
            yy=y+cap+(n-1)*pitch
            if d.weekday()>=5:c.rect(x,yy,w-16,pitch,t)
            col=a if d.weekday()>=5 else k
            fs=min(21,pitch*.68)
            c.line(x,yy,x+w-16,yy,k if d.weekday()==c.first else s,1.1 if d.weekday()==c.first else .4)
            c.text(x+2,yy+pitch*.75,f'{n:02}',fs,col,'bold')
            c.text(x+fs*1.94,yy+pitch*.75,weekday(c,d.weekday()),fs*.71,col,'mono')
            c.day(d,x+fs*.7,yy+pitch*.5)

def orbit(c):
    p,k,a,s,t=c.colors
    c.text(42,214,2027,224,k,'bold',maxw=905)
    cx,cy=500,746
    def point(theta,r):
        return cx+r*sin(theta),cy-r*cos(theta)
    for j in range(8):
        c.circle(cx,cy,167+j*37,None,s,.55)
    for j in range(53):
        theta=tau*j/53
        c.line(*point(theta,167),*point(theta,426),s,.55)
        theta+=tau/106
        for r in range(7):
            d=JAN+(7*j+r-c.column(4))*DAY
            if d.year!=2027:continue
            x,y=point(theta,185.5+37*r)
            col=a if d.weekday()>=5 else k
            if d.day==1:
                c.circle(x,y,10,a)
                col=p
                c.line(*point(theta,427),*point(theta,439),a,1.5)
            c.text(x,y+4,d.day,12,col,'bold','center')
            c.day(d,x,y)
    for mo in range(1,13):
        first=(date(2027,mo,1)-JAN).days+c.column(4)
        n=monthrange(2027,mo)[1]
        angle=tau*(first+n/2)/371
        pts=[point(tau*(first+u*(n-.8)/24)/371,430) for u in range(25)]
        for u,v in zip(pts,pts[1:]):c.line(*u,*v,a if mo%2 else k,5)
        x,y=point(angle,450)
        c.text(x,y+6,month(c,mo),15,k,'bold','center')
    for j in range(7):
        wd=c.weekday(j)
        c.text(464,cy-81+j*29,f'{j+1:02}',15,s,'mono','right')
        c.text(490,cy-81+j*29,weekday(c,wd),18,a if wd>=5 else k,'bold')
    c.line(43,1267,957,1267,k)
    for j in range(7):
        wd=c.weekday(j)
        c.text(43+133*j,1324,weekday(c,wd),21,a if wd>=5 else k,'mono')
        for q in range(j+1):c.circle(48+133*j+q*12,1345,3,a if wd>=5 else k)

def verso(c):
    p,k,a,s,t=c.colors
    left,top,cols=43,337,3
    c.text(29,270,2027,316,k,'black',maxw=930)
    w=(c.w-left-17)/cols
    h=(c.h-top-20)/(12//cols)
    for m in range(1,13):
        x=left+(m-1)%cols*w
        y=top+(m-1)//cols*h
        c.line(x,y,x+w-26,y,k,1)
        c.text(x+2,y+34,c.month_label(m),30,k,'bold',maxw=w-41)
        dx=(w-26)/7
        pitch=(h-91)/6
        for j in range(7):
            wd=c.weekday(j)
            c.text(x+(j+.5)*dx,y+62,weekday(c,wd),11,a if wd>=5 else k,'mono','center')
        for r,week in enumerate(c.weeks(m)):
            for j,n in enumerate(week):
                if not n:continue
                xx=x+(j+.5)*dx
                yy=y+79+(r+.5)*pitch
                col=a if c.weekday(j)>=5 else k
                if n==1:
                    c.circle(xx,yy,13,k)
                    col=p
                c.text(xx,yy+6,n,19,col,'sans','center')
                c.day(date(2027,m,n),xx,yy)


def big_year(c):
    """Continuous three-week rows. Measurements are from the A3 master."""
    paper,number,flag,rule,weekend=c.colors
    mm=c.h/297
    pt=mm*25.4/72
    edge=5*mm
    offset=c.column(JAN.weekday())
    cols=21
    dx=(c.w-2*edge)/cols
    dy=(c.h-2*edge)/ceil((365+offset)/cols)
    size=16*pt/3
    bold='avenir-bold'
    # The original year sits in the unused days before 1 January.
    tracking=31*pt-c.width('2',48*pt,bold)
    c.text(edge+offset*dx/2,edge+dy/2+15*pt,JAN.year,48*pt,
           c.mix(paper,number,8/9),bold,'center',tracking=tracking)
    for i in range(365):
        d=JAN+i*DAY
        row,col=divmod(i+offset,cols)
        x,y=edge+col*dx,edge+row*dy
        wd=d.weekday()
        c.rect(x,y,dx,dy,weekend if wd>=5 else None,rule,.2*mm)
        c.day(d,x+dx/2,y+dy/2)
        c.field(d,x+2*pt,y+12*pt,dx-4*pt,dy-14*pt)
        baseline=y+size+2*pt
        if d.day==1:
            label=month(c,d.month)
            face=c.type_style(label,bold)[0]
            width=min(dx*.4,c.width(label,size,face))
            c.rect(x-.25*mm,y+.1*mm,.5*mm,dy-.2*mm,flag)
            c.rect(x,y+.1*mm,width+3.2*pt,10.516*pt,flag)
            c.text(x+1.6*pt,baseline,label,size,paper,bold,maxw=width)
        right=x+dx-2*pt
        digits=str(d.day)
        tracking=3*pt-c.width('0',size,bold)
        c.text(right,baseline,digits,size,number,bold,'right',tracking=tracking)
        c.text(right-(3*len(digits)+1)*pt,baseline,weekday(c,wd),size,
               c.mix(paper,number,2/3),'avenir','right',dx*.38)
