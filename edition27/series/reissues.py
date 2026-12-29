"""Re-cut the original Typst tables as native, language-aware stationery."""
from calendar import month_abbr, day_abbr, monthrange
from datetime import date, timedelta
from math import cos, sin, tau, ceil

RUST=('fffaf1','211d1a','ae2a0f','857565','eddece')
BIC=('ffffff','102150','0042d8','7284aa','e9efff')
INK=('ffffff','141416','4d5056','87878c','efeff0')
VERM=('fffdf8','161517','d52c11','8d786c','f5ede2')
PINE=('f5f6ef','0e342c','006357','64867a','e2ece4')
DESIGNS=[
 ('recto','Recto','month','L',RUST,'A linen-coloured monthly sheet with a long writing line for each day and a separate bottom margin for notes.'),
 ('seven-lines','Seven lines','week','L',BIC,'A week in seven horizontal bands. Two ruled lines per day, a running month index and a dot grid for notes on every sheet.'),
 ('small-hours','Small hours','year','L',RUST,'Twelve open serif calendars in four columns. Red weekend dates and quiet rules separate the seasons.'),
 ('running-head','Running head','year','P',VERM,'Three weeks to a line. Each month opens with a vermilion tab and a stepped boundary that follows the days.'),
 ('day-columns','Day columns','year','L',BIC,'Twelve long columns of dates, with a mark at each new week. Read across to compare the same day of each month.'),
 ('fourfold','Fourfold','year','L',INK,'Twenty-eight continuous days on each line. Alternate months change tone and weekends carry a double rule.'),
 ('half-step','Half step','year','P',PINE,'Fourteen-day writing strips with a margin for week numbers. A green lead-in marks every change of month.'),
 ('six-pairs','Six pairs','year','P',VERM,'Two rows of six daily lists. Oversized italic month initials and red weekend dates keep a long plan easy to scan.'),
 ('day-slip','Day slip','month','P',INK,'One line for each day, plus a separate notes column. An open ledger for appointments and deadlines.'),
 ('twelve-up','Twelve up','year','P',PINE,'Quarterly shelves of three month logs with shaded weekend rows. The wide right side of each line is left clear for a pen.'),
 ('two-tides','Two tides','year','L',BIC,'Six months per bank of weeks, read down and across. A solid blue tab marks the first day of each month.'),
 ('week-scroll','Week scroll','year','P',INK,'One continuous column of 53 weeks with wide fields, stepped month edges and a narrow index.'),
 ('orbit-365','Orbit 365','year','P',VERM,'A polar year chart. Follow each spoke outwards through one week. Month bands run around the rim, weekends in red.'),
 ('index-37','Index 37','year','L',INK,'Twelve aligned runs of dates. Weekends line up from January to December and the leading cells stay open.'),
 ('double-entry','Double entry','year','L',PINE,'Two facing columns of weeks with seven ruled appointment spaces on each row.'),
 ('quarter-deck','Quarter deck','year','L',BIC,'Four quarter panels with blue month tabs and weekday headings. Each row starts on the same weekday.'),
 ('verso','Verso','year','P',INK,'A black typographic masthead over twelve compact calendars. The first of each month is set in reverse.'),
 ('watermark','Watermark','year','L',PINE,'A translucent pair of monumental year numerals behind a crisp four-column date grid.'),
 ('side-title','Side title','year','P',BIC,'A vertical blue year masthead and a narrow matrix of open calendars. Weekend columns share a blue wash.'),
 ('quarto','Quarto','year','L',VERM,'Four seasons set as parallel rows, with large quarter numbers and a continuous band through each weekend.'),
]
JAN=date(2027,1,1)
DAY=timedelta(days=1)

def month(c,m):
    return c.month_label(m,month_abbr[m].upper())

def weekday(c,j):
    return c.weekday_label(j,day_abbr[j].upper())

def draw(c,i,m):
    if i==0: recto(c,m)
    elif i==1: weekly(c)
    elif i in (3,5,6,10,11,14): roll(c,i)
    elif i in (4,7,8,9): lists(c,i,m)
    elif i==12: orbit(c)
    elif i==13: index(c)
    elif i==15: quarters(c)
    else: almanac(c,i)

