"""Printed photographs. The fallback engravings are original landscapes of sine waves."""
import calendar
from datetime import date
from math import sin, cos, sqrt

DESIGNS = [
    ('silverprint','Silverprint','year','L',('fcfcf8','063eb5','09266a'),
     'One portrait in blue ink beside twelve small calendars. The weekends are underlined in pairs. Try a close crop with a clear silhouette.'),
    ('contact-strip','Contact strip','month','P',('faf7ef','1b1b19','cf3215'),
     'Three photographs, a wide date grid and open lines for plans. The same triptych carries through all twelve sheets. Replace one frame or all three.'),
]
FRAMES = {
    'silverprint': [(45,46,621,908)],
    'contact-strip': [(45+307*i,45,296,414) for i in range(3)]
}


def landscape(c,index,box,ink):
    x,y,w,h = box
    cols = 90 if w>400 else 46
    p = w/cols
    rows = int(h/p)
    paths = []
    for j in range(rows):
        v = j/rows
        for i in range(cols):
            u = (i/cols+index)/len(FRAMES[c.slug])
            density = .075 + .20*(1-v)
            if ((u-.63)*.8)**2 + ((v-.265)*h/(w*len(FRAMES[c.slug])))**2 < (.088 if index or len(FRAMES[c.slug])>1 else .113)**2:
                density = .97
            for k in range(5):
                edge = .35+k*.112+.09*sin(5*u+k*2)+.052*sin(11*u+1.3*k)+.019*sin(24*u+k)+.009*cos(65*u)
                if v>edge:
                    density = min(.995,.4+.13*k+1.45*(v-edge)+.065*cos(33*u+12*v))
            r = p*.5*sqrt(density)
            tx,ty = x+(i+.5)*p,y+(j+.5)*p
            a,b=round(tx-r,1),round(ty-r,1)
            d = round(2*r,1)
            paths.append(f'M{a} {b}h{d}v{d}h-{d}Z')
    c.elements.append(f'<g data-window="{index}" fill="{ink}">')
    c.path(''.join(paths),ink)
    c.elements.append('</g>')


def draw(c,i,m):
    paper,ink,accent = c.colors
    for j,box in enumerate(FRAMES[c.slug]):
        landscape(c,j,box,ink)
    if i==0:
        c.text(690,202,'2027',212,ink,'bold',tracking=-17)
        c.text(1365,78,'365',36,ink,'mono','right')
        c.line(1299,96,1365,96,ink,2)
        c.text(1365,133,c.label('DAYS'),22,ink,'mono','right')
        for n in range(12):
            month=n+1
            x,y = 704+(n%3)*225,257+(n//3)*181
            c.line(x,y,x+205,y,ink,1.4)
            c.text(x,y+24,c.month_label(month),20,ink,'bold',tracking=-.65)
            c.text(x+205,y+23,f'{month:02}',13,ink,'mono','right')
            for col,name in enumerate(c.headings(['M','T','W','T','F','S','S'])):
                X=x+(col+.5)*29.25
                c.text(X,y+47,c.weekday_label(c.weekday(col),name),12,ink,'mono','center')
                if c.weekday(col)>4:c.line(X-12,y+52,X+12,y+52,ink,2.4)
            for row,week in enumerate(c.weeks(month)):
                for col,d in enumerate(week):
                    if not d:continue
                    X,Y=x+(col+.5)*29.25,y+70+row*18
                    c.text(X,Y,d,14.4,ink,'bold' if c.weekday(col)>4 else 'sans','center')
                    c.day(date(2027,month,d),X,Y)
        c.line(704,954,1359,954,ink,1.4)
    else:
        c.text(40,578,c.month_label(m),108,ink,'serif',maxw=690,tracking=-5)
        c.text(955,575,'2027',45,accent,'mono','right',tracking=-3)
        for col,name in enumerate(c.headings(list(calendar.day_name))):
            X=45+130*col
            weekend=c.weekday(col)>4
            c.text(X,635,c.weekday_label(c.weekday(col),name,True),18,accent if weekend else ink,'bold',tracking=-.5)
            if weekend:c.line(X,650,X+130,650,accent,5)
        weeks=c.weeks(m)
        h=708/len(weeks)
        for row,week in enumerate(weeks):
            Y=650+row*h
            c.line(45,Y,955,Y,ink,1)
            for col,d in enumerate(week):
                if not d:continue
                X=45+130*col
                color=accent if c.weekday(col)>4 else ink
                c.text(X,Y+32,d,26,color,'mono',tracking=-1)
                c.day(date(2027,m,d),X,Y+32)
                for k in range(1,4):
                    c.circle(X+124,Y+k*h/4,1.1,c.mix(ink,paper,.55))
        c.line(45,1358,955,1358,ink,1.3)
