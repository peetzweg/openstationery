"""Simple everyday stationery paper: dot grid, square grid and ruled lines (metric & imperial)."""
import math

SPECS = {
    'dot-grid-metric': dict(pattern='dots', unit='mm', step=5.0, marginLine=False),
    'dot-grid-imperial': dict(pattern='dots', unit='in', step=6.35, marginLine=False),
    'square-grid-metric': dict(pattern='grid', unit='mm', step=5.0, marginLine=False),
    'square-grid-imperial': dict(pattern='grid', unit='in', step=6.35, marginLine=False),
    'lined-metric': dict(pattern='lines', unit='mm', step=7.0, marginLine=False),
    'lined-imperial': dict(pattern='lines', unit='in', step=7.14375, marginLine=True),
}

DESIGNS = [
    ('dot-grid-metric', 'Dot grid · 5 mm', 'sheet', 'P', ('ffffff', '677285', '073fce'),
     'True 5 mm metric dot grid centred cleanly within printable margins. Stays exact 5 mm at any paper size from A5 to A0.'),
    ('dot-grid-imperial', 'Dot grid · ¼ in', 'sheet', 'P', ('ffffff', '677285', '073fce'),
     'True quarter-inch imperial dot grid centred cleanly on Letter, Legal, Tabloid or any selected stock.'),
    ('square-grid-metric', 'Square grid · 5 mm', 'sheet', 'P', ('ffffff', '9aa7bd', '5d6d88'),
     'True 5 mm metric graph paper with hairline rules and a crisp outer bounding frame. Scales by adding squares, never stretching.'),
    ('square-grid-imperial', 'Square grid · ¼ in', 'sheet', 'P', ('ffffff', '9aa7bd', '5d6d88'),
     'True quarter-inch imperial quadrille graph paper (4 squares per inch) with hairline rules and a clean frame.'),
    ('lined-metric', 'Lined · 7 mm', 'sheet', 'P', ('ffffff', '8e98a8', '4c5b75'),
     'Clean 7 mm metric ruled writing paper with a calm top header margin. Stays exact 7 mm across A5, A4, A3 and larger.'),
    ('lined-imperial', 'Lined · 9/32 in', 'sheet', 'P', ('ffffff', '8e98a8', 'c65344'),
     'Classic US college-ruled writing paper at 9/32 inch spacing with a subtle vertical left margin rule.'),
]


def _fmt(v):
    return f'{v:.4f}'.rstrip('0').rstrip('.')


def draw(c, index, month):
    spec = SPECS[c.slug]
    W, H = c.w, c.h
    _, rule, accent = c.colors[:3]
    step = spec['step']
    pattern = spec['pattern']
    if pattern in ('dots', 'grid'):
        m = min(12.0, max(7.0, min(W, H) * 0.055))
        nx = max(1, int(math.floor((W - 2 * m) / step)))
        ny = max(1, int(math.floor((H - 2 * m) / step)))
        x0 = (W - nx * step) / 2
        y0 = (H - ny * step) / 2
        if pattern == 'dots':
            r = 0.33
            parts = []
            for j in range(ny + 1):
                cy = y0 + j * step
                for i in range(nx + 1):
                    cx = x0 + i * step
                    parts.append(
                        f'M{_fmt(cx)},{_fmt(cy-r)}'
                        f'Q{_fmt(cx+r)},{_fmt(cy-r)} {_fmt(cx+r)},{_fmt(cy)}'
                        f'Q{_fmt(cx+r)},{_fmt(cy+r)} {_fmt(cx)},{_fmt(cy+r)}'
                        f'Q{_fmt(cx-r)},{_fmt(cy+r)} {_fmt(cx-r)},{_fmt(cy)}'
                        f'Q{_fmt(cx-r)},{_fmt(cy-r)} {_fmt(cx)},{_fmt(cy-r)}Z'
                    )
            c.path(''.join(parts), rule)
        else:
            gw, gh = nx * step, ny * step
            parts = []
            for i in range(1, nx):
                x = x0 + i * step
                parts.append(f'M{_fmt(x)} {_fmt(y0)}V{_fmt(y0+gh)}')
            for j in range(1, ny):
                y = y0 + j * step
                parts.append(f'M{_fmt(x0)} {_fmt(y)}H{_fmt(x0+gw)}')
            if parts:
                c.path(''.join(parts), None, rule, 0.22)
            c.rect(x0, y0, gw, gh, None, accent, 0.34)
    else:
        mx = min(16.0, max(10.0, W * 0.075))
        top = min(25.4, max(16.0, H * 0.09)) if spec['unit'] == 'in' else min(24.0, max(14.0, H * 0.08))
        bot = min(16.0, max(10.0, H * 0.055))
        rows = max(2, int(math.floor((H - top - bot) / step)))
        x1, x2 = mx, W - mx
        parts = [f'M{_fmt(x1)} {_fmt(top + i * step)}H{_fmt(x2)}' for i in range(1, rows + 1)]
        c.path(''.join(parts), None, rule, 0.24)
        c.line(x1, top, x2, top, accent if not spec['marginLine'] else rule, 0.36 if not spec['marginLine'] else 0.28)
        if spec['marginLine']:
            xm = min(31.75, W * 0.147)
            c.line(xm, 0, xm, H, accent, 0.32)
