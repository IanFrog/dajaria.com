"""DAJARIA identity — engraved emblem (direction B, selected December 2026).

The emblem is the letter D built from a column and a half-disc of almost equal
area (42 x 100 ~ pi x 50^2 / 2), engraved in fine lines inside a double frame.
It comes in three optical cuts, because fine engraving cannot survive small sizes:
  L  emblem rendered 96 px and larger  — 7 rules, 5 rings and a solid core
  M  40–96 px (website header/footer) — 4 rules, 3 rings and a solid core
  S  under 40 px (favicon)             — solid D in a single frame
Requires: pip install fonttools skia-pathops uharfbuzz brotli
"""
import os, sys
import pathops
from fontTools.pens.recordingPen import RecordingPen
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from wm import rect, rrect, U, SUB, to_d
from glyphs import Face

K = 0.5523
FONTS = os.path.join(here, '..', '..', 'assets', 'fonts')
SERIF = Face(os.path.join(FONTS, 'source-serif-4-latin.woff2'), {'wght': 600})
SANS = Face(os.path.join(FONTS, 'source-sans-3-latin.woff2'), {'wght': 600})

def ts(path, sc, dx, dy):
    rp = RecordingPen(); path.draw(rp); out = pathops.Path(); pen = out.getPen()
    for op, args in rp.value: getattr(pen, op)(*[(x * sc + dx, y * sc + dy) for x, y in args])
    return out
def ring(x0, y0, x1, y1, t): return SUB(rect(x0, y0, x1, y1), rect(x0 + t, y0 + t, x1 - t, y1 - t))
def half_disc(x0, cy, r): return rrect(x0, cy - r, x0 + r, cy + r, tr=(r, r), br=(r, r), k=K)

CUTS = {
    #       outer frame, inner frame, D scale, column rules, gap ratio, rings
    'L': dict(fo=4.0, fi=1.1, s=0.60, n=7, ratio=0.62, rings=5),
    'M': dict(fo=5.0, fi=1.7, s=0.60, n=4, ratio=0.70, rings=3),
    'S': dict(fo=8.0, fi=0.0, s=0.64, n=0, ratio=0.0, rings=0),
}

def emblem(cut='L'):
    c = CUTS[cut]
    frame = ring(0, 0, 100, 100, c['fo'])
    if c['fi']:
        inset = c['fo'] + 3.2 if cut == 'L' else c['fo'] + 3.4
        frame = U(frame, ring(inset, inset, 100 - inset, 100 - inset, c['fi']))
    s = c['s']; size = 100 * s; ox = oy = (100 - size) / 2
    colW, gap, r = 42 * s, 8 * s, 50 * s
    dx0, cy = ox + colW + gap, oy + size / 2
    if c['n'] == 0:
        return U(frame, rect(ox, oy, ox + colW, oy + size), half_disc(dx0, cy, r))
    lw = colW / (c['n'] + (c['n'] - 1) * c['ratio']); lg = lw * c['ratio']
    parts = [frame]
    x = ox
    for i in range(c['n']):
        parts.append(rect(x, oy, x + lw, oy + size)); x += lw + lg
    rr = r
    for i in range(c['rings']):
        inner = rr - lw
        parts.append(SUB(half_disc(dx0, cy, rr), half_disc(dx0 - 0.01, cy, inner)))
        rr = inner - lg
    parts.append(half_disc(dx0, cy, rr))           # solid core: reads as an arch, not a signal icon
    return U(*parts)

def wordmark(cap, tracking=0.16):
    size = cap / 0.66
    pair = {'AJ': -0.02}
    p, w = SERIF.text('DAJARIA', size, 0, cap, tracking=tracking, pair=pair)
    pj, _ = SERIF.text('DAJ', size, 0, cap, tracking=tracking, pair=pair)
    pa, _ = SERIF.text('DA', size, 0, cap, tracking=tracking, pair=pair)
    return p, w, SUB(pj, pa).bounds

def descriptor_fit(txt, cap, width):
    size = cap / 0.66
    _, w0 = SANS.text(txt, size, 0, cap, tracking=0.0)
    return SANS.text(txt, size, 0, cap, tracking=(width - w0) / ((len(txt) - 1) * size))

def lockup(full=True, cut='L'):
    """Emblem height = 100. Full: wordmark, rule (broken where the J passes) and descriptor."""
    E = emblem(cut)
    x = 100 + 22
    if not full:
        cap = 34.0
        wm, ww, _ = wordmark(cap)
        return U(E, ts(wm, 1, x, (100 - cap) / 2))
    cap = 30.0
    wm, ww, (jx0, jy0, jx1, jy1) = wordmark(cap)
    dcap = 8.5; rule_gap = 0.155 * cap; rule_t = 0.9; d_gap = 0.30 * cap
    top = (100 - (cap + rule_gap + rule_t + d_gap + dcap)) / 2 + 1.5
    ry = top + cap + rule_gap
    R = SUB(rect(x, ry, x + ww, ry + rule_t), rect(x + jx0 - 1.6, ry - 1, x + jx1 + 1.6, ry + rule_t + 1))
    D, _ = descriptor_fit('IMPORT & EXPORT  ·  HEFEI', dcap, ww)
    return U(E, ts(wm, 1, x, top), R, ts(D, 1, x, ry + rule_t + d_gap))

if __name__ == '__main__':
    import json
    out = {}
    for k, p in {'full_L': lockup(True, 'L'), 'compact_M': lockup(False, 'M'), 'compact_L': lockup(False, 'L'),
                 'emblem_L': emblem('L'), 'emblem_M': emblem('M'), 'emblem_S': emblem('S')}.items():
        out[k] = {'d': to_d(p), 'b': p.bounds}
        print(k, [round(v, 1) for v in p.bounds], len(out[k]['d']), 'chars')
    json.dump(out, open('/tmp/claude-0/-home-user/4a29c028-372d-5f72-a744-dcfb5ac11f24/scratchpad/logo3/marksB.json', 'w'))
