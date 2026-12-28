"""Edition 27 — Architecture, Isometric Construction & Impossible Sculptures.

Eight art-directed 2027 calendar designs (5 monthly series with month-varying
architectural compositions + 3 annual posters):
  0. monolith-axon      — Axonometric Steps (month, P, B&W + vermilion)
  1. la-muralla         — Bofill Cutaway (month, P, terracotta/cobalt/ochre)
  2. penrose-foundry    — Impossible Object (month, L, pure graphic B&W)
  3. domino-pavilion    — Vertical Courtyard (month, L, Bauhaus color ribbon)
  4. nocturne-blueprint — Cyanotype Blueprint (month, P, indigo/white/brass)
  5. twelve-towers      — City of Twelve (year, P, 12 landmarks lithograph)
  6. escher-year        — Impossible Monument (year, P, obsidian + vermilion)
  7. axon-metropolis    — Horizontal Elevation (year, L, cityscape facade)
"""

from datetime import date
import calendar
import math

YEAR = 2027
COS30 = math.cos(math.radians(30.0))
SIN30 = 0.5

MONTH_NAMES = [
    '', 'JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE',
    'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER',
]
MONTH_SHORT = [
    '', 'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
    'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC',
]
WD_1 = ['M', 'T', 'W', 'T', 'F', 'S', 'S']
WD_2 = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU']
WD_3 = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']

DESIGNS = [
    (
        'monolith-axon',
        'Axonometric Steps',
        'month',
        'P',
        ('f7f5f0', '141413', 'd4391f', '6f6c66', 'dfd9ce'),
        'Twelve isometric architectural monoliths with hatched shadow lines above a drafted surveyor schedule.',
    ),
    (
        'la-muralla',
        'Bofill Cutaway',
        'month',
        'P',
        ('f6efe6', '162040', 'e05c4d', '26499e', 'efb856'),
        'Sunlit Mediterranean isometric cutaways with arches, staircases, and plunge pools above an arcaded grid.',
    ),
    (
        'penrose-foundry',
        'Impossible Object',
        'month',
        'L',
        ('f4f3ef', '101010', '101010', '555550', 'c8c6be'),
        'Pure black-and-white paradoxical isometric sculptures with engraved shadow hatching and Swiss typography.',
    ),
    (
        'domino-pavilion',
        'Vertical Courtyard',
        'month',
        'L',
        ('f3efe4', '181c1a', 'd93829', '1b6e58', 'e6a82e'),
        'Playful modernist pavilions in emerald, vermilion, and ochre above a continuous 31-bay colonnade calendar.',
    ),
    (
        'nocturne-blueprint',
        'Cyanotype Blueprint',
        'month',
        'P',
        ('122543', 'f2f5f8', 'e8b84b', '4ea8de', '1e3d6b'),
        'Prussian-blue architectural cutaways with white linework, brass dimensioning, and a drafted title block.',
    ),
    (
        'twelve-towers',
        'City of Twelve',
        'year',
        'P',
        ('f5efe2', '1a1816', 'c84b31', '2b5b6c', 'd9a74a'),
        'An imaginary lithograph city where twelve distinct miniature isometric landmarks crown each month of 2027.',
    ),
    (
        'escher-year',
        'Impossible Monument',
        'year',
        'P',
        ('121212', 'f3f1ec', 'e63b2e', '6b6a65', '262624'),
        'Obsidian gallery poster featuring a towering impossible isometric monument above a crisp 4x3 year matrix.',
    ),
    (
        'axon-metropolis',
        'Horizontal Elevation',
        'year',
        'L',
        ('f8f8f5', '16181c', '1c4ed8', 'e85d3f', 'cfd4dc'),
        'Panoramic cutaway cityscape spanning twelve vertical facade columns with stepped diagonal weekend bands.',
    ),
]


# ---------------------------------------------------------------------------
# Calendar helpers
# ---------------------------------------------------------------------------

def _month_days(month):
    return calendar.monthrange(YEAR, month)[1]


def _day_of_year(month, day):
    return (date(YEAR, month, day) - date(YEAR, 1, 1)).days + 1


def _iso_week(month, day):
    return date(YEAR, month, day).isocalendar()[1]


# ---------------------------------------------------------------------------
# Core Geometry & Textured Shadow-Line Hatching Engine
# ---------------------------------------------------------------------------

