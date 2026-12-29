"""A5 inserts. All live content stays 10 mm inside the binding edges."""
from calendar import monthrange, day_abbr
from datetime import date

DESIGNS = [
    ('longhand','Longhand','month','P',('fffdf6','221b19','c62c14','f2d5bf','ac978b'),
     'Two half-month lists with a ruled notebook below. Red weekend tabs leave a full line for every date.'),
    ('sidenote','Sidenote','month','P',('ffffff','111722','184bd6','e7efff','899abc'),
     'One continuous agenda alongside a full-height dot grid for notes, sketches and lists. Blue bars mark weekends.'),
    ('rest-days','Rest days','month','L',('fdfdf9','10362d','0a6550','e0eee2','80a79b'),
     'A landscape week grid with extra-wide Saturdays and Sundays and a full-width ruled notes section.')
]


def draw(c,i,month):
    (longhand,sidenote,rest_days)[i](c,month)


def longhand(c,m):
    paper,ink,red,peach,rule=c.colors
    # A twelve-loop ribbon doubles as a month index.
    for j in range(12):
        x=76+j*71
        c.path(f'M{x} 72 c12 -40 24 -40 36 0 s24 40 35 0',None,red if j<m else peach,6)
    c.text(70,208,c.month_label(m),123,ink,'cooper-i',maxw=666)
    c.text(930,205,'2027',65,red,'slab','right',maxw=175)
    for n in range(1,monthrange(2027,m)[1]+1):
        col,r=divmod(n-1,16)
        x,y=72+444*col,252+r*52
        d=date(2027,m,n)
        day=d.weekday()
        if day>=5:
            c.rect(x,y+5,84,42,red,r=21)
        c.text(x+25,y+35,f'{n:02}',25,paper if day>=5 else ink,'bold','center')
        c.text(x+61,y+32,c.weekday_label(day,day_abbr[day][:2]),16,paper if day>=5 else ink,'bold','center')
        c.line(x+92,y+50,x+412,y+50,rule,1)
        if day==c.first:c.circle(x-9,y+26,3.8,red)
        c.day(d,x+25,y+26)
        c.field(d,x+94,y+2,315,47)
    c.line(72,1112,928,1112,ink,2.4)
    c.text(72,1160,c.label('Notes'),39,red,'cooper-i')
    for j in range(4):c.line(72,1212+j*48,928,1212+j*48,rule,1)
    c.memo=(74,1166,852,188)


def sidenote(c,m):
    paper,ink,blue,tint,rule=c.colors
    c.text(70,108,f'{m:02}',95,blue,'bold',tracking=-6)
    c.text(221,106,c.month_label(m),55,ink,'sans',maxw=320,tracking=-2)
    c.text(928,103,'2027',30,ink,'mono','right')
    c.line(72,135,928,135,ink,2)
    c.text(586,173,c.label('NOTES'),20,blue,'mono',tracking=2)
    # Optical register, twelve punched marks, current month reversed.
    for j in range(12):
        c.rect(710+j*19,154,9,20,blue if j==m-1 else tint)
    for n in range(1,monthrange(2027,m)[1]+1):
        d=date(2027,m,n)
        day=d.weekday()
        y=144+(n-1)*39
        if day>=5:
            c.rect(72,y,479,39,tint)
            c.rect(72,y,5,39,blue)
        c.line(72,y+39,551,y+39,rule,.8)
        if day==c.first:
            c.line(72,y,551,y,ink,1.9)
        color=blue if day>=5 else ink
        c.text(87,y+28,f'{n:02}',24,color,'bold')
        c.text(131,y+26,c.weekday_label(day,day_abbr[day].upper()),18,color,'mono')
        c.day(d,103,y+19)
        c.field(d,181,y+1,366,37)
    for j in range(35):
        for k in range(11):
            c.circle(586+k*34,195+j*34,1.55,rule)
    c.memo=(586,195,340,1156)


def rest_days(c,m):
    paper,ink,green,tint,rule=c.colors
    c.text(70,114,c.month_label(m),97,ink,'italic',maxw=645)
    c.text(1342,111,'2027',64,green,'serif','right')
    x=72
    weeks=c.weeks(m)
    pitch=576/len(weeks)
    for j in range(7):
        day=c.weekday(j)
        wide=day>=5
        w=230 if wide else 162
        if wide:c.rect(x,146,w,624,tint)
        c.text(x+9,174,c.weekday_label(day,day_abbr[day].upper()),20,green if wide else ink,'bold',tracking=2)
        c.line(x,189,x,770,rule,.9)
        for r,week in enumerate(weeks):
            n=week[j]
            if not n:continue
            y=190+pitch*r
            d=date(2027,m,n)
            c.text(x+9,y+26,str(n),26,green if wide else ink,'bold')
            c.day(d,x+22,y+17)
            c.field(d,x+7,y+29,w-14,pitch-31)
        x+=w
    c.line(x,189,x,770,rule,.9)
    for j in range(len(weeks)+1):c.line(72,190+pitch*j,1342,190+pitch*j,ink if not j else rule,2 if not j else 1)
    c.text(72,819,c.label('Notes'),40,ink,'italic')
    for j in range(3):c.line(72,861+j*42,1342,861+j*42,rule,.9)
    c.memo=(74,822,1266,121)
