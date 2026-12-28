"""Drawing with time. Every engraving uses the dates of the year as its input."""
import calendar
import math
from math import cos,sin,pi,hypot
from random import Random
from .flow import DAYS, MONDAY, groups, ab, wd

DESIGNS = [
 ('fault','Fault lines','year','P',('fafaf8','141414','ff3c12','b6b6b1','ebebe9'),'Twelve lifted sections. The two steep cuts on each ridge correspond to Saturday and Sunday.'),
 ('epicycle','Epicycle','year','P',('fffffd','0b0b0e','211ec3','939390','e5e5e5'),'Twelve gears, one tooth per date. Start at twelve o’clock and read clockwise. Each Sunday turns the curve inwards.'),
 ('register','Register','year','L',('ffffff','111111','db3018','858585','eeeeee'),'A field for stickers or pencil. Mondays carry a dot and weekends carry hatching. Each new month starts in reverse.'),
 ('advection','Advection','year','P',('f6f5f0','171714','ea4226','1745c1','b1aa91'),'Streamlines grow from the year’s twelve starting weekdays. Read the calendar in four rows beneath the drawing.'),
 ('interval','Interval','year','P',('17191c','fcfcf7','c6ff4c','969699','323539'),'A pulse train of twelve months. Cross out a day as it passes. Sundays are boxed, Mondays have a week number.'),
 ('twelve-faces','Twelve faces','year','L',('ffffff','171717','f94129','0018c1','ffd60a'),'The number of days sets the density of each mark. The first weekday rotates it. A compact index for a small wall.'),
]
def linepath(points):
    return 'M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
def dotcross(c,x,y,k,r=5):
    c.line(x-r,y,x+r,y,k,.8)
    c.line(x,y-r,x,y+r,k,.8)
def mast(c,subtitle,high=105):
    p,k,a,b,l=c.colors
    c.text(37,high,'2027',94,k,'bold',tracking=-6)
    c.text(300,high-30,subtitle,18,k,'sans',tracking=-.45)
    c.text(300,high-7,'01.01    /    31.12',11,k,'mono')
    c.text(c.w-46,high-30,'365 D',12,k,'mono','right')
    c.text(c.w-46,high-7,'52 W + 1 D',12,k,'mono','right')
    c.line(42,high+20,c.w-42,high+20,k,1)

def fault(c):
    p,k,a,b,l=c.colors
    mast(c,'Sections')
    for idx,ds in enumerate(groups(DAYS)):
        y=208+idx*102
        x=149
        step=26.2
        n=len(ds)
        def crest(t):
            f=(t+ds[0].weekday())%7
            cut=min(1,max(0,(f-4.2)/.8))*min(1,(7-f)/.55)
            return 11*sin(.035*t*2*pi+idx*.55)+4*sin(.45*t-idx*.2)-16*cut
        c.text(44,y,ab(ds[0]),29,k,'bold',tracking=-1.8)
        c.text(45,y+22,f'{idx+1:02} / {n}',10.8,k,'mono')
        for s in range(10,-1,-1):
            points=[(x+j*step/8-s*1.65,y+crest(j/8)+s*2.7) for j in range((n-1)*8+1)]
            c.path(linepath(points),None,k,1.3 if s in [0,10] else .55)
        for j,d in enumerate(ds):
            xx=x+j*step
            yy=y+crest(j)
            if d.weekday()>4:
                c.line(xx,yy,xx-16.5,yy+27,a,2.4)
            c.circle(xx,yy,2.7,k)
            c.text(xx,yy-9,d.day,12,k,'bold','center')
            c.text(xx-16.5,yy+41,wd(d)[:2],9.5,k,'mono','center')
            c.day(d,xx,yy)
        c.line(42,y+57,111,y+57,b,.65)


