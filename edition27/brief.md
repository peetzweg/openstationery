# Edition 27 drawing interface

Pair a Python module with its [series metadata](../CONTRIBUTING.md) and provide a list of design specifications plus a drawing function.
```py
from datetime import date
import calendar, math
DESIGNS = [
    # unique lowercase slug, display title, 'year' or 'month', 'P' or 'L', background / ink / accent / secondary / tertiary, short useful description in English
    ('my-slug','My Title','month','P',('ffffff','131210','de2300','76b803','fe9ccb'),'One sentence.'),
]
def draw(c, i, month):
    # i zero-based local design index, month 1..12 for month, None for year. Fixed year 2027, English, Monday first.
    W,H=c.w,c.h  # P: 1000 x 1414, L: 1414 x 1000. EXACTLY. Auto-fitted for US. Leave at least 28 units on all edges for live material. Full bleed background is automatic.
    paper, ink, a,b,d = c.colors  # '#rrggbb' each. mix with c.mix(ink,paper,0.8) -> 80% paper. Use this palette for everything.
    c.rect(x,y,w,h,fill,stroke=None,sw=1,r=0)
    c.line(x1,y1,x2,y2,color,sw=1)
    c.circle(cx,cy,radius,fill,stroke=None,sw=1)
    c.poly([(x,y),...],fill,stroke=None,sw=1)
    c.path('M ... Z',fill,stroke=None,sw=1) # SVG syntax, nonzero
    c.text(x,y,'text',size,color,font='sans',align='left',maxw=None,tracking=0,rotate=0)
    # y baseline. size = font size (cap height ~0.72), align left/center/right. maxw shrinks width only. tracking in absolute units, rotate degrees clockwise around anchor. Fonts: sans=Inter regular, bold=Inter bold, black=Archivo Black, narrow=Barlow Condensed ExtraBold, mono=IBM Plex Mono medium, serif=Bodoni Moda regular, italic=Bodoni Moda italic, slab=Cooper bold. Use printable Latin. c.width('text',size,font='sans',tracking=0).
    c.day(date(2027,month,1),x,y) # REQUIRED once per displayed date (one for each real day in the year or month) at center of each date cell. Invisible metadata for tests, draw the actual numbers yourself.
```

Use `None` for no fill and nonnegative dimensions. The drawing is in logical units. An annual sheet registers 365 unique dates, and a monthly sheet registers exactly the days in its month.

- `c.first` is 0 for Monday and 6 for Sunday. Use `c.weeks(month)`, `c.weekday(column)`, `c.column(weekday)` and `c.row_week(month,week)` for shifted grids. Set the Sunday flag in your series metadata for adjustable designs.
- `c.memo = (x,y,width,height)` adds a multiline monthly notes field to a fillable design. Set the sample line pitch in `notes.annotate` and keep the rectangle clear of daily fields. See `series/pocket.py`.
- `c.field(day,x,y,width,height)` reserves a rectangular writing zone after `c.day`. Register the design in `notes.writable`. Check the first day of a month, weekend hatching, week changes and six-row months with both preview modes.
- `c.colors` follows the active ink edition. Gradations should use `c.mix` for consistent grayscale conversion.
- Run `build/e27env/bin/python edition27/build.py proof MODULE` to preview a series before exporting. A complete build verifies the actual files with `audit.py`.
