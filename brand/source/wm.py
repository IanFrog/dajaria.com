"""DAJARIA wordmark — parametric construction.
Coordinates: SVG (y down). Cap height H=100, baseline y=100, cap line y=0."""
import pathops
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import RecordingPen

H = 100.0

def poly(pts):
    p = pathops.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

def rect(x0, y0, x1, y1): return poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])

def rrect(x0, y0, x1, y1, tl=(0,0), tr=(0,0), br=(0,0), bl=(0,0), k=0.64):
    w, h = x1 - x0, y1 - y0
    def cl(r, a, b):
        return (min(r[0], w - a[0]) if r[0] else 0, min(r[1], h - b[1]) if r[1] else 0)
    tr = (min(tr[0], w/2 if tl[0] else w), min(tr[1], h/2 if br[1] else h))
    br = (min(br[0], w/2 if bl[0] else w), min(br[1], h/2 if tr[1] else h))
    bl = (min(bl[0], w/2 if br[0] else w), min(bl[1], h/2 if tl[1] else h))
    tl = (min(tl[0], w/2 if tr[0] else w), min(tl[1], h/2 if bl[1] else h))
    p = pathops.Path()
    def corner(p0, c, p1):
        p.cubicTo(p0[0]+k*(c[0]-p0[0]), p0[1]+k*(c[1]-p0[1]),
                  p1[0]+k*(c[0]-p1[0]), p1[1]+k*(c[1]-p1[1]), *p1)
    p.moveTo(x0+tl[0], y0)
    p.lineTo(x1-tr[0], y0)
    if tr[0]: corner((x1-tr[0],y0),(x1,y0),(x1,y0+tr[1]))
    p.lineTo(x1, y1-br[1])
    if br[0]: corner((x1,y1-br[1]),(x1,y1),(x1-br[0],y1))
    p.lineTo(x0+bl[0], y1)
    if bl[0]: corner((x0+bl[0],y1),(x0,y1),(x0,y1-bl[1]))
    p.lineTo(x0, y0+tl[1])
    if tl[0]: corner((x0,y0+tl[1]),(x0,y0),(x0+tl[0],y0))
    p.close(); return p

def U(*ps):
    out = ps[0]
    for q in ps[1:]:
        out = pathops.op(out, q, pathops.PathOp.UNION)
    return out
def SUB(a, b): return pathops.op(a, b, pathops.PathOp.DIFFERENCE)
def AND(a, b): return pathops.op(a, b, pathops.PathOp.INTERSECTION)

def translate(path, dx, dy=0):
    rp = RecordingPen(); path.draw(rp)
    out = pathops.Path(); pen = out.getPen()
    for op, args in rp.value:
        args = [(x+dx, y+dy) for x, y in args]
        getattr(pen, op)(*args)
    return out

class P:  # default parameters
    S = 17.0        # vertical stem
    T = 15.0        # horizontal stroke (top/bottom of bowls)
    Tb = 14.0       # crossbars / R junction
    Dr = 18.8       # right (heavy) diagonal, horizontal measure
    Dl = 16.6       # left (light) diagonal, horizontal measure
    k = 0.66        # superellipse tension
    D_W = 76; D_rx = 38; D_ry = 44; D_rix = 25; D_riy = 31; D_curve = 18.2
    A_W = 80; A_F = 9.0; A_bar = 25.0   # A width, flat apex width, crossbar bottom height above baseline
    J_W = 52; J_r = 26; J_t = 30.0; J_desc = 0.0; J_over = 1.2
    R_W = 70; R_bw = 66; R_bh = 54; R_rx = 30; R_ry = 26; R_leg_x = 30
    I_W = None

def glyph_D(p):
    W = p.D_W
    outer = rrect(0,0,W,H, tr=(p.D_rx,p.D_ry), br=(p.D_rx,p.D_ry), k=p.k)
    inner = rrect(p.S, p.T, W-p.D_curve, H-p.T, tr=(p.D_rix,p.D_riy), br=(p.D_rix,p.D_riy), k=p.k)
    return SUB(outer, inner), W

def glyph_A(p):
    W = p.A_W; F = p.A_F
    xl, xr = W/2 - F/2, W/2 + F/2
    left = poly([(0,H),(p.Dl,H),(xl+p.Dl,0),(xl,0)])
    right = poly([(W-p.Dr,H),(W,H),(xr,0),(xr-p.Dr,0)])
    yb1 = H - p.A_bar; yb0 = yb1 - p.Tb
    bar = rect(W*0.15, yb0, W*0.85, yb1)
    # clip bar to the A's outer silhouette
    sil = poly([(0,H),(W,H),(xr,0),(xl,0)])
    return AND(U(left, right, bar), sil), W

def glyph_J(p):
    W = p.J_W; r = p.J_r; dsc = p.J_desc
    bottom = H + dsc + p.J_over
    outer = rrect(0, -50, W, bottom, br=(r, r+2), bl=(r, r+2), k=p.k)
    inner = rrect(p.S*0.94, -60, W-p.S, bottom - p.T*1.04, br=(r-p.S*0.75, r-p.T*0.7), bl=(r-p.S*0.75, r-p.T*0.7), k=p.k)
    u = SUB(outer, inner)
    u = AND(u, rect(-1, 0, W+1, bottom+1))
    u = SUB(u, rect(-1, -1, W-p.S-0.01, H + dsc - p.J_t))
    return u, W