def epicycle(c):
    p,k,a,b,l=c.colors
    for j,g in enumerate(groups(DAYS)):
        x=189+311*(j%3)
        y=199+306*(j//3)
        def pt(t,r):
            angle=2*pi*t/len(g)-pi/2
            return x+cos(angle)*r,y+sin(angle)*r
        c.circle(x,y,102,None,b,.5)
        for s in range(20):
            points=[]
            for i in range(len(g)*8+1):
                t=i/8
                u=(t+g[0].weekday())%7
                lift=math.exp(-((u-5.72)/.85)**2)
                r=53+2.35*s-(10+s*.6)*lift+5*sin(t*(j%5+1)*2*pi/len(g)+s*.18)
                points.append(pt(t,r))
            c.path(linepath(points)+'Z',None,k,.75)
        for i,d in enumerate(g):
            dark=d.weekday()==6
            xx,yy=pt(i,131)
            wx,wy=pt(i,114)
            c.line(*pt(i,102),*pt(i,106),k,.9)
            if dark:c.circle(xx,yy,10,a)
            c.text(xx,yy+4.4,d.day,12.6,p if dark else k,'bold','center')
            c.text(wx,wy+3,wd(d)[0],8.4,k,'mono','center')
            c.day(d,xx,yy)
        c.text(x,y+5,ab(g[0]),16,k,'bold','center',tracking=-.5)
    c.line(50,1261,950,1261,k,1)
    c.text(46,1363,'2027',102,k,'sans',tracking=-7)
    c.text(948,1358,'January     —     December',16,k,'sans','right')


def register(c):
    p,k,a,b,l=c.colors
    # Twenty columns break the seven-day cadence and make the weekends walk across the page.
    for i,d in enumerate(DAYS):
        j=i+15
        x=38+j%20*67
        y=36+j//20*49
        if d.day==1:
            c.rect(x,y,64,18,k)
            c.rect(x,y+17,2,29,k)
            c.text(x+15,y+13,ab(d),10,p,'bold',maxw=21)
        elif d.weekday()>4:
            for v in range(0,66,4):
                c.line(x+v,y+46,x+min(v+23,64),y+46-min(23,64-v),c.mix(p,b,.57),.7)
                if v<23:c.line(x,y+46-v,x+23-v,y+23,c.mix(p,b,.57),.7)
        if d.weekday()==0:c.circle(x+55,y+34,4,a)
        elif d.day!=1:dotcross(c,x+55,y+34,b,3)
        c.text(x+4,y+14,d.day,13.2,p if d.day==1 else k,'bold')
        c.text(x+59,y+13,wd(d),10,p if d.day==1 else k,'mono','right')
        if d.day!=1 and j>15:c.line(x,y,x+64,y,k,.8)
        c.day(d,x+32,y+23)
        c.field(d,x+4,y+19,44,25)
    c.text(36,75,'2027',54,k,'bold',tracking=-3)
    c.text(245,73,'Monday',16,k)
    c.circle(232,67,4,a)
    c.text(427,73,'Saturday + Sunday',16,k)
    for i in range(7):c.line(388+i*4,74,401+i*4,61,k,.9)
    c.text(1018,72,'365',16,k,'mono','right')


def flowfield(c, x,y,w,h,seed):
    """Integrate both directions in a vector field. Reserve a tube around each accepted stroke."""
    p,k,a,b,l=c.colors
    rng=Random(seed)
    poles=[(rng.random()*w,rng.random()*h,g[0].weekday()/7) for g in groups(DAYS)]
    def field(xx,yy):
        angle=.28+1.62*sin(.004*xx+.006*yy+seed)+.74*cos(.011*xx-.008*yy)
        for u,v,weekday in poles:
            dx=xx-u
            dy=yy-v
            angle+=weekday*2.9*math.exp(-(dx*dx+dy*dy)/17600)
        return cos(angle),sin(angle)
    taken=set()
    for _ in range(1700):
        xx,yy=rng.uniform(0,w),rng.uniform(0,h)
        r=rng.choices([.9,1.45,3.8,8,15],[5,4,3,2,1])[0]
        if (int(xx/3),int(yy/3)) in taken: continue
        def walk(sign):
            sx,sy=xx,yy
            pts=[]
            for i in range(105):
                dx,dy=field(sx,sy)
                sx+=sign*dx*3
                sy+=sign*dy*3
                if not (r<sx<w-r and r<sy<h-r):break
                if (int(sx/3),int(sy/3)) in taken:break
                pts.append((sx,sy))
            return pts
        pts=walk(-1)[::-1]+[(xx,yy)]+walk(1)
        if len(pts)<7:continue
        color=rng.choices([k,a,b,l],[14,2,2,3])[0]
        path=linepath([(x+u,y+v) for u,v in pts])
        c.path(path,None,color,r)
        if r>6:
            c.path(path,None,p,.95)
        mark=int(r/6)+1
        for u,v in pts:
            for dx in range(-mark,mark+1):
                for dy in range(-mark,mark+1):
                    taken.add((int(u/3)+dx,int(v/3)+dy))

def matrix(c,ds,x,y,w,h,small=False):
    p,k,a,b,l=c.colors
    c.line(x,y,x+w,y,k,1)
    c.text(x,y+24,calendar.month_name[ds[0].month],20,k,'bold',tracking=-.8)
    c.text(x+w,y+23,f'{ds[0].month:02}',12,k,'mono','right')
    pitch=w/7
    for j,label in enumerate('SMTWTFS' if c.first else 'MTWTFSS'):
        c.text(x+(j+.5)*pitch,y+45,label,10.5,k,'mono','center')
    row=(h-50)/6
    for d in ds:
        xx=x+((d.weekday()-c.first)%7+.5)*pitch
        yy=y+50+((d.day-1+(ds[0].weekday()-c.first)%7)//7+.5)*row
        c.text(xx,yy+5,d.day,min(16,row*.81),a if d.weekday()==6 else k,'sans','center')
        c.day(d,xx,yy)


def advection(c):
    p,k,a,b,l=c.colors
    flowfield(c,44,43,912,535,2027)
    c.text(38,687,'2027',99,k,'bold',tracking=-6)
    for i,g in enumerate(groups(DAYS)):
        matrix(c,g,48+i%3*312,725+i//3*165,278,154)
        c.text(464+i*42,676,f'{g[0].timetuple().tm_yday:03}',11,k,'mono')
        c.line(464+i*42,653,464+i*42,651-g[0].weekday()*5,a,2)


def interval(c):
    p,k,a,b,l=c.colors
    mast(c,'Intervals')
    for idx,g in enumerate(groups(DAYS)):
        x=44+76*idx
        for j in range(42):
            xx=x+j*1.7
            y=300-140*abs(sin((j+idx)*pi/42)*cos(idx*.8+j*.07))
            c.line(xx,300,xx,y,a if j%7==g[0].weekday() else k,.76)
        c.text(x,353,ab(g[0]),24,k,'bold',tracking=-1)
        for d in g:
            yy=374+(d.day-1)*32
            if d.weekday()==6:c.rect(x,yy,71,30,a)
            c.line(x,yy,x+71,yy,b,.62)
            c.text(x+3,yy+20,d.day,14.4,p if d.weekday()==6 else k,'bold')
            day='W'+str(d.isocalendar().week).zfill(2) if d.weekday()==0 else wd(d)[:2]
            c.text(x+67,yy+19,day,10,p if d.weekday()==6 else a if d.weekday()==0 else k,'mono','right')
            c.day(d,x+35,yy+15)


def faces(c):
    p,k,a,b,l=c.colors
    c.text(36,138,'2027',142,k,'bold',tracking=-10)
    for idx,ds in enumerate(groups(DAYS)):
        x=39+(idx%4)*336
        y=199+(idx//4)*265
        xx=x+63
        yy=y+111
        t=(k,a,k,b,k,l,a,k,b,k,k,a)[idx]
        for j in range(len(ds)):
            angle=(j/len(ds))*2*pi+ds[0].weekday()
            beta=angle+(.7+idx*.18)
            r=60
            inner=12+15*sin((2+idx%6)*angle)
            c.line(xx+inner*cos(beta),yy+inner*sin(beta),xx+r*cos(angle),yy+r*sin(angle),t,2.75)
        matrix(c,ds,x+140,y,178,215)
        c.line(x,y,x+140,y,k,1)
        c.text(x,y+24,f'{ds[0].timetuple().tm_yday:03}',11,k,'mono')
    for i,t in enumerate([k,a,b,l]):
        c.circle(1162+59*i,116,24,t)


def draw(c,i,month):
    (fault,epicycle,register,advection,interval,faces)[i](c)
