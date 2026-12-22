import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
NAVY, ROUTE, WATER = "#0E2238", "#B0176A", "#DCE8F1"
_c = {}
def font(w, wd):
    if (w, wd) not in _c: _c[w, wd] = instantiateVariableFont(TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Archivo.ttf")), {"wght": w, "wdth": wd})
    return _c[w, wd]
def word(text, cap, w=600, wd=125, track=0.0, x=0, y=0):
    """Text as outlines; cap height = cap, baseline at y. Returns path, width."""
    f = font(w, wd); gs, cm = f.getGlyphSet(), f.getBestCmap(); k = cap/f["OS/2"].sCapHeight
    d, cx, first = "", 0, True
    for ch in text:
        g = cm[ord(ch)]
        if first:
            b = BoundsPen(gs); gs[g].draw(b); cx = -b.bounds[0]*k; first = False
        p = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); gs[g].draw(TransformPen(p, (k, 0, 0, -k, x+cx, y))); d += p.getCommands()
        cx += gs[g].width*k + track*cap; last = g
    b = BoundsPen(gs); gs[last].draw(b); w_ = cx-track*cap-(gs[last].width-b.bounds[2])*k
    return d, w_
f2 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
def arc(x0, rx, ry, cy, s, stroke, y1=None):
    """Right half of an ellipse centred on x0, clipped at |y| <= y1."""
    y1 = ry if y1 is None else y1; dx = rx*math.sqrt(max(0, 1-(y1/ry)**2))
    return f'<path d="M{f2(x0+dx)} {f2(cy-y1)}A{f2(rx)} {f2(ry)} 0 0 1 {f2(x0+dx)} {f2(cy+y1)}" fill="none" stroke="{s}" stroke-width="{f2(stroke)}"/>'
