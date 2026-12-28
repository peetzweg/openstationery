"""Linear writing surfaces — a month always has a visual address."""
import calendar as cal
from datetime import date, timedelta
from itertools import groupby

DESIGNS = [
 ('relay','Relay','year','L',('ffffff','191919','ff572d','1f46cd','dfff33'),'Three weeks across. A named rail follows each month onto the next line. Weekends have a wash of ink.'),
 ('typecase','Typecase','year','P',('fffdf6','1b1b19','ef4022','758465','f7e272'),'Read down a fortnight, across seven columns, then down to the next shelf. A letterpress index anchors each month.'),
 ('folio','Folio','year','P',('ffffff','141414','141414','858585','eeeeee'),'Two continuous weeks per line. A second month name appears at the right whenever a row crosses a boundary.'),
 ('staves','Staves','year','L',('fffef8','14392d','f1705d','8db9ed','ffcd55'),'Each block of three months starts on the same baseline. Follow the ribbons down, with a separate column for each week.'),
 ('tabs','Twelve tabs','year','L',('faf9f4','1b1b19','f44027','ffbfca','afcbed'),'Twelve index tabs run along the left edge. Each month starts in exactly the same column.'),
 ('new-wave','New Wave','year','P',('f8f8f6','001f98','ff4a1d','ffc800','b2ddfb'),'Two halves of the year, staggered to keep weekdays aligned. Add a key or a short list underneath each month.'),
 ('postmark','Postmark','year','P',('fffdf8','191f1a','e23228','a2c6aa','efc98b'),'Each month is a two-column address book. Short lines have room for a name, a place or a birthday.'),
 ('railway','Railway','year','L',('ffffff','1b1c28','e60043','004cfe','ffc900'),'Seven days per column with a dedicated station for every month. Follow ISO week numbers across the four tracks.'),
]
DAYS=[date(2027,1,1)+timedelta(days=i) for i in range(365)]
MONDAY=date(2026,12,28)
def ab(d):
    return cal.month_abbr[d.month].upper()
def wd(d):
    return cal.day_abbr[d.weekday()].upper()
def anchor(c):
    return MONDAY-timedelta(days=int(c.first==6))