def recto(c,m):
    p,k,a,s,t=c.colors
    c.text(48,142,c.month_label(m),128,k,'italic',maxw=990)
    c.text(1362,142,2027,66,a,'serif','right')
    for j in range(7):
        d=c.weekday(j)
        c.text(52+j*188,211,weekday(c,d),17,a if d>=5 else k,'bold')
    weeks=c.weeks(m)
    h=630/len(weeks)
    for r,week in enumerate(weeks):
        y=229+r*h
        for j,n in enumerate(week):
            x=49+188*j
            col=a if c.weekday(j)>=5 else k
            c.line(x,y,x+176,y,col,1.3)
            if n:
                c.day(date(2027,m,n),x+18,y+28)
                c.text(x+2,y+39,n,34,col,'serif')
                c.line(x,y+h-18,x+176,y+h-18,s,.55)
    c.text(49,925,c.label('Notes'),28,k,'italic')
    c.line(185,925,1362,925,s,.7)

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

def roll(c,i):
    p,k,a,s,t=c.colors
    heading(c)
    span={3:21,5:28,6:14,10:7,11:7,14:7}[i]
    across,down={10:(1,2),14:(2,1)}.get(i,(1,1))
    horizontal=i==10
    count=ceil(53*7/span/across/down)
    for panel in range(across*down):
        w=(c.w-46)/across-34
        h=(c.h-145)/down-36
        x0=57+panel*(w+34) if across==2 else 57
        y0=161+panel*(h+36) if down==2 else 161
        cols,rows=(count,7) if horizontal else (span,count)
        dx,dy=w/cols,h/rows
        for j in range(span):
            wd=c.weekday(j)
            if horizontal:c.text(x0-8,y0+(j+.53)*dy,weekday(c,wd),11,k,'mono','right')
            else:c.text(x0+j*dx+2,y0-7,weekday(c,wd),10 if span>14 else 12,a if wd>=5 else k,'mono',maxw=dx-4)
        dates={}
        for n in range(span*count):
            idx=panel*span*count+n
            d=JAN+(idx-c.column(4))*DAY
            r,j=divmod(n,span)
            if horizontal:r,j=j,r
            x,y=x0+dx*j,y0+dy*r
            if (r if horizontal else j)==0 and idx<371:
                c.text(x+2 if horizontal else x0-7,y0-7 if horizontal else y+13,
                       f'{((d+DAY*c.column(0)).isocalendar().week):02}',10,s,'mono','left' if horizontal else 'right')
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

def lists(c,i,m):
    p,k,a,s,t=c.colors
    cols,rows={4:(12,1),7:(6,2),8:(1,1),9:(3,4)}[i]
    if i==8:
        c.text(42,138,c.month_label(m),116,k,'italic',maxw=666)
        c.text(956,133,2027,61,k,'serif','right')
    else:heading(c)
    top=174 if m else 158
    w=(c.w-72)/cols
    h=(c.h-top-27)/rows
    cap={4:48,7:102,8:15,9:39}[i]
    pitch=(h-cap-17)/31
    for z in range(cols*rows):
        mo=m or z+1
        x=44+z%cols*w
        y=top+z//cols*h
        if not m:
            if i==7:
                c.text(x,y+76,month(c,mo)[0] if c.lang=='en' else month(c,mo),86,a,'italic',maxw=w-53)
                c.text(x+w-23,y+76,f'{mo:02}',16,k,'mono','right')
            else:c.text(x,y+cap-10,month(c,mo),min(26,cap*.61),k,'bold')
        else:c.text(709,y,c.label('Notes'),18,k,'mono')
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
        if m:c.line(687,y+cap,687,y+cap+31*pitch,k,.7)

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

