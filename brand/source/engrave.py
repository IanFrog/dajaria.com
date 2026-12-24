"""DAJARIA product drawings, engraved with the same parallel lines as the maps and the logo.
Every part is a shape filled with lines; parts added later stand in front of earlier ones."""
import json, sys
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union
from shapely import affinity as A
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
class Scene:
    def __init__(s, gap=5): s.parts, s.gap, s.ink = [], gap, []       # ink: outlines drawn as they are, hiding nothing
    def add(s, shape, lines, w="a"): s.parts.append((shape, lines, w)); return shape
    # fills -------------------------------------------------------------
    def v(s, shape, step=8, w="a"):
        x0, y0, x1, y1 = shape.bounds; k = max(1, round((x1-x0-3)/step)); xs = np.linspace(x0+1.5, x1-1.5, k+1)
        return s.add(shape, [LineString([(x, y0-1), (x, y1+1)]) for x in xs], w)
    def h(s, shape, step=8, w="a"):
        x0, y0, x1, y1 = shape.bounds; k = max(1, round((y1-y0-3)/step)); ys = np.linspace(y0+1.5, y1-1.5, k+1)
        return s.add(shape, [LineString([(x0-1, y), (x1+1, y)]) for y in ys], w)
    def d(s, shape, step=8, ang=45, w="a"):
        x0, y0, x1, y1 = shape.bounds; cx, cy, r = (x0+x1)/2, (y0+y1)/2, np.hypot(x1-x0, y1-y0)
        return s.add(shape, [A.rotate(LineString([(cx-r, cy+o), (cx+r, cy+o)]), ang, origin=(cx, cy)) for o in np.arange(-r, r, step)], w)
    def rings(s, cx, cy, r0, r1, step=7, w="a", clip=None):
        shape = Point(cx, cy).buffer(r1, 64)
        if r0 > 0: shape = shape.difference(Point(cx, cy).buffer(r0, 64))
        if clip is not None: shape = shape.intersection(clip)
        k = max(1, round((r1-r0-3)/step)); rs = np.linspace(max(r0+1.5, 1.5), r1-1.5, k+1)
        t = np.radians(np.arange(0, 361, 4))
        return s.add(shape, [LineString(np.column_stack([cx+r*np.cos(t), cy+r*np.sin(t)])) for r in rs], w)
    def turn(s, cx, prof, k=9, w="a", smooth=True):
        """Solid of revolution seen from the side: its meridians, like the globe on the home page."""
        p = np.array(prof, float); y = np.linspace(p[0, 0], p[-1, 0], 60 if smooth else 2)
        if smooth:
            from math import isclose
            m = np.gradient(p[:, 1], p[:, 0]); r = []
            for yy in y:
                i = min(max(np.searchsorted(p[:, 0], yy)-1, 0), len(p)-2); H = p[i+1, 0]-p[i, 0]; t = (yy-p[i, 0])/H
                r.append((2*t**3-3*t*t+1)*p[i, 1]+(t**3-2*t*t+t)*H*m[i]+(-2*t**3+3*t*t)*p[i+1, 1]+(t**3-t*t)*H*m[i+1])
            r = np.array(r)
        else: y, r = p[:, 0], p[:, 1]
        shape = Polygon([*zip(cx-r, y), *zip((cx+r)[::-1], y[::-1])]).buffer(0)
        lam = np.linspace(-np.pi/2, np.pi/2, k)
        return s.add(shape, [LineString(np.column_stack([cx+(r-1.4)*np.sin(l), y])) for l in lam], w)
    def path(s):
        out = {"a": "", "b": ""}; front = Polygon()
        for shape, lines, w in reversed(s.parts):
            vis = shape.difference(front.buffer(s.gap, join_style=2)) if not front.is_empty else shape
            vis = vis.buffer(.6)
            for l in lines:
                g = l.intersection(vis)
                for q in getattr(g, "geoms", [g]):
                    if q.geom_type != "LineString" or q.length < 3: continue
                    c = list(q.simplify(.35).coords); closed = c[0] == c[-1]
                    out[w] += "M"+" ".join(f"{n(a)} {n(b)}" for a, b in (c[:-1] if closed else c)) + ("Z" if closed else "")
            front = unary_union([front, shape])
        for l, w in s.ink: out[w] += "M"+" ".join(f"{n(a)} {n(b)}" for a, b in l.simplify(.2).coords)
        return out
def rr(x, y, w, h, r=8): return box(x+r, y+r, x+w-r, y+h-r).buffer(r, 8)
def poly(*p): return Polygon(p)