def rows(c,n):
    for i,group in groupby(DAYS,lambda d:(d-anchor(c)).days//n):
        yield i, list(group)
def groups(ds):
    for _,g in groupby(ds, lambda d:d.month):
        yield list(g)
def shade(c,k,t):
    return c.mix(c.colors[0],k,t)


def relay(c):
    p,k,a,b,l=c.colors
    margin=31
    n=28 if c.w>2000 else 21
    cw=(c.w-2*margin)/n
    ch=(c.h-2*margin)/((368//n)+1)
    c.text(margin-2,margin+ch*.83,'2027',ch*1.14,k,'black',maxw=3.7*cw,tracking=-4)
    for i,ds in rows(c,n):
        y=margin+i*ch
        for g in groups(ds):
            start=g[0]
            x=margin+(start-anchor(c)).days%n*cw
            tint=(a,b,k)[(start.month-1)%3]
            # One continuous band in the margin of the cells. Repeat the month on the first partial rail.
            rail=len(g)*cw
            c.rect(x,y,rail-1,12,tint)
            name=(f'{start.month:02}   '+cal.month_name[start.month].upper()) if len(g)>=3 else ab(start)
            c.text(x+4,y+9.4,name,10,p,'bold',maxw=rail-12,tracking=.45)
            for j,d in enumerate(g):
                xx=x+j*cw
                if d.weekday()>4:c.rect(xx,y+12,cw,ch-12,shade(c,tint,.085))
                c.line(xx,y+12,xx,y+ch,k if d.day==1 else shade(c,k,.39),2.3 if d.day==1 else .72)
                if d.day==1: c.rect(xx+1,y+12,24,17,l)
                c.text(xx+4,y+25.8,d.day,14,k,'bold',tracking=-.5)
                c.text(xx+cw-4,y+24,wd(d),8.8,tint if d.weekday()>4 else k,'mono','right')
                c.day(d,xx+cw/2,y+ch*.6)
                c.field(d,xx+3,y+30,cw-6,ch-32)
            c.line(x+rail-1,y+12,x+rail-1,y+ch,shade(c,k,.39),.72)
        if i==368//n:
            c.line(margin,y+ch,margin+((369+bool(c.first))%n)*cw,y+ch,k,1)
            for j,t in enumerate((a,b,k)):
                c.circle(c.w-margin-72+j*30,y+ch-12,12,t)


def typecase(c):
    p,k,a,b,l=c.colors
    # Twenty-seven two-week columns laid out in four bands.
    w,h=930/7,1344/4
    for i,ds in rows(c,14):
        x=35+(i%7)*w
        y=35+(i//7)*h
        for g in groups(ds):
            start=g[0]
            yy=y+(start-anchor(c)).days%14*22
            tint=k if start.month%2 else a
            c.rect(x,yy,w-6,len(g)*22,shade(c,tint,.045))
            c.rect(x,yy,27,len(g)*22,tint)
            c.text(x+20,yy+len(g)*11,ab(start),21,p,'narrow','center',len(g)*22-6,rotate=-90)
            for j,d in enumerate(g):
                top=yy+j*22
                if d.weekday()>=5:c.rect(x+27,top,w-33,22,l if d.weekday()==6 else shade(c,b,.20))
                c.text(x+32,top+15.7,d.day,13.8,k,'bold')
                c.line(x+27,top,x+w-6,top,tint,1 if d.weekday()==0 or d.day==1 else .35)
                c.text(x+w-10,top+15,wd(d)[0],10.5,k,'mono','right')
                c.day(d,x+78,top+11)
    for j in range(13):
        y=1051+j*23
        c.line(842,y,959,y,shade(c,k,.38),.8)
    c.text(842,1041,'NOTES',17,k,'narrow')
    c.text(33,101,'2027',54,k,'narrow',tracking=-2)


def folio(c):
    p,k,a,b,l=c.colors
    c.text(21,166,'2027',190,k,'sans',tracking=-15)
    for j in range(12):
        x=599+91*(j%4)
        y=65+47*(j//4)
        c.text(x,y,f'{j+1:02}',16,b,'mono')
        c.text(x+27,y,cal.month_abbr[j+1],18,k,'bold')
    left,right=114,886
    cw=(right-left)/14
    for i,ds in rows(c,14):
        y=205+i*43.45
        for g in groups(ds):
            s=g[0]
            x=left+(s-anchor(c)).days%14*cw
            end=x+len(g)*cw
            if s==ds[0]:
                c.text(34,y+19,ab(s),19,k,'black')
                c.line(34,y,x,y,k,2 if s.day==1 else .65)
            if s.month!=ds[0].month:
                c.text(966,y+19,ab(s),19,k,'black','right')
                c.line(end,y,966,y,k,2)
            for j,d in enumerate(g):
                xx=x+j*cw
                if d.weekday()>4:c.rect(xx,y,cw,43.45,l)
                if d.day==1:
                    c.rect(xx,y,cw,18,k)
                    c.line(xx,y,xx,y+43.5,k,2)
                c.text(xx+4,y+13.8,d.day,13.8,p if d.day==1 else k,'bold')
                c.text(xx+cw-4,y+13,wd(d)[:2],10,p if d.day==1 else k,'mono','right')
                c.line(xx,y+20,xx,y+43.5,b,.5)
                c.day(d,xx+cw/2,y+22)
            c.line(x,y,end,y,k,2 if s.day==1 or (i and DAYS[(s-DAYS[0]).days-1].month==s.month and s.day<15) else .75)
    c.line(34,1378,966,1378,k,2)


def staves(c):
    p,k,a,b,l=c.colors
    c.text(26,113,'2027',113,k,'slab',tracking=-6)
    cw=1348/14
    for q in range(4):
        base=147+q*208
        ds=[d for d in DAYS if (d.month-1)//3==q]
        anchor=ds[0]-timedelta(days=(ds[0].weekday()-c.first)%7)
        for g in groups(ds):
            x=33+(g[0]-anchor).days/7*cw
            end=x+len(g)/7*cw
            shadeink=(a,b,l)[(g[0].month-1)%3]
            c.rect(x,base,end-x-2,36,shadeink,r=18)
            c.text((x+end)/2,base+26,cal.month_name[g[0].month],24,k,'slab','center')
            for d in g:
                xx=33+(d-anchor).days//7*cw
                y=base+41+((d.weekday()-c.first)%7)*22
                c.rect(xx,y,cw-3,21,shade(c,shadeink,.22 if d.weekday()<5 else .66),r=4)
                c.text(xx+4,y+15,d.day,13.6,k,'bold')
                c.text(xx+cw-8,y+14.5,wd(d)[0],10.3,k,'mono','right')
                c.day(d,xx+cw*.5,y+10)
    for j in range(7):
        x=726+j*cw
        c.text(x,104,cal.day_abbr[(j+c.first)%7],18,k,'slab')
        for u in range(7):
            c.circle(x+4+u*10,74,4,k if u==j else shade(c,k,.2))


def tabs(c):
    p,k,a,b,l=c.colors
    c.text(31,130,'2027',128,k,'black',tracking=-9)
    for i in range(12):
        x=380+83.25*i
        c.rect(x,37,83.5,95,[b,a,l][i%3])
        c.text(x+9,66,f'{i+1:02}',27,k,'mono')
        c.text(x+9,120,cal.month_abbr[i+1].lower(),32,k,'bold',tracking=-2)
    cw=1204/31
    for g in groups(DAYS):
        m=g[0].month
        y=159+(m-1)*67.8
        fill=(b,a,l)[(m-1)%3]
        c.rect(35,y,138,66,fill,r=10)
        c.rect(135,y,40,66,fill)
        c.text(45,y+47,ab(g[0]),44,k,'black',tracking=-2)
        for j,d in enumerate(g):
            x=175+j*cw
            c.rect(x,y,cw,66,shade(c,fill,.49 if d.weekday()>4 else .075))
            c.line(x,y,x,y+66,k,.6)
            c.text(x+4,y+17,d.day,15.2,k,'bold')
            c.text(x+cw-4,y+16,wd(d)[0],11,k,'mono','right')
            c.day(d,x+cw/2,y+33)
        c.line(175,y,1379,y,k,1)


def wave(c):
    p,k,a,b,l=c.colors
    c.text(30,132,'2027',146,k,'narrow',tracking=-5)
    for i in range(24):
        x=362+23.8*i
        c.poly([(x,130),(x+40,40),(x+56,40),(x+16,130)],(k,k,a,b)[i%4])
    for g in groups(DAYS):
        m=g[0].month-1
        col=m%6
        x=34+156*col
        y=170+608*(m//6)
        c.rect(x,y,151,53,(l,b)[m%2])
        c.text(x+9,y+41,cal.month_abbr[m+1].upper(),44,k,'narrow',tracking=-.5)
        for j in range(37):
            yy=y+55+j*14.5
            c.rect(x,yy,151,14.65,shade(c,k,.09 if (j+c.first)%7>4 else .02))
            c.line(x,yy,x+151,yy,k if j%7==0 else shade(c,k,.45),1 if j%7==0 else .44)
            n=j-(g[0].weekday()-c.first)%7
            if 0<=n<len(g):
                d=g[n]
                c.text(x+3,yy+11.7,d.day,11.8,k,'bold')
                c.text(x+147,yy+11,wd(d),9.2,k,'mono','right')
                c.day(d,x+75,yy+7)
            else:
                c.line(x+4,yy+7,x+17,yy+7,a,3)
        c.line(x,y+591,x+151,y+591,k,1.3)


def postmark(c):
    p,k,a,b,l=c.colors
    c.text(33,119,'Twenty',103,k,'italic',tracking=-5)
    c.text(970,119,'Twenty Seven',103,k,'italic','right',tracking=-5)
    c.line(34,158,966,158,k,1)
    for g in groups(DAYS):
        m=g[0].month-1
        x=34+(m%3)*317
        y=186+(m//3)*300
        t=a if m%3==0 else k
        c.text(x+5,y+33,cal.month_name[m+1],38,t,'serif',tracking=-1.4)
        c.text(x+291,y+32,f'{m+1:02}',20,t,'mono','right')
        for j,d in enumerate(g):
            xx=x+(j//16)*152
            yy=y+46+(j%16)*14.9
            if d.weekday()>4:c.rect(xx,yy,141,14.9,shade(c,b,.34))
            c.line(xx,yy,xx+141,yy,shade(c,k,.5),.55)
            c.text(xx+2,yy+11.6,d.day,12,k,'bold')
            c.text(xx+137,yy+10.7,wd(d)[:2],9.2,k,'mono','right')
            c.day(d,xx+70,yy+7)
        c.line(x,y+284.4,x+293,y+284.4,k,1.3)


def railway(c):
    p,k,a,b,l=c.colors
    # Thirteen or fourteen weeks per track, with transitions marked twice.
    c.text(30,112,'2027',108,k,'bold',tracking=-7)
    for m in range(12):
        x=333+m*86.8
        t=(a,b,k)[m%3]
        c.line(x,66,x+78,66,t,4)
        c.circle(x,66,8,p,t,4)
        c.text(x-8,103,cal.month_abbr[m+1],18,t,'bold')
    for row in range(4):
        y=142+row*208
        for col in range(14 if row==3 else 13):
            idx=13*row+col
            x=34+col*96
            start=anchor(c)+timedelta(weeks=idx)
            c.text(x,y+13,f'W{(start+timedelta(days=1)).isocalendar().week:02}',12,k,'mono')
            for j in range(7):
                d=start+timedelta(days=j)
                if d.year!=2027:continue
                t=(a,b,k)[(d.month-1)%3]
                yy=y+18+25*j
                c.rect(x,yy,93,24.5,shade(c,t,.14 if j>4 else .036))
                c.rect(x,yy,4,25,t)
                c.text(x+8,yy+17,d.day,14,k,'bold')
                c.text(x+89,yy+16,wd(d)[0],10,k,'mono','right')
                if j==0:
                    c.text(x+92,yy-5,ab(d),11,t,'bold','right')
                elif d.day==1:
                    c.text(x+70,yy+16,ab(d),11,t,'bold','right')
                c.day(d,x+47,yy+12)
        if row<3:
            c.text(1377,y+62,'0'+str(row+1),69,k,'narrow','right')


def draw(c,i,month):
    (relay,typecase,folio,staves,tabs,wave,postmark,railway)[i](c)
