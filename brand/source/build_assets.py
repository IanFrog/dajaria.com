"""Writes the DAJARIA vector brand assets (engraved emblem, direction B) into ../../assets.
Requires: pip install fonttools skia-pathops uharfbuzz brotli"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from logo_b import lockup, emblem, ts
from wm import to_d, rect, U, SUB
A = os.path.join(here, '..', '..', 'assets')
NAVY, WHITE = '#0E2238', '#FFFFFF'

def write(name, path, fill, label='DAJARIA', scale=2):
    x0, y0, x1, y1 = path.bounds; w, h = x1 - x0, y1 - y0
    open(os.path.join(A, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" width="{w*scale:.0f}" height="{h*scale:.0f}" role="img" aria-label="{label}">\n'
        f'  <title>{label}</title>\n  <path fill="{fill}" d="{to_d(path)}"/>\n</svg>\n')

full, compact = lockup(True, 'L'), lockup(False, 'M')
write('logo.svg', full, NAVY); write('logo-white.svg', full, WHITE); write('logo-black.svg', full, '#000000')
write('logo-compact.svg', compact, NAVY); write('logo-compact-white.svg', compact, WHITE)
for cut in 'LMS':
    write(f'emblem-{cut}.svg', emblem(cut), NAVY)
write('emblem-L-white.svg', emblem('L'), WHITE)

def tile(name, size, cut, k):
    """Navy square with the white emblem centred (app icons, favicon)."""
    e = ts(emblem(cut), k, 50 - 50 * k, 50 - 50 * k)
    open(os.path.join(A, name), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="{size}" height="{size}" role="img" aria-label="DAJARIA">\n'
        f'  <title>DAJARIA</title>\n  <rect width="100" height="100" fill="{NAVY}"/>\n  <path fill="{WHITE}" d="{to_d(e)}"/>\n</svg>\n')
tile('app-icon.svg', 512, 'M', 0.72)
# favicon: the small cut alone, navy on transparent — the frame itself is the tile
open(os.path.join(A, 'favicon.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="32" height="32" role="img" aria-label="DAJARIA">\n'
    f'  <title>DAJARIA</title>\n  <rect width="100" height="100" fill="{WHITE}"/>\n  <path fill="{NAVY}" d="{to_d(emblem("S"))}"/>\n</svg>\n')
print('assets written')