def glyph_R(p):
    W = p.R_W; bw = p.R_bw; bh = p.R_bh
    bowl_o = rrect(0,0,bw,bh, tr=(p.R_rx,p.R_ry), br=(p.R_rx,p.R_ry), k=p.k)
    bowl_i = rrect(p.S, p.T, bw-p.D_curve*0.97, bh-p.Tb, tr=(p.R_rx-11,p.R_ry-11), br=(p.R_rx-11,p.R_ry-11), k=p.k)
    bowl = SUB(bowl_o, bowl_i)
    stem = rect(0,0,p.S,H)
    # leg: parallel to A's right diagonal
    slope = (p.A_W/2 - p.A_F/2) / H  # dx per unit dy of A right edge
    y0 = bh - p.Tb
    x_bot_r = W
    x_top_r = W - slope*(H - y0)
    leg = poly([(x_top_r - p.Dr, y0), (x_top_r, y0), (x_bot_r, H), (x_bot_r - p.Dr, H)])
    leg = AND(leg, rect(0, y0, W+1, H))
    return U(bowl, stem, leg), W

def glyph_I(p):
    return rect(0,0,p.S,H), p.S

GLYPHS = {'D':glyph_D, 'A':glyph_A, 'J':glyph_J, 'R':glyph_R, 'I':glyph_I}

# ---------- optical spacing ----------
def flatten(path, n=24):
    rp = RecordingPen(); path.draw(rp)
    segs = []; cur = None; start = None
    for op, args in rp.value:
        if op == 'moveTo': cur = start = args[0]
        elif op == 'lineTo': segs.append((cur, args[0])); cur = args[0]
        elif op == 'curveTo':
            (c1, c2, e) = args; p0 = cur
            prev = p0
            for i in range(1, n+1):
                t = i/n; mt = 1-t
                x = mt**3*p0[0]+3*mt*mt*t*c1[0]+3*mt*t*t*c2[0]+t**3*e[0]
                y = mt**3*p0[1]+3*mt*mt*t*c1[1]+3*mt*t*t*c2[1]+t**3*e[1]
                segs.append((prev,(x,y))); prev=(x,y)
            cur = e
        elif op == 'qCurveTo':
            raise NotImplementedError
        elif op in ('closePath','endPath'):
            if cur != start: segs.append((cur, start))
            cur = start
    return segs

def profile(path, ys):
    segs = flatten(path)
    out = []
    for y in ys:
        xs = []
        for (a, b) in segs:
            if (a[1] <= y < b[1]) or (b[1] <= y < a[1]):
                t = (y - a[1]) / (b[1] - a[1]); xs.append(a[0] + t*(b[0]-a[0]))
        out.append((min(xs), max(xs)) if xs else None)
    return out

YS = [i + 0.5 for i in range(0, 100)]

def side_area(prof, W, side, depth):
    a = 0
    for pr in prof:
        if pr is None: a += depth; continue
        d = (W - pr[1]) if side == 'R' else pr[0]
        a += min(d, depth)
    return a

def build(word='DAJARIA', p=P, base_gap=22.0, depth=26.0, kern=None, return_parts=False):
    kern = kern or {}
    gl = [GLYPHS[c](p) for c in word]
    profs = [profile(g, YS) for g, w in gl]
    # target white area per pair = straight|straight with base_gap
    target = len(YS) * base_gap
    x = 0; parts = []; positions = []
    for i, (g, w) in enumerate(gl):
        if i > 0:
            pg, pw = gl[i-1]
            a = side_area(profs[i-1], pw, 'R', depth) + side_area(profs[i], w, 'L', depth)
            gap = (target - a) / len(YS)
            gap += kern.get(word[i-1:i+1], 0)
            x += gap
        parts.append(translate(g, x)); positions.append(x)
        x += w
    total = U(*parts)
    if return_parts: return total, x, positions
    return total, x

def to_d(path, scale=1.0, dx=0, dy=0, prec=2):
    rp = RecordingPen(); path.draw(rp)
    sp = SVGPathPen(None, ntos=lambda v: (f"{v:.{prec}f}").rstrip('0').rstrip('.'))
    for op, args in rp.value:
        args = [(x*scale+dx, y*scale+dy) for x, y in args]
        getattr(sp, op)(*args)
    return sp.getCommands()

def bounds(path):
    return path.bounds  # (xmin, ymin, xmax, ymax)


# sidebearings as fractions of the straight sidebearing s (classic Tracy-style method)
SB = {  # (left, right) in units of s, measured from glyph bbox
  'D': (1.0, 0.62), 'A': (0.06, 0.06), 'J': (None, 1.0), 'R': (1.0, 0.18), 'I': (1.0, 1.0)}

def build_sb(word='DAJARIA', p=P, s=11.0, kern=None):
    kern = kern or {}
    x = 0; parts = []; prev = None
    for i, c in enumerate(word):
        g, w = GLYPHS[c](p)
        if prev is not None:
            pc, pw = prev
            lsb = SB[c][0]
            if c == 'J':
                # descending J: position by its stem, the hook may tuck under the previous letter
                stem_left = w - p.S
                gap = SB[pc][1]*s + 1.0*s - stem_left
            else:
                gap = SB[pc][1]*s + lsb*s
            x += gap + kern.get(word[i-1:i+1], 0)
        b = g.bounds
        parts.append(translate(g, x)); prev = (c, w); x += w
    return U(*parts), x
