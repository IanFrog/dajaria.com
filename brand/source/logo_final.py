"""DAJARIA logo, identity v3. Run: python logo_final.py <assets folder>
The D is two upright lines (Hefei) and circles spreading from one point (Cork), drawn with the
same parallel lines as the maps on the website. Letters: Archivo SemiBold Expanded, outlined."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from logo import *
LIGHT = "#F06AAE"   # route colour on navy
def mark(c=NAVY, r=ROUTE, st=8, gap=5, cols=2, n=3):
    o = "".join(f'<path fill="{c}" d="M{f2(i*(st+gap))} 0h{st}v100h-{st}z"/>' for i in range(cols)); x0 = cols*(st+gap)
    for i in range(n):
        a = 50-i*(st+gap); b = a-st
        o += f'<path fill="{c}" d="M{x0} {50-a}A{a} {a} 0 0 1 {x0} {50+a}V{50+b}A{b} {b} 0 0 0 {x0} {50-b}z"/>'
    k = 50-n*(st+gap); o += f'<path fill="{r}" d="M{x0} {50-k}A{k} {k} 0 0 1 {x0} {50+k}z"/>'
    return o, x0+50
small = lambda c=NAVY, r=ROUTE: mark(c, r, 11, 6.5, 1, 2)      # below 32 px: fewer, thicker lines
def lockup(m, c=NAVY, cap=52, gap=25):
    o, W = m; d, ww = word("DAJARIA", cap, 600, 125, .05, W+gap, 50+cap/2); return o+f'<path fill="{c}" d="{d}"/>', W+gap+ww
svg = lambda body, w, h=100, p=0, x="": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f2(-p)} {f2(-p)} {f2(w+2*p)} {f2(h+2*p)}"{x}>{body}</svg>'
def icon(size=100, k=.56):
    o, W = small("#fff", LIGHT); s = size*k/100
    return f'<path fill="{NAVY}" d="M0 0h{size}v{size}H0z"/><g transform="translate({f2((size-W*s)/2)} {f2(size*(1-k)/2)}) scale({f2(s)})">{o}</g>'
if __name__ == "__main__":
    A = pathlib.Path(sys.argv[1]); w = lambda n, s: (A/n).write_text(s)
    for n, c, r in (("", NAVY, ROUTE), ("-white", "#fff", LIGHT), ("-black", "#000", "#000"), ("-white-mono", "#fff", "#fff")):
        w(f"logo{n}.svg", svg(*lockup(mark(c, r), c))); w(f"mark{n}.svg", svg(*mark(c, r)))
    o, W = small(); w("favicon.svg", svg(f'<g transform="translate({f2((100-W)/2)} 0)">{o}</g>', 100)); w("app-icon.svg", svg(icon(), 100))
    print("lockup", f2(lockup(mark())[1]), "mark", mark()[1], "small", small()[1])