# ---------------------------------------------------------------- industrial 1000 x 520, ground at y=500
def industrial():
    s = Scene()
    # vertical machining centre
    s.v(box(60, 452, 470, 500), 13, "b")                               # base
    s.v(poly((40, 96), (490, 96), (490, 446), (40, 446)), 8)           # enclosure
    s.h(box(150, 40, 330, 90), 8)                                      # spindle motor housing
    s.v(box(196, 14, 284, 34), 8)
    win = s.add(box(84, 140, 352, 380), [])                            # window: clear
    s.turn(218, [(140, 44), (206, 44), (207, 30), (238, 30), (239, 15), (262, 15)], 9, smooth=False)
    s.turn(218, [(268, 8), (318, 8)], 5, smooth=False)
    s.h(box(170, 324, 268, 342), 7)                                    # workpiece
    s.v(box(112, 348, 324, 364), 9, "b")                               # table
    s.v(box(98, 370, 338, 380), 14)
    s.add(box(376, 140, 466, 300), [])                                 # control panel
    s.h(box(386, 150, 456, 216), 6, "b")
    for r in range(3):
        for c in range(3): s.h(box(386+25*c, 228+23*r, 386+25*c+20, 228+23*r+16), 6)
    # ball bearing
    cx, cy = 660, 168
    s.rings(cx, cy, 112, 146, 7, "b"); s.rings(cx, cy, 38, 62, 7, "b")
    for a in np.radians(np.arange(0, 360, 40)):
        s.rings(cx+87*np.cos(a), cy+87*np.sin(a), 0, 19, 6)
    # end mill
    X = 900; s.turn(X, [(20, 44), (170, 44)], 11, smooth=False)
    for i in range(6):
        y = 178+i*50; f = poly((X-44, y+62), (X+44, y), (X+44, y+40), (X-44, y+102)).intersection(box(X-44, 176, X+44, 500))
        s.d(f, 8, -35, "b")
    # cordless drill
    s.v(rr(560, 456, 150, 44, 8), 9, "b")                              # battery
    s.d(poly((590, 396), (664, 396), (686, 452), (604, 452)), 8, 0)    # grip
    body = s.h(rr(548, 344, 168, 60, 18), 8)
    ch = [(0, 26), (30, 26), (31, 20), (52, 13)]
    for (a, b), (c, d) in zip(ch, ch[1:]):
        if c-a > 2: s.h(poly((722+a, 374-b), (722+c, 374-d), (722+c, 374+d), (722+a, 374+b)), 7, "b")
    s.h(box(780, 370, 834, 378), 5)
    return s.path()

# ---------------------------------------------------------------- energy 640 x 420, ground at y=400
def energy():
    s = Scene()
    # solar module, tilted: 6 x 4 cells
    o, ux, uy = np.array([34, 262.]), np.array([53, 0.]), np.array([15, -56.])
    for i in range(6):
        for j in range(4):
            q = o+i*ux+j*uy; c = [q+a*ux+b*uy for a, b in ((.04, .04), (.96, .04), (.96, .96), (.04, .96))]
            sh = Polygon(c); k = [LineString([q+t*ux+-.1*uy, q+t*ux+1.1*uy]) for t in np.linspace(.14, .86, 6)]
            s.add(sh, k, "b" if (i+j) % 1 == 0 else "a")
    s.v(poly((108, 270), (122, 270), (122, 400), (108, 400)), 5); s.v(box(286, 270, 300, 400), 5)
    s.h(box(80, 392, 328, 400), 5)
    # inverter
    s.v(rr(448, 40, 158, 132, 8), 8); s.add(box(486, 66, 568, 104), []); s.h(box(494, 74, 560, 96), 6, "b")
    for x in (474, 504, 534, 564): s.v(box(x, 178, x+14, 198), 5, "b")
    # storage cabinet
    s.v(box(420, 392, 520, 400), 8, "b")
    for j in range(4): s.h(rr(420, 226+j*41, 100, 36, 5), 7, "b" if j % 2 else "a")
    # cable coil
    s.rings(580, 352, 20, 48, 7)
    return s.path()

