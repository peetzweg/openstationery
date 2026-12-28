"""Numerical sculpture. Orthographic depth surfaces become nested vector ink separations."""
from math import cos,sin,pi,hypot
from functools import lru_cache
import calendar
import numpy as np
from contourpy import contour_generator
from simplification.cutil import simplify_coords
from .flow import DAYS,groups,ab,wd

DESIGNS=[
 ('quicksilver','Quicksilver','month','P',('f5f4f2','0e0e0e','e83611','718096','fcfdff'),'A continuous, reflective knot turns behind the month. Read down the two rails, with a colour change on weekends.'),
 ('afterimage','Afterimage','month','P',('100e13','fffffa','ff4820','c1030f','411397'),'A refracting screen samples an imaginary light source through narrow vertical lenses. Read down the weeks.'),
 ('spore','Spore','month','P',('16161a','eeeef0','e1ff20','4c4a4b','bababb'),'A halftone relief grows a lobe for every weekday. Read clockwise around the edge from the top left.'),
 ('membrane','Membrane','month','L',('f7f7f5','111115','1444f1','bbc1d2','f2f4ff'),'A twisted mesh opens at each week boundary. Week labels follow the declining edge, with the month on the long axis.'),
 ('silica','Silica','year','P',('e9eaec','151415','f6350d','7688ba','ffffff'),'A chrome orbit separates two banks of six months. Look for the day of the week above each column.'),
 ('glasshouse','Glasshouse','year','L',('100f11','fafafa','c4e6f4','4048cc','fa471d'),'A fluted glass field moves through the year in four bands. The turning angle changes at every quarter.'),
]

def dates(m):
    return [d for d in DAYS if d.month==m]

def point(t,angle,mode):
    if mode=='silica':
        x,y,z=214*sin(2*t+.45),544*cos(t),248*sin(t)
        return x+38*sin(5*t),y,z,79+30*sin(3*t+.4)
    # A trefoil with a rippling radius, spun about two axes.
    x=138*(sin(t)+2*sin(2*t))
    y=138*(cos(t)-2*cos(2*t))
    z=-185*sin(3*t+.25)
    beta=.43*sin(angle)
    y,z=y*cos(beta)-z*sin(beta),y*sin(beta)+z*cos(beta)
    return x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle),z,91+19*cos(5*t+angle)


def surface(m,mode):
    w,h=(675,1290) if mode=='silica' else (1040,1080)
    z=np.full((h,w),-1000.,dtype=np.float32)
    for t in np.linspace(0,2*pi,1800):
        x,y,d,r=point(t,m*.49+.45,mode)
        x+=w/2
        y+=h/2
        l,rgt=max(0,int(x-r)),min(w,int(x+r)+2)
        top,bot=max(0,int(y-r)),min(h,int(y+r)+2)
        if top>=bot or l>=rgt:continue
        yy,xx=np.ogrid[top:bot,l:rgt]
        dist=r*r-(xx-x)**2-(yy-y)**2
        patch=z[top:bot,l:rgt]
        np.maximum(patch,d+np.sqrt(np.maximum(0,dist)),out=patch,where=dist>0)
    # Reflection of a striped photographic light tent in a polished surface.
    gy,gx=np.gradient(z)
    nz=1/np.sqrt(1+gx*gx+gy*gy)
    rx,ry,rz=-2*gx*nz*nz,-2*gy*nz*nz,2*nz*nz-1
    sky=ry*.78+rz*.32+.31*rx+.13*np.sin(5*rx+3*rz)
    val=.46-.34*np.tanh(sky*8)+.16*rx
    val+=.90*np.exp(-((sky-.29)/.11)**2)+.55*np.exp(-((sky-.5)/.027)**2)
    val-=.70*np.exp(-((sky+.4)/.12)**2)
    val+=.54*np.exp(-((rx+.66+.18*ry)/.08)**2)
    val-=.6*np.exp(-((rx-.64+.22*ry)/.035)**2)
    val=np.clip(val,.008,1)
    val[z<-900]=-1
    return val