def index(c):
    p,k,a,s,t=c.colors
    heading(c)
    for j in range(37):
        wd=c.weekday(j)
        x=119+j*33.8
        if wd>=5:c.rect(x,169,33.8,792,t)
        c.text(x+17,157,weekday(c,wd),11,k,'mono','center')
    for m in range(1,13):
        y=169+(m-1)*66
        c.line(43,y,1370,y,k,2 if m%3==1 else .6)
        c.text(44,y+25,month(c,m),20,k,'bold')
        for n in range(1,monthrange(2027,m)[1]+1):
            d=date(2027,m,n)
            x=119+(c.column(date(2027,m,1).weekday())+n-1)*33.8
            c.line(x,y,x,y+66,s,.5)
            if n==1:c.rect(x,y,33.8,24,k)
            c.text(x+17,y+18,n,16,p if n==1 else k,'bold' if n==1 else 'sans','center')
            c.day(d,x+17,y+13)
    c.line(43,961,1370,961,k)

def quarters(c):
    p,k,a,s,t=c.colors
    heading(c)
    for q in range(4):
        x=42+336*q
        c.text(x,186,f'{q+1:02}',40,k,'mono')
        for j in range(7):
            wd=c.weekday(j)
            c.text(x+56+39*j,215,weekday(c,wd),12,a if wd>=5 else k,'mono','center')
        m=q*3+1
        start=date(2027,m,1)
        for j in range(98):
            d=start+DAY*(j-c.column(start.weekday()))
            if d.year!=2027 or (d.month-1)//3!=q:continue
            u=x+37+39*(j%7)
            y=233+(j//7)*51
            if d.day==1:c.text(x,y+15,month(c,d.month),11,k,'bold',maxw=31)
            if d.month%3==2:c.rect(u,y,39,51,t)
            if d.day==1:c.rect(u,y,39,21,a)
            c.line(u,y,u+39,y,k,.7)
            c.line(u,y,u,y+51,s,.4)
            c.text(u+4,y+16,d.day,14,p if d.day==1 else a if d.weekday()>=5 else k,'bold')
            c.day(d,u+12,y+11)

def almanac(c,i):
    p,k,a,s,t=c.colors
    left,top,cols=43,170,4
    if i==16:
        cols,top=3,337
        c.text(29,270,2027,316,k,'black',maxw=930)
    elif i==17:
        top=66
        for j,v in enumerate(('20','27')):
            c.text(707,461+j*466,v,590,c.mix(p,a,.1),'black','center',1280)
        c.text(1365,43,2027,17,k,'mono','right')
    elif i==18:
        left,top,cols=249,65,3
        c.text(200,1362,2027,218,a,'black',rotate=-90)
        c.line(222,55,222,1361,k,2)
    elif i==19:
        left,top,cols=211,58,3
        c.text(46,45,2027,18,k,'mono')
    else:
        c.text(40,119,2027,113,k,'italic')
        c.line(370,114,1364,114,a,3)
    w=(c.w-left-17)/cols
    h=(c.h-top-20)/(12//cols)
    for m in range(1,13):
        x=left+(m-1)%cols*w
        y=top+(m-1)//cols*h
        if i==19 and m%3==1:c.text(36,y+108,f'{(m+2)//3:02}',112,a,'italic',maxw=140)
        if i!=17:c.line(x,y,x+w-26,y,k,1)
        c.text(x+2,y+34,c.month_label(m),30 if i!=18 else 24,k,'italic' if i in (2,19) else 'bold',maxw=w-41)
        dx=(w-26)/7
        pitch=(h-91)/6
        for j in range(7):
            wd=c.weekday(j)
            if i in (18,19) and wd>=5:c.rect(x+j*dx,y+44,dx,h-61,t)
            c.text(x+(j+.5)*dx,y+62,weekday(c,wd),11,a if wd>=5 else k,'mono','center')
        for r,week in enumerate(c.weeks(m)):
            for j,n in enumerate(week):
                if not n:continue
                xx=x+(j+.5)*dx
                yy=y+79+(r+.5)*pitch
                col=a if c.weekday(j)>=5 else k
                if i==16 and n==1:
                    c.circle(xx,yy,13,k)
                    col=p
                c.text(xx,yy+6,n,19 if i!=19 else 17,col,'serif' if i==2 else 'sans','center')
                c.day(date(2027,m,n),xx,yy)