# ---------------------------------------------------------------- home 640 x 420, ground at y=400
def home():
    s = Scene()
    # pendant lamp
    s.v(box(497, 0, 503, 74), 3); s.turn(500, [(80, 12), (100, 14)], 4, smooth=False)
    s.turn(500, [(106, 16), (122, 40), (150, 74), (186, 92), (206, 96)], 17, "b")
    # vase
    s.turn(132, [(96, 36), (110, 28), (140, 24), (176, 42), (224, 78), (276, 88), (330, 70), (378, 44), (400, 42)], 17, "b")
    # jug-like carafe
    s.turn(300, [(196, 30), (212, 24), (240, 25), (276, 46), (326, 64), (372, 62), (400, 50)], 13)
    # bowls, stacked
    s.turn(500, [(306, 104), (330, 98), (360, 74), (384, 42), (392, 32), (400, 32)], 15, "b")
    s.turn(500, [(270, 78), (284, 76), (300, 66)], 15)
    return s.path()

# ---------------------------------------------------------------- OEM/ODM 960 x 510, ground at y=500: the drawing, the finished part, the customer's box
def oem():
    s = Scene()
    def line(*g, w="a"):                                               # thin drawn outline on the sheet
        s.ink += [(q, w) for q in g]
    ring = lambda x, y, r: LineString([(x+r*np.cos(t), y+r*np.sin(t)) for t in np.radians(np.arange(0, 361, 4))])
    seg = lambda *p: LineString(p)
    # drawing sheet
    s.v(box(20, 96, 440, 500), 8)
    s.add(box(46, 122, 414, 474), [])
    cx, cy = 168, 262
    line(ring(cx, cy, 92), ring(cx, cy, 36), w="b"); line(ring(cx, cy, 43))
    for a in np.radians(np.arange(30, 390, 60)): line(ring(cx+67*np.cos(a), cy+67*np.sin(a), 11))
    for a, b in ((-108, -14), (-6, 6), (14, 108)): line(seg((cx+a, cy), (cx+b, cy)), seg((cx, cy+a), (cx, cy+b)))
    # section beside it, hatched where the metal is cut
    X = 316
    for y0, y1 in ((cy-92, cy-36), (cy+36, cy+92)): s.d(box(X, y0, X+34, y1), 8, -45)
    line(LineString(box(X, cy-92, X+34, cy+92).exterior.coords), w="b"); line(seg((X, cy-36), (X+34, cy-36)), seg((X, cy+36), (X+34, cy+36)))
    # dimensions and title block
    y = 392; line(seg((cx-92, y), (cx+92, y)), seg((cx-92, 366), (cx-92, y+8)), seg((cx+92, 366), (cx+92, y+8)))
    line(seg((X, y), (X+34, y)), seg((X, 366), (X, y+8)), seg((X+34, 366), (X+34, y+8)))
    s.h(box(286, 424, 402, 462), 7, "b"); s.h(box(58, 438, 180, 462), 7)
    # the part, made
    px, py, R = 590, 172, 132
    s.rings(px, py, 52, R, 7, "b")
    for a in np.radians(np.arange(30, 390, 60)): s.add(Point(px+94*np.cos(a), py+94*np.sin(a)).buffer(15, 32), []); line(ring(px+94*np.cos(a), py+94*np.sin(a), 14), w="b")
    # spanner
    y = 438
    jaw = Point(516, y).buffer(56, 32).difference(poly((440, y-22), (508, y-22), (524, y-11), (524, y+11), (508, y+22), (440, y+22)))
    s.h(unary_union([jaw, box(552, y-17, 650, y+17), Point(672, y).buffer(42, 32)]).difference(Point(672, y).buffer(19, 32)), 6, "b")
    line(ring(672, y, 19), w="b")
    # box with a blank label
    x0, x1, yt, yb, dx, dy = 752, 900, 286, 500, 44, 40
    s.h(poly((x0, yt-5), (x1, yt-5), (x1+dx, yt-dy), (x0+dx, yt-dy)), 7)
    side = poly((x1+5, yt), (x1+dx, yt-dy+5), (x1+dx, yb-dy), (x1+5, yb)); s.v(side, 8)
    s.v(box(x0, yt, x1, yb), 8, "b")
    s.add(box(x0+30, 340, x1-30, 434), []); s.h(box(x0+42, 354, x1-42, 382), 7, "b"); s.h(box(x0+42, 398, x1-42, 420), 7)
    return s.path()
for name, size, d in (("industrial", "960 510", industrial()), ("energy", "640 410", energy()), ("home", "640 410", home()), ("oem", "960 510", oem())):
    open(f"{sys.argv[1]}/draw-{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#0E2238" stroke-linejoin="round" viewBox="0 0 {size}"><path stroke-width="1.9" d="{d["a"]}"/><path stroke-width="3.2" d="{d["b"]}"/></svg>')