def _hatch_poly(c, pts, angle_deg, spacing, color, sw=0.8, offset=0.0):
    """Clip parallel hatch lines at angle_deg inside an arbitrary 2D polygon."""
    if len(pts) < 3 or spacing <= 0.5:
        return
    rad = math.radians(angle_deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    # Rotate polygon so hatch lines become horizontal (ry = const)
    rpts = [(x * ca + y * sa, -x * sa + y * ca) for (x, y) in pts]
    ys = [p[1] for p in rpts]
    ymin = min(ys)
    ymax = max(ys)
    if ymax - ymin < 1.0:
        return

    n = len(rpts)
    y = math.floor((ymin - offset) / spacing) * spacing + offset + spacing * 0.5
    while y < ymax:
        if y > ymin:
            xs = []
            for idx in range(n):
                x0, y0 = rpts[idx]
                x1, y1 = rpts[(idx + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) >= 2:
                xs.sort()
                for k in range(0, len(xs) - 1, 2):
                    xa = xs[k]
                    xb = xs[k + 1]
                    if xb - xa > 1.4:
                        px0 = xa * ca - y * sa
                        py0 = xa * sa + y * ca
                        px1 = xb * ca - y * sa
                        py1 = xb * sa + y * ca
                        c.line(px0, py0, px1, py1, color, sw)
        y += spacing


def _cross_hatch(c, pts, ang1, ang2, spacing, color, sw=0.75):
    _hatch_poly(c, pts, ang1, spacing, color, sw)
    _hatch_poly(c, pts, ang2, spacing, color, sw)


def _dashed_line(c, x1, y1, x2, y2, color, sw=0.9, dash=6.0, gap=4.0):
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 0.5:
        return
    ux = dx / dist
    uy = dy / dist
    t = 0.0
    step = dash + gap
    while t < dist:
        t1 = min(t + dash, dist)
        c.line(x1 + ux * t, y1 + uy * t, x1 + ux * t1, y1 + uy * t1, color, sw)
        t += step


def _dim_line(c, x1, y1, x2, y2, label, color, sw=0.9, tick=5.5, font_size=9.5, label_off=10.0):
    """Architectural dimension line with 45-degree surveyor ticks and centered label."""
    c.line(x1, y1, x2, y2, color, sw)
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return
    ang = math.atan2(dy, dx)
    tx = math.cos(ang + math.pi * 0.25) * tick
    ty = math.sin(ang + math.pi * 0.25) * tick
    c.line(x1 - tx, y1 - ty, x1 + tx, y1 + ty, color, sw * 1.2)
    c.line(x2 - tx, y2 - ty, x2 + tx, y2 + ty, color, sw * 1.2)
    if label:
        mx = (x1 + x2) * 0.5
        my = (y1 + y2) * 0.5
        nx = -dy / dist
        ny = dx / dist
        rot = math.degrees(ang)
        if rot > 90 or rot < -90:
            rot += 180
        c.text(
            mx + nx * label_off,
            my + ny * label_off + font_size * 0.35,
            label,
            font_size,
            color,
            font='mono',
            align='center',
            rotate=rot,
        )


def _crosshair(c, x, y, r, color, sw=0.9):
    c.line(x - r, y, x + r, y, color, sw)
    c.line(x, y - r, x, y + r, color, sw)


class Iso:
    """30-degree isometric architectural projection engine with exact box sorting."""

    def __init__(self, ox, oy, scale):
        self.ox = ox
        self.oy = oy
        self.s = scale

    def pt(self, u, v, z=0.0):
        x = self.ox + (u - v) * self.s * COS30
        y = self.oy + (u + v) * self.s * SIN30 - z * self.s
        return (x, y)

    def poly3(self, c, pts3, fill, stroke=None, sw=1.0, hatch=None):
        pts2 = [self.pt(u, v, z) for (u, v, z) in pts3]
        c.poly(pts2, fill, stroke=None)
        if hatch:
            ang, sp, hcol, hsw = hatch
            _hatch_poly(c, pts2, ang, sp, hcol, hsw)
        if stroke:
            c.poly(pts2, None, stroke=stroke, sw=sw)
        return pts2

    def line3(self, c, p0, p1, color, sw=1.0):
        x0, y0 = self.pt(*p0)
        x1, y1 = self.pt(*p1)
        c.line(x0, y0, x1, y1, color, sw)

    def dashed3(self, c, p0, p1, color, sw=0.9, dash=5.0, gap=4.0):
        x0, y0 = self.pt(*p0)
        x1, y1 = self.pt(*p1)
        _dashed_line(c, x0, y0, x1, y1, color, sw, dash, gap)

    def box(
        self,
        c,
        u0, v0, z0,
        u1, v1, z1,
        top_fill, left_fill, right_fill,
        stroke=None, sw=1.2,
        hatch_t=None, hatch_l=None, hatch_r=None,
    ):
        """Draw an axis-aligned isometric prism [u0..u1] x [v0..v1] x [z0..z1]."""
        # Left-front face: v = v1
        left_p = [(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)]
        # Right-front face: u = u1
        right_p = [(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)]
        # Top face: z = z1
        top_p = [(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]

        if left_fill is not None or hatch_l is not None or stroke is not None:
            self.poly3(c, left_p, left_fill, stroke, sw, hatch_l)
        if right_fill is not None or hatch_r is not None or stroke is not None:
            self.poly3(c, right_p, right_fill, stroke, sw, hatch_r)
        if top_fill is not None or hatch_t is not None or stroke is not None:
            self.poly3(c, top_p, top_fill, stroke, sw, hatch_t)

    def sort_boxes(self, boxes):
        """Exact analytic topological painter's sort for axis-aligned isometric boxes.

        Each item in boxes is a dict containing 'b': (u0, v0, z0, u1, v1, z1).
        """
        n = len(boxes)
        eps = 1e-6
        adj = [[] for _ in range(n)]
        indeg = [0] * n
        coords = [item['b'] for item in boxes]

        for i in range(n):
            au0, av0, az0, au1, av1, az1 = coords[i]
            for j in range(i + 1, n):
                bu0, bv0, bz0, bu1, bv1, bz1 = coords[j]
                # Does j occlude i?
                lo_ji = max(0.0, bu0 - au1, bv0 - av1, bz0 - az1)
                hi_ji = min(bu1 - au0, bv1 - av0, bz1 - az0)
                if hi_ji > lo_ji + eps and (au1 <= bu0 + eps or av1 <= bv0 + eps or az1 <= bz0 + eps):
                    adj[i].append(j)
                    indeg[j] += 1
                    continue
                # Does i occlude j?
                lo_ij = max(0.0, au0 - bu1, av0 - bv1, az0 - bz1)
                hi_ij = min(au1 - bu0, av1 - bv0, az1 - bz0)
                if hi_ij > lo_ij + eps and (bu1 <= au0 + eps or bv1 <= av0 + eps or bz1 <= az0 + eps):
                    adj[j].append(i)
                    indeg[i] += 1

        # Tie-break by depth key
        depth = [
            (b[0] + b[3]) + (b[1] + b[4]) + (b[2] + b[5]) * 0.9
            for b in coords
        ]
        ready = [i for i in range(n) if indeg[i] == 0]
        ready.sort(key=lambda idx: depth[idx])
        out = []
        used = [False] * n
        while len(out) < n:
            if not ready:
                # Cycle fallback: pick smallest remaining depth
                rem = [i for i in range(n) if not used[i]]
                rem.sort(key=lambda idx: depth[idx])
                cur = rem[0]
            else:
                cur = ready.pop(0)
            if used[cur]:
                continue
            used[cur] = True
            out.append(boxes[cur])
            for nxt in adj[cur]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0 and not used[nxt]:
                    ready.append(nxt)
            ready.sort(key=lambda idx: depth[idx])
        return out

    def stairs(
        self,
        c,
        u0, v0, z0,
        u1, v1, z1,
        steps, direction,
        top_fill, left_fill, right_fill,
        stroke=None, sw=1.0,
        hatch_l=None, hatch_r=None,
    ):
        """Draw crisp isometric staircase ascending in '+u', '-u', '+v', or '-v'."""
        steps = max(2, int(steps))
        dz = (z1 - z0) / steps
        boxes = []
        if direction == '+u':
            du = (u1 - u0) / steps
            for k in range(steps):
                boxes.append((u0 + k * du, v0, z0, u0 + (k + 1) * du, v1, z0 + (k + 1) * dz))
        elif direction == '-u':
            du = (u1 - u0) / steps
            for k in range(steps):
                boxes.append((u1 - (k + 1) * du, v0, z0, u1 - k * du, v1, z0 + (k + 1) * dz))
        elif direction == '+v':
            dv = (v1 - v0) / steps
            for k in range(steps):
                boxes.append((u0, v0 + k * dv, z0, u1, v0 + (k + 1) * dv, z0 + (k + 1) * dz))
        else:  # '-v'
            dv = (v1 - v0) / steps
            for k in range(steps):
                boxes.append((u0, v1 - (k + 1) * dv, z0, u1, v1 - k * dv, z0 + (k + 1) * dz))

        # Order back-to-front
        if direction in ('-u', '-v'):
            boxes.reverse()
        for bu0, bv0, bz0, bu1, bv1, bz1 in boxes:
            self.box(
                c, bu0, bv0, bz0, bu1, bv1, bz1,
                top_fill, left_fill, right_fill,
                stroke=stroke, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r,
            )

    def arch_opening(
        self,
        c,
        face, coord,
        a0, a1, z0, z1,
        depth,
        void_fill, intrados_fill,
        stroke=None, sw=1.1,
        hatch_void=None, hatch_intrados=None,
    ):
        """Draw a recessed semicircular architectural arch on face 'left' (v=coord) or 'right' (u=coord)."""
        mid = (a0 + a1) * 0.5
        rad = (a1 - a0) * 0.5
        spring_z = max(z0 + 0.05, z1 - rad)
        segs = 14

        def fpt(a, z, d=0.0):
            if face == 'left':
                return (a, coord - d, z)
            return (coord - d, a, z)

        # Front arch contour
        arc_front = [fpt(a0, z0), fpt(a0, spring_z)]
        for k in range(segs + 1):
            th = math.pi - math.pi * k / segs
            aa = mid + rad * math.cos(th)
            zz = spring_z + rad * math.sin(th)
            arc_front.append(fpt(aa, zz))
        arc_front.append(fpt(a1, z0))

        # Draw dark void background
        self.poly3(c, arc_front, void_fill, stroke=None, hatch=hatch_void)

        # Draw visible 3D inner thickness (intrados)
        if depth > 0.02:
            if face == 'left':
                # Visible inner wall is on the a0 side + upper-left curve
                inner = [fpt(a0, z0, 0.0), fpt(a0, spring_z, 0.0)]
                split_k = segs // 2 + 2
                for k in range(split_k + 1):
                    th = math.pi - math.pi * k / segs
                    inner.append(fpt(mid + rad * math.cos(th), spring_z + rad * math.sin(th), 0.0))
                for k in range(split_k, -1, -1):
                    th = math.pi - math.pi * k / segs
                    inner.append(fpt(mid + rad * math.cos(th), spring_z + rad * math.sin(th), depth))
                inner.append(fpt(a0, spring_z, depth))
                inner.append(fpt(a0, z0, depth))
                self.poly3(c, inner, intrados_fill, stroke=stroke, sw=sw * 0.85, hatch=hatch_intrados)
            else:
                # face == 'right' (u = coord): visible inner wall is on the a0 side + upper-left curve
                inner = [fpt(a0, z0, 0.0), fpt(a0, spring_z, 0.0)]
                split_k = segs // 2 + 2
                for k in range(split_k + 1):
                    th = math.pi - math.pi * k / segs
                    inner.append(fpt(mid + rad * math.cos(th), spring_z + rad * math.sin(th), 0.0))
                for k in range(split_k, -1, -1):
                    th = math.pi - math.pi * k / segs
                    inner.append(fpt(mid + rad * math.cos(th), spring_z + rad * math.sin(th), depth))
                inner.append(fpt(a0, spring_z, depth))
                inner.append(fpt(a0, z0, depth))
                self.poly3(c, inner, intrados_fill, stroke=stroke, sw=sw * 0.85, hatch=hatch_intrados)

        if stroke:
            self.poly3(c, arc_front, None, stroke=stroke, sw=sw)

    def window_grid(
        self,
        c,
        face, coord,
        a0, a1, z0, z1,
        cols, rows,
        fill, stroke, sw=0.9,
        pad_a=0.14, pad_z=0.16,
    ):
        """Draw crisp architectural fenestration windows on a left or right isometric facade."""
        da = (a1 - a0) / cols
        dz = (z1 - z0) / rows
        for r in range(rows):
            for col in range(cols):
                wa0 = a0 + col * da + da * pad_a
                wa1 = a0 + (col + 1) * da - da * pad_a
                wz0 = z0 + r * dz + dz * pad_z
                wz1 = z0 + (r + 1) * dz - dz * pad_z
                if face == 'left':
                    pts = [(wa0, coord, wz0), (wa1, coord, wz0), (wa1, coord, wz1), (wa0, coord, wz1)]
                else:
                    pts = [(coord, wa0, wz0), (coord, wa1, wz0), (coord, wa1, wz1), (coord, wa0, wz1)]
                self.poly3(c, pts, fill, stroke=stroke, sw=sw)

    def cylinder(
        self,
        c,
        cu, cv, z0, z1, r,
        top_fill, side_light, side_dark,
        stroke=None, sw=1.2,
        segs=28, hatch_dark=None,
    ):
        """Draw an isometric vertical cylinder (silo, drum, column, rotunda)."""
        # Angles visible on front side in isometric: from -pi/4 to 3*pi/4 in (u,v)
        # In screen coords, x ~ u - v = r*(cos t - sin t), extremes at t = -pi/4 (+x) and t = 3*pi/4 (-x)
        t_start = -math.pi * 0.25
        t_end = math.pi * 0.75
        front_bot = []
        front_top = []
        for k in range(segs + 1):
            t = t_start + (t_end - t_start) * k / segs
            u = cu + r * math.cos(t)
            v = cv + r * math.sin(t)
            front_bot.append((u, v, z0))
            front_top.append((u, v, z1))

        # Split front side into sunlit half and shadowed half
        mid = segs // 2
        right_quad = front_bot[:mid + 1] + list(reversed(front_top[:mid + 1]))
        left_quad = front_bot[mid:] + list(reversed(front_top[mid:]))
        self.poly3(c, right_quad, side_dark, stroke=None, hatch=hatch_dark)
        self.poly3(c, left_quad, side_light, stroke=None)

        if stroke:
            # Outer silhouette of cylinder body
            body = front_bot + list(reversed(front_top))
            self.poly3(c, body, None, stroke=stroke, sw=sw)

        # Top ellipse
        top_pts = []
        for k in range(segs * 2):
            t = 2.0 * math.pi * k / (segs * 2)
            top_pts.append((cu + r * math.cos(t), cv + r * math.sin(t), z1))
        self.poly3(c, top_pts, top_fill, stroke=stroke, sw=sw)

    def dome(
        self,
        c,
        cu, cv, z0, r, h,
        fill_light, fill_dark,
        stroke=None, sw=1.1,
        ribs=8,
    ):
        """Draw a faceted/ribbed isometric architectural dome."""
        # Draw base profile silhouette as stacked latitude rings (or clean hemisphere silhouette)
        segs = 24
        t_start = -math.pi * 0.25
        t_end = math.pi * 0.75
        base_arc = [
            (cu + r * math.cos(t_start + (t_end - t_start) * k / segs),
             cv + r * math.sin(t_start + (t_end - t_start) * k / segs), z0)
            for k in range(segs + 1)
        ]
        # Dome profile in 2D screen space above center
        cx, cy = self.pt(cu, cv, z0)
        rx = r * self.s * math.sqrt(2.0) * COS30
        # Silhouette arc from right (+rx) over top (-h*s) to left (-rx)
        top_arc_2d = []
        for k in range(segs + 1):
            ph = math.pi * k / segs
            top_arc_2d.append((cx + rx * math.cos(ph), cy - h * self.s * math.sin(ph)))

        base_2d = [self.pt(*p) for p in base_arc]
        dome_poly = base_2d + list(reversed(top_arc_2d))
        c.poly(dome_poly, fill_light, stroke=None)

        # Shadowed right crescent
        shadow_poly = []
        for k in range(segs // 2 + 1):
            ph = math.pi * 0.5 * k / (segs // 2)
            shadow_poly.append((cx + rx * math.cos(ph), cy - h * self.s * math.sin(ph)))
        for k in range(segs // 2, -1, -1):
            ph = math.pi * 0.5 * k / (segs // 2)
            shadow_poly.append((cx + rx * 0.22 * math.cos(ph), cy - h * self.s * math.sin(ph)))
        c.poly(shadow_poly, fill_dark, stroke=None)

        if stroke:
            # Meridians / ribs
            for r_i in range(1, ribs):
                ang = -math.pi * 0.25 + math.pi * r_i / ribs
                rib_pts = []
                for k in range(12):
                    el = math.pi * 0.5 * k / 11
                    rr = r * math.cos(el)
                    zz = z0 + h * math.sin(el)
                    rib_pts.append(self.pt(cu + rr * math.cos(ang), cv + rr * math.sin(ang), zz))
                for k in range(len(rib_pts) - 1):
                    c.line(rib_pts[k][0], rib_pts[k][1], rib_pts[k + 1][0], rib_pts[k + 1][1], stroke, sw * 0.65)
            c.poly(dome_poly, None, stroke=stroke, sw=sw)

    def gable_prism(
        self,
        c,
        u0, v0, z0, u1, v1, z_ridge,
        axis,
        roof_light, roof_dark, gable_fill,
        stroke=None, sw=1.2,
        hatch_dark=None,
    ):
        """Draw an isometric pitched/gable roof prism along axis 'u' or 'v'."""
        if axis == 'u':
            vm = (v0 + v1) * 0.5
            # Front-left slope (v from vm to v1)
            slope_l = [(u0, vm, z_ridge), (u1, vm, z_ridge), (u1, v1, z0), (u0, v1, z0)]
            # Front-right gable triangle (u = u1)
            gable_r = [(u1, v0, z0), (u1, v1, z0), (u1, vm, z_ridge)]
            self.poly3(c, slope_l, roof_light, stroke, sw)
            self.poly3(c, gable_r, gable_fill, stroke, sw, hatch_dark)
        else:
            um = (u0 + u1) * 0.5
            # Front-right slope (u from um to u1)
            slope_r = [(um, v0, z_ridge), (um, v1, z_ridge), (u1, v1, z0), (u1, v0, z0)]
            # Front-left gable triangle (v = v1)
            gable_l = [(u0, v1, z0), (u1, v1, z0), (um, v1, z_ridge)]
            self.poly3(c, slope_r, roof_dark, stroke, sw, hatch_dark)
            self.poly3(c, gable_l, gable_fill, stroke, sw)

    def pyramid(
        self,
        c,
        u0, v0, z0, u1, v1, z_apex,
        left_fill, right_fill,
        stroke=None, sw=1.2, hatch_r=None,
    ):
        um = (u0 + u1) * 0.5
        vm = (v0 + v1) * 0.5
        apex = (um, vm, z_apex)
        f_left = [(u0, v1, z0), (u1, v1, z0), apex]
        f_right = [(u1, v0, z0), (u1, v1, z0), apex]
        self.poly3(c, f_left, left_fill, stroke, sw)
        self.poly3(c, f_right, right_fill, stroke, sw, hatch_r)

    def cast_shadow_box(self, c, u0, v0, u1, v1, h, sun_du, sun_dv, z_plane, fill, hatch=None):
        """Project a crisp directional isometric ground shadow from a box footprint."""
        # Footprints on z_plane + shifted top footprint
        du = sun_du * h
        dv = sun_dv * h
        # Convex hull of base + shifted base
        pts = [
            (u0, v0, z_plane), (u1, v0, z_plane), (u1, v1, z_plane), (u0, v1, z_plane),
            (u0 + du, v0 + dv, z_plane), (u1 + du, v0 + dv, z_plane),
            (u1 + du, v1 + dv, z_plane), (u0 + du, v1 + dv, z_plane),
        ]
        p2 = [self.pt(*p) for p in pts]
        hull = _convex_hull_2d(p2)
        if len(hull) >= 3:
            c.poly(hull, fill, stroke=None)
            if hatch:
                ang, sp, hcol, hsw = hatch
                _hatch_poly(c, hull, ang, sp, hcol, hsw)


def _convex_hull_2d(points):
    pts = sorted(set((round(x, 3), round(y, 3)) for (x, y) in points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


# ---------------------------------------------------------------------------
# DESIGN 0: monolith-axon — "Axonometric Steps" (month, P, B&W + vermilion)
# ---------------------------------------------------------------------------

_MONOLITH_PLATES = [
    '',
    'ZIGGURAT STAIRWELL',
    'TWIN SKYBRIDGES',
    'CANTILEVERED GALLERY',
    'CLOISTER COURTYARD',
    'CAMPANILE SPIRE',
    'TERRACED AMPHITHEATER',
    'AQUEDUCT VIADUCT',
    'FLOATING PAVILION',
    'LABYRINTH KEEP',
    'SPLIT LIGHTWELL ATRIUM',
    'OBELISK TERRACE',
    'WINTER CITADEL',
]


def _draw_monolith_axon(c, month):
    W, H = c.w, c.h
    paper, ink, accent, mid, sand = c.colors

    c_top = paper
    c_left = c.mix(paper, sand, 0.72)
    c_right = c.mix(ink, paper, 0.14)
    c_grid = c.mix(paper, ink, 0.08)
    c_rule = c.mix(paper, ink, 0.22)
    c_dim = c.mix(paper, ink, 0.45)
    c_hatch_l = c.mix(ink, paper, 0.42)
    c_hatch_r = c.mix(paper, ink, 0.36)
    c_shad = c.mix(paper, sand, 0.55)

    # --- Subtle isometric drafting field dots in illustration area ---
    iso = Iso(500.0, 560.0, 34.0)
    for gu in range(-8, 9, 2):
        for gv in range(-8, 9, 2):
            gx, gy = iso.pt(gu, gv, 0)
            if 58 < gx < W - 58 and 165 < gy < 885:
                c.circle(gx, gy, 1.1, c.mix(paper, ink, 0.18))

    # --- Top Architectural Drafting Header (y = 48..144) ---
    m_str = f'{month:02d}'
    c.text(54, 118, m_str, 76, ink, font='black', align='left')
    # Vermilion vertical datum bar
    c.rect(170, 56, 4.5, 66, accent)
    c.text(192, 96, MONTH_NAMES[month], 42, ink, font='narrow', align='left', tracking=1.8)
    c.text(194, 121, f'PLATE {m_str} / {_MONOLITH_PLATES[month]}', 11.5, mid, font='mono', align='left', tracking=1.0)

    # Right header: Year + graphic scale bar + elevation marker
    c.text(946, 84, str(YEAR), 28, ink, font='mono', align='right', tracking=3.0)
    # Graphic architectural scale bar (x = 776..946, y = 98..106)
    sb_x, sb_y, sb_w, sb_h = 776.0, 98.0, 170.0, 7.0
    c.rect(sb_x, sb_y, sb_w, sb_h, paper, stroke=ink, sw=1.0)
    segs = [0.0, 0.2, 0.4, 0.6, 1.0]
    for idx in range(len(segs) - 1):
        if idx % 2 == 0:
            c.rect(sb_x + segs[idx] * sb_w, sb_y, (segs[idx + 1] - segs[idx]) * sb_w, sb_h, ink)
    for lbl, frac in [('0', 0.0), ('2', 0.4), ('5M', 1.0)]:
        c.text(sb_x + frac * sb_w, sb_y + 20, lbl, 8.5, mid, font='mono', align='center' if frac < 1 else 'right')
    c.text(756, 118, f'EL +{month * 1.25:05.2f}M', 9.5, accent, font='mono', align='right')

    # Full-width structural top rule
    c.line(54, 144, 946, 144, ink, sw=1.8)
    c.line(54, 149, 946, 149, c_rule, sw=0.7)

    # --- Month-Varying Isometric Architectural Monolith ---
    # Sun direction shifts subtly by season
    sun_du = 0.55 + 0.18 * math.cos(month * 0.52)
    sun_dv = -0.35 - 0.12 * math.sin(month * 0.52)

    # Base ground plinth diamond
    plinth_pts = [(-5.6, -5.6, 0), (5.6, -5.6, 0), (5.6, 5.6, 0), (-5.6, 5.6, 0)]
    iso.poly3(c, plinth_pts, c.mix(paper, sand, 0.30), stroke=c_rule, sw=0.9)
    # Isometric cardinal axes extending from plinth
    iso.dashed3(c, (-6.8, 0, 0), (6.8, 0, 0), c_rule, sw=0.8, dash=5, gap=4)
    iso.dashed3(c, (0, -6.8, 0), (0, 6.8, 0), c_rule, sw=0.8, dash=5, gap=4)

    # Build 12 distinct architectural massings: list of box dicts + stairs + arches
    boxes = []
    stairs_list = []
    arches = []
    windows = []
    accents = []

    def add_b(u0, v0, z0, u1, v1, z1, style='std'):
        boxes.append({'b': (u0, v0, z0, u1, v1, z1), 'style': style})

    if month == 1:  # Ziggurat Stairwell
        add_b(-4.5, -4.5, 0, 4.5, 4.5, 1.0)
        add_b(-3.5, -3.5, 1.0, 2.5, 3.5, 2.6)
        add_b(-2.5, -2.5, 2.6, 1.5, 1.5, 4.8)
        add_b(-1.5, -1.5, 4.8, 0.6, 0.6, 7.2)
        add_b(2.5, -3.5, 1.0, 4.0, -1.0, 3.6)
        add_b(-3.5, 1.5, 2.6, -1.8, 3.5, 4.6, 'accent')
        stairs_list.append((2.5, -0.5, 1.0, 4.4, 3.5, 2.6, 7, '-v'))
        stairs_list.append((-1.5, 1.5, 2.6, 1.5, 3.3, 4.8, 8, '-u'))
        stairs_list.append((-3.4, -3.4, 1.0, -2.5, 1.0, 2.6, 6, '+v'))
        arches.append(('left', 4.5, -1.6, 1.2, 0.0, 0.85, 0.5))
        arches.append(('right', 1.5, -1.8, 0.8, 2.6, 4.5, 0.5))
        windows.append(('left', 0.6, -1.2, 0.3, 5.1, 6.8, 2, 2))
    elif month == 2:  # Twin Skybridges
        add_b(-4.5, -4.5, 0, 4.5, 4.5, 0.8)
        add_b(-4.0, -4.0, 0.8, -1.2, 0.2, 7.4)
        add_b(1.2, -0.2, 0.8, 4.0, 4.0, 6.2)
        add_b(-4.0, 1.8, 0.8, -1.6, 4.0, 4.2)
        add_b(-1.2, -3.2, 3.6, 3.2, -1.4, 4.5, 'accent')
        add_b(1.8, -3.6, 0.8, 3.8, -1.2, 4.5)
        add_b(-1.2, 2.0, 2.8, 1.2, 3.4, 3.6)
        stairs_list.append((-1.2, -0.2, 0.8, 1.2, 1.8, 2.8, 8, '+u'))
        arches.append(('left', 4.0, 1.7, 3.5, 0.8, 3.2, 0.5))
        arches.append(('right', -1.2, -3.5, -1.0, 0.8, 3.0, 0.5))
        windows.append(('left', 0.2, -3.6, -1.6, 4.8, 6.9, 2, 2))
        windows.append(('right', 4.0, 0.4, 3.4, 3.8, 5.7, 3, 2))
    elif month == 3:  # Cantilevered Gallery
        add_b(-4.5, -4.2, 0, 4.5, 4.2, 0.8)
        add_b(-3.6, -3.6, 0.8, -0.6, 0.6, 5.8)
        add_b(-3.6, -3.6, 4.2, 4.2, -0.2, 5.8)
        add_b(2.2, -3.2, 0.8, 3.4, -0.8, 4.2)
        add_b(-2.0, 1.0, 0.8, 3.2, 3.6, 2.4)
        add_b(-0.6, 1.4, 2.4, 1.2, 3.2, 3.4, 'accent')
        add_b(-3.2, -3.2, 5.8, -1.2, -1.2, 7.6)
        stairs_list.append((-2.0, -0.2, 0.8, 0.8, 1.0, 2.4, 7, '+u'))
        stairs_list.append((3.2, 0.2, 0.8, 4.3, 3.6, 2.4, 7, '-v'))
        arches.append(('left', 3.6, -1.3, 0.6, 0.8, 2.1, 0.45))
        windows.append(('left', -0.2, -0.2, 3.8, 4.5, 5.5, 4, 1))
    elif month == 4:  # Cloister Courtyard
        add_b(-4.6, -4.6, 0, 4.6, 4.6, 0.9)
        add_b(-4.2, -4.2, 0.9, 4.2, -2.6, 4.8)
        add_b(-4.2, -2.6, 0.9, -2.6, 4.2, 5.8)
        add_b(2.6, -2.6, 0.9, 4.2, 4.2, 3.6)
        add_b(-2.6, 2.6, 0.9, 2.6, 4.2, 2.8)
        # Central courtyard pavilion
        add_b(-1.2, -1.2, 0.9, 1.2, 1.2, 2.6, 'accent')
        add_b(-0.6, -0.6, 2.6, 0.6, 0.6, 4.0)
        stairs_list.append((-2.6, 0.6, 0.9, -1.2, 2.6, 2.8, 7, '+v'))
        arches.append(('left', 4.2, -1.8, -0.3, 0.9, 2.4, 0.4))
        arches.append(('left', 4.2, 0.3, 1.8, 0.9, 2.4, 0.4))
        arches.append(('right', 4.2, -1.6, 0.0, 0.9, 2.8, 0.4))
        arches.append(('right', 4.2, 0.6, 2.2, 0.9, 2.8, 0.4))
    elif month == 5:  # Campanile Spire
        add_b(-4.2, -4.2, 0, 4.2, 4.2, 1.0)
        add_b(-3.4, -3.4, 1.0, 1.4, 1.4, 2.8)
        add_b(-2.2, -2.2, 2.8, 0.4, 0.4, 6.2)
        add_b(-1.8, -1.8, 6.2, 0.0, 0.0, 8.8)
        add_b(-1.5, -1.5, 8.8, -0.3, -0.3, 9.6, 'accent')
        add_b(1.4, -3.0, 1.0, 3.6, 3.2, 2.2)
        add_b(-3.4, 1.4, 1.0, 0.2, 3.6, 3.4)
        stairs_list.append((0.2, 1.4, 1.0, 1.4, 3.6, 2.8, 7, '-v'))
        stairs_list.append((1.4, 3.2, 1.0, 3.6, 4.1, 2.2, 5, '-u'))
        arches.append(('left', 0.0, -1.5, -0.3, 6.4, 8.2, 0.4))
        arches.append(('right', 0.0, -1.5, -0.3, 6.4, 8.2, 0.4))
        windows.append(('left', 0.4, -1.8, 0.0, 3.4, 5.6, 2, 2))
    elif month == 6:  # Terraced Amphitheater
        add_b(-4.6, -4.6, 0, 4.6, 4.6, 0.8)
        add_b(-4.4, -4.4, 0.8, 4.4, -2.4, 5.4)
        add_b(-4.4, -2.4, 0.8, -2.4, 4.4, 5.4)
        add_b(-2.4, -2.4, 0.8, 3.2, -0.8, 3.8)
        add_b(-2.4, -0.8, 0.8, -0.8, 3.2, 3.8)
        add_b(-0.8, -0.8, 0.8, 1.8, 1.8, 2.2)
        add_b(1.8, 1.8, 0.8, 3.8, 3.8, 1.8, 'accent')
        stairs_list.append((-0.8, 1.8, 0.8, 1.8, 3.6, 2.2, 6, '-v'))
        stairs_list.append((1.8, -0.8, 0.8, 3.6, 1.8, 2.2, 6, '-u'))
        stairs_list.append((3.2, -2.4, 0.8, 4.4, 1.6, 3.8, 9, '-v'))
        windows.append(('left', -2.4, -1.8, 3.8, 4.1, 5.1, 5, 1))
    elif month == 7:  # Aqueduct Viaduct
        add_b(-4.8, -4.0, 0, 4.8, 4.0, 0.8)
        # Main long aqueduct wall
        add_b(-4.6, -2.6, 0.8, 4.6, -0.6, 6.2)
        # Lower parallel gallery
        add_b(-4.0, 0.8, 0.8, 3.8, 3.4, 3.2)
        # Connecting cross tower
        add_b(-1.0, -3.4, 0.8, 1.2, 3.8, 4.8)
        add_b(-0.8, -2.4, 6.2, 1.0, -0.8, 7.6, 'accent')
        stairs_list.append((1.2, 0.8, 0.8, 3.8, 3.2, 3.2, 8, '-u'))
        arches.append(('left', -0.6, -4.0, -2.0, 0.8, 4.4, 0.6))
        arches.append(('left', -0.6, 2.0, 4.0, 0.8, 4.4, 0.6))
        arches.append(('left', 3.4, -3.4, -1.6, 0.8, 2.6, 0.5))
        windows.append(('left', -0.6, -4.2, 4.2, 4.9, 5.8, 7, 1))
    elif month == 8:  # Floating Pavilion
        add_b(-4.6, -4.6, 0, 4.6, 4.6, 0.9)
        # Four slender pilotis columns
        for pu in (-3.2, 2.4):
            for pv in (-3.2, 2.4):
                add_b(pu, pv, 0.9, pu + 0.8, pv + 0.8, 4.0)
        # Suspended upper slab & gallery
        add_b(-4.0, -4.0, 4.0, 4.0, 4.0, 5.0)
        add_b(-2.8, -2.8, 5.0, 1.8, 1.8, 6.8)
        add_b(-1.6, -1.6, 6.8, 0.4, 0.4, 7.9, 'accent')
        # Central plinth below
        add_b(-1.6, -1.6, 0.9, 1.6, 1.6, 2.4)
        stairs_list.append((-1.4, 1.6, 0.9, 1.4, 4.0, 4.0, 10, '-v'))
        windows.append(('left', 1.8, -2.4, 1.4, 5.3, 6.5, 4, 1))
        windows.append(('right', 1.8, -2.4, 1.4, 5.3, 6.5, 4, 1))
    elif month == 9:  # Labyrinth Keep
        add_b(-4.5, -4.5, 0, 4.5, 4.5, 0.8)
        add_b(-4.2, -4.2, 0.8, -0.8, -1.2, 6.6)
        add_b(-0.8, -4.2, 0.8, 4.2, -2.0, 4.4)
        add_b(1.8, -2.0, 0.8, 4.2, 3.8, 5.4)
        add_b(-4.2, 0.8, 0.8, 0.6, 4.2, 3.8)
        add_b(-1.4, -1.0, 0.8, 1.4, 1.6, 7.4)
        add_b(-0.8, -0.4, 7.4, 0.8, 1.0, 8.2, 'accent')
        stairs_list.append((0.6, 1.6, 0.8, 1.8, 4.2, 3.8, 9, '-v'))
        arches.append(('left', 4.2, -3.4, -1.2, 0.8, 2.9, 0.5))
        arches.append(('right', 4.2, -0.4, 1.8, 0.8, 3.4, 0.5))
        windows.append(('left', 1.6, -1.0, 1.0, 4.4, 6.8, 2, 2))
    elif month == 10:  # Split Lightwell Atrium
        add_b(-4.6, -4.4, 0, 4.6, 4.4, 0.8)
        # Left block
        add_b(-4.2, -3.8, 0.8, -0.8, 3.8, 6.2)
        # Right block
        add_b(0.8, -3.8, 0.8, 4.2, 3.8, 5.2)
        # High bridge crossing the canyon
        add_b(-0.8, -2.6, 4.2, 0.8, -0.4, 5.2, 'accent')
        # Low bridge in front
        add_b(-0.8, 1.2, 1.8, 0.8, 3.0, 2.6)
        # Rooftop lantern
        add_b(-3.6, -3.2, 6.2, -1.4, -0.8, 7.8)
        stairs_list.append((-0.8, 3.0, 0.8, 0.8, 4.2, 1.8, 5, '-v'))
        arches.append(('left', 3.8, -3.5, -1.5, 0.8, 3.4, 0.55))
        arches.append(('left', 3.8, 1.5, 3.5, 0.8, 3.2, 0.55))
        windows.append(('right', 4.2, -3.0, 3.0, 2.8, 4.7, 4, 2))
    elif month == 11:  # Obelisk Terrace
        add_b(-4.5, -4.5, 0, 4.5, 4.5, 0.9)
        add_b(-3.6, -3.6, 0.9, 3.6, 3.6, 2.1)
        add_b(-2.4, -2.4, 2.1, 2.4, 2.4, 3.4)
        add_b(-0.9, -0.9, 3.4, 0.9, 0.9, 8.8)
        add_b(-4.2, -1.4, 0.9, -2.4, 1.4, 4.4)
        add_b(2.4, -3.6, 0.9, 4.0, -1.2, 4.6, 'accent')
        stairs_list.append((-1.2, 2.4, 0.9, 1.2, 4.4, 3.4, 9, '-v'))
        stairs_list.append((2.4, -1.0, 0.9, 4.4, 1.4, 3.4, 9, '-u'))
        windows.append(('left', 0.9, -0.6, 0.6, 4.4, 8.0, 1, 3))
        windows.append(('right', 0.9, -0.6, 0.6, 4.4, 8.0, 1, 3))
    else:  # 12: Winter Citadel
        add_b(-4.6, -4.6, 0, 4.6, 4.6, 1.0)
        add_b(-4.2, -4.2, 1.0, 1.8, 1.8, 3.6)
        add_b(-3.6, -3.6, 3.6, 0.6, 0.6, 5.8)
        add_b(-2.4, -2.4, 5.8, -0.4, -0.4, 8.2)
        add_b(1.8, -4.0, 1.0, 4.0, -1.2, 5.2)
        add_b(1.8, 1.0, 1.0, 4.0, 3.8, 3.2)
        add_b(-4.0, 1.8, 1.0, -1.2, 4.0, 4.8, 'accent')
        stairs_list.append((-1.2, 1.8, 1.0, 1.8, 4.0, 3.6, 9, '-v'))
        arches.append(('left', 4.0, -3.5, -1.7, 1.0, 3.4, 0.5))
        arches.append(('right', 4.0, -3.4, -1.8, 1.0, 3.6, 0.5))
        windows.append(('left', 0.6, -3.0, 0.0, 4.2, 5.4, 3, 1))
        windows.append(('right', 0.6, -3.0, 0.0, 4.2, 5.4, 3, 1))

    # Ground cast shadows first
    for item in boxes:
        u0, v0, z0, u1, v1, z1 = item['b']
        if z0 <= 1.1:
            iso.cast_shadow_box(
                c, u0, v0, u1, v1, z1, sun_du, sun_dv, 0.0,
                c_shad, hatch=(30.0, 5.5, c.mix(ink, paper, 0.68), 0.7),
            )

    # Sort and render boxes
    sorted_boxes = iso.sort_boxes(boxes)
    for item in sorted_boxes:
        u0, v0, z0, u1, v1, z1 = item['b']
        st = item['style']
        if st == 'accent':
            iso.box(
                c, u0, v0, z0, u1, v1, z1,
                c.mix(accent, paper, 0.12),
                accent,
                c.mix(accent, ink, 0.35),
                stroke=ink, sw=1.5,
                hatch_r=(90.0, 5.0, c.mix(ink, accent, 0.3), 0.75),
            )
        else:
            iso.box(
                c, u0, v0, z0, u1, v1, z1,
                c_top, c_left, c_right,
                stroke=ink, sw=1.5,
                hatch_l=(90.0, 5.5, c_hatch_l, 0.75),
                hatch_r=(-30.0, 5.5, c_hatch_r, 0.7),
            )

    # Pyramid cap for month 11 obelisk
    if month == 11:
        iso.pyramid(c, -0.9, -0.9, 8.8, 0.9, 0.9, 10.2, c_left, accent, stroke=ink, sw=1.5)

    # Render stairs
    for st in stairs_list:
        u0, v0, z0, u1, v1, z1, nst, dirc = st
        iso.stairs(
            c, u0, v0, z0, u1, v1, z1, nst, dirc,
            c_top, c_left, c_right, stroke=ink, sw=1.0,
            hatch_r=(90.0, 5.0, c_hatch_r, 0.6),
        )

    # Render recessed arches
    for face, coord, a0, a1, z0, z1, dep in arches:
        iso.arch_opening(
            c, face, coord, a0, a1, z0, z1, dep,
            ink, c_left, stroke=ink, sw=1.3,
            hatch_intrados=(90.0, 4.5, c_hatch_l, 0.7),
        )

    # Render architectural fenestration
    for face, coord, a0, a1, z0, z1, cols, rows in windows:
        wfill = ink if face == 'left' else c.mix(paper, sand, 0.45)
        iso.window_grid(c, face, coord, a0, a1, z0, z1, cols, rows, wfill, ink, sw=0.9)

    # Architectural section-cut annotation arrows around monolith
    sx0, sy0 = iso.pt(-6.2, 5.8, 0)
    sx1, sy1 = iso.pt(6.2, 5.8, 0)
    _dim_line(c, sx0, sy0 + 18, sx1, sy1 + 18, f'SPAN 12.0M  //  SEC {ROMAN[month]}-{ROMAN[month]}', c_dim, sw=0.85, tick=5.0, font_size=9.5, label_off=12.0)

    # --- Stepped Architectural Calendar Schedule (y = 922..1366) ---
    cal_x = 54.0
    cal_w = 892.0
    col_w = cal_w / 7.0

    # Structural datum line with stepped architectural notch on right
    c.line(cal_x, 922, cal_x + cal_w - 120, 922, ink, sw=2.4)
    c.line(cal_x + cal_w - 120, 922, cal_x + cal_w - 104, 908, ink, sw=2.4)
    c.line(cal_x + cal_w - 104, 908, cal_x + cal_w, 908, accent, sw=2.4)
    c.text(cal_x + cal_w, 902, f'{_month_days(month)} DAYS', 9.5, accent, font='mono', align='right')

    # Weekday header strip (y = 930..966)
    for col, wd in enumerate(c.headings(WD_3)):
        cx = cal_x + (col + 0.5) * col_w
        col_clr = accent if c.weekday(col) == 6 else (mid if c.weekday(col) == 5 else ink)
        c.text(cx, 956, wd, 12.0, col_clr, font='mono', align='center', tracking=2.0)
    c.line(cal_x, 968, cal_x + cal_w, 968, ink, sw=1.2)

    # 6 uniform week rows (y = 968..1334, row_h = 61)
    grid_y0 = 968.0
    row_h = 61.0
    weeks = c.weeks(month)

    # Subtle weekend vertical tints
    c.rect(cal_x + c.column(5) * col_w, grid_y0, col_w, 6 * row_h, c.mix(paper, sand, 0.42))
    c.rect(cal_x + c.column(6) * col_w, grid_y0, col_w, 6 * row_h, c.mix(paper, accent, 0.075))

    # Horizontal week rules + drafting crosshairs at intersections
    for r in range(1, 7):
        ry = grid_y0 + r * row_h
        c.line(cal_x, ry, cal_x + cal_w, ry, c_rule, sw=0.8)
    for r in range(7):
        ry = grid_y0 + r * row_h
        for col in range(8):
            rx = cal_x + col * col_w
            _crosshair(c, rx, ry, 3.2, c.mix(paper, ink, 0.42), sw=0.8)

    # Draw days
    for r, wk in enumerate(weeks):
        for col, dnum in enumerate(wk):
            if dnum == 0:
                continue
            x0 = cal_x + col * col_w
            y0 = grid_y0 + r * row_h
            cx = x0 + col_w * 0.5
            cy = y0 + row_h * 0.52
            c.day(date(YEAR, month, dnum), cx, cy)

            if c.weekday(col) == 6:
                # Tiny vermilion architectural corner triangle
                c.poly([(x0 + col_w - 11, y0 + 2), (x0 + col_w - 2, y0 + 2), (x0 + col_w - 2, y0 + 11)], accent)
                d_clr = accent
            elif c.weekday(col) == 5:
                d_clr = c.mix(ink, mid, 0.25)
            else:
                d_clr = ink

            c.text(cx, cy + 9.5, str(dnum), 26.0, d_clr, font='bold', align='center')
            # Tiny drafting coordinate day-of-year index top-left
            doy = _day_of_year(month, dnum)
            c.text(x0 + 8, y0 + 15, f'{doy:03d}', 8.2, c.mix(paper, ink, 0.34), font='mono', align='left')

    # Bottom drafting colophon
    c.line(cal_x, 1344, cal_x + cal_w, 1344, ink, sw=1.2)
    c.text(cal_x, 1364, 'AXONOMETRIC PROJECTION 30 DEG', 9.5, mid, font='mono', align='left', tracking=1.0)
    c.text(cal_x + cal_w, 1364, f'2027 / {MONTH_SHORT[month]}', 9.5, mid, font='mono', align='right', tracking=1.0)


# ---------------------------------------------------------------------------
# DESIGN 1: la-muralla — "Bofill Cutaway" (month, P, terracotta/cobalt/ochre)
# ---------------------------------------------------------------------------

_BOFILL_ROOMS = [
    '',
    'SUNKEN PLUNGE COURT',
    'SWITCHBACK ATRIUM',
    'ARCHED LOGGIA WING',
    'CHECKERBOARD PATIO',
    'ROOFTOP SOLARIUM',
    'COBALT BATHHOUSE',
    'COLONNADE TERRACE',
    'DOUBLE-HEIGHT GALLERY',
    'STEPPED CITADEL',
    'OCHRE STAIR TOWER',
    'BRIDGE CLOISTER',
    'WINTER COURTYARD',
]


def _draw_la_muralla(c, month):
    W, H = c.w, c.h
    paper, ink, terra, cobalt, ochre = c.colors

    terra_lt = c.mix(terra, paper, 0.32)
    terra_dk = c.mix(terra, ink, 0.26)
    cobalt_lt = c.mix(cobalt, paper, 0.28)
    cobalt_dk = c.mix(cobalt, ink, 0.35)
    ochre_lt = c.mix(ochre, paper, 0.30)
    ochre_dk = c.mix(ochre, ink, 0.22)
    cream = c.mix(paper, ochre, 0.12)

    # Rotate dominant color accent softly per season
    season = (month - 1) % 3
    if season == 0:
        wall_a, wall_b, wall_c = terra, cobalt, ochre
        wall_a_lt, wall_a_dk = terra_lt, terra_dk
        wall_b_lt, wall_b_dk = cobalt_lt, cobalt_dk
        wall_c_lt, wall_c_dk = ochre_lt, ochre_dk
    elif season == 1:
        wall_a, wall_b, wall_c = cobalt, ochre, terra
        wall_a_lt, wall_a_dk = cobalt_lt, cobalt_dk
        wall_b_lt, wall_b_dk = ochre_lt, ochre_dk
        wall_c_lt, wall_c_dk = terra_lt, terra_dk
    else:
        wall_a, wall_b, wall_c = ochre, terra, cobalt
        wall_a_lt, wall_a_dk = ochre_lt, ochre_dk
        wall_b_lt, wall_b_dk = terra_lt, terra_dk
        wall_c_lt, wall_c_dk = cobalt_lt, cobalt_dk

    # --- Framed Mediterranean Sky Proscenium (x = 52..948, y = 48..884) ---
    px, py, pw, ph = 52.0, 48.0, 896.0, 832.0
    sky_bg = c.mix(paper, wall_b, 0.10)
    c.rect(px, py, pw, ph, sky_bg)

    # Month-varying atmospheric sun / geometric backdrop inside proscenium
    sun_x = px + pw * (0.24 + 0.52 * ((month * 5) % 12) / 11.0)
    sun_y = py + 175.0 + 40.0 * math.sin(month * 0.9)
    if month % 3 == 1:
        c.circle(sun_x, sun_y, 118.0, c.mix(ochre, paper, 0.28))
        c.rect(px, py + ph - 210, pw, 210, c.mix(paper, wall_a, 0.12))
    elif month % 3 == 2:
        # Giant architectural arched niche backdrop (kept strictly inside proscenium!)
        arch_cx = px + pw * 0.5
        arch_cy = py + 318.0
        arch_r = 248.0
        c.rect(arch_cx - arch_r, arch_cy, arch_r * 2.0, py + ph - arch_cy, c.mix(paper, ochre, 0.24))
        c.circle(arch_cx, arch_cy, arch_r, c.mix(paper, ochre, 0.24))
    else:
        # Stepped diagonal Mediterranean shadow wall
        c.poly([
            (px, py + ph), (px, py + 380),
            (px + pw, py + 150), (px + pw, py + ph),
        ], c.mix(paper, wall_a, 0.14))
        c.circle(sun_x, sun_y, 82.0, c.mix(wall_c, paper, 0.20))

    # Crisp proscenium border
    c.rect(px, py, pw, ph, None, stroke=ink, sw=1.8)
    # Corner architectural rosette ticks
    c.text(px + 20, py + 32, f'PLATE {ROMAN[month]}  /  {_BOFILL_ROOMS[month]}', 11.0, ink, font='mono', align='left', tracking=1.4)
    c.text(px + pw - 20, py + 32, f'{YEAR}', 11.5, ink, font='mono', align='right', tracking=2.0)

    # --- Isometric Bofill Cutaway Fortress ---
    iso = Iso(500.0, 540.0, 39.0)

    # Ground shadow
    iso.cast_shadow_box(c, -4.6, -4.6, 4.6, 4.6, 3.6, 0.55, -0.32, 0.0, c.mix(ink, sky_bg, 0.80), hatch=(30.0, 6.0, c.mix(ink, sky_bg, 0.65), 0.7))

    # Outer courtyard plinth base
    iso.box(c, -4.6, -4.6, 0.0, 4.6, 4.6, 0.65, cream, wall_a_lt, wall_a_dk, stroke=ink, sw=1.4)

    # Back cutaway interior floor (u in [-4.0..3.4], v in [-4.0..3.4], z = 0.65)
    # Checkerboard Mediterranean tiles!
    tile_n = 7
    tu0, tv0 = -3.8, -3.8
    ts = 7.4 / tile_n
    for ti in range(tile_n):
        for tj in range(tile_n):
            tcol = cream if (ti + tj) % 2 == 0 else c.mix(wall_b, paper, 0.65)
            iso.poly3(
                c,
                [
                    (tu0 + ti * ts, tv0 + tj * ts, 0.65),
                    (tu0 + (ti + 1) * ts, tv0 + tj * ts, 0.65),
                    (tu0 + (ti + 1) * ts, tv0 + (tj + 1) * ts, 0.65),
                    (tu0 + ti * ts, tv0 + (tj + 1) * ts, 0.65),
                ],
                tcol, stroke=c.mix(ink, paper, 0.75), sw=0.45,
            )

    # Interior plunge pool (varies position by month!)
    pool_variants = [
        (-1.2, -1.2, 2.2, 2.2),
        (-2.4, 0.2, 1.4, 2.8),
        (0.0, -2.4, 2.8, 1.4),
        (-1.6, -1.6, 1.8, 1.8),
    ]
    pu0, pv0, pu1, pv1 = pool_variants[(month - 1) % 4]
    pool_water = cobalt if season != 1 else c.mix(cobalt, paper, 0.10)
    iso.poly3(c, [(pu0, pv0, 0.66), (pu1, pv0, 0.66), (pu1, pv1, 0.66), (pu0, pv1, 0.66)], pool_water, stroke=ink, sw=1.1)
    # Inner pool recessed rim shadow
    iso.poly3(c, [(pu0, pv0, 0.66), (pu1, pv0, 0.66), (pu1, pv0 + 0.35, 0.66), (pu0, pv0 + 0.35, 0.66)], cobalt_dk)
    iso.poly3(c, [(pu0, pv0, 0.66), (pu0 + 0.35, pv0, 0.66), (pu0 + 0.35, pv1, 0.66), (pu0, pv1, 0.66)], c.mix(cobalt, ink, 0.18))
    # Water shimmer lines
    for sh in range(3):
        f = 0.28 + sh * 0.22
        iso.line3(c, (pu0 + 0.5, pv0 + (pv1 - pv0) * f, 0.66), (pu1 - 0.4, pv0 + (pv1 - pv0) * f, 0.66), c.mix(paper, cobalt, 0.35), sw=1.1)

    # Interior back walls (sliced away cleanly on front-left & front-right so we see inside!)
    back_h = 5.4 + (month % 3) * 0.65
    # Back-left interior wall (u in [-4.2..-3.4], v in [-4.2..3.6])
    iso.box(
        c, -4.2, -4.2, 0.65, -3.2, 3.6, back_h,
        cream, wall_a, wall_a_dk, stroke=ink, sw=1.4,
        hatch_r=(90.0, 6.0, c.mix(ink, wall_a_dk, 0.4), 0.7),
    )
    # Back-right interior wall (u in [-3.2..3.6], v in [-4.2..-3.2])
    iso.box(
        c, -3.2, -4.2, 0.65, 3.6, -3.2, back_h,
        cream, wall_b_lt, wall_b_dk, stroke=ink, sw=1.4,
        hatch_l=(90.0, 6.0, c.mix(ink, wall_b_lt, 0.45), 0.7),
    )

    # Arched loggia openings punched into interior back walls!
    for a_idx in range(3):
        aa0 = -2.6 + a_idx * 2.0
        iso.arch_opening(c, 'left', -3.2, aa0, aa0 + 1.35, 0.65, 3.3, 0.45, cobalt_dk, wall_c, stroke=ink, sw=1.2)
    for a_idx in range(2):
        aa0 = -2.4 + a_idx * 2.4
        iso.arch_opening(c, 'right', -3.2, aa0, aa0 + 1.45, 0.65, 3.3, 0.45, terra_dk, ochre_lt, stroke=ink, sw=1.2)

    # Upper mezzanine balcony running along back-right wall
    iso.box(c, -3.2, -3.2, 3.45, 3.6, -2.0, 3.85, ochre_lt, wall_c, wall_c_dk, stroke=ink, sw=1.2)
    # Parapet railing along mezzanine
    iso.box(c, -3.2, -2.18, 3.85, 3.6, -2.0, 4.45, cream, wall_a_lt, wall_a_dk, stroke=ink, sw=1.1)

    # Month-varying interior towers, switchback stairs, bridges & cutaway wing!
    cfg = month % 4
    if cfg == 1:
        # Dramatic central stair climbing to mezzanine + corner turret
        iso.stairs(c, -3.2, -2.0, 0.65, -1.6, 1.8, 3.45, 9, '-v', cream, wall_c, wall_c_dk, stroke=ink, sw=1.0)
        iso.box(c, 1.8, -3.2, 0.65, 3.8, -0.4, 6.8, cream, wall_a, wall_a_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'left', -0.4, 2.2, 3.4, 3.8, 6.1, 0.4, ink, ochre, stroke=ink, sw=1.1)
        iso.box(c, -3.2, 1.6, 0.65, -1.4, 3.8, 3.1, ochre_lt, wall_b, wall_b_dk, stroke=ink, sw=1.3)
        iso.stairs(c, -1.4, 2.5, 0.65, 1.5, 3.8, 2.5, 7, '-u', cream, wall_a_lt, wall_a_dk, stroke=ink, sw=1.0)
    elif cfg == 2:
        # Elevated red skybridge + stepped fortress corner
        iso.box(c, -3.2, -0.4, 3.45, 3.6, 0.9, 4.1, cream, terra, terra_dk, stroke=ink, sw=1.3)
        iso.stairs(c, 2.0, 0.9, 0.65, 3.6, 3.8, 3.45, 9, '-v', cream, ochre, ochre_dk, stroke=ink, sw=1.0)
        iso.box(c, -4.2, -4.2, back_h, -1.2, -1.6, back_h + 2.2, cream, wall_c, wall_c_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'left', -1.6, -3.5, -1.9, back_h, back_h + 1.8, 0.45, cobalt_dk, cream, stroke=ink, sw=1.1)
        iso.box(c, -4.2, 2.2, 0.65, -1.0, 4.0, 2.4, cream, wall_b, wall_b_dk, stroke=ink, sw=1.3)
    elif cfg == 3:
        # Stepped ziggurat tower rising from rear + arched front colonnade wall
        iso.box(c, -4.2, -4.2, back_h, 0.4, -1.8, back_h + 1.8, cream, wall_a, wall_a_dk, stroke=ink, sw=1.4)
        iso.box(c, -3.4, -3.8, back_h + 1.8, -0.6, -2.2, back_h + 3.2, ochre_lt, cobalt, cobalt_dk, stroke=ink, sw=1.3)
        iso.stairs(c, -3.2, -2.0, 0.65, -1.8, 2.4, 3.45, 10, '-v', cream, wall_a_lt, wall_a_dk, stroke=ink, sw=1.0)
        # Cutaway front-right low arcade
        iso.box(c, 2.8, -1.6, 0.65, 4.0, 3.6, 3.4, cream, wall_b, wall_b_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'right', 4.0, -1.0, 0.8, 0.65, 2.7, 0.45, ink, wall_c, stroke=ink, sw=1.1)
        iso.arch_opening(c, 'right', 4.0, 1.3, 3.1, 0.65, 2.7, 0.45, ink, wall_c, stroke=ink, sw=1.1)
    else:
        # Twin crenellated turrets + double stair court
        iso.box(c, -4.2, 1.4, 0.65, -1.8, 4.0, 4.8, cream, wall_a, wall_a_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'left', 4.0, -3.6, -2.4, 0.65, 3.2, 0.45, cobalt_dk, ochre, stroke=ink, sw=1.1)
        iso.box(c, 1.6, -4.2, back_h, 3.8, -2.0, back_h + 2.0, cream, wall_c, wall_c_dk, stroke=ink, sw=1.4)
        iso.stairs(c, -1.8, 2.4, 0.65, 1.6, 3.8, 3.0, 8, '-u', cream, ochre, ochre_dk, stroke=ink, sw=1.0)
        iso.stairs(c, 1.6, -2.0, 0.65, 3.2, 1.8, 3.45, 9, '-v', cream, wall_b_lt, wall_b_dk, stroke=ink, sw=1.0)

    # Rooftop crenellated parapets / pergolas along top of back walls (signature Bofill detail!)
    for pi in range(4):
        bu = -3.8 + pi * 1.9
        iso.box(c, bu, -4.2, back_h, bu + 0.9, -3.4, back_h + 0.65, cream, wall_c, wall_c_dk, stroke=ink, sw=1.0)
    # Cutaway section-cut cap hatching on exposed front ends of back walls!
    cut_end_l = [(-4.2, 3.6, 0.65), (-3.2, 3.6, 0.65), (-3.2, 3.6, back_h), (-4.2, 3.6, back_h)]
    iso.poly3(c, cut_end_l, paper, stroke=ink, sw=1.5, hatch=(45.0, 5.0, ink, 0.85))
    cut_end_r = [(3.6, -4.2, 0.65), (3.6, -3.2, 0.65), (3.6, -3.2, back_h), (3.6, -4.2, back_h)]
    iso.poly3(c, cut_end_r, paper, stroke=ink, sw=1.5, hatch=(45.0, 5.0, ink, 0.85))

    # --- Editorial Modernist Facade Title Band (y = 894..974) ---
    band_fill = cobalt if season != 1 else terra
    c.rect(52, 896, 896, 76, band_fill)
    # Stepped ochre cornice trim
    c.rect(52, 896, 896, 7, ochre)
    c.rect(52, 967, 896, 5, ink)
    c.text(78, 952, MONTH_NAMES[month], 48.0, paper, font='serif', align='left', tracking=3.5)
    c.text(922, 949, f'{ROMAN[month]}  /  {YEAR}', 26.0, ochre_lt, font='italic', align='right', tracking=1.5)

    # --- Arcaded Modernist Courtyard Calendar Grid (y = 988..1362) ---
    cal_x = 52.0
    cal_w = 896.0
    col_w = cal_w / 7.0
    head_y = 988.0
    grid_y0 = 1034.0
    row_h = 54.0
    weeks = c.weeks(month)

    # Weekend tinted courtyard bays
    c.rect(cal_x + c.column(5) * col_w, grid_y0, col_w, 6 * row_h, c.mix(paper, ochre, 0.24))
    c.rect(cal_x + c.column(6) * col_w, grid_y0, col_w, 6 * row_h, c.mix(paper, terra, 0.16))

    # Mini architectural arch arcade header above the 7 columns!
    for col, wd in enumerate(c.headings(WD_3)):
        bx = cal_x + col * col_w
        cx = bx + col_w * 0.5
        arch_fill = terra if c.weekday(col) == 6 else (ochre if c.weekday(col) == 5 else c.mix(paper, cobalt, 0.14))
        # Draw flat-bottomed arch cap
        r_arch = 20.0
        ay = grid_y0 - 4.0
        pts = [(cx - r_arch, ay), (cx - r_arch, ay - 14.0)]
        for k in range(13):
            th = math.pi - math.pi * k / 12.0
            pts.append((cx + r_arch * math.cos(th), ay - 14.0 - r_arch * 0.72 * math.sin(th)))
        pts.append((cx + r_arch, ay))
        c.poly(pts, arch_fill, stroke=ink, sw=1.0)
        wd_clr = paper if c.weekday(col) == 6 else ink
        c.text(cx, ay - 8.5, wd, 10.5, wd_clr, font='mono', align='center', tracking=1.2)

    c.line(cal_x, grid_y0, cal_x + cal_w, grid_y0, ink, sw=1.6)
    for r in range(1, 7):
        ry = grid_y0 + r * row_h
        c.line(cal_x, ry, cal_x + cal_w, ry, c.mix(ink, paper, 0.76), sw=0.8)
    for col in range(1, 7):
        vx = cal_x + col * col_w
        c.line(vx, grid_y0, vx, grid_y0 + 6 * row_h, c.mix(ink, paper, 0.82), sw=0.7)

    for r, wk in enumerate(weeks):
        for col, dnum in enumerate(wk):
            if dnum == 0:
                continue
            cx = cal_x + (col + 0.5) * col_w
            cy = grid_y0 + (r + 0.5) * row_h
            c.day(date(YEAR, month, dnum), cx, cy)
            if dnum == 1:
                c.rect(cx - 22, cy - 16, 44, 32, ochre, stroke=ink, sw=1.1, r=16)
                d_clr = ink
            elif c.weekday(col) == 6:
                d_clr = terra
            else:
                d_clr = ink
            c.text(cx, cy + 8.5, str(dnum), 23.0, d_clr, font='bold', align='center')

    c.line(cal_x, grid_y0 + 6 * row_h, cal_x + cal_w, grid_y0 + 6 * row_h, ink, sw=1.8)


# ---------------------------------------------------------------------------
# DESIGN 2: penrose-foundry — "Impossible Object" (month, L, pure B&W)
# ---------------------------------------------------------------------------

_PENROSE_TITLES = [
    '',
    'PENROSE TRIBAR',
    'PARADOXICAL FRAME',
    'ENDLESS STAIRCASE',
    'IMPOSSIBLE CRATE',
    'CHAINED TRIBARS',
    'TWISTED ARCHWAY',
    'HEXAGONAL KNOT',
    'TRIDENT MONOLITH',
    'INTERLOCKING CROSS',
    'NESTED RINGS',
    'MOBIUS ZIGGURAT',
    'PARADOX HEXAGRAM',
]


def _iso_bar(iso, c, p0, p1, w, top_f, left_f, right_f, stroke, sw=1.6, hatch_l=None, hatch_r=None):
    """Draw a square-section isometric beam aligned along one axis (u, v, or z)."""
    u0, v0, z0 = p0
    u1, v1, z1 = p1
    hw = w * 0.5
    bu0, bu1 = min(u0, u1) - (0 if abs(u1 - u0) > 1e-4 else hw), max(u0, u1) + (0 if abs(u1 - u0) > 1e-4 else hw)
    bv0, bv1 = min(v0, v1) - (0 if abs(v1 - v0) > 1e-4 else hw), max(v0, v1) + (0 if abs(v1 - v0) > 1e-4 else hw)
    bz0, bz1 = min(z0, z1) - (0 if abs(z1 - z0) > 1e-4 else hw), max(z0, z1) + (0 if abs(z1 - z0) > 1e-4 else hw)
    iso.box(c, bu0, bv0, bz0, bu1, bv1, bz1, top_f, left_f, right_f, stroke=stroke, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)


def _draw_penrose_tribar(iso, c, cx_u, cx_v, cx_z, L, t, paper, ink, hatch_l, hatch_r, sw=1.8):
    """True mathematical Penrose impossible triangle rendered via 3 interlocked arms + seam cap."""
    # Vertices in 3D isometric space such that (0,0,L) projects onto (L,L,0) -> (u-v, u+v-2z) match!
    # Wait: pt(u,v,z) = (u-v, (u+v)/2 - z). Adding (k, k, k) leaves 2D projection IDENTICAL!
    # So A=(0,0,0), B=(L,0,0), C=(L,L,0), D=(L,L,L) -> D projects to exact same 2D point as A=(0,0,0)!
    A = (cx_u, cx_v, cx_z)
    B = (cx_u + L, cx_v, cx_z)
    C = (cx_u + L, cx_v + L, cx_z)
    D = (cx_u + L, cx_v + L, cx_z + L)

    # Draw 3 arms in sequence, then overdraw the A/D overlap seam cleanly!
    # Arm 1: A -> B (along +u)
    iso.box(c, A[0], A[1], A[2], B[0] + t, B[1] + t, B[2] + t, paper, paper, ink, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
    # Arm 2: B -> C (along +v)
    iso.box(c, B[0], B[1], B[2], C[0] + t, C[1] + t, C[2] + t, paper, paper, ink, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
    # Arm 3: C -> D (along +z)
    iso.box(c, C[0], C[1], C[2], D[0] + t, D[1] + t, D[2] + t, paper, paper, ink, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)

    # Paradox seam: redraw the first half of Arm 1 (from A toward B) over the top of Arm 3!
    # Because D == A in 2D, the top of Arm 3 meets the start of Arm 1 seamlessly!
    mid_u = A[0] + L * 0.48
    # Redraw only top and left face of Arm 1 near A so it seamlessly merges with Arm 3's top/left!
    top_patch = [(A[0], A[1], A[2] + t), (mid_u, A[1], A[2] + t), (mid_u, A[1] + t, A[2] + t), (A[0], A[1] + t, A[2] + t)]
    left_patch = [(A[0], A[1] + t, A[2]), (mid_u, A[1] + t, A[2]), (mid_u, A[1] + t, A[2] + t), (A[0], A[1] + t, A[2] + t)]
    iso.poly3(c, left_patch, paper, stroke=None, hatch=hatch_l)
    iso.poly3(c, top_patch, paper, stroke=None)
    # Crisp continuity edge lines across the paradox seam
    iso.line3(c, (A[0], A[1], A[2] + t), (mid_u, A[1], A[2] + t), ink, sw)
    iso.line3(c, (A[0], A[1] + t, A[2] + t), (mid_u, A[1] + t, A[2] + t), ink, sw)
    iso.line3(c, (A[0], A[1] + t, A[2]), (mid_u, A[1] + t, A[2]), ink, sw)
    iso.line3(c, (A[0], A[1], A[2] + t), (A[0], A[1] + t, A[2] + t), ink, sw)


def _draw_impossible_sculpture(c, month, cx, cy, scale, paper, ink, accent_fill=None, sw=1.8):
    """Draw 12 distinct mathematically constructed impossible isometric sculptures."""
    iso = Iso(cx, cy, scale)
    hatch_l = (90.0, 5.2, ink, 0.85)
    hatch_d = (30.0, 5.2, ink, 0.85)
    hatch_r = (-30.0, 5.8, paper, 0.7)
    dark_f = ink
    acc_f = accent_fill if accent_fill else ink

    if month == 1:
        # Classic Penrose Tribar (heroically scaled & dead-centered on axis!)
        iso_t = Iso(cx - scale * 0.25, cy - scale * 1.95, scale * 1.16)
        _draw_penrose_tribar(iso_t, c, -2.6, -2.6, -2.6, 5.2, 1.20, paper, ink, hatch_l, hatch_r, sw=sw)

    elif month == 2:
        # Impossible 4-bar Paradoxical Frame (square loop with impossible corner twist)
        L, t = 4.6, 1.05
        # Corner A=(-2.3,-2.3,0) -> B=(2.3,-2.3,0) -> C=(2.3,2.3,0) -> D=(-2.3,2.3,0) -> up to E=(-2.3,2.3,L*0.65)
        # Wait: exact 4-bar Penrose square: shift by (k, k, k) = (2.3, 2.3, 2.3)
        # Path: (0,0,0)->(4.6,0,0)->(4.6,4.6,0)->(2.3,4.6,0)->(2.3,2.3,0)? Even cleaner:
        # P0=(0,0,0) -> P1=(4.5,0,0) -> P2=(4.5,4.5,0) -> P3=(4.5,4.5,2.2) -> P4=(2.2,4.5,2.2) -> P5=(2.2,2.2,2.2) == P0!
        o = -2.25
        iso.box(c, o, o, 0, o + 4.5 + t, o + t, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
        iso.box(c, o + 4.5, o, 0, o + 4.5 + t, o + 4.5 + t, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
        iso.box(c, o + 4.5, o + 4.5, 0, o + 4.5 + t, o + 4.5 + t, 2.25 + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
        iso.box(c, o + 2.25, o + 4.5, 2.25, o + 4.5 + t, o + 4.5 + t, 2.25 + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
        iso.box(c, o + 2.25, o + 2.25, 2.25, o + 2.25 + t, o + 4.5 + t, 2.25 + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
        # Seam patch: redraw start of bar 1 over bar 5!
        iso.poly3(c, [(o, o + t, 0), (o + 2.2, o + t, 0), (o + 2.2, o + t, t), (o, o + t, t)], paper, stroke=None, hatch=hatch_l)
        iso.poly3(c, [(o, o, t), (o + 2.2, o, t), (o + 2.2, o + t, t), (o, o + t, t)], paper, stroke=None)
        iso.line3(c, (o, o, t), (o + 2.2, o, t), ink, sw)
        iso.line3(c, (o, o + t, t), (o + 2.2, o + t, t), ink, sw)
        iso.line3(c, (o, o + t, 0), (o + 2.2, o + t, 0), ink, sw)

    elif month == 3:
        # Escher / Penrose Endless 4-Flight Impossible Staircase!
        # 4 flights rising continuously around a square courtyard, closing by shift (1.2, 1.2, 1.2)
        s_iso = Iso(cx, cy + scale * 0.4, scale * 0.92)
        # Base pillars supporting the impossible loop
        s_iso.box(c, -3.2, -3.2, -2.6, 3.2, 3.2, -1.8, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Flight 1 (back-left, rising +u): 5 steps
        for k in range(5):
            u = -3.0 + k * 1.0
            z = -0.6 + k * 0.28
            s_iso.box(c, u, -3.0, -1.8, u + 1.0, -1.5, z, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)
        # Flight 2 (back-right, rising +v): 5 steps
        for k in range(5):
            v = -3.0 + k * 1.0
            z = 0.8 + k * 0.28
            s_iso.box(c, 2.0, v, -1.8, 3.5, v + 1.0, z, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)
        # Flight 3 (front-right, rising -u): 5 steps
        for k in range(5):
            u = 2.0 - k * 1.0
            z = 2.2 + k * 0.28
            s_iso.box(c, u, 2.0, -1.8, u + 1.0, 3.5, z, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)
        # Flight 4 (front-left, rising -v): 5 steps from (u=-3.0.. -1.5, v=2.0 -> -3.0)
        # Shift by (-1.2, -1.2, -1.2) visually links the top step directly back onto step 0 of Flight 1!
        for k in range(4):
            v = 1.0 - k * 1.0
            z = 3.6 + k * 0.28
            s_iso.box(c, -3.0, v, -1.8, -1.5, v + 1.0, z, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)
        # Seam bridge connecting Flight 4 top back seamlessly into Flight 1!
        s_iso.box(c, -3.0, -3.0, -1.8, -1.5, -1.5, -0.6, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)
        s_iso.box(c, -2.0, -3.0, -1.8, -1.0, -1.5, -0.32, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)

    elif month == 4:
        # Escher Impossible Open Cube (Necker-Crate with weaving front/back edges!)
        s = 2.45
        t = 0.72
        # Back-bottom & back vertical struts
        iso.box(c, -s, -s, -s, s + t, -s + t, -s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, -s, -s, -s, -s + t, s + t, -s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, -s, -s, -s, -s + t, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Side uprights
        iso.box(c, s, -s, -s, s + t, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, -s, s, -s, -s + t, s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Top back edges
        iso.box(c, -s, -s, s, s + t, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, -s, -s, s, -s + t, s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Front bottom edges
        iso.box(c, -s, s, -s, s + t, s + t, -s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, s, -s, -s, s + t, s + t, -s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Front vertical strut
        iso.box(c, s, s, -s, s + t, s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Front top edges
        iso.box(c, -s, s, s, s + t, s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, s, -s, s, s + t, s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # IMPOSSIBLE WEAVE: bring the deep back-center vertical pillar IN FRONT of the front-top corner!
        iso.box(c, -s, -s, 0.2, -s + t, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # And bring back-left top bar IN FRONT of front-right vertical pillar at crossing!
        iso.box(c, -s, -s, s, 0.5, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)

    elif month == 5:
        # Chained Double Penrose Tribars (cleanly centered & interlocking)
        iso1 = Iso(cx - scale * 1.65, cy - scale * 0.55, scale * 0.88)
        iso2 = Iso(cx + scale * 0.45, cy + scale * 0.35, scale * 0.88)
        _draw_penrose_tribar(iso1, c, -2.4, -2.4, -2.4, 4.8, 1.05, paper, ink, hatch_l, hatch_r, sw=sw * 0.95)
        _draw_penrose_tribar(iso2, c, -2.4, -2.4, -2.4, 4.8, 1.05, paper, ink, hatch_d, hatch_r, sw=sw * 0.95)
        # Cleanly weave the top-left horizontal arm of tribar 1 over tribar 2's vertical arm
        iso1.poly3(c, [(0.6, -2.4, -2.4 + 1.05), (2.4 + 1.05, -2.4, -2.4 + 1.05), (2.4 + 1.05, -2.4 + 1.05, -2.4 + 1.05), (0.6, -2.4 + 1.05, -2.4 + 1.05)], paper, stroke=ink, sw=sw * 0.95)
        iso1.poly3(c, [(0.6, -2.4 + 1.05, -2.4), (2.4 + 1.05, -2.4 + 1.05, -2.4), (2.4 + 1.05, -2.4 + 1.05, -2.4 + 1.05), (0.6, -2.4 + 1.05, -2.4 + 1.05)], paper, stroke=ink, sw=sw * 0.95, hatch=hatch_l)

    elif month == 6:
        # Impossible Stepped Archway (twisted portal pillars)
        s_iso = Iso(cx, cy + scale * 0.6, scale * 0.95)
        # Base platform
        s_iso.box(c, -3.8, -1.6, -2.4, 3.8, 1.6, -1.6, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Three parallel columns at bottom that merge into two impossible lintels at top!
        for cu in (-3.0, -0.5, 2.0):
            s_iso.box(c, cu, -0.5, -1.6, cu + 1.0, 0.5, 2.6, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Upper impossible arch beam loop
        _draw_penrose_tribar(Iso(cx - scale * 0.3, cy - scale * 0.85, scale * 0.78), c, -2.2, -2.2, -2.2, 4.4, 1.05, paper, ink, hatch_l, hatch_r, sw=sw)

    elif month == 7:
        # Impossible Hexagonal Ribbon Knot (6 isometric arms weaving over/under)
        R = 3.0
        t = 0.92
        # Build a 6-segment closed hexagonal stepped ring in 3D isometric space
        pts = [
            (-R, -R * 0.2, 0),
            (0, -R, 0),
            (R, -R * 0.2, 0),
            (R, R * 0.6, 1.6),
            (0, R, 1.6),
            (-R, R * 0.6, 1.6),
        ]
        # Clean isometric orthogonal 6-bar woven cube-perimeter hexagon!
        # Coordinates of a cube's 6 silhouette edges + paradox weave:
        s = 2.35
        t = 0.85
        bars = [
            ((-s, -s, s), (s, -s, s)),     # back-left top
            ((s, -s, s), (s, -s, -s)),     # right-back vertical
            ((s, -s, -s), (s, s, -s)),     # right-bottom
            ((s, s, -s), (-s, s, -s)),     # left-bottom
            ((-s, s, -s), (-s, s, s)),     # left-front vertical
            ((-s, s, s), (-s, -s, s)),     # top-left
        ]
        for p0, p1 in bars:
            _iso_bar(iso, c, p0, p1, t, paper, paper, dark_f, ink, sw=sw, hatch_l=hatch_l, hatch_r=hatch_r)
        # Inner woven tribar core
        _draw_penrose_tribar(Iso(cx - scale * 0.18, cy + scale * 0.1, scale * 0.62), c, -2.1, -2.1, -2.1, 4.2, 0.95, paper, ink, hatch_d, hatch_r, sw=sw * 0.9)
        # Over-weave one outer bar on top for impossible locking
        _iso_bar(iso, c, (-s, s, -s), (0.6, s, -s), t, paper, paper, dark_f, ink, sw=sw, hatch_l=hatch_l)

    elif month == 8:
        # Impossible Trident / Blivet Monolith (3 prongs merging into 2 beams!)
        iso_b = Iso(cx - scale * 0.15, cy + scale * 0.15, scale * 1.02)
        # Draw stabilizing twin back columns FIRST so they sit cleanly underneath the monolith!
        iso_b.box(c, -3.4, -2.6, -3.0, -1.6, -1.3, -0.5, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso_b.box(c, -3.4, 1.3, -3.0, -1.6, 2.6, -0.5, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Solid back block (u in [-3.4..-1.6])
        iso_b.box(c, -3.4, -2.6, -0.5, -1.6, 2.6, 1.0, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Three parallel prongs emerging along +u (back-to-front by v!)
        iso_b.box(c, -1.8, -2.6, -0.5, 3.4, -1.3, 1.0, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso_b.box(c, -0.4, -0.65, -0.5, 3.4, 0.65, 1.0, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_d)
        iso_b.box(c, -1.8, 1.3, -0.5, 3.4, 2.6, 1.0, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # End cylindrical/circular caps on the 3 prongs for classic blivet optical shock!
        for pv in (-1.95, 0.0, 1.95):
            px, py = iso_b.pt(3.4, pv, 0.25)
            c.circle(px, py, scale * 0.56, paper, stroke=ink, sw=sw)
            c.circle(px, py, scale * 0.26, ink)

    elif month == 9:
        # Impossible Cantilevered Interlocking Cross (4-arm pinwheel paradox)
        t = 0.95
        L = 3.2
        # 4 interlocking arms around center void
        iso.box(c, -L, -t, 0, L, 0, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, 0, -L, 0, t, L, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, -t, -t, -L, 0, 0, L, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_d)
        # Outer stepped frame arms linking the cross tips impossibly
        iso.box(c, -L, -t, -L, -L + t, 0, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, 0, L - t, 0, t, L, L, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        iso.box(c, L - t, -t, 0, L, L, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)
        # Overdraw center arm segment to create cyclic occlusion
        iso.box(c, -1.6, -t, 0, 0.2, 0, t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)

    elif month == 10:
        # Nested Concentric Impossible Rings (big tribar + inverted inner tribar)
        iso_o = Iso(cx - scale * 0.35, cy + scale * 0.3, scale * 1.08)
        _draw_penrose_tribar(iso_o, c, -2.7, -2.7, -2.7, 5.4, 0.95, paper, ink, hatch_l, hatch_r, sw=sw)
        iso_i = Iso(cx - scale * 0.15, cy + scale * 0.15, scale * 0.56)
        _draw_penrose_tribar(iso_i, c, -2.4, -2.4, -2.4, 4.8, 1.05, paper, ink, hatch_d, hatch_r, sw=sw * 0.9)

    elif month == 11:
        # Impossible Stepped Ziggurat Ribbon
        iso_z = Iso(cx, cy + scale * 0.2, scale * 0.92)
        # Stepped outer base + impossible vertical ribbon
        for k in range(3):
            s = 3.4 - k * 0.9
            iso_z.box(c, -s, -s, -2.6 + k * 0.7, s, s, -1.9 + k * 0.7, paper, paper, dark_f, stroke=ink, sw=sw * 0.9, hatch_l=hatch_l)
        _draw_penrose_tribar(Iso(cx - scale * 0.25, cy - scale * 0.45, scale * 0.82), c, -2.2, -2.2, -2.2, 4.4, 1.0, paper, ink, hatch_d, hatch_r, sw=sw)

    else:
        # 12: Impossible Star Hexagram (two interlocking opposite isometric triangles!)
        iso_a = Iso(cx - scale * 0.3, cy + scale * 0.4, scale * 0.96)
        _draw_penrose_tribar(iso_a, c, -2.4, -2.4, -2.4, 4.8, 0.92, paper, ink, hatch_l, hatch_r, sw=sw)
        # Inverted 3-arm frame weaving through it
        s = 2.4
        t = 0.85
        iso_b = Iso(cx + scale * 0.15, cy - scale * 0.15, scale * 0.96)
        iso_b.box(c, -s, -s, s, s, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_d)
        iso_b.box(c, -s, -s, -s, -s + t, -s + t, s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_d)
        iso_b.box(c, -s, -s, -s, -s + t, s, -s + t, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_d)
        # Re-weave front arm of tribar A on top
        iso_a.box(c, 2.4, -0.4, -2.4, 2.4 + 0.92, 2.4 + 0.92, -2.4 + 0.92, paper, paper, dark_f, stroke=ink, sw=sw, hatch_l=hatch_l)


def _draw_penrose_foundry(c, month):
    W, H = c.w, c.h
    paper, ink, _a, mid, light = c.colors

    # --- Left Monumental Gallery Stage (x = 48..812, y = 48..952) ---
    sx0, sy0, sx1, sy1 = 48.0, 48.0, 812.0, 952.0
    # Crisp corner gallery registration brackets
    bl = 24.0
    for bx, by, dx, dy in [
        (sx0, sy0, 1, 1), (sx1, sy0, -1, 1),
        (sx0, sy1, 1, -1), (sx1, sy1, -1, -1),
    ]:
        c.line(bx, by, bx + dx * bl, by, ink, sw=1.8)
        c.line(bx, by, bx, by + dy * bl, ink, sw=1.8)

    # Subtle isometric construction axis rays behind sculpture
    scx, scy = 432.0, 504.0
    for ang in (30, 90, 150, 210, 270, 330):
        rad = math.radians(ang)
        _dashed_line(
            c,
            scx + math.cos(rad) * 28, scy + math.sin(rad) * 28,
            scx + math.cos(rad) * 320, scy + math.sin(rad) * 320,
            light, sw=0.85, dash=5, gap=6,
        )

    # Oversized graphic month index top-left
    c.text(72, 148, f'{month:02d}', 92.0, ink, font='black', align='left')
    c.text(74, 174, f'FIG. {month:02d}  /  {_PENROSE_TITLES[month]}', 11.5, mid, font='mono', align='left', tracking=1.6)

    # Draw the month's impossible sculpture
    _draw_impossible_sculpture(c, month, scx, scy, 56.0, paper, ink, sw=2.0)

    # Bottom-left optical caption
    c.text(72, 916, 'PARADOXICAL ISOMETRIC SOLID', 10.5, ink, font='mono', align='left', tracking=1.8)
    c.text(72, 936, 'AXONOMETRY 30 / 90 / 150 DEG  //  PURE MONOCHROME', 9.5, mid, font='mono', align='left', tracking=1.0)
    c.text(788, 936, f'{YEAR}', 14.0, ink, font='mono', align='right', tracking=2.5)

    # --- Heavy Vertical Structural Divider ---
    c.line(836, 48, 836, 952, ink, sw=2.2)

    # --- Right Swiss Museum Typographic Calendar (x = 868..1366, width = 498) ---
    rx = 868.0
    rw = 498.0
    c.text(rx, 114, MONTH_NAMES[month], 54.0, ink, font='black', align='left', maxw=rw)
    c.text(rx, 148, f'{YEAR}  /  MONTH {month:02d} OF 12', 12.0, mid, font='mono', align='left', tracking=2.0)
    c.text(rx + rw, 148, f'{_month_days(month)} DAYS', 12.0, ink, font='mono', align='right', tracking=1.5)
    c.rect(rx, 168, rw, 7.0, ink)

    # Weekday header (with ISO week gutter on left)
    wk_w = 46.0
    col_w = (rw - wk_w) / 7.0
    c.text(rx + 4, 214, 'WK', 11.0, mid, font='mono', align='left')
    for col, wd in enumerate(c.headings(WD_2)):
        cx = rx + wk_w + (col + 0.5) * col_w
        c.text(cx, 214, wd, 12.0, ink if c.weekday(col) < 5 else mid, font='mono', align='center', tracking=1.2)
    c.line(rx, 230, rx + rw, 230, ink, sw=1.5)

    # 6 uniform week rows (y = 230..872, row_h = 107)
    grid_y0 = 230.0
    row_h = 107.0
    weeks = c.weeks(month)

    for r in range(1, 7):
        ry = grid_y0 + r * row_h
        c.line(rx, ry, rx + rw, ry, light if r < 6 else ink, sw=1.0 if r < 6 else 1.8)

    for r, wk in enumerate(weeks):
        ry = grid_y0 + r * row_h
        cy = ry + row_h * 0.52
        # Find first valid day in week for ISO week number
        first_d = next((d for d in wk if d > 0), 1)
        iwk = c.row_week(month,wk)
        c.text(rx + 4, cy + 4.5, f'{iwk:02d}', 11.5, mid, font='mono', align='left')

        for col, dnum in enumerate(wk):
            if dnum == 0:
                continue
            cx = rx + wk_w + (col + 0.5) * col_w
            c.day(date(YEAR, month, dnum), cx, cy)
            if c.weekday(col) == 6:
                # Stark inverted solid black badge for Sunday
                c.rect(cx - 21, cy - 21, 42, 42, ink)
                c.text(cx, cy + 9.0, str(dnum), 25.0, paper, font='bold', align='center')
            elif c.weekday(col) == 5:
                # Subtle engraved top tick bar for Saturday
                c.rect(cx - 16, ry + 14, 32, 3.0, ink)
                c.text(cx, cy + 9.0, str(dnum), 25.0, ink, font='bold', align='center')
            else:
                c.text(cx, cy + 9.0, str(dnum), 25.0, ink, font='bold', align='center')

    # Bottom right Swiss caption
    c.text(rx, 916, 'EDITION 27  //  ' + ('SUN-SAT' if c.first else 'MON-SUN'), 10.5, mid, font='mono', align='left', tracking=1.6)
    c.text(rx + rw, 916, f'NO. {month:02d}', 10.5, ink, font='mono', align='right', tracking=1.6)
    # Mini optical barcode decoration
    for bi in range(14):
        bx = rx + bi * 12.0
        bw = 5.0 if bi % 3 == 0 else 2.0
        c.rect(bx, 932, bw, 16, ink)


# ---------------------------------------------------------------------------
# DESIGN 3: domino-pavilion — "Vertical Courtyard" (month, L, 31-bay ribbon)
# ---------------------------------------------------------------------------

_PAVILION_TITLES = [
    '',
    'SAWTOOTH ATELIER',
    'TWIN SILO CONSERVATORY',
    'CANTILEVERED LIBRARY',
    'ARCHED MARKET HALL',
    'BOTANICAL TERRACES',
    'COASTAL BATHHOUSE',
    'HILLSIDE OBSERVATORY',
    'TRUSS BRIDGE TERMINAL',
    'COURTYARD MUSEUM',
    'FOLDED-PLATE CHAPEL',
    'CLOCKTOWER FOUNDRY',
    'WINTER GREENHOUSE',
]


def _draw_domino_pavilion(c, month):
    W, H = c.w, c.h
    paper, ink, red, green, gold = c.colors

    red_lt = c.mix(red, paper, 0.25)
    red_dk = c.mix(red, ink, 0.28)
    green_lt = c.mix(green, paper, 0.28)
    green_dk = c.mix(green, ink, 0.30)
    gold_lt = c.mix(gold, paper, 0.28)
    gold_dk = c.mix(gold, ink, 0.24)
    cream = c.mix(paper, gold, 0.14)

    # --- Top Left Sculptural Display Typography (x = 52, y = 52..210) ---
    m_name = MONTH_NAMES[month]
    # Playful offset architectural drop shadow in ochre/red
    c.text(58, 138, m_name, 78.0, gold, font='slab', align='left', maxw=610)
    c.text(52, 132, m_name, 78.0, ink, font='slab', align='left', maxw=610)
    c.rect(52, 152, 64, 6, red)
    c.text(130, 160, f'{YEAR}  /  NO. {month:02d}  —  {_PAVILION_TITLES[month]}'.replace('—', '-'), 13.0, green, font='mono', align='left', tracking=1.4)

    # Top-right geometric sun/horizon badge
    c.circle(1312, 108, 44, gold_lt, stroke=ink, sw=1.5)
    c.circle(1312, 108, 18, red)
    c.text(1248, 104, f'MONTH {month:02d}/12', 11.5, ink, font='mono', align='right', tracking=1.5)
    c.text(1248, 124, f'{_month_days(month)} DAYS', 11.5, red, font='mono', align='right', tracking=1.5)

    # --- Wide Isometric Pavilion Diorama (x = 90..1350, y = 160..635) ---
    iso = Iso(748.0, 428.0, 38.5)

    # Graphic horizon architectural rule behind the diorama
    c.line(52, 428, 1362, 428, c.mix(ink, paper, 0.84), sw=1.0)
    # Long graphic ground deck / plaza slab
    iso.box(c, -6.6, -3.2, -0.55, 6.6, 3.2, 0.0, cream, green_lt, green_dk, stroke=ink, sw=1.5)
    # Cast shadow across plaza
    iso.cast_shadow_box(c, -4.5, -2.0, 4.5, 2.0, 3.4, 0.62, -0.34, 0.01, c.mix(ink, cream, 0.78), hatch=(30.0, 5.5, c.mix(ink, cream, 0.6), 0.7))
    # Subtle plaza paving tiles along front edge
    for tu in range(-6, 6, 2):
        iso.line3(c, (tu, 2.0, 0.01), (tu, 3.2, 0.01), c.mix(ink, cream, 0.65), sw=0.8)

    # Draw 12 completely different modernist pavilions!
    if month == 1:  # Sawtooth Atelier
        # 4 sawtooth factory bays
        for k in range(4):
            u0 = -4.8 + k * 2.1
            iso.box(c, u0, -2.2, 0, u0 + 2.1, 1.8, 2.8, cream, cream, green_lt, stroke=ink, sw=1.3)
            # Sawtooth skylight wedge
            iso.poly3(c, [(u0, -2.2, 2.8), (u0 + 2.1, -2.2, 2.8), (u0 + 2.1, 1.8, 2.8), (u0, 1.8, 2.8)], cream)
            iso.poly3(c, [(u0, 1.8, 2.8), (u0 + 2.1, 1.8, 2.8), (u0 + 2.1, 1.8, 4.4)], green, stroke=ink, sw=1.3)
            iso.poly3(c, [(u0, -2.2, 2.8), (u0 + 2.1, -2.2, 4.4), (u0 + 2.1, 1.8, 4.4), (u0, 1.8, 2.8)], gold_lt, stroke=ink, sw=1.3)
            iso.poly3(c, [(u0 + 2.1, -2.2, 2.8), (u0 + 2.1, 1.8, 2.8), (u0 + 2.1, 1.8, 4.4), (u0 + 2.1, -2.2, 4.4)], red, stroke=ink, sw=1.3, hatch=(90.0, 5.0, red_dk, 0.8))
        # Tall vermilion factory chimney
        iso.cylinder(c, 4.5, -1.2, 0, 6.2, 0.65, gold, red, red_dk, stroke=ink, sw=1.4)
        iso.stairs(c, -4.8, 1.8, 0, -2.4, 2.8, 1.2, 5, '-v', cream, gold, gold_dk, stroke=ink, sw=1.0)

    elif month == 2:  # Twin Silo Conservatory
        iso.box(c, -4.2, -1.6, 0, 4.2, 1.6, 2.2, cream, green_lt, green_dk, stroke=ink, sw=1.4)
        iso.window_grid(c, 'left', 1.6, -3.6, 3.6, 0.5, 1.8, 6, 1, ink, ink, sw=0.9)
        iso.cylinder(c, -3.0, 0.0, 0, 5.6, 1.4, gold, cream, gold_dk, stroke=ink, sw=1.5, hatch_dark=(90.0, 5.5, ink, 0.65))
        iso.dome(c, -3.0, 0.0, 5.6, 1.4, 1.2, green, green_dk, stroke=ink, sw=1.3)
        iso.cylinder(c, 2.8, -0.2, 0, 4.8, 1.35, red_lt, gold, gold_dk, stroke=ink, sw=1.5)
        # Elevated red skybridge linking the two silos
        iso.box(c, -1.8, -0.6, 3.2, 1.8, 0.6, 4.1, cream, red, red_dk, stroke=ink, sw=1.4)
        iso.stairs(c, -0.8, 1.6, 0, 1.4, 2.8, 1.6, 6, '-v', cream, red_lt, red_dk, stroke=ink, sw=1.0)

    elif month == 3:  # Cantilevered Library
        # Pilotis columns
        for pu in (-3.6, -1.2, 1.2):
            iso.box(c, pu, -1.4, 0, pu + 0.6, -0.8, 2.4, cream, green, green_dk, stroke=ink, sw=1.2)
            iso.box(c, pu, 0.8, 0, pu + 0.6, 1.4, 2.4, cream, green, green_dk, stroke=ink, sw=1.2)
        # Dramatic cantilevered upper red gallery
        iso.box(c, -4.6, -2.0, 2.4, 5.2, 2.0, 4.6, cream, red, red_dk, stroke=ink, sw=1.5, hatch_r=(90.0, 5.5, ink, 0.7))
        iso.window_grid(c, 'left', 2.0, -4.0, 4.6, 2.8, 4.2, 7, 1, gold_lt, ink, sw=1.0)
        # Rooftop skylight lantern
        iso.box(c, -2.0, -1.2, 4.6, 2.2, 1.2, 5.8, gold, green, green_dk, stroke=ink, sw=1.3)
        # Outdoor amphitheater steps below cantilever
        iso.stairs(c, 2.2, -1.6, 0, 4.8, 1.8, 1.8, 6, '-u', cream, gold, gold_dk, stroke=ink, sw=1.0)

    elif month == 4:  # Arched Market Hall
        iso.box(c, -5.2, -2.2, 0, 5.2, 2.0, 3.6, cream, gold_lt, gold_dk, stroke=ink, sw=1.5)
        for ai in range(4):
            au = -4.6 + ai * 2.35
            iso.arch_opening(c, 'left', 2.0, au, au + 1.8, 0, 2.6, 0.55, green_dk, red, stroke=ink, sw=1.2)
        # Pitched green market roof + central clock gable
        iso.gable_prism(c, -5.2, -2.2, 3.6, 5.2, 2.0, 5.2, 'u', green, green_dk, red, stroke=ink, sw=1.4)
        iso.box(c, -1.0, -1.0, 3.6, 1.0, 1.0, 6.2, gold, red, red_dk, stroke=ink, sw=1.4)
        cx_c, cy_c = iso.pt(0.0, 1.0, 5.2)
        c.circle(cx_c, cy_c, 13.0, paper, stroke=ink, sw=1.2)
        c.line(cx_c, cy_c, cx_c, cy_c - 8, ink, 1.4)
        c.line(cx_c, cy_c, cx_c + 6, cy_c + 2, red, 1.4)

    elif month == 5:  # Botanical Terraces
        iso.box(c, -5.0, -2.4, 0, 5.0, 2.4, 1.4, green_lt, gold, gold_dk, stroke=ink, sw=1.4)
        iso.box(c, -3.8, -2.0, 1.4, 3.8, 1.6, 2.8, cream, green, green_dk, stroke=ink, sw=1.4)
        iso.box(c, -2.4, -1.6, 2.8, 2.4, 1.0, 4.2, gold_lt, red, red_dk, stroke=ink, sw=1.4)
        iso.dome(c, 0.0, -0.3, 4.2, 1.6, 1.6, cream, green_lt, stroke=ink, sw=1.3, ribs=8)
        iso.stairs(c, -1.2, 1.6, 0, 1.2, 2.8, 1.4, 5, '-v', cream, red, red_dk, stroke=ink, sw=1.0)
        iso.window_grid(c, 'left', 1.6, -3.2, 3.2, 1.7, 2.5, 6, 1, cream, ink, sw=0.9)

    elif month == 6:  # Coastal Bathhouse
        # Sunken green/teal pool
        iso.poly3(c, [(-3.6, -1.6, 0.02), (2.4, -1.6, 0.02), (2.4, 2.0, 0.02), (-3.6, 2.0, 0.02)], green, stroke=ink, sw=1.2)
        for sh in range(3):
            iso.line3(c, (-3.0, -0.8 + sh * 0.9, 0.03), (1.8, -0.8 + sh * 0.9, 0.03), paper, sw=1.1)
        # Striped cabanas along back
        for ci in range(4):
            cu = -4.8 + ci * 1.9
            col_c = red if ci % 2 == 0 else gold
            iso.box(c, cu, -2.8, 0, cu + 1.6, -1.6, 2.8, cream, col_c, c.mix(col_c, ink, 0.25), stroke=ink, sw=1.3)
        # Tall sculptural diving tower on right
        iso.box(c, 3.2, -1.4, 0, 4.6, 1.2, 5.2, cream, red, red_dk, stroke=ink, sw=1.4)
        iso.box(c, 1.6, -0.5, 4.4, 3.6, 0.5, 4.75, gold, gold, gold_dk, stroke=ink, sw=1.2)
        iso.stairs(c, 4.6, -1.2, 0, 5.8, 1.2, 3.2, 9, '-v', cream, gold, gold_dk, stroke=ink, sw=1.0)

    elif month == 7:  # Hillside Observatory
        iso.box(c, -4.8, -2.2, 0, 4.8, 2.2, 1.8, cream, gold, gold_dk, stroke=ink, sw=1.4)
        iso.box(c, -3.2, -1.8, 1.8, 1.8, 1.8, 3.6, cream, green, green_dk, stroke=ink, sw=1.4)
        iso.cylinder(c, -0.7, 0.0, 3.6, 4.8, 1.6, cream, cream, gold_lt, stroke=ink, sw=1.4)
        iso.dome(c, -0.7, 0.0, 4.8, 1.6, 1.7, cream, red, stroke=ink, sw=1.4, ribs=10)
        # Side transit wing + stair ramp
        iso.box(c, 1.8, -1.4, 1.8, 4.2, 1.4, 3.0, cream, red, red_dk, stroke=ink, sw=1.3)
        iso.stairs(c, 1.8, 1.4, 0, 4.4, 2.6, 1.8, 7, '-u', cream, gold_lt, gold_dk, stroke=ink, sw=1.0)

    elif month == 8:  # Truss Bridge Terminal (drawn strict back-to-front!)
        # Back-left gatehouse tower
        iso.box(c, -5.4, -2.0, 0, -3.2, 2.0, 4.8, cream, green, green_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'left', 2.0, -4.9, -3.7, 0, 2.8, 0.45, ink, gold, stroke=ink, sw=1.1)
        # Bridge deck & red structural diagonal truss spanning between towers
        iso.box(c, -3.2, -1.4, 2.0, 3.2, 1.4, 2.6, gold, red, red_dk, stroke=ink, sw=1.4)
        for ti in range(4):
            tu0 = -3.2 + ti * 1.6
            tu1 = tu0 + 1.6
            iso.line3(c, (tu0, 1.4, 2.6), (tu0, 1.4, 4.4), red, sw=2.8)
            iso.line3(c, (tu0, 1.4, 2.6), (tu1, 1.4, 4.4), ink, sw=2.2)
            iso.line3(c, (tu1, 1.4, 2.6), (tu0, 1.4, 4.4), ink, sw=1.6)
        iso.line3(c, (-3.2, 1.4, 4.4), (3.2, 1.4, 4.4), red, sw=3.2)
        # Front-right gatehouse tower drawn AFTER bridge so bridge tucks cleanly into it!
        iso.box(c, 3.2, -2.0, 0, 5.4, 2.0, 4.8, cream, green, green_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'left', 2.0, 3.7, 4.9, 0, 2.8, 0.45, ink, gold, stroke=ink, sw=1.1)

    elif month == 9:  # Courtyard Museum
        iso.box(c, -5.0, -2.4, 0, 5.0, -1.0, 3.6, cream, green, green_dk, stroke=ink, sw=1.4)
        iso.box(c, -5.0, -1.0, 0, -3.4, 2.4, 4.4, cream, gold, gold_dk, stroke=ink, sw=1.4)
        iso.box(c, 3.4, -1.0, 0, 5.0, 2.4, 3.2, cream, red, red_dk, stroke=ink, sw=1.4)
        # Central courtyard sculpture obelisk
        iso.box(c, -0.7, -0.2, 0, 0.7, 1.2, 4.6, cream, red, red_dk, stroke=ink, sw=1.4)
        iso.pyramid(c, -0.7, -0.2, 4.6, 0.7, 1.2, 5.8, gold, red_dk, stroke=ink, sw=1.3)
        iso.window_grid(c, 'left', -1.0, -2.8, 2.8, 1.0, 2.8, 5, 1, gold_lt, ink, sw=0.9)

    elif month == 10:  # Folded-Plate Chapel
        # 3 faceted folded-plate roof bays
        for k in range(3):
            u0 = -4.2 + k * 2.4
            iso.box(c, u0, -2.0, 0, u0 + 2.4, 2.0, 2.4, cream, cream, green_lt, stroke=ink, sw=1.3)
            iso.gable_prism(c, u0, -2.0, 2.4, u0 + 2.4, 2.0, 4.8, 'v', gold, green, red if k == 1 else gold_lt, stroke=ink, sw=1.4)
        # Tall freestanding bell spire on right
        iso.box(c, 3.8, -1.2, 0, 5.2, 0.8, 6.4, cream, red, red_dk, stroke=ink, sw=1.4)
        iso.arch_opening(c, 'left', 0.8, 4.1, 4.9, 4.6, 6.0, 0.4, ink, gold, stroke=ink, sw=1.1)

    elif month == 11:  # Clocktower Foundry
        iso.box(c, -5.0, -2.0, 0, 1.4, 2.0, 3.2, cream, green, green_dk, stroke=ink, sw=1.4)
        iso.window_grid(c, 'left', 2.0, -4.4, 0.8, 0.8, 2.6, 4, 2, gold_lt, ink, sw=0.9)
        # Tall mustard clocktower
        iso.box(c, 1.6, -1.6, 0, 4.4, 1.6, 6.2, cream, gold, gold_dk, stroke=ink, sw=1.5)
        iso.pyramid(c, 1.6, -1.6, 6.2, 4.4, 1.6, 7.6, red, red_dk, stroke=ink, sw=1.4)
        # Clock dial on front-left face
        ccx, ccy = iso.pt(3.0, 1.6, 4.8)
        c.circle(ccx, ccy, 19.0, paper, stroke=ink, sw=1.5)
        c.circle(ccx, ccy, 3.0, red)
        c.line(ccx, ccy, ccx, ccy - 12, ink, 1.8)
        c.line(ccx, ccy, ccx + 10, ccy - 3, red, 1.5)

    else:  # 12: Winter Greenhouse
        iso.box(c, -5.2, -2.2, 0, 5.2, 2.2, 1.4, cream, red, red_dk, stroke=ink, sw=1.4)
        iso.box(c, -4.2, -1.8, 1.4, 4.2, 1.8, 3.8, paper, c.mix(green, paper, 0.55), green_lt, stroke=ink, sw=1.3, hatch_l=(90.0, 8.0, green, 0.9))
        iso.gable_prism(c, -4.2, -1.8, 3.8, 4.2, 1.8, 5.4, 'u', c.mix(gold, paper, 0.45), green, cream, stroke=ink, sw=1.4)
        iso.box(c, -1.2, -1.2, 3.8, 1.2, 1.2, 6.2, gold, red, red_dk, stroke=ink, sw=1.4)
        iso.stairs(c, -1.2, 2.2, 0, 1.2, 3.1, 1.4, 5, '-v', cream, gold, gold_dk, stroke=ink, sw=1.0)

    # --- Lower 31-Bay Continuous Horizontal Architectural Colonnade (y = 668..950) ---
    cal_x = 48.0
    cal_w = 1318.0
    bay_w = cal_w / 31.0  # Fixed 31-bay pitch across all 12 months!
    top_y = 668.0
    bot_y = 948.0
    ndays = _month_days(month)

    # Continuous entablature rail
    c.rect(cal_x, top_y, cal_w, 10.0, ink)
    c.rect(cal_x, top_y + 10.0, cal_w, 4.0, green)

    hdr_y0 = top_y + 14.0
    hdr_h = 36.0
    body_y0 = hdr_y0 + hdr_h
    body_h = bot_y - body_y0

    for d in range(1, ndays + 1):
        bx = cal_x + (d - 1) * bay_w
        cx = bx + bay_w * 0.5
        wd = date(YEAR, month, d).weekday()  # 0=Mon..6=Sun

        if wd == 6:  # Sunday: bold vermilion bay
            c.rect(bx, hdr_y0, bay_w, hdr_h, red)
            c.rect(bx, body_y0, bay_w, body_h, c.mix(paper, red, 0.14))
            # Hatched plinth footer
            _hatch_poly(c, [(bx, bot_y - 40), (bx + bay_w, bot_y - 40), (bx + bay_w, bot_y), (bx, bot_y)], 45.0, 5.5, red, sw=0.85)
            wd_clr = paper
            num_clr = red
        elif wd == 5:  # Saturday: warm mustard bay
            c.rect(bx, hdr_y0, bay_w, hdr_h, gold)
            c.rect(bx, body_y0, bay_w, body_h, c.mix(paper, gold, 0.24))
            wd_clr = ink
            num_clr = ink
        else:
            c.rect(bx, hdr_y0, bay_w, hdr_h, c.mix(paper, green, 0.10))
            wd_clr = green
            num_clr = ink

        # Vertical structural column line
        c.line(bx, hdr_y0, bx, bot_y, c.mix(ink, paper, 0.62), sw=0.8)

        # Weekday initial in header cap
        c.text(cx, hdr_y0 + 23.0, WD_1[wd], 13.0, wd_clr, font='mono', align='center')

        # Tall narrow day numeral
        cy = body_y0 + 46.0
        c.day(date(YEAR, month, d), cx, cy)
        c.text(cx, cy + 12.0, str(d), 30.0, num_clr, font='narrow', align='center')

        # Subtle horizontal architectural datum ticks in writing bay below
        for ty in (body_y0 + 96, body_y0 + 136, body_y0 + 176):
            c.line(bx + 7, ty, bx + bay_w - 7, ty, c.mix(ink, paper, 0.80), sw=0.7)

        # Week-start small architectural pillar dot on Mondays
        if wd == 0:
            c.circle(cx, body_y0 + 14.0, 2.8, green)

    # Cutaway hatched end-panel for months shorter than 31 days
    if ndays < 31:
        ex0 = cal_x + ndays * bay_w
        ew = (31 - ndays) * bay_w
        c.rect(ex0, hdr_y0, ew, bot_y - hdr_y0, c.mix(paper, ink, 0.05), stroke=ink, sw=0.9)
        _hatch_poly(c, [(ex0, hdr_y0), (ex0 + ew, hdr_y0), (ex0 + ew, bot_y), (ex0, bot_y)], -45.0, 7.5, c.mix(ink, paper, 0.55), sw=0.8)

    # Outer colonnade border lines
    c.line(cal_x, body_y0, cal_x + cal_w, body_y0, ink, sw=1.2)
    c.rect(cal_x, hdr_y0, cal_w, bot_y - hdr_y0, None, stroke=ink, sw=1.6)


# ---------------------------------------------------------------------------
# DESIGN 4: nocturne-blueprint — "Cyanotype Blueprint" (month, P, dark indigo)
# ---------------------------------------------------------------------------

_BLUEPRINT_DWG = [
    '',
    'GEODESIC PAVILION',
    'VIADUCT ARCH SPAN',
    'CANTILEVERED TOWER',
    'BARREL-VAULT STATION',
    'CLIFFSIDE RESIDENCE',
    'SPIRAL RAMP GALLERY',
    'TIMBER PAGODA FRAME',
    'CONCRETE LIGHTHOUSE',
    'HELIX STAIR ATRIUM',
    'ARCH DAM OVERLOOK',
    'SKYBRIDGE TWIN TOWERS',
    'OCULUS ROTUNDA',
]


def _draw_nocturne_blueprint(c, month):
    W, H = c.w, c.h
    paper, ink, brass, cyan, grid_b = c.colors

    face_t = c.mix(paper, cyan, 0.24)
    face_l = c.mix(paper, cyan, 0.12)
    face_r = c.mix(paper, grid_b, 0.55)
    hatch_c = (90.0, 5.5, c.mix(cyan, paper, 0.35), 0.7)
    hatch_45 = (45.0, 5.0, brass, 0.8)

    # --- Subtle Blueprint Drafting Grid ---
    for gx in range(80, int(W) - 40, 40):
        c.line(gx, 42, gx, H - 42, grid_b, sw=0.55)
    for gy in range(80, int(H) - 40, 40):
        c.line(42, gy, W - 42, gy, grid_b, sw=0.55)

    # Double architectural blueprint border
    c.rect(40, 40, W - 80, H - 80, None, stroke=ink, sw=2.0)
    c.rect(50, 50, W - 100, H - 100, None, stroke=cyan, sw=0.8)

    # Grid reference ticks cleanly centered inside the 10-unit double-border channel
    for idx, ch in enumerate(['A', 'B', 'C', 'D', 'E', 'F']):
        tx = 50 + (idx + 0.5) * (W - 100) / 6.0
        c.text(tx, 47.6, ch, 7.5, cyan, font='mono', align='center')
        c.text(tx, H - 42.4, ch, 7.5, cyan, font='mono', align='center')

    # --- Top-Left Mini Orthographic Plan Inset (x = 76..220, y = 74..206) ---
    c.rect(74, 74, 148, 128, c.mix(paper, grid_b, 0.4), stroke=cyan, sw=0.9)
    c.text(84, 92, 'PLAN 1:250', 8.5, brass, font='mono', align='left')
    # Stylized mini architectural plan diagram varying by month
    pcx, pcy = 148.0, 144.0
    if month % 3 == 1:
        c.circle(pcx, pcy, 38, None, stroke=ink, sw=1.1)
        c.circle(pcx, pcy, 22, None, stroke=cyan, sw=0.8)
        _crosshair(c, pcx, pcy, 44, brass, sw=0.7)
    elif month % 3 == 2:
        c.rect(pcx - 42, pcy - 28, 84, 56, None, stroke=ink, sw=1.1)
        c.rect(pcx - 24, pcy - 14, 48, 28, None, stroke=cyan, sw=0.9)
        c.line(pcx - 42, pcy, pcx + 42, pcy, brass, sw=0.7)
    else:
        c.rect(pcx - 36, pcy - 36, 72, 72, None, stroke=ink, sw=1.1)
        c.rect(pcx - 16, pcy - 16, 32, 32, None, stroke=brass, sw=0.9)
        c.line(pcx - 36, pcy - 36, pcx + 36, pcy + 36, cyan, sw=0.7)

    # --- Top-Right Architectural Compass & Sun-Angle Rose ---
    rcx, rcy = 868.0, 134.0
    c.circle(rcx, rcy, 42, None, stroke=cyan, sw=0.9)
    c.circle(rcx, rcy, 30, None, stroke=ink, sw=0.7)
    c.line(rcx, rcy - 48, rcx, rcy + 48, ink, sw=1.0)
    c.line(rcx - 48, rcy, rcx + 48, rcy, ink, sw=1.0)
    # Compass arrow pointing north-east (isometric north)
    c.poly([(rcx, rcy - 36), (rcx - 7, rcy - 12), (rcx + 7, rcy - 12)], brass)
    c.text(rcx, rcy - 52, 'N', 10.0, brass, font='mono', align='center')
    c.text(rcx, rcy + 62, f'AZ {month * 30:03d} DEG', 8.5, cyan, font='mono', align='center')

    # --- Main Isometric Blueprint Cutaway (centered around 500, 520) ---
    iso = Iso(500.0, 555.0, 36.0)

    # Isometric ground drafting grid lines
    for g in range(-5, 6):
        iso.line3(c, (g, -5, 0), (g, 5, 0), grid_b, sw=0.7)
        iso.line3(c, (-5, g, 0), (5, g, 0), grid_b, sw=0.7)

    # Draw 12 distinct white-line structural cutaway studies!
    m_type = month
    if m_type == 1:  # Geodesic Pavilion
        iso.box(c, -4.4, -4.4, 0, 4.4, 4.4, 0.9, face_t, face_l, face_r, stroke=ink, sw=1.4, hatch_r=hatch_c)
        iso.cylinder(c, 0, 0, 0.9, 2.2, 3.6, face_t, face_l, face_r, stroke=ink, sw=1.3, hatch_dark=hatch_c)
        iso.dome(c, 0, 0, 2.2, 3.6, 3.4, face_l, face_r, stroke=ink, sw=1.4, ribs=12)
        # Brass oculus skylight collar & centerline datum axis
        ox, oy = iso.pt(0, 0, 5.55)
        c.circle(ox, oy, 14.0, paper, stroke=brass, sw=1.8)
        iso.dashed3(c, (0, 0, 0.9), (0, 0, 6.8), brass, sw=1.0, dash=6, gap=4)
        iso.stairs(c, -1.0, 1.2, 0.9, 1.0, 3.8, 2.4, 7, '-v', face_t, face_l, face_r, stroke=ink, sw=1.0)
    elif m_type == 2:  # Viaduct Arch Span
        iso.box(c, -4.8, -1.8, 0, 4.8, 1.8, 5.2, face_t, face_l, face_r, stroke=ink, sw=1.5, hatch_r=hatch_c)
        for au in (-4.0, -1.0, 2.0):
            iso.arch_opening(c, 'left', 1.8, au, au + 2.0, 0, 3.8, 0.7, paper, face_r, stroke=ink, sw=1.3, hatch_intrados=hatch_c)
        # Upper track parapet + cutaway section end
        iso.box(c, -4.8, -1.8, 5.2, 4.8, -1.3, 5.9, face_t, face_l, face_r, stroke=ink, sw=1.1)
        iso.poly3(c, [(4.8, -1.8, 0), (4.8, 1.8, 0), (4.8, 1.8, 5.2), (4.8, -1.8, 5.2)], face_r, stroke=brass, sw=1.6, hatch=hatch_45)
    elif m_type == 3:  # Cantilevered Tower
        iso.box(c, -3.6, -3.6, 0, 3.6, 3.6, 0.8, face_t, face_l, face_r, stroke=ink, sw=1.3)
        iso.box(c, -2.0, -2.0, 0.8, 1.6, 1.6, 8.2, face_t, face_l, face_r, stroke=ink, sw=1.5, hatch_r=hatch_c)
        # Cantilevered floor plates jutting out
        for fz, u1 in [(2.6, 4.2), (4.6, 4.8), (6.4, 3.6)]:
            iso.box(c, -2.0, -2.0, fz, u1, 2.2, fz + 0.55, face_t, face_l, face_r, stroke=brass, sw=1.3)
        iso.window_grid(c, 'left', 1.6, -1.6, 1.2, 1.4, 7.6, 2, 5, face_r, cyan, sw=0.8)
    elif m_type == 4:  # Barrel-Vault Station
        iso.box(c, -4.6, -3.4, 0, 4.6, 3.4, 2.2, face_t, face_l, face_r, stroke=ink, sw=1.4, hatch_r=hatch_c)
        # Arched barrel ribs along u
        for ru in (-4.0, -2.0, 0.0, 2.0, 4.0):
            rib = []
            for k in range(15):
                th = math.pi * k / 14.0
                rib.append((ru, -2.8 * math.cos(th), 2.2 + 2.8 * math.sin(th)))
            for k in range(len(rib) - 1):
                iso.line3(c, rib[k], rib[k + 1], ink if ru in (-4.0, 4.0) else cyan, sw=1.6 if ru in (-4.0, 4.0) else 1.0)
        iso.line3(c, (-4.0, 0.0, 5.0), (4.0, 0.0, 5.0), brass, sw=1.5)
        iso.arch_opening(c, 'left', 3.4, -3.6, -1.6, 0, 1.9, 0.4, paper, face_r, stroke=ink, sw=1.1)
        iso.arch_opening(c, 'left', 3.4, 1.6, 3.6, 0, 1.9, 0.4, paper, face_r, stroke=ink, sw=1.1)
    elif m_type == 5:  # Cliffside Residence
        # Stepped terrain cliff cutaway
        iso.box(c, -4.8, -3.6, 0, 0.0, 3.6, 3.2, face_t, face_l, face_r, stroke=ink, sw=1.4, hatch_r=hatch_c)
        iso.box(c, -4.8, -3.6, 3.2, -1.6, 3.6, 5.2, face_t, face_l, face_r, stroke=ink, sw=1.4)
        # Cantilevered glass pavilion projecting over cliff
        iso.box(c, -2.4, -2.4, 4.4, 4.6, 2.0, 6.4, face_t, face_l, face_r, stroke=brass, sw=1.6)
        iso.window_grid(c, 'left', 2.0, -1.8, 4.2, 4.7, 6.1, 5, 1, paper, cyan, sw=0.9)
        # Diagonal structural struts underneath
        iso.line3(c, (0.0, 1.8, 2.0), (3.6, 1.8, 4.4), brass, sw=1.8)
        iso.line3(c, (0.0, -1.8, 2.0), (3.6, -1.8, 4.4), cyan, sw=1.3)
        iso.stairs(c, 0.0, 2.0, 0, 2.2, 3.4, 3.2, 9, '-u', face_t, face_l, face_r, stroke=ink, sw=1.0)
    elif m_type == 6:  # Spiral Ramp Gallery
        for tier in range(4):
            r = 4.0 - tier * 0.65
            iso.cylinder(c, 0, 0, tier * 1.4, (tier + 1) * 1.4, r, face_t, face_l, face_r, stroke=ink, sw=1.3, hatch_dark=hatch_c)
        # Vertical glass elevator core
        iso.box(c, -0.9, -0.9, 5.6, 0.9, 0.9, 7.6, face_t, face_l, face_r, stroke=brass, sw=1.4)
    elif m_type == 7:  # Timber Pagoda Frame
        for tier in range(4):
            s = 3.8 - tier * 0.65
            z0 = tier * 1.85
            iso.box(c, -s, -s, z0, s, s, z0 + 0.35, face_t, face_l, face_r, stroke=brass, sw=1.2)
            # Corner columns
            cs = s - 0.55
            for pu in (-cs, cs - 0.35):
                for pv in (-cs, cs - 0.35):
                    iso.box(c, pu, pv, z0 + 0.35, pu + 0.35, pv + 0.35, z0 + 1.85, face_t, face_l, face_r, stroke=ink, sw=1.0)
        iso.pyramid(c, -1.8, -1.8, 7.4, 1.8, 1.8, 9.2, face_l, face_r, stroke=ink, sw=1.4)
    elif m_type == 8:  # Concrete Lighthouse
        iso.box(c, -3.6, -3.6, 0, 3.6, 3.6, 1.2, face_t, face_l, face_r, stroke=ink, sw=1.4)
        iso.cylinder(c, 0, 0, 1.2, 4.6, 2.1, face_t, face_l, face_r, stroke=ink, sw=1.4, hatch_dark=hatch_c)
        iso.cylinder(c, 0, 0, 4.6, 7.4, 1.5, face_t, face_l, face_r, stroke=ink, sw=1.4)
        iso.cylinder(c, 0, 0, 7.4, 8.6, 1.1, face_t, face_l, face_r, stroke=brass, sw=1.5)
        iso.dome(c, 0, 0, 8.6, 1.1, 1.0, face_l, face_r, stroke=ink, sw=1.3)
        # Beacon light rays!
        bx, by = iso.pt(0, 0, 8.0)
        for ang in (-22, -10, 2, 14):
            rad = math.radians(ang)
            _dashed_line(c, bx + 20, by, bx + math.cos(rad) * 260, by + math.sin(rad) * 260, brass, sw=1.0, dash=8, gap=5)
    elif m_type == 9:  # Helix Stair Atrium
        iso.box(c, -3.8, -3.8, 0, 3.8, 3.8, 0.8, face_t, face_l, face_r, stroke=ink, sw=1.3)
        iso.box(c, -3.4, -3.4, 0.8, -2.2, 3.4, 7.2, face_t, face_l, face_r, stroke=ink, sw=1.4, hatch_r=hatch_c)
        iso.box(c, -2.2, -3.4, 0.8, 3.4, -2.2, 7.2, face_t, face_l, face_r, stroke=ink, sw=1.4)
        # Interlocking multi-level criss-cross stairs inside cutaway atrium!
        iso.stairs(c, -2.2, -1.8, 0.8, 2.8, 0.0, 3.2, 9, '+u', face_t, face_l, face_r, stroke=brass, sw=1.1)
        iso.stairs(c, -2.2, 0.6, 3.2, 2.8, 2.4, 5.6, 9, '-u', face_t, face_l, face_r, stroke=ink, sw=1.1)
        iso.box(c, 1.6, -2.2, 3.0, 3.4, 2.6, 3.4, face_t, face_l, face_r, stroke=brass, sw=1.2)
    elif m_type == 10:  # Arch Dam Overlook
        iso.box(c, -4.6, -3.8, 0, 4.6, -1.4, 6.4, face_t, face_l, face_r, stroke=ink, sw=1.5, hatch_r=hatch_c)
        iso.box(c, -4.6, -1.4, 0, -2.4, 3.4, 4.2, face_t, face_l, face_r, stroke=ink, sw=1.4)
        iso.box(c, 2.4, -1.4, 0, 4.6, 3.4, 4.2, face_t, face_l, face_r, stroke=ink, sw=1.4)
        # Spillway water lines
        for wu in (-1.6, -0.8, 0.0, 0.8, 1.6):
            iso.dashed3(c, (wu, -1.4, 6.2), (wu, 3.2, 0.0), cyan, sw=1.2, dash=7, gap=4)
        # Overlook footbridge
        iso.box(c, -2.4, 1.2, 3.6, 2.4, 2.4, 4.2, face_t, face_l, face_r, stroke=brass, sw=1.5)
    elif m_type == 11:  # Skybridge Twin Towers
        iso.box(c, -4.2, -2.2, 0, -1.4, 2.2, 7.6, face_t, face_l, face_r, stroke=ink, sw=1.5, hatch_r=hatch_c)
        iso.box(c, 1.4, -2.2, 0, 4.2, 2.2, 7.6, face_t, face_l, face_r, stroke=ink, sw=1.5, hatch_r=hatch_c)
        iso.box(c, -1.4, -1.2, 4.4, 1.4, 1.2, 5.6, face_t, face_l, face_r, stroke=brass, sw=1.6)
        iso.window_grid(c, 'left', 2.2, -3.8, -1.8, 1.0, 7.0, 2, 5, paper, cyan, sw=0.8)
        iso.window_grid(c, 'left', 2.2, 1.8, 3.8, 1.0, 7.0, 2, 5, paper, cyan, sw=0.8)
    else:  # 12: Oculus Rotunda
        iso.box(c, -4.4, -4.4, 0, 4.4, 4.4, 1.0, face_t, face_l, face_r, stroke=ink, sw=1.4)
        iso.cylinder(c, 0, 0, 1.0, 4.4, 3.5, face_t, face_l, face_r, stroke=ink, sw=1.5, hatch_dark=hatch_c)
        iso.dome(c, 0, 0, 4.4, 3.5, 2.8, face_l, face_r, stroke=ink, sw=1.4, ribs=12)
        # Brass oculus ring at crown
        ox, oy = iso.pt(0, 0, 7.1)
        c.circle(ox, oy, 20.0, paper, stroke=brass, sw=2.0)
        # Front portico pediment
        iso.box(c, -1.8, 2.8, 1.0, 1.8, 4.4, 3.8, face_t, face_l, face_r, stroke=brass, sw=1.3)
        iso.gable_prism(c, -1.8, 2.8, 3.8, 1.8, 4.4, 4.8, 'v', face_t, face_r, face_l, stroke=brass, sw=1.3)

    # Brass architectural dimension lines framing the cutaway
    dl0 = iso.pt(-4.8, 5.2, 0)
    dl1 = iso.pt(4.8, 5.2, 0)
    _dim_line(c, dl0[0], dl0[1] + 22, dl1[0], dl1[1] + 22, f'L = 24.0M  //  DWG {month:02d}', brass, sw=1.0, tick=5.5, font_size=9.5, label_off=13.0)
    vh0 = iso.pt(-5.6, -3.5, 0)
    vh1 = iso.pt(-5.6, -3.5, 7.5)
    _dim_line(c, vh0[0] - 18, vh0[1], vh1[0] - 18, vh1[1], 'H = 18.5M', cyan, sw=0.9, tick=5.0, font_size=9.0, label_off=-13.0)

    # --- Architectural Title Block & Calendar Schedule (y = 906..1358) ---
    bx0, by0, bx1, by1 = 54.0, 906.0, 946.0, 1358.0
    c.rect(bx0, by0, bx1 - bx0, by1 - by0, c.mix(paper, grid_b, 0.35), stroke=ink, sw=1.8)

    # Left Title Block (x = 54..322)
    tb_x1 = 322.0
    c.line(tb_x1, by0, tb_x1, by1, ink, sw=1.6)
    c.text(72, 938, f'SHEET {month:02d} / 12', 11.5, brass, font='mono', align='left', tracking=1.8)
    c.text(72, 996, MONTH_NAMES[month], 46.0, ink, font='narrow', align='left', maxw=234)
    c.text(72, 1028, f'YEAR {YEAR}  /  ' + ('SUN-SAT' if c.first else 'MON-SUN'), 12.0, cyan, font='mono', align='left', tracking=1.6)
    c.line(bx0, 1048, tb_x1, 1048, cyan, sw=1.0)

    c.text(72, 1076, 'PROJECT TITLE', 8.5, cyan, font='mono', align='left', tracking=1.2)
    c.text(72, 1098, _BLUEPRINT_DWG[month], 12.5, ink, font='mono', align='left', maxw=236)
    c.line(bx0, 1116, tb_x1, 1116, cyan, sw=0.8)

    c.text(72, 1140, 'PROJECTION', 8.5, cyan, font='mono', align='left')
    c.text(196, 1140, 'SCALE', 8.5, cyan, font='mono', align='left')
    c.text(72, 1160, 'ISO 30 DEG', 11.5, ink, font='mono', align='left')
    c.text(196, 1160, '1 : 100', 11.5, brass, font='mono', align='left')
    c.line(184, 1116, 184, 1176, cyan, sw=0.8)
    c.line(bx0, 1176, tb_x1, 1176, cyan, sw=0.8)

    # Mini blueprint elevation graphic inside lower title block
    ex_c = (bx0 + tb_x1) * 0.5
    ey_b = 1322.0
    c.line(bx0 + 26, ey_b, tb_x1 - 26, ey_b, brass, sw=1.2)
    for k in range(5):
        bh = 26 + ((k * 17 + month * 11) % 58)
        bw = 26.0
        bx = bx0 + 44 + k * 36.0
        c.rect(bx, ey_b - bh, bw, bh, c.mix(paper, cyan, 0.14), stroke=ink, sw=1.0)
    c.text(ex_c, 1344, f'EDITION 27  //  DWG NO. 2027-{month:02d}', 8.5, cyan, font='mono', align='center')

    # Right Drafted Calendar Schedule (x = 322..946, width = 624)
    cal_x = tb_x1
    cal_w = bx1 - tb_x1
    col_w = cal_w / 7.0
    hdr_y = 944.0
    grid_y0 = 960.0
    row_h = (by1 - grid_y0) / 6.0  # 66.33
    weeks = c.weeks(month)

    # Sunday highlight tint
    c.rect(cal_x + c.column(6) * col_w, grid_y0, col_w, 6 * row_h, c.mix(paper, brass, 0.11))

    for col, wd in enumerate(c.headings(WD_3)):
        cx = cal_x + (col + 0.5) * col_w
        wcol = brass if c.weekday(col) == 6 else (cyan if c.weekday(col) == 5 else ink)
        c.text(cx, hdr_y, wd, 11.5, wcol, font='mono', align='center', tracking=1.4)
    c.line(cal_x, grid_y0, bx1, grid_y0, ink, sw=1.4)

    for r in range(1, 6):
        ry = grid_y0 + r * row_h
        c.line(cal_x, ry, bx1, ry, c.mix(cyan, paper, 0.48), sw=0.8)
    for col in range(1, 7):
        vx = cal_x + col * col_w
        c.line(vx, grid_y0, vx, by1, c.mix(cyan, paper, 0.55), sw=0.7)

    for r, wk in enumerate(weeks):
        for col, dnum in enumerate(wk):
            if dnum == 0:
                continue
            cx = cal_x + (col + 0.5) * col_w
            cy = grid_y0 + (r + 0.52) * row_h
            c.day(date(YEAR, month, dnum), cx, cy)
            if c.weekday(col) == 6:
                c.circle(cx, cy, 18.5, None, stroke=brass, sw=1.2)
                d_clr = brass
            elif c.weekday(col) == 5:
                d_clr = c.mix(ink, cyan, 0.35)
            else:
                d_clr = ink
            c.text(cx, cy + 8.0, str(dnum), 22.0, d_clr, font='bold', align='center')


# ---------------------------------------------------------------------------
# DESIGN 5: twelve-towers — "City of Twelve" (year, P, 3x4 miniature landmarks)
# ---------------------------------------------------------------------------

def _draw_mini_landmark(c, month, cx, cy, scale, paper, ink, terra, teal, ochre):
    """Draw 12 unique miniature isometric architectural landmarks (one per month)."""
    iso = Iso(cx, cy, scale)
    t_lt = c.mix(terra, paper, 0.25)
    t_dk = c.mix(terra, ink, 0.28)
    b_lt = c.mix(teal, paper, 0.28)
    b_dk = c.mix(teal, ink, 0.30)
    o_lt = c.mix(ochre, paper, 0.28)
    o_dk = c.mix(ochre, ink, 0.24)
    cream = c.mix(paper, ochre, 0.14)
    shad = c.mix(paper, ink, 0.14)
    ht = (90.0, 4.2, ink, 0.55)

    # Isometric ground diamond & crisp cast shadow
    iso.poly3(c, [(-2.6, -2.6, 0), (2.6, -2.6, 0), (2.6, 2.6, 0), (-2.6, 2.6, 0)], c.mix(paper, ochre, 0.18), stroke=c.mix(ink, paper, 0.65), sw=0.7)
    iso.cast_shadow_box(c, -1.6, -1.6, 1.6, 1.6, 2.2, 0.55, -0.35, 0.01, shad)

    if month == 1:  # Stepped Ziggurat
        iso.box(c, -2.0, -2.0, 0, 2.0, 2.0, 1.0, cream, terra, t_dk, stroke=ink, sw=1.0)
        iso.box(c, -1.4, -1.4, 1.0, 1.4, 1.4, 2.1, cream, ochre, o_dk, stroke=ink, sw=1.0)
        iso.box(c, -0.8, -0.8, 2.1, 0.8, 0.8, 3.3, cream, teal, b_dk, stroke=ink, sw=1.0, hatch_r=ht)
        iso.stairs(c, -0.6, 1.4, 0, 0.6, 2.4, 1.0, 4, '-v', cream, ochre, o_dk, stroke=ink, sw=0.8)
    elif month == 2:  # Domed Rotunda
        iso.cylinder(c, 0, 0, 0, 2.1, 1.75, cream, teal, b_dk, stroke=ink, sw=1.0, segs=18)
        iso.dome(c, 0, 0, 2.1, 1.75, 1.6, terra, t_dk, stroke=ink, sw=1.0, ribs=8)
        iso.box(c, -0.7, 1.4, 0, 0.7, 2.2, 1.5, cream, ochre, o_dk, stroke=ink, sw=0.9)
    elif month == 3:  # Sawtooth Studio
        for k in range(3):
            u0 = -2.1 + k * 1.4
            iso.box(c, u0, -1.5, 0, u0 + 1.4, 1.5, 1.8, cream, cream, b_lt, stroke=ink, sw=0.95)
            iso.poly3(c, [(u0, 1.5, 1.8), (u0 + 1.4, 1.5, 1.8), (u0 + 1.4, 1.5, 2.9)], teal, stroke=ink, sw=0.95)
            iso.poly3(c, [(u0, -1.5, 1.8), (u0 + 1.4, -1.5, 2.9), (u0 + 1.4, 1.5, 2.9), (u0, 1.5, 1.8)], o_lt, stroke=ink, sw=0.95)
            iso.poly3(c, [(u0 + 1.4, -1.5, 1.8), (u0 + 1.4, 1.5, 1.8), (u0 + 1.4, 1.5, 2.9), (u0 + 1.4, -1.5, 2.9)], terra, stroke=ink, sw=0.95)
    elif month == 4:  # Twin-Arch Viaduct
        iso.box(c, -2.3, -1.1, 0, 2.3, 1.1, 2.8, cream, ochre, o_dk, stroke=ink, sw=1.0)
        iso.arch_opening(c, 'left', 1.1, -1.9, -0.3, 0, 1.9, 0.4, ink, terra, stroke=ink, sw=0.9)
        iso.arch_opening(c, 'left', 1.1, 0.3, 1.9, 0, 1.9, 0.4, ink, terra, stroke=ink, sw=0.9)
        iso.box(c, -2.3, -1.1, 2.8, 2.3, 1.1, 3.3, cream, terra, t_dk, stroke=ink, sw=0.9)
    elif month == 5:  # Cantilevered Villa
        iso.box(c, -1.8, -1.4, 0, 0.2, 1.4, 2.0, cream, teal, b_dk, stroke=ink, sw=1.0)
        iso.box(c, -2.2, -1.6, 2.0, 2.2, 1.6, 3.2, cream, terra, t_dk, stroke=ink, sw=1.0)
        iso.box(c, -0.8, -0.8, 3.2, 0.8, 0.8, 4.1, o_lt, ochre, o_dk, stroke=ink, sw=0.9)
    elif month == 6:  # Clocktower Keep
        iso.box(c, -1.8, -1.6, 0, 1.8, 1.6, 1.5, cream, b_lt, b_dk, stroke=ink, sw=1.0)
        iso.box(c, -0.9, -0.9, 1.5, 0.9, 0.9, 4.0, cream, ochre, o_dk, stroke=ink, sw=1.0)
        iso.pyramid(c, -0.9, -0.9, 4.0, 0.9, 0.9, 5.1, terra, t_dk, stroke=ink, sw=1.0)
        cx_d, cy_d = iso.pt(0, 0.9, 3.1)
        c.circle(cx_d, cy_d, 6.0, paper, stroke=ink, sw=0.9)
    elif month == 7:  # Vaulted Conservatory
        iso.box(c, -2.0, -1.6, 0, 2.0, 1.6, 1.8, cream, terra, t_dk, stroke=ink, sw=1.0)
        iso.gable_prism(c, -2.0, -1.6, 1.8, 2.0, 1.6, 3.4, 'u', b_lt, teal, ochre, stroke=ink, sw=1.0)
        iso.box(c, -0.6, -0.6, 2.6, 0.6, 0.6, 4.1, cream, ochre, o_dk, stroke=ink, sw=0.9)
    elif month == 8:  # Pyramid Atrium
        iso.box(c, -2.1, -2.1, 0, 2.1, 2.1, 0.9, cream, teal, b_dk, stroke=ink, sw=1.0)
        iso.pyramid(c, -1.8, -1.8, 0.9, 1.8, 1.8, 4.2, ochre, t_dk, stroke=ink, sw=1.0, hatch_r=ht)
    elif month == 9:  # Courtyard Cloister
        iso.box(c, -2.0, -2.0, 0, 2.0, -0.9, 2.6, cream, terra, t_dk, stroke=ink, sw=1.0)
        iso.box(c, -2.0, -0.9, 0, -0.9, 2.0, 3.1, cream, ochre, o_dk, stroke=ink, sw=1.0)
        iso.box(c, 0.9, -0.9, 0, 2.0, 2.0, 2.0, cream, teal, b_dk, stroke=ink, sw=1.0)
        iso.box(c, -0.5, -0.2, 0, 0.5, 0.8, 1.5, cream, terra, t_dk, stroke=ink, sw=0.9)
    elif month == 10:  # Lighthouse Spire
        iso.box(c, -1.7, -1.7, 0, 1.7, 1.7, 0.9, cream, ochre, o_dk, stroke=ink, sw=1.0)
        iso.cylinder(c, 0, 0, 0.9, 3.6, 1.0, cream, cream, b_lt, stroke=ink, sw=1.0, segs=16)
        iso.cylinder(c, 0, 0, 3.6, 4.3, 0.75, terra, terra, t_dk, stroke=ink, sw=1.0, segs=16)
        iso.dome(c, 0, 0, 4.3, 0.75, 0.7, teal, b_dk, stroke=ink, sw=0.9, ribs=6)
    elif month == 11:  # Twin Bridge Towers
        iso.box(c, -2.1, -1.2, 0, -0.7, 1.2, 3.8, cream, teal, b_dk, stroke=ink, sw=1.0)
        iso.box(c, 0.7, -1.2, 0, 2.1, 1.2, 3.8, cream, terra, t_dk, stroke=ink, sw=1.0)
        iso.box(c, -0.7, -0.6, 2.2, 0.7, 0.6, 2.9, cream, ochre, o_dk, stroke=ink, sw=1.0)
    else:  # 12: Winter Citadel
        iso.box(c, -2.0, -2.0, 0, 2.0, 2.0, 1.4, cream, teal, b_dk, stroke=ink, sw=1.0)
        iso.box(c, -1.6, -1.6, 1.4, 0.6, 0.6, 3.2, cream, terra, t_dk, stroke=ink, sw=1.0)
        iso.box(c, 0.6, -1.6, 1.4, 1.8, -0.2, 4.1, cream, ochre, o_dk, stroke=ink, sw=1.0)
        iso.pyramid(c, -1.6, -1.6, 3.2, 0.6, 0.6, 4.5, ochre, t_dk, stroke=ink, sw=1.0)


def _draw_twelve_towers(c):
    W, H = c.w, c.h
    paper, ink, terra, teal, ochre = c.colors

    # --- Architectural Frieze Masthead (y = 40..158) ---
    c.text(48, 120, str(YEAR), 76.0, ink, font='black', align='left')
    c.rect(282, 58, 5.5, 64, terra)
    c.text(304, 92, 'CITY OF TWELVE', 30.0, ink, font='serif', align='left', tracking=3.0)
    c.text(306, 118, 'TWELVE IMAGINARY STRUCTURES  /  ARCHITECTURAL ALMANAC', 10.5, teal, font='mono', align='left', tracking=1.1)

    # Right architectural compass emblem
    c.poly([(924, 62), (944, 86), (924, 110), (904, 86)], ochre, stroke=ink, sw=1.2)
    c.poly([(924, 62), (944, 86), (924, 86)], terra)
    c.text(890, 82, '365 DAYS', 11.0, ink, font='mono', align='right', tracking=1.4)
    c.text(890, 100, 'MON - SUN', 10.0, teal, font='mono', align='right', tracking=1.4)

    c.line(48, 142, 952, 142, ink, sw=2.2)
    c.line(48, 148, 952, 148, terra, sw=1.0)

    # --- 3 Columns x 4 Rows Isometric City Matrix (y = 166..1366) ---
    mx0 = 48.0
    my0 = 166.0
    gap_x = 22.0
    gap_y = 18.0
    tile_w = (904.0 - 2 * gap_x) / 3.0  # 286.67
    tile_h = (1200.0 - 3 * gap_y) / 4.0  # 286.5

    bar_colors = [terra, teal, ink]
    for m in range(1, 13):
        gc = (m - 1) % 3
        gr = (m - 1) // 3
        tx = mx0 + gc * (tile_w + gap_x)
        ty = my0 + gr * (tile_h + gap_y)

        # Miniature architectural landmark in top 122 units
        _draw_mini_landmark(c, m, tx + tile_w * 0.5, ty + 84.0, 15.2, paper, ink, terra, teal, ochre)

        # Plinth Header Bar (y = ty + 123 .. ty + 148)
        bar_y = ty + 123.0
        bcol = bar_colors[(m - 1) % 3]
        c.rect(tx, bar_y, tile_w, 25.0, bcol)
        c.text(tx + 10, bar_y + 18.5, MONTH_NAMES[m], 16.5, paper, font='narrow', align='left', tracking=1.2)
        c.text(tx + tile_w - 10, bar_y + 17.5, f'{m:02d}', 12.0, c.mix(paper, ochre, 0.35), font='mono', align='right')

        # Mini 7-column calendar (y = bar_y + 25 .. ty + tile_h)
        cal_y0 = bar_y + 25.0
        col_w = tile_w / 7.0
        # Weekday header
        for col, wd in enumerate(c.headings(WD_1)):
            wcx = tx + (col + 0.5) * col_w
            wcol = terra if c.weekday(col) == 6 else (teal if c.weekday(col) == 5 else c.mix(ink, paper, 0.35))
            c.text(wcx, cal_y0 + 14.0, wd, 9.5, wcol, font='mono', align='center')
        grid_y = cal_y0 + 20.0
        c.line(tx, grid_y, tx + tile_w, grid_y, c.mix(ink, paper, 0.55), sw=0.8)

        row_h = (ty + tile_h - grid_y) / 6.0  # ~18.9
        # Subtle Sunday column tint
        c.rect(tx + c.column(6) * col_w, grid_y, col_w, 6 * row_h, c.mix(paper, terra, 0.11))

        weeks = c.weeks(m)
        for r, wk in enumerate(weeks):
            ry = grid_y + r * row_h
            if r > 0:
                c.line(tx, ry, tx + tile_w, ry, c.mix(ink, paper, 0.86), sw=0.5)
            for col, dnum in enumerate(wk):
                if dnum == 0:
                    continue
                dcx = tx + (col + 0.5) * col_w
                dcy = ry + row_h * 0.52
                c.day(date(YEAR, m, dnum), dcx, dcy)
                d_clr = terra if c.weekday(col) == 6 else ink
                c.text(dcx, dcy + 4.5, str(dnum), 12.5, d_clr, font='bold', align='center')

        c.line(tx, ty + tile_h, tx + tile_w, ty + tile_h, ink, sw=1.0)


# ---------------------------------------------------------------------------
# DESIGN 6: escher-year — "Impossible Monument" (year, P, obsidian + vermilion)
# ---------------------------------------------------------------------------

def _draw_escher_year(c):
    W, H = c.w, c.h
    paper, ink, verm, ash, slate = c.colors

    # --- Subtle Obsidian Gallery Frame & Registration Marks ---
    c.rect(40, 40, W - 80, H - 80, None, stroke=slate, sw=1.2)
    for cx_m, cy_m in [(40, 40), (W - 40, 40), (40, H - 40), (W - 40, H - 40), (40, 778), (W - 40, 778)]:
        _crosshair(c, cx_m, cy_m, 7.0, ash, sw=1.0)

    # --- Woven Colossal "20" / "27" Architectural Masonry Typography ---
    yr_tone = c.mix(slate, ash, 0.24)
    c.text(64, 272, '20', 210.0, yr_tone, font='black', align='left')
    c.text(936, 704, '27', 210.0, yr_tone, font='black', align='right')
    # Fine isometric construction guidelines behind monument
    mcx, mcy = 500.0, 408.0
    for ang in (30, 90, 150, 210, 270, 330):
        rad = math.radians(ang)
        _dashed_line(
            c,
            mcx + math.cos(rad) * 30, mcy + math.sin(rad) * 30,
            mcx + math.cos(rad) * 350, mcy + math.sin(rad) * 350,
            c.mix(paper, ash, 0.35), sw=0.8, dash=5, gap=6,
        )

    # --- Monumental Central Multi-Tier Impossible Isometric Sculpture ---
    iso = Iso(mcx, mcy + 14.0, 46.0)
    h_light = (90.0, 4.8, paper, 0.8)
    h_diag = (30.0, 5.0, ash, 0.75)
    c_top = ink
    c_left = c.mix(ink, slate, 0.42)
    c_right = slate

    # Outer impossible Escher open cube frame (s = 3.4, t = 0.85)
    s, t = 3.4, 0.82
    # Back & side edges of outer paradoxical monolith
    iso.box(c, -s, -s, -s, s + t, -s + t, -s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, -s, -s, -s, -s + t, s + t, -s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, -s, -s, -s, -s + t, -s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, s, -s, -s, s + t, -s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, -s, s, -s, -s + t, s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, -s, -s, s, s + t, -s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, -s, -s, s, -s + t, s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)

    # Inner suspended Vermilion Penrose Tribar core!
    iso_core = Iso(mcx - 10.0, mcy + 18.0, 42.0)
    A = (-2.1, -2.1, -2.1)
    L, ct = 4.2, 0.88
    B = (A[0] + L, A[1], A[2])
    C = (A[0] + L, A[1] + L, A[2])
    D = (A[0] + L, A[1] + L, A[2] + L)
    v_top = c.mix(verm, ink, 0.18)
    v_left = verm
    v_right = c.mix(verm, paper, 0.42)
    iso_core.box(c, A[0], A[1], A[2], B[0] + ct, B[1] + ct, B[2] + ct, v_top, v_left, v_right, stroke=ink, sw=1.4, hatch_l=(90.0, 5.0, paper, 0.65))
    iso_core.box(c, B[0], B[1], B[2], C[0] + ct, C[1] + ct, C[2] + ct, v_top, v_left, v_right, stroke=ink, sw=1.4, hatch_l=(90.0, 5.0, paper, 0.65))
    iso_core.box(c, C[0], C[1], C[2], D[0] + ct, D[1] + ct, D[2] + ct, v_top, v_left, v_right, stroke=ink, sw=1.4, hatch_l=(90.0, 5.0, paper, 0.65))
    # Vermilion seam overlap
    mid_u = A[0] + L * 0.46
    iso_core.poly3(c, [(A[0], A[1] + ct, A[2]), (mid_u, A[1] + ct, A[2]), (mid_u, A[1] + ct, A[2] + ct), (A[0], A[1] + ct, A[2] + ct)], v_left, hatch=(90.0, 5.0, paper, 0.65))
    iso_core.poly3(c, [(A[0], A[1], A[2] + ct), (mid_u, A[1], A[2] + ct), (mid_u, A[1] + ct, A[2] + ct), (A[0], A[1] + ct, A[2] + ct)], v_top)
    iso_core.line3(c, (A[0], A[1], A[2] + ct), (mid_u, A[1], A[2] + ct), ink, 1.4)
    iso_core.line3(c, (A[0], A[1] + ct, A[2] + ct), (mid_u, A[1] + ct, A[2] + ct), ink, 1.4)
    iso_core.line3(c, (A[0], A[1] + ct, A[2]), (mid_u, A[1] + ct, A[2]), ink, 1.4)

    # Front outer cube edges weaving in front of the vermilion core
    iso.box(c, -s, s, -s, s + t, s + t, -s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, s, -s, -s, s + t, s + t, -s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, s, s, -s, s + t, s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, -s, s, s, s + t, s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    iso.box(c, s, -s, s, s + t, s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)
    # Impossible back-bar over-weave
    iso.box(c, -s, -s, 0.5, -s + t, -s + t, s + t, c_top, c_left, c_right, stroke=ink, sw=1.4, hatch_l=h_light)

    # Tiny sculptural white stair flights climbing the outer top edges
    iso.stairs(c, -2.4, s, s + t, 0.2, s + t, s + t + 0.9, 5, '+u', c_top, verm, v_right, stroke=ink, sw=0.9)

    # --- Monument Frieze Rule (y = 746..784) ---
    c.text(54, 766, 'IMPOSSIBLE MONUMENT', 22.0, ink, font='narrow', align='left', tracking=4.0)
    c.text(946, 766, f'ANNUAL POSTER  //  {YEAR}  //  365 DAYS', 11.5, verm, font='mono', align='right', tracking=1.6)
    c.line(54, 778, 946, 778, ink, sw=1.8)

    # --- 4 Columns x 3 Rows Obsidian Architectural Year Matrix (y = 798..1360) ---
    gx0, gy0 = 54.0, 798.0
    gap_x, gap_y = 22.0, 22.0
    tw = (892.0 - 3 * gap_x) / 4.0  # 206.5
    th = (562.0 - 2 * gap_y) / 3.0  # 172.67

    for m in range(1, 13):
        gc = (m - 1) % 4
        gr = (m - 1) // 4
        tx = gx0 + gc * (tw + gap_x)
        ty = gy0 + gr * (th + gap_y)

        # Month header
        c.text(tx, ty + 16, MONTH_NAMES[m], 15.5, ink, font='narrow', align='left', tracking=1.4)
        c.text(tx + tw, ty + 15, f'{m:02d}', 12.0, verm, font='mono', align='right')
        c.line(tx, ty + 23, tx + tw, ty + 23, ash, sw=0.9)

        # Weekday initials
        col_w = tw / 7.0
        for col, wd in enumerate(c.headings(WD_1)):
            cx = tx + (col + 0.5) * col_w
            wcol = verm if c.weekday(col) == 6 else ash
            c.text(cx, ty + 38, wd, 8.8, wcol, font='mono', align='center')

        row_y0 = ty + 45.0
        row_h = (th - 45.0) / 6.0  # 21.28
        # Subtle dark slate Sunday tint
        c.rect(tx + c.column(6) * col_w, row_y0, col_w, 6 * row_h, c.mix(paper, verm, 0.13))

        weeks = c.weeks(m)
        for r, wk in enumerate(weeks):
            ry = row_y0 + r * row_h
            for col, dnum in enumerate(wk):
                if dnum == 0:
                    continue
                cx = tx + (col + 0.5) * col_w
                cy = ry + row_h * 0.52
                c.day(date(YEAR, m, dnum), cx, cy)
                if c.weekday(col) == 6:
                    d_clr = verm
                elif c.weekday(col) == 5:
                    d_clr = c.mix(ink, ash, 0.45)
                else:
                    d_clr = ink
                c.text(cx, cy + 4.2, str(dnum), 11.8, d_clr, font='bold', align='center')

        # Subtle architectural corner crosshairs at bottom-right of each block
        _crosshair(c, tx + tw, ty + th, 3.0, ash, sw=0.7)


# ---------------------------------------------------------------------------
# DESIGN 7: axon-metropolis — "Horizontal Elevation" (year, L, 12x31 facade)
# ---------------------------------------------------------------------------

def _draw_axon_metropolis(c):
    W, H = c.w, c.h
    paper, ink, cobalt, coral, concrete = c.colors

    cob_lt = c.mix(cobalt, paper, 0.30)
    cob_dk = c.mix(cobalt, ink, 0.32)
    cor_lt = c.mix(coral, paper, 0.28)
    cor_dk = c.mix(coral, ink, 0.28)
    con_lt = c.mix(concrete, paper, 0.35)
    con_dk = c.mix(concrete, ink, 0.35)
    hatch_k = (90.0, 4.5, ink, 0.6)
    hatch_c = (30.0, 4.5, cob_dk, 0.65)

    # --- Top-Left Monumental Title in Open Daylight Sky ---
    c.text(46, 102, str(YEAR), 68.0, ink, font='black', align='left')
    c.rect(256, 48, 5.0, 56, cobalt)
    c.text(274, 78, 'HORIZONTAL ELEVATION', 22.0, cobalt, font='narrow', align='left', tracking=2.6)
    c.text(275, 100, 'PANORAMIC CUTAWAY METROPOLIS  //  12 MONTHS  //  365 DAYS', 10.5, c.mix(ink, concrete, 0.4), font='mono', align='left', tracking=1.0)

    # Top-right horizon elevation indicator
    c.text(1368, 74, 'DATUM +00.00M', 10.5, coral, font='mono', align='right', tracking=1.5)
    c.text(1368, 92, 'ISO 30 DEG  //  MON - SUN', 9.5, c.mix(ink, concrete, 0.45), font='mono', align='right', tracking=1.0)

    # --- Panoramic Isometric Cutaway Cityscape Spanning All 12 Columns (y = 110..336) ---
    cal_x = 44.0
    cal_w = 1326.0
    col_w = cal_w / 12.0  # 110.5
    datum_y = 330.0

    # Continuous daylight plaza band & cast shadow horizon
    c.rect(cal_x, 294, cal_w, 36, c.mix(paper, concrete, 0.40))
    _hatch_poly(c, [(cal_x, 304), (cal_x + cal_w, 304), (cal_x + cal_w, 330), (cal_x, 330)], 30.0, 7.0, c.mix(ink, paper, 0.78), sw=0.7)
    c.line(cal_x, datum_y, cal_x + cal_w, datum_y, ink, sw=2.2)

    # Draw 12 interconnected isometric architectural towers/cutaways aligned over Jan..Dec!
    # Each tower sits cleanly centered over its month column with varied heights & silhouettes
    tower_specs = [
        # (h_main, style)
        (4.2, 'step'),     # Jan
        (5.4, 'silo'),     # Feb
        (3.8, 'saw'),      # Mar
        (5.8, 'arch'),     # Apr
        (4.6, 'cut'),      # May
        (6.4, 'spire'),    # Jun
        (4.8, 'dome'),     # Jul
        (5.6, 'cant'),     # Aug
        (4.4, 'gable'),    # Sep
        (6.0, 'cut2'),     # Oct
        (5.0, 'arch2'),    # Nov
        (4.6, 'zigg'),     # Dec
    ]

    for m_idx, (th, style) in enumerate(tower_specs):
        bx_c = cal_x + (m_idx + 0.5) * col_w
        iso = Iso(bx_c, 292.0, 22.0)

        # Ground shadow (tucked cleanly inside calendar horizontal span on far right)
        s_du = 0.28 if m_idx == 11 else 0.50
        iso.cast_shadow_box(c, -1.5, -1.5, 1.5, 1.5, th * 0.65, s_du, -0.32, 0.0, c.mix(concrete, paper, 0.25))

        if style == 'step':
            iso.box(c, -1.8, -1.5, 0, 1.8, 1.5, 1.8, paper, con_lt, con_dk, stroke=ink, sw=1.1, hatch_r=hatch_k)
            iso.box(c, -1.2, -1.2, 1.8, 1.4, 1.0, th, paper, cobalt, cob_dk, stroke=ink, sw=1.1)
            iso.stairs(c, -1.8, 0.2, 0, -0.4, 1.5, 1.8, 5, '-v', paper, coral, cor_dk, stroke=ink, sw=0.8)
        elif style == 'silo':
            iso.box(c, -1.8, -1.4, 0, 1.8, 1.4, 2.0, paper, paper, con_dk, stroke=ink, sw=1.1)
            iso.cylinder(c, -0.4, 0.0, 2.0, th, 1.15, paper, con_lt, cob_dk, stroke=ink, sw=1.1, segs=16, hatch_dark=hatch_k)
            iso.cylinder(c, 1.0, -0.3, 0, 3.8, 0.7, cor_lt, coral, cor_dk, stroke=ink, sw=1.0, segs=14)
        elif style == 'saw':
            for k in range(2):
                u0 = -1.8 + k * 1.8
                iso.box(c, u0, -1.4, 0, u0 + 1.8, 1.4, 2.4, paper, paper, con_lt, stroke=ink, sw=1.0)
                iso.poly3(c, [(u0, 1.4, 2.4), (u0 + 1.8, 1.4, 2.4), (u0 + 1.8, 1.4, 3.8)], cobalt, stroke=ink, sw=1.0)
                iso.poly3(c, [(u0, -1.4, 2.4), (u0 + 1.8, -1.4, 3.8), (u0 + 1.8, 1.4, 3.8), (u0, 1.4, 2.4)], con_lt, stroke=ink, sw=1.0)
                iso.poly3(c, [(u0 + 1.8, -1.4, 2.4), (u0 + 1.8, 1.4, 2.4), (u0 + 1.8, 1.4, 3.8), (u0 + 1.8, -1.4, 3.8)], coral, stroke=ink, sw=1.0)
        elif style == 'arch':
            iso.box(c, -1.8, -1.4, 0, 1.8, 1.4, th, paper, paper, con_dk, stroke=ink, sw=1.1, hatch_r=hatch_k)
            iso.arch_opening(c, 'left', 1.4, -1.2, 1.2, 0, 3.2, 0.5, cobalt, coral, stroke=ink, sw=1.0)
            iso.window_grid(c, 'left', 1.4, -1.3, 1.3, 3.8, th - 0.5, 3, 1, cobalt, ink, sw=0.8)
        elif style == 'cut':
            # Cutaway room showing coral staircase inside!
            iso.box(c, -1.8, -1.5, 0, 1.8, 1.5, 0.5, paper, con_lt, con_dk, stroke=ink, sw=1.0)
            iso.box(c, -1.8, -1.5, 0.5, -1.2, 1.5, th, paper, cobalt, cob_dk, stroke=ink, sw=1.0)
            iso.box(c, -1.2, -1.5, 0.5, 1.8, -0.9, th, paper, con_lt, con_dk, stroke=ink, sw=1.0)
            iso.stairs(c, -1.2, -0.8, 0.5, 1.4, 1.2, 3.4, 7, '+u', paper, coral, cor_dk, stroke=ink, sw=0.85)
        elif style == 'spire':
            iso.box(c, -1.7, -1.5, 0, 1.7, 1.5, 2.6, paper, con_lt, con_dk, stroke=ink, sw=1.1)
            iso.box(c, -1.1, -1.1, 2.6, 1.1, 1.1, 5.4, paper, cobalt, cob_dk, stroke=ink, sw=1.1, hatch_r=hatch_c)
            iso.pyramid(c, -1.1, -1.1, 5.4, 1.1, 1.1, 7.2, coral, cor_dk, stroke=ink, sw=1.1)
        elif style == 'dome':
            iso.box(c, -1.8, -1.5, 0, 1.8, 1.5, 2.2, paper, coral, cor_dk, stroke=ink, sw=1.1)
            iso.cylinder(c, 0, 0, 2.2, 3.2, 1.4, paper, paper, con_dk, stroke=ink, sw=1.0, segs=16)
            iso.dome(c, 0, 0, 3.2, 1.4, 1.6, cob_lt, cobalt, stroke=ink, sw=1.1, ribs=8)
        elif style == 'cant':
            iso.box(c, -1.0, -1.0, 0, 1.0, 1.0, 3.2, paper, con_lt, con_dk, stroke=ink, sw=1.1)
            iso.box(c, -2.0, -1.4, 3.2, 2.0, 1.4, th, paper, coral, cor_dk, stroke=ink, sw=1.1)
            iso.window_grid(c, 'left', 1.4, -1.6, 1.6, 3.7, th - 0.5, 4, 1, paper, ink, sw=0.8)
        elif style == 'gable':
            iso.box(c, -1.8, -1.5, 0, 1.8, 1.5, 3.0, paper, paper, con_dk, stroke=ink, sw=1.1, hatch_r=hatch_k)
            iso.gable_prism(c, -1.8, -1.5, 3.0, 1.8, 1.5, 4.8, 'u', cobalt, cob_dk, coral, stroke=ink, sw=1.1)
        elif style == 'cut2':
            # Clean architectural cutaway tower revealing stepped coral staircase & gallery!
            iso.box(c, -1.8, -1.5, 0, 1.8, 1.5, 2.0, paper, cobalt, cob_dk, stroke=ink, sw=1.1)
            iso.box(c, -1.8, -1.5, 2.0, -0.9, 1.5, th, paper, cobalt, cob_dk, stroke=ink, sw=1.1)
            iso.box(c, -0.9, -1.5, 2.0, 1.8, -0.6, th, paper, con_lt, con_dk, stroke=ink, sw=1.1)
            iso.stairs(c, -0.9, -0.5, 2.0, 1.5, 1.2, 4.4, 6, '-v', paper, coral, cor_dk, stroke=ink, sw=0.85)
            iso.window_grid(c, 'left', 1.5, -1.4, 1.4, 0.5, 1.6, 3, 1, paper, ink, sw=0.8)
        elif style == 'arch2':
            iso.box(c, -1.8, -1.4, 0, 1.8, 1.4, th, paper, con_lt, con_dk, stroke=ink, sw=1.1, hatch_r=hatch_k)
            iso.arch_opening(c, 'left', 1.4, -1.5, -0.2, 0, 2.4, 0.45, ink, cobalt, stroke=ink, sw=0.95)
            iso.arch_opening(c, 'left', 1.4, 0.2, 1.5, 0, 2.4, 0.45, ink, coral, stroke=ink, sw=0.95)
        else:  # zigg
            iso.box(c, -1.9, -1.5, 0, 1.9, 1.5, 1.6, paper, con_lt, con_dk, stroke=ink, sw=1.1)
            iso.box(c, -1.4, -1.2, 1.6, 1.4, 1.2, 3.2, paper, coral, cor_dk, stroke=ink, sw=1.1)
            iso.box(c, -0.8, -0.8, 3.2, 0.8, 0.8, 4.8, paper, cobalt, cob_dk, stroke=ink, sw=1.1)

        # Elevated skybridges linking select adjacent city towers!
        if m_idx in (0, 3, 7, 10):
            br_y = 212.0 if m_idx in (3, 7) else 234.0
            c.rect(bx_c + 24, br_y, col_w - 48, 13.0, coral if m_idx % 2 == 0 else cobalt, stroke=ink, sw=1.0)
            c.line(bx_c + 24, br_y + 4, bx_c + col_w - 24, br_y + 4, paper, sw=0.8)

    # --- 12-Column x 31-Row Architectural Facade Year Matrix (y = 344..958) ---
    hdr_y0 = 344.0
    hdr_h = 38.0
    grid_y0 = hdr_y0 + hdr_h
    grid_h = 956.0 - grid_y0  # 574.0
    row_h = grid_h / 31.0     # 18.516

    for m in range(1, 13):
        cx0 = cal_x + (m - 1) * col_w
        ndays = _month_days(m)

        # Month header frieze block
        c.rect(cx0, hdr_y0, col_w, hdr_h, ink)
        # Cobalt or coral accent cap on top of frieze
        c.rect(cx0, hdr_y0, col_w, 4.5, cobalt if m % 2 == 1 else coral)
        c.text(cx0 + 10, hdr_y0 + 27.5, MONTH_SHORT[m], 18.0, paper, font='narrow', align='left', tracking=1.4)
        c.text(cx0 + col_w - 10, hdr_y0 + 26.0, f'{m:02d}', 11.0, concrete, font='mono', align='right')

        # 31 day floor-slab rows
        for d in range(1, 32):
            ry = grid_y0 + (d - 1) * row_h
            if d <= ndays:
                wd = date(YEAR, m, d).weekday()
                # Cell background fill for stepped diagonal weekend bands!
                if wd == 6:  # Sunday: cobalt architectural bay
                    c.rect(cx0, ry, col_w, row_h, c.mix(paper, cobalt, 0.16))
                    c.rect(cx0, ry, 4.0, row_h, cobalt)
                    num_clr = cobalt
                    wd_clr = cobalt
                elif wd == 5:  # Saturday: cool concrete bay
                    c.rect(cx0, ry, col_w, row_h, c.mix(paper, concrete, 0.48))
                    num_clr = ink
                    wd_clr = cob_dk
                else:
                    num_clr = ink
                    wd_clr = c.mix(ink, concrete, 0.55)

                # Subtle horizontal slab rule
                c.line(cx0, ry, cx0 + col_w, ry, c.mix(ink, paper, 0.85), sw=0.6)

                # Register day center for Engine API!
                c.day(date(YEAR, m, d), cx0 + col_w * 0.5, ry + row_h * 0.5)

                # Day numeral + weekday initial
                by = ry + row_h * 0.5 + 4.0
                c.text(cx0 + 24, by, str(d), 11.5, num_clr, font='bold', align='right')
                c.text(cx0 + 34, by, WD_1[wd], 9.2, wd_clr, font='mono', align='left')

                # Coral architectural datum dot on the 1st of each month
                if d == 1:
                    c.circle(cx0 + col_w - 11, ry + row_h * 0.5, 3.2, coral)
                # Subtle Monday horizontal structural accent
                elif wd == 0:
                    c.line(cx0 + 48, ry + row_h * 0.5, cx0 + col_w - 8, ry + row_h * 0.5, c.mix(ink, paper, 0.88), sw=0.6)
            else:
                # Non-existent tail day: architectural cutaway diagonal hatch!
                c.rect(cx0, ry, col_w, row_h, c.mix(paper, concrete, 0.22))
                _hatch_poly(
                    c,
                    [(cx0, ry), (cx0 + col_w, ry), (cx0 + col_w, ry + row_h), (cx0, ry + row_h)],
                    -45.0, 6.0, c.mix(concrete, ink, 0.25), sw=0.65,
                )

    # Vertical structural mullions between the 12 columns
    for m in range(13):
        vx = cal_x + m * col_w
        c.line(vx, hdr_y0, vx, 956.0, ink, sw=1.1 if m in (0, 12) else 0.85)
    c.line(cal_x, 956.0, cal_x + cal_w, 956.0, ink, sw=1.8)


# ---------------------------------------------------------------------------
# Public Entrypoint
# ---------------------------------------------------------------------------

def draw(c, i, month):
    if i == 0:
        _draw_monolith_axon(c, month)
    elif i == 1:
        _draw_la_muralla(c, month)
    elif i == 2:
        _draw_penrose_foundry(c, month)
    elif i == 3:
        _draw_domino_pavilion(c, month)
    elif i == 4:
        _draw_nocturne_blueprint(c, month)
    elif i == 5:
        _draw_twelve_towers(c)
    elif i == 6:
        _draw_escher_year(c)
    elif i == 7:
        _draw_axon_metropolis(c)
    else:
        raise ValueError(f'Unknown design index: {i}')