def compound(region,tolerance=.53):
    pts,paths=region
    parts=[]
    for p,offsets in zip(pts,paths):
        for i,j in zip(offsets,offsets[1:]):
            if j-i<6:continue
            poly=simplify_coords(p[i:j],tolerance)
            if len(poly)>3:
                parts.append('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in poly)+'Z')
    return ''.join(parts)


@lru_cache(maxsize=14)
def metal(m,mode):
    light=surface(m,mode)
    h,w=light.shape
    cg=contour_generator(x=np.arange(w),y=np.arange(h),z=light,fill_type='OuterOffset')
    return [(v,compound(cg.filled(v,2))) for v in np.linspace(0,1,33,endpoint=False)]


def chrome(c,m,x,y,scale,mode):
    p,k,a,b,l=c.colors
    start=len(c.elements)
    for v,path in metal(m,mode):
        if path:
            ink=c.mix(k,b,v/.51) if v<.51 else c.mix(b,l,(v-.51)/.49)
            c.path(path,ink)
    c.elements.insert(start,f'<g transform="translate({x} {y}) scale({scale})">')
    c.elements.append('</g>')


def quicksilver(c,m):
    p,k,a,b,l=c.colors
    c.text(33,183,f'{m:02}',206,k,'sans',tracking=-17)
    c.text(946,180,'2027',39,k,'bold','right',tracking=-2.7)
    c.line(49,219,950,219,k,1)
    name=calendar.month_name[m]
    c.text(36,1337,name,154,k,'sans',maxw=911,tracking=-10)
    # Type and foreground puncture different layers of the knot.
    chrome(c,m,35,221,.89,'mercury')
    for j,d in enumerate(dates(m)):
        right=j>=16
        x=947 if right else 46
        y=271+(j%16)*59.2
        color=a if d.weekday()>4 else k
        c.rect(x-80 if right else x-5,y-30,85,39,p)
        c.text(x,y,f'{d.day:02}',32,color,'bold','right' if right else 'left',tracking=-1.85)
        c.text(x+(-51 if right else 53),y-11,wd(d),11.2,color,'mono','right' if right else 'left')
        c.day(d,x+(-24 if right else 24),y-12)
    c.line(49,1195,950,1195,k,1)


def glass(c,x,y,width,height,phase,strips,rotate=False):
    p,k,a,b,l=c.colors
    # Solid vector slivers. A sinusoidal lens bends a second wave inside each flute.
    step=width/strips
    for i in range(strips):
        u=(i+.5)/strips
        ang=u*7.7+phase
        lift=.44+.155*cos(ang)+.095*sin(1.7*ang+1)
        radius=.27+.115*sin(ang-1.6)+.02*sin(6*ang)
        for j in range(10):
            t=(j+.5)/10
            h=radius*(.37+.58*(1-t*t)+.18*abs(sin(t*pi)))
            centre=lift+.165*(t-.5)*cos(ang)
            col=c.mix(b,a,.16+.84*abs(cos(u*2.7+phase/2))**1.25)
            edge=c.mix(p,l,.42+.45*abs(sin(u*2+phase)))
            xx=x+(i+j*.1)*step
            # Shade with elliptical isolines on either side of the caustic.
            for k0 in range(12):
                f=k0/12
                col0=c.mix(p,edge,2*f) if f<.5 else c.mix(edge,col,2*f-1)
                high=h*(1-f*.78)
                c.rect(xx,y+(centre-high)*height,step*.1+.6,high*height*2,col0)

def afterimage(c,m):
    p,k,a,b,l=c.colors
    glass(c,-2,118,1004,1100,.22+m*.45,34)
    c.text(33,161,calendar.month_name[m],161,k,'sans',tracking=-14,maxw=928)
    c.text(46,227,'2027',31,k,'bold',tracking=-2)
    c.text(953,227,f'({m:02})',31,k,'sans','right',tracking=-1.6)
    # Align a slim negative lane to the top of each column of dates.
    for j in range(7):
        x=42+j*132
        d=c.weekday(j)
        c.rect(x,1057,124,321,p)
        c.text(x+4,1085,calendar.day_abbr[d],20,k,'sans',tracking=-.65)
        c.line(x+4,1101,x+118,1101,k,2 if d>4 else .6)
    for d in dates(m):
        j=c.column(d.weekday())
        row=(d.day-1+c.column(date_start(m)))//7
        x=48+j*132
        y=1143+row*43
        c.text(x,y,d.day,35,a if d.weekday()>4 else k,'sans',tracking=-2.2)
        c.day(d,x+21,y-14)

def date_start(m):return calendar.monthrange(2027,m)[0]


def spore(c,m):
    p,k,a,b,l=c.colors
    # A modulated seven-lobed harmonic shell engraved into a dot screen.
    ds=dates(m)
    for row in range(-72,73):
        for i in range(-72,73):
            u,v=(i+(row%2)*.5)/71,row/71
            t=hypot(u,v)
            phi=np.arctan2(v,u)
            limit=.82+.095*cos(phi*7+m*.33)+.069*sin(phi*4-m*.7)
            if t>limit:continue
            z=(1-(t/limit)**2)**.5
            light=.52+.36*cos(19*z+.7*sin(13*phi)*t+m*.4)+.32*sin(phi*3+t*4+m*.88)
            r=3.18*min(1.18,max(.09,light))
            c.circle(500+u*424,706+v*424,r,a)
    c.text(499,173,calendar.month_name[m],92,k,'sans','center',645,tracking=-6)
    c.text(499,1324,'2027',88,k,'sans','center',tracking=-5)
    for j,d in enumerate(ds):
        x=49 if j<16 else 951
        y=268+(j if j<16 else len(ds)-j-1)*60
        align='left' if j<16 else 'right'
        c.text(x,y,d.day,29,a if d.weekday()>4 else k,'bold',align,tracking=-1.4)
        c.text(x,y+17,wd(d),11,k,'mono',align)
        c.day(d,x,y)
    c.text(48,221,'↓',26,k)
    c.text(952,221,'↑',26,k,'sans','right')


def membrane(c,m):
    p,k,a,b,l=c.colors
    # Developable paper surfaces between a fixed line of type and two displaced edges.
    c.text(33,147,calendar.month_name[m],140,k,'sans',tracking=-10,maxw=755)
    c.text(1373,145,'2027',140,k,'sans','right',tracking=-10)
    for j in range(7):
        x=47+j*188
        d=c.weekday(j)
        c.text(x,201,calendar.day_name[d],21,k,'sans',tracking=-1)
    for row,wk in enumerate(c.weeks(m)):
        for t in range(43):
            f=t/42
            points=[]
            for j in range(151):
                u=j/150
                y=337+118*row
                q=u*(6+m*.12)+m*.5+row*.58
                v=55*sin(q+f*2.5)*sin(pi*f)
                points.append((43+1318*u+20*sin(f*2+u*4),y-50+v-12*cos(3*q+f)))
            c.path('M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points),None,a if row%3==2 else k,.76)
        for col,d in enumerate(wk):
            if not d:continue
            x=49+col*188
            from datetime import date
            day=date(2027,m,d)
            y=337+118*row
            c.rect(x-4,y-42,66,51,p)
            c.text(x,y,d,44,a if day.weekday()>4 else k,'bold',tracking=-2)
            c.day(day,x+31,y-21)


def silica(c):
    p,k,a,b,l=c.colors
    chrome(c,1,180,85,.955,'silica')
    c.text(32,157,'20',154,k,'sans',tracking=-12)
    c.text(951,157,'27',154,k,'sans','right',tracking=-12)
    for i,g in enumerate(groups(DAYS)):
        x=44 if i<6 else 742
        y=209+(i%6)*197
        c.rect(x-7,y-14,230,187,p)
        c.line(x,y-10,x+215,y-10,k,1)
        c.text(x,y+20,calendar.month_name[i+1],25,k,'sans',tracking=-1)
        for j in range(7):
            c.text(x+15+j*30,y+43,calendar.day_name[c.weekday(j)][0],10,k,'mono','center')
        for d in g:
            xx=x+15+c.column(d.weekday())*30
            yy=y+67+((d.day-1+c.column(g[0].weekday()))//7)*19
            c.text(xx,yy,d.day,14,a if d.weekday()>4 else k,'bold','center')
            c.day(d,xx,yy-5)


def glasshouse(c):
    p,k,a,b,l=c.colors
    c.text(41,143,'2027',148,k,'bold',tracking=-12)
    glass(c,465,13,970,223,2.4,28)
    for i,g in enumerate(groups(DAYS)):
        x=48+338*(i//3)
        y=261+244*(i%3)
        glass(c,x+2,y-29,308,60,i*.71,16)
        c.rect(x,y+24,316,187,p)
        c.text(x,y+57,calendar.month_name[g[0].month],28,k,'sans',tracking=-1.5)
        for j in range(7):c.text(x+j*44+12,y+82,calendar.day_abbr[c.weekday(j)][:2],11,a,'mono','center')
        for d in g:
            xx=x+12+c.column(d.weekday())*44
            yy=y+107+((d.day-1+c.column(g[0].weekday()))//7)*20
            c.text(xx,yy,d.day,16,a if d.weekday()>4 else k,'sans','center')
            c.day(d,xx,yy-6)


def draw(c,i,m):
    if i<4:(quicksilver,afterimage,spore,membrane)[i](c,m)
    else:(silica,glasshouse)[i-4](c)
