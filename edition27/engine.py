"""Small vector drawing vocabulary. Shape text once, use the same outlines everywhere."""
import calendar
from locales import Labels, LABELS
import datetime as dt
import math
from functools import lru_cache
from pathlib import Path
from html import escape
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / 'build' / 'edition27'
FACES = {
    'sans': ROOT / 'assets/fonts/cv/Inter-Regular.ttf',
    'bold': ROOT / 'assets/fonts/cv/Inter-Bold.ttf',
    'bounce': HERE / 'fonts/BagelFatOne-Regular.ttf',
    'cooper-i': ROOT / 'assets/fonts/letter/Cooper-BoldItalic.ttf',
    'slab': ROOT / 'assets/fonts/letter/Cooper-Bold.ttf',
    'black': HERE / 'fonts/ArchivoBlack-Regular.ttf',
    'narrow': HERE / 'fonts/BarlowCondensed-ExtraBold.ttf',
    'pen': HERE / 'fonts/Kalam-Regular.ttf',
    'mono': HERE / 'fonts/IBMPlexMono-Medium.ttf',
    'serif': HERE / 'fonts/BodoniModa.ttf',
    'italic': HERE / 'fonts/BodoniModa-Italic.ttf',
}


FACES.update({row[0]:HERE/'fonts'/f'noto-{row[0]}.ttf' for row in LABELS.values() if row[0]})


def num(v):
    assert math.isfinite(v)
    return f'{v:.5f}'.rstrip('0').rstrip('.')


@lru_cache(None)
def face(font):
    # Big year uses the system's Avenir Next outlines where available.
    # No system font files are copied into the browser or repository.
    if font in ('avenir','avenir-bold'):
        collection = Path('/System/Library/Fonts/Avenir Next.ttc')
        if collection.is_file():
            from fontTools.ttLib import TTCollection
            name = 'AvenirNext-Bold' if font=='avenir-bold' else 'AvenirNext-Regular'
            data = collection.read_bytes()
            from io import BytesIO
            for index,tt in enumerate(TTCollection(BytesIO(data),lazy=True).fonts):
                if tt['name'].getDebugName(6)==name:
                    return hb.Font(hb.Face(data,index)), tt.getGlyphSet(), tt.getGlyphOrder()
        return face('bold' if font=='avenir-bold' else 'sans')
    path = FACES[font]
    tt = TTFont(path)
    f = hb.Font(hb.Face(path.read_bytes()))
    return f, tt.getGlyphSet(), tt.getGlyphOrder()


@lru_cache(None)
def outline(font, gid):
    _, glyphs, order = face(font)
    pen = SVGPathPen(glyphs)
    glyphs[order[gid]].draw(pen)
    return pen.getCommands()


@lru_cache(12000)
def shape(font, text):
    f = face(font)[0]
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(f, b, {} if font == 'hi' else {'liga': False})
    glyphs = []
    x = 0
    for g, pos in zip(b.glyph_infos, b.glyph_positions):
        if not g.codepoint:
            raise ValueError(f'Unsupported glyph in {font}: {text!r}')
        glyphs.append((g.codepoint, x + pos.x_offset, pos.y_offset))
        x += pos.x_advance
    return glyphs, x, f.face.upem


def rgb(color):
    return tuple(bytes.fromhex(color.lstrip('#')))


def hexcolor(channels):
    return '#' + bytes(max(0,min(255,round(k))) for k in channels).hex()


class Canvas(Labels):
    def __init__(self, spec, month, dims=None):
        self.slug, self.title, self.kind, orientation, colors, _ = spec
        self.w, self.h = dims or ((1000,1414) if orientation == 'P' else (1414,1000))
        self.colors = tuple('#'+v.lstrip('#') for v in colors)
        self.month = month
        self.first, self.weekends = 0, "hatch"
        self.elements, self.labels = [], []
        self.defs, self.dates, self.fields = {}, {}, {}
        self.memo = None

    def weekday(self,column):
        return (self.first+column)%7

    def column(self,weekday):
        return (weekday-self.first)%7

    def headings(self,names):
        return names[self.first:]+names[:self.first]

    def weeks(self,month,year=2027):
        return calendar.Calendar(self.first).monthdayscalendar(year, month)

    def row_week(self,month,week):
        # ISO weeks begin on Monday. Find the Monday in the row, even across a month boundary.
        j=next(j for j,day in enumerate(week) if day)
        monday=dt.date(2027,month,week[j])+dt.timedelta(days=self.column(0)-j)
        return monday.isocalendar().week

    def day(self, date, x, y):
        assert date not in self.dates and 0 <= x <= self.w and 0 <= y <= self.h, (date,x,y)
        self.dates[date] = (round(x,3), round(y,3))

    def field(self, date, x, y, width, height):
        assert date in self.dates and date not in self.fields
        assert min(x, y, width, height) > 0 and x+width < self.w and y+height < self.h
        self.fields[date] = (x, y, width, height)

    def week_start(self):
        return dt.date(2026,12,28) + dt.timedelta(7*(self.month-1)-int(self.first==6))

    def verify(self):
        if self.kind == 'sheet': return
        if self.fields:
            assert self.fields.keys() == self.dates.keys(), self.slug
        dates = [dt.date(2027,1,1) + dt.timedelta(i) for i in range(365)]
        expected = {d for d in dates if not self.month or d.month == self.month}
        if self.kind=='week':
            expected={d for d in dates if 0 <= (d-self.week_start()).days < 7}
        assert self.dates.keys() == expected, (self.slug, self.dates.keys() ^ expected)
        assert len(set(self.dates.values())) == len(expected), self.slug

    @staticmethod
    def mix(a,b,t):
        return hexcolor(x+(y-x)*t for x,y in zip(rgb(a),rgb(b)))

    @staticmethod
    def style(fill,stroke,sw):
        return f'fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="{num(sw)}"' if stroke and sw else '')

    def rect(self,x,y,w,h,fill,stroke=None,sw=1,r=0):
        assert min(w,h,r) >= -1e-6, (x,y,w,h,r)
        if min(w,h) <= 0: return
        rx = f' rx="{num(r)}"' if r else ''
        self.elements.append(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}"{rx} {self.style(fill,stroke,sw)}/>')

    def line(self,x1,y1,x2,y2,color,sw=1):
        self.path(f'M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}',None,color,sw)

    def circle(self,cx,cy,radius,fill,stroke=None,sw=1):
        assert radius>=0
        self.elements.append(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(radius)}" {self.style(fill,stroke,sw)}/>')

    def poly(self,points,fill,stroke=None,sw=1):
        self.path('M'+' '.join(f'{num(x)},{num(y)}' for x,y in points)+'Z',fill,stroke,sw)

    def path(self,d,fill,stroke=None,sw=1):
        self.elements.append(f'<path d="{d}" {self.style(fill,stroke,sw)}/>')

    @staticmethod
    def width(text,size,font='sans',tracking=0):
        if not str(text): return 0
        g, adv, units = shape(font,str(text))
        return adv*size/units + max(0,len(g)-1)*tracking

    def text(self,x,y,text,size,color,font='sans',align='left',maxw=None,tracking=0,rotate=0):
        t = str(text)
        if not t.strip(): return
        font,tracking = self.type_style(t,font,tracking)
        width = self.width(t,size,font,tracking)
        factor = min(1,maxw/width) if maxw else 1
        assert factor>0 and size>0
        start = -width*{'left':0,'center':.5,'right':1}[align]
        glyphs, _, units = shape(font,t)
        s = size/units
        parts = []
        for j,(gid,gx,gy) in enumerate(glyphs):
            key = f'g-{font}-{gid}'
            path = outline(font,gid)
            if path:
                self.defs[key] = path
                parts.append(f'<use xlink:href="#{key}" x="{num(gx+(start+j*tracking)/s)}" y="{num(gy)}"/>')
        self.labels.append((t,x,y,start*factor,width*factor,size,rotate))
        trans = f'translate({num(x)} {num(y)}) rotate({num(rotate)}) scale({factor*s:.10f} {-s:.10f})'
        self.elements.append(f'<g aria-label="{escape(t)}" fill="{color}" transform="{trans}">{"".join(parts)}</g>')

    def svg(self, dimensions=None, transparent=False):
        # Centre a uniform scale on non-ISO stock. Extra area takes the paper colour.
        W,H = dimensions or (self.w,self.h)
        scale = min(W/self.w,H/self.h)
        unit = 'mm' if dimensions else 'pt'
        dx,dy = (W/scale-self.w)/2,(H/scale-self.h)/2
        defs = ''.join(f'<path id="{k}" d="{v}"/>' for k,v in self.defs.items())
        meta = ' '.join(f'{d.isoformat()}@{x},{y}' for d,(x,y) in sorted(self.dates.items()))
        name = self.title if self.kind=='sheet' else f'{self.title} · 2027 / W{self.month:02}' if self.kind=='week' else f'{self.title} · {self.month_label(self.month)+" " if self.month else ""}2027'
        box = f'{num(-dx)} {num(-dy)} {num(W/scale)} {num(H/scale)}'
        bg = '' if transparent else f'<rect x="{num(-dx)}" y="{num(-dy)}" width="{num(W/scale)}" height="{num(H/scale)}" fill="{self.colors[0]}"/>'
        lang = '' if self.lang=='en' else f' xml:lang="{self.lang}"'
        return (f'<svg{lang} xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{num(W)}{unit}" height="{num(H)}{unit}" viewBox="{box}" role="img">'
                f'<title>{escape(name)}</title><metadata>{meta}</metadata><defs>{defs}<clipPath id="sheet"><rect width="{num(self.w)}" height="{num(self.h)}"/></clipPath></defs>'
                f'{bg}'
                f'<g clip-path="url(#sheet)">{"".join(self.elements)}</g></svg>')
